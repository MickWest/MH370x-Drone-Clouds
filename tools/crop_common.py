"""Shared code of make_crop.py and check_crop.py.

What is here:
  - the paths of the repository and the SHA-256 values of the inputs and of the weights;
  - small helpers (SHA-256, library versions, JSON, paths for printing);
  - frames of a video in decode order (OpenCV reads one frame after the other; it never seeks);
  - the recolored crop: the place of the crop in the photo and the palette of the drone video;
  - the matching of the crop against one frame: SuperPoint keypoints, LightGlue matches, local affine models and
    the dense check. The settings are those of the search of the first run (see tools/find_match.py). One thing
    is different: the photo side is the crop in data/, not the tiles of the whole photo band.

This module does not import tools/common.py, so that the crop check stays the same when the search changes. The
constants that both files hold (paths, SHA-256 values, search settings) must stay equal.

All places in the photo are in pixels of the L size of the photo (3000 x 1962; x to the right, y down).
"""
import hashlib
import json
import os
import platform
import sys
from pathlib import Path

import numpy as np
import cv2

# ----------------------------------------------------------------------------------------------------
# Paths and known files
# ----------------------------------------------------------------------------------------------------

ROOT = Path(__file__).resolve().parents[1]           # the repository folder
DATA = ROOT / 'data'
OUT = ROOT / 'out'                                    # run outputs (the .gitignore excludes out/)
VIDEO = ROOT / 'videos' / 'stabilized_cleaned.mp4'   # the included video
PHOTO = ROOT / 'photo' / 'TCom_Aerials0022_XL.jpg'    # the included photo (with permission from Textures.com;
                                                      # not under the MIT License: photo/README.md)
MODEL_DIR = ROOT / 'models' / 'lightglue_superpoint'  # the weights (tools/fetch_model.py puts them there)
CROP_PNG = DATA / 'aerials0022_crop.png'             # the recolored crop of the photo
CROP_JSON = DATA / 'aerials0022_crop.json'           # its record

VIDEO_SHA256 = 'd1cee423a270b67d9265696af7efb3d080b85050f176c8ec36afbb0fd022b16e'
VIDEO_PROPS = dict(width=1280, height=720, fps=24.0, frames=1489)

PHOTO_NAME = 'Textures.com Aerials0022'
PHOTO_URL = 'https://www.textures.com/download/aerials-0022/53163'
PHOTO_COPIES = {   # SHA-256 -> the copy. Both sizes have the same framing; XL is exactly 1.5 times L.
    '1ca23ee5198801f20267cc5ac64590361b757627f9c8c6915a201e30dcfa7b8b':
        dict(size='L', width=3000, height=1962, bytes=2226928),
    '3448b4eced725cbe8c4db279b2c071a68c43f06711cd10b59fd3e172075a890d':
        dict(size='XL', width=4500, height=2943, bytes=3909179),
}
L_WIDTH, L_HEIGHT = 3000, 1962

MODEL_REPO = 'ETH-CVG/lightglue_superpoint'
MODEL_REVISION = '5f5f626efee99f37dbc9eafea879d24d297aeab8'
MODEL_FILES = {   # file -> (bytes, SHA-256)
    'config.json': (898, 'adea6db482a567b4f01c342b5771f18a0cdcdef047a44974f22e3bf490714471'),
    'model.safetensors': (55016112, '320864fabf972cd00ce314e889cf89039e44c238e08d74d2b42d9cf2e80fc867'),
    'preprocessor_config.json': (234, '481e9a7a4b07cf0230870bf7f5cec1eda3303248e13e2a56bee94825448ff8e0'),
}

# The crop: photo x 1775-2649, y 250-469 in pixels of the L size (x1 and y1 are not included).
CROP_BOX = (1775, 250, 2650, 470)

# The palette of the cloud background of the drone video: one curve of colors from purple to violet-blue. On it,
# red and green are functions of blue. (blue, red, green) at 36 points, measured on the grain-removed video. Green
# below 0 is set to 0 when a picture is made. The same table is in tools/common.py (PALETTE_BRG).
PALETTE_BRG = np.array([
    (82.77, 34.82, -6.20), (87.22, 33.93, -5.92), (91.66, 33.04, -5.63), (96.11, 32.16, -5.35),
    (100.55, 31.28, -5.05), (105.01, 30.40, -4.76), (109.46, 29.52, -4.47), (113.91, 28.65, -4.17),
    (118.37, 27.78, -3.87), (122.83, 26.91, -3.57), (127.29, 26.04, -3.27), (131.76, 25.18, -2.96),
    (136.22, 24.31, -2.66), (140.69, 23.45, -2.35), (145.16, 22.59, -2.04), (149.63, 21.73, -1.73),
    (154.10, 20.87, -1.42), (158.57, 20.01, -1.10), (163.04, 19.15, -0.79), (167.51, 18.29, -0.47),
    (171.99, 17.44, -0.15), (176.46, 16.58, 0.17), (180.94, 15.72, 0.49), (185.42, 14.86, 0.81),
    (189.89, 14.00, 1.13), (194.37, 13.14, 1.45), (198.85, 12.28, 1.77), (203.32, 11.42, 2.10),
    (207.80, 10.56, 2.42), (212.28, 9.69, 2.75), (216.76, 8.83, 3.07), (221.23, 7.96, 3.40),
    (225.71, 7.09, 3.73), (230.19, 6.21, 4.06), (234.66, 5.34, 4.38), (239.14, 4.46, 4.71)], np.float64)
STRETCH_PERCENTILES = (0.5, 99.5)

# ----------------------------------------------------------------------------------------------------
# Settings of the matching (the values of the search of the first run)
# ----------------------------------------------------------------------------------------------------

X0, X1 = 160, 1120          # the active columns of the video (the picture between the black bars)
SCALES = (1.5, 2.25, 3.4)   # reductions d of the frame: d is about the video px per photo px of a match
TILE_PX = 96                # CLAHE tile size in pixels
CLAHE_CLIP = 3.0
KP_THRESHOLD = 0.0015       # SuperPoint keypoint threshold
CROP_KP = 512               # keypoints of the crop (the strongest), as for one photo tile of the first run
DRONE_KP = 512              # keypoints of one frame at one reduction
PHOTO_PRE_SIGMA = 2.0       # Gaussian blur of the photo value before the stretch and CLAHE
DRONE_PRE_SIGMA = 1.0       # the same for the frame
LG_MIN_SCORE = 0.1          # LightGlue match score
RANSAC_PX, MIN_INLIERS, MAX_MODELS = 5.0, 6, 3
MAX_ROT_DEG = 40.0          # limits of a local model
MIN_SV, MAX_SV, MAX_ANISO = 0.33, 3.0, 3.5
BP_SIGMAS = (1.2, 6.0)      # band-pass of the dense check (difference of Gaussians)
MIN_PIXELS = 300            # the dense check needs this many pixels
# The 8 directions in which the dense check moves a placement, by half the size of the segment.
MOVES = [(1, 0), (-1, 0), (0, 1), (0, -1), (0.7, 0.7), (-0.7, 0.7), (0.7, -0.7), (-0.7, -0.7)]
_ERODE = cv2.getStructuringElement(cv2.MORPH_ELLIPSE, (9, 9))
_GROW = cv2.getStructuringElement(cv2.MORPH_ELLIPSE, (15, 15))
_clahe_cache = {}

# The three forms of the crop that the check uses.
FORMS = ('as_is', 'mirrored', 'inverted')
FORM_TEXT = {'as_is': 'the crop as it is', 'mirrored': 'the crop mirrored (left-right)',
             'inverted': 'the crop inverted (dark and bright exchanged)'}


# ----------------------------------------------------------------------------------------------------
# Small helpers
# ----------------------------------------------------------------------------------------------------

def say(*args):
    """Print a progress line at once."""
    print(*args, flush=True)


def rel(path):
    """A path for printing: relative to the repository folder when it is inside it, else the file name only, so
    that no output holds the name of a folder of this computer."""
    p = Path(path).resolve()
    try:
        return str(p.relative_to(ROOT))
    except ValueError:
        return p.name if p.name else str(p)


def sha256_file(path, chunk=1 << 20):
    h = hashlib.sha256()
    with open(path, 'rb') as f:
        while True:
            b = f.read(chunk)
            if not b:
                break
            h.update(b)
    return h.hexdigest()


def versions():
    """Versions of Python and of the libraries that a result depends on (None: not installed)."""
    v = dict(python=platform.python_version(), platform=platform.platform(terse=True), machine=platform.machine(),
             numpy=np.__version__, opencv=cv2.__version__)
    for name in ('torch', 'transformers', 'huggingface_hub', 'safetensors', 'scipy', 'PIL'):
        try:
            mod = __import__(name)
            v['pillow' if name == 'PIL' else name] = getattr(mod, '__version__', '?')
        except Exception:   # a missing library is a fact to record, not an error here
            v['pillow' if name == 'PIL' else name] = None
    return v


def versions_line(v):
    return ', '.join('%s %s' % (k, v[k]) for k in ('python', 'numpy', 'opencv', 'torch', 'transformers', 'pillow',
                                                    'scipy', 'platform', 'machine') if v.get(k))


def write_json(path, obj):
    path = Path(path)
    path.parent.mkdir(parents=True, exist_ok=True)
    with open(path, 'w') as f:
        json.dump(obj, f, indent=1)
        f.write('\n')


def parse_frames(text):
    """'280-416' -> [280, 416]; '336' -> [336, 336]. Several ranges: '0-120,1300-1488'."""
    out = []
    for part in text.replace(' ', '').split(','):
        if not part:
            continue
        if '-' in part:
            a, b = part.split('-', 1)
            out.append([int(a), int(b)])
        else:
            out.append([int(part), int(part)])
    return out


def thread_env(n):
    """Environment values for the number of threads; a tool sets them before it imports numpy."""
    return {k: str(n) for k in ('OMP_NUM_THREADS', 'VECLIB_MAXIMUM_THREADS', 'OPENBLAS_NUM_THREADS',
                                'MKL_NUM_THREADS')}


# ----------------------------------------------------------------------------------------------------
# Video
# ----------------------------------------------------------------------------------------------------

def video_props(path):
    cap = cv2.VideoCapture(str(path))
    if not cap.isOpened():
        raise OSError('cannot open the video ' + rel(path))
    p = dict(width=int(cap.get(cv2.CAP_PROP_FRAME_WIDTH)), height=int(cap.get(cv2.CAP_PROP_FRAME_HEIGHT)),
             fps=round(float(cap.get(cv2.CAP_PROP_FPS)), 3), frames_header=int(cap.get(cv2.CAP_PROP_FRAME_COUNT)))
    cap.release()
    return p


def iter_frames(path, wanted):
    """Yield (frame number, BGR frame) for each frame number in `wanted`, in decode order. OpenCV reads the frames
    one after the other from frame 0 (grab() for a frame that is not wanted). It never seeks: a seek can land on
    the wrong frame."""
    wanted = sorted(set(int(f) for f in wanted))
    if not wanted:
        return
    todo = set(wanted)
    last = wanted[-1]
    cap = cv2.VideoCapture(str(path))
    if not cap.isOpened():
        raise OSError('cannot open the video ' + rel(path))
    f = 0
    try:
        while f <= last:
            if f in todo:
                ok, fr = cap.read()
                if not ok:
                    break
                yield f, fr
            elif not cap.grab():
                break
            f += 1
    finally:
        cap.release()


# ----------------------------------------------------------------------------------------------------
# The photo and the recolored crop
# ----------------------------------------------------------------------------------------------------

def photo_at_L(path):
    """The photo at the L size, 3000 x 1962 (BGR uint8), and what it is. An XL copy (4500 x 2943) is reduced with
    INTER_AREA; every other size is refused, because the crop must have the pixel grid of the L size."""
    sha = sha256_file(path)
    im = cv2.imread(str(path), cv2.IMREAD_COLOR)
    if im is None:
        raise OSError('cannot read the image ' + rel(path))
    h, w = im.shape[:2]
    known = PHOTO_COPIES.get(sha)
    info = dict(file=Path(path).name, sha256=sha, bytes=os.path.getsize(path), width=w, height=h,
                known_copy=known is not None, size=known['size'] if known else None)
    if (w, h) == (L_WIDTH, L_HEIGHT):
        info['size'] = info['size'] or 'L (by its pixel size)'
        return im, info
    if (w, h) == (4500, 2943):
        info['size'] = info['size'] or 'XL (by its pixel size)'
        info['reduced_to'] = [L_WIDTH, L_HEIGHT]
        info['reduction'] = 'cv2.resize INTER_AREA'
        return cv2.resize(im.copy(), (L_WIDTH, L_HEIGHT), interpolation=cv2.INTER_AREA), info
    raise ValueError('%s is %d x %d. The tool takes the L size (3000 x 1962) or the XL size (4500 x 2943) of %s.'
                     % (rel(path), w, h, PHOTO_NAME))


def luminance(bgr):
    """Luminance as OpenCV computes it for a uint8 image (0.299 R + 0.587 G + 0.114 B, rounded), as float32."""
    return cv2.cvtColor(bgr.copy(), cv2.COLOR_BGR2GRAY).astype(np.float32)


def palette_rgb_from_unit(t):
    """Values 0..1 (any shape) -> RGB uint8 along the palette (0 = the darkest purple, 1 = the brightest
    violet-blue)."""
    t = np.clip(np.asarray(t, np.float64), 0.0, 1.0)
    b = PALETTE_BRG[0, 0] + t * (PALETTE_BRG[-1, 0] - PALETTE_BRG[0, 0])
    r = np.interp(b, PALETTE_BRG[:, 0], PALETTE_BRG[:, 1])
    g = np.interp(b, PALETTE_BRG[:, 0], PALETTE_BRG[:, 2])
    rgb = np.stack([r, np.maximum(g, 0.0), b], -1)
    return np.clip(np.rint(rgb), 0, 255).astype(np.uint8)


def recolor(lum, lo, hi):
    """Luminance -> BGR uint8 in the palette of the drone video: t = (L - lo) / (hi - lo), clipped to 0..1."""
    t = (np.asarray(lum, np.float64) - lo) / max(hi - lo, 1e-6)
    rgb = palette_rgb_from_unit(t)
    return np.ascontiguousarray(rgb[..., ::-1])


def load_crop(png=CROP_PNG, record=CROP_JSON):
    """The committed crop (BGR uint8) and its record. Raises an error when the PNG is not the one of the record."""
    rec = json.load(open(record))
    sha = sha256_file(png)
    if sha != rec['sha256']:
        raise ValueError('%s has SHA-256 %s; its record %s says %s' % (rel(png), sha, rel(record), rec['sha256']))
    bgr = cv2.imread(str(png), cv2.IMREAD_COLOR)
    if bgr is None:
        raise OSError('cannot read ' + rel(png))
    if [bgr.shape[1], bgr.shape[0]] != [rec['width'], rec['height']]:
        raise ValueError('%s is %d x %d; its record says %d x %d' % (rel(png), bgr.shape[1], bgr.shape[0],
                                                                    rec['width'], rec['height']))
    return bgr, rec


def crop_value(bgr, form):
    """The value of a form of the crop, as float32: the blue level (it rises with the luminance of the photo along
    the palette). mirrored: left-right; inverted: 255 - blue."""
    v = bgr[..., 0].astype(np.float32)
    if form == 'mirrored':
        v = np.ascontiguousarray(v[:, ::-1])
    elif form == 'inverted':
        v = 255.0 - v
    elif form != 'as_is':
        raise ValueError(form)
    return v


def crop_to_photo(x, y, form, crop_w):
    """Crop pixel coordinates of a form -> photo pixels of the L size (a mirrored form is mapped back)."""
    x = np.asarray(x, np.float64)
    if form == 'mirrored':
        x = (crop_w - 1) - x
    return x + CROP_BOX[0], np.asarray(y, np.float64) + CROP_BOX[1]


# ----------------------------------------------------------------------------------------------------
# Image preparation
# ----------------------------------------------------------------------------------------------------

def clahe(img, tile=TILE_PX, clip=CLAHE_CLIP):
    h, w = img.shape
    g = (max(1, round(h / tile)), max(1, round(w / tile)))
    key = (g, clip)
    if key not in _clahe_cache:
        _clahe_cache[key] = cv2.createCLAHE(clipLimit=clip, tileGridSize=(g[1], g[0]))
    return _clahe_cache[key].apply(img.copy())


def fill_invalid(val, valid, sigma=12):
    """Replace invalid pixels by a normalized-convolution average of the valid pixels near them."""
    v = val.astype(np.float32)
    m = (valid > 0).astype(np.float32)
    num = cv2.GaussianBlur(v * m, (0, 0), sigma)
    den = cv2.GaussianBlur(m.copy(), (0, 0), sigma)
    fill = num / np.maximum(den, 1e-3)
    big = den < 0.05                       # a second pass for large holes
    if big.any():
        num2 = cv2.GaussianBlur(v * m, (0, 0), sigma * 6)
        den2 = cv2.GaussianBlur(m.copy(), (0, 0), sigma * 6)
        fill[big] = (num2 / np.maximum(den2, 1e-4))[big]
    return np.where(m > 0, v, fill)


def prep_value(val, valid=None, pre_sigma=1.0):
    """Value image -> uint8 image for SuperPoint: fill, blur, stretch (0.5-99.5 %), CLAHE."""
    v = val.astype(np.float32)
    if valid is not None:
        v = fill_invalid(v, valid)
    if pre_sigma > 0:
        v = cv2.GaussianBlur(v.copy(), (0, 0), pre_sigma)
    if valid is None or (valid > 0).sum() > 100:
        lo, hi = np.percentile(v if valid is None else v[valid > 0], [0.5, 99.5])
    else:
        lo, hi = 0, 255
    v = np.clip((v - lo) / max(hi - lo, 1e-3) * 255, 0, 255).astype(np.uint8)
    return clahe(v)


def bandpass(x, s1, s2):
    x = x.astype(np.float32)
    return cv2.GaussianBlur(x.copy(), (0, 0), s1) - cv2.GaussianBlur(x.copy(), (0, 0), s2)


def drone_valid(bgr_active):
    """Valid pixels of the cloud background in a BGR frame (active columns). Not valid: hot objects (green > 3 or
    red > 60), the gray reticle and text, black bars and borders (blue < 40), bright orbs (blue > 235); each grown
    by 15 px."""
    b = bgr_active[..., 0].astype(np.int16)
    g = bgr_active[..., 1].astype(np.int16)
    r = bgr_active[..., 2].astype(np.int16)
    fg = ((g > 3) | (r > 60) | (b < 40) | (b > 235)).astype(np.uint8)
    fg = cv2.dilate(fg.copy(), _GROW)
    return (fg == 0).astype(np.uint8)


def frame_value(bgr):
    """Full BGR frame -> (blue value of the active columns as float32, validity mask)."""
    act = bgr[:, X0:X1] if bgr.shape[1] == VIDEO_PROPS['width'] else bgr
    return act[..., 0].astype(np.float32), drone_valid(act)


def scaled(val, valid, d):
    """The frame value and mask reduced by d (INTER_AREA); a pixel stays valid only if all of it was valid."""
    h, w = val.shape
    sz = (max(8, round(w / d)), max(8, round(h / d)))
    v2 = cv2.resize(val.astype(np.float32).copy(), sz, interpolation=cv2.INTER_AREA)
    m2 = (cv2.resize(valid.astype(np.float32).copy(), sz, interpolation=cv2.INTER_AREA) > 0.999).astype(np.uint8)
    return v2, m2


# ----------------------------------------------------------------------------------------------------
# SuperPoint + LightGlue (transformers)
# ----------------------------------------------------------------------------------------------------

def check_model_files(model_dir):
    """[(name, bytes, SHA-256 or None, ok)] for the three files of the pinned revision."""
    d = Path(model_dir)
    out = []
    for name, (nbytes, sha) in MODEL_FILES.items():
        p = d / name
        if not p.exists():
            out.append((name, None, None, False))
            continue
        s = sha256_file(p)
        out.append((name, p.stat().st_size, s, s == sha))
    return out


class Matcher:
    """SuperPoint keypoints and LightGlue matches. The keypoints of each image are normalized by the size of that
    image (the transformers code normalizes both images with one size). One pair of images per call: pairs padded
    into one call gave far fewer matches in transformers 4.53."""

    def __init__(self, model_dir, threads=4):
        import torch
        from transformers import LightGlueForKeypointMatching
        self.torch = torch
        torch.set_num_threads(int(threads))
        torch.manual_seed(0)
        self.net = LightGlueForKeypointMatching.from_pretrained(str(model_dir), local_files_only=True).eval()

    def detect(self, gray, max_kp, thr=KP_THRESHOLD, valid=None):
        """gray: uint8 HxW; valid: optional uint8 mask (keypoints outside it are dropped). max_kp: keep the
        strongest (0: all). Returns xy (N, 2 float32 pixel coordinates), scores (N,), descriptors (N, 256)."""
        torch = self.torch
        with torch.inference_mode():
            kd = self.net.keypoint_detector
            kd.keypoint_decoder.keypoint_threshold = thr
            kd.keypoint_decoder.max_keypoints = -1
            h, w = gray.shape
            p = torch.from_numpy(np.ascontiguousarray(gray)).float()[None, None] / 255.
            k, s, d, mask = kd(p)[:4]
            v = mask[0].bool()
            xy = (k[0, v] * torch.tensor([w, h])).numpy().astype(np.float32)
            sc = s[0, v].numpy().astype(np.float32)
            de = d[0, v].numpy().astype(np.float32)
        if valid is not None and len(xy):
            xi = np.clip(np.rint(xy[:, 0]).astype(int), 0, w - 1)
            yi = np.clip(np.rint(xy[:, 1]).astype(int), 0, h - 1)
            keep = valid[yi, xi] > 0
            xy, sc, de = xy[keep], sc[keep], de[keep]
        if max_kp and len(sc) > max_kp:
            o = np.sort(np.argsort(-sc, kind='stable')[:max_kp])
            xy, sc, de = xy[o], sc[o], de[o]
        return xy, sc, de

    @staticmethod
    def _norm(xy, w, h):
        size = np.array([w, h], np.float32)
        return (xy - size / 2) / (max(w, h) / 2)

    def match(self, xa, da, sa, xb, db, sb, min_score=LG_MIN_SCORE):
        """LightGlue matches of one pair of images (A, B); sa, sb = (width, height). Returns (indices in A,
        indices in B, scores)."""
        torch = self.torch
        if len(xa) < 4 or len(xb) < 4:
            return np.zeros(0, int), np.zeros(0, int), np.zeros(0, np.float32)
        with torch.inference_mode():
            n = max(len(xa), len(xb))
            K = torch.zeros((1, 2, n, 2))
            D = torch.zeros((1, 2, n, 256))
            M = torch.zeros((1, 2, n), dtype=torch.long)
            for j, (x, d, s) in enumerate([(xa, da, sa), (xb, db, sb)]):
                K[0, j, :len(x)] = torch.from_numpy(self._norm(x, *s) + 1.0)
                D[0, j, :len(x)] = torch.from_numpy(d)
                M[0, j, :len(x)] = 1
            # height = width = 2 makes the library's own normalization a shift by 1, which _norm undoes in advance
            matches, scores, *_ = self.net._match_image_pair(K, D, 2, 2, mask=M, output_attentions=False,
                                                             output_hidden_states=False)
            idx = matches[0, 0, :len(xa)].numpy()
            sc = scores[0, 0, :len(xa)].numpy()
        keep = (idx >= 0) & (idx < len(xb)) & (sc >= min_score)
        return np.nonzero(keep)[0], idx[keep], sc[keep]


# ----------------------------------------------------------------------------------------------------
# Geometry
# ----------------------------------------------------------------------------------------------------

def hull_area(pts):
    if len(pts) < 3:
        return 0.0
    return float(cv2.contourArea(cv2.convexHull(pts.astype(np.float32).copy())))


def affine_ok(A):
    """The limits of a local model (crop -> reduced frame): not mirrored (determinant above 0; a mirrored crop is
    a form of its own); singular values 0.33-3 (relative to d); anisotropy at most 3.5; turn at most 40 degrees."""
    M = A[:, :2]
    if np.linalg.det(M) <= 0:
        return False, None
    s = np.linalg.svd(M, compute_uv=False)
    if s[1] < MIN_SV or s[0] > MAX_SV or s[0] / max(s[1], 1e-6) > MAX_ANISO:
        return False, None
    rot = np.degrees(np.arctan2(M[1, 0] - M[0, 1], M[0, 0] + M[1, 1]))
    if abs(rot) > MAX_ROT_DEG:
        return False, None
    return True, dict(s1=float(s[0]), s2=float(s[1]), rot=float(rot))


def local_models(P, D, conf):
    """Sequential RANSAC of affine maps crop -> reduced frame (5 px, at least 6 inliers, up to 3 models), within
    the limits. OpenCV's RANSAC starts from a fixed seed, so the result does not change from run to run."""
    models = []
    idx = np.arange(len(P))
    for _ in range(MAX_MODELS):
        if len(idx) < MIN_INLIERS:
            break
        A, inl = cv2.estimateAffine2D(P[idx].copy(), D[idx].copy(), method=cv2.RANSAC,
                                      ransacReprojThreshold=RANSAC_PX, maxIters=3000, confidence=0.999,
                                      refineIters=10)
        if A is None:
            break
        inl = inl.ravel().astype(bool)
        n = int(inl.sum())
        if n < MIN_INLIERS:
            break
        ok, geo = affine_ok(A)
        sel = idx[inl]
        if ok:
            models.append(dict(A=A, inl=sel, n=n, area=hull_area(D[sel]), **geo))
        idx = idx[~inl]
    return models


# ----------------------------------------------------------------------------------------------------
# The dense check
# ----------------------------------------------------------------------------------------------------

def ncc(a, b, m):
    a = a[m].astype(np.float64)
    b = b[m].astype(np.float64)
    a = a - a.mean()
    b = b - b.mean()
    den = np.sqrt((a * a).sum() * (b * b).sum())
    return float((a * b).sum() / den) if den > 0 else 0.0


def dense_check(dval, dvalid, pval, A, Dpts):
    """Band-passed NCC between the frame segment (hull of the inliers + 10 px, valid pixels) and the crop value
    warped into the reduced frame by the model A, and the NCC of the same model moved by half the segment size in
    each of 8 directions. A moved placement that leaves too little of the crop over the segment (fewer than 300
    pixels) gets no value (None).

    Returns dict(ncc, moved (8 values or None), moved_max, n_moved, seg_px)."""
    h, w = dval.shape
    hull = cv2.convexHull(Dpts.astype(np.float32).copy()).astype(np.int32)
    seg = np.zeros((h, w), np.uint8)
    cv2.fillConvexPoly(seg, hull, 1)
    seg = cv2.dilate(seg.copy(), np.ones((21, 21), np.uint8))
    seg &= (dvalid > 0).astype(np.uint8)
    out = dict(ncc=0.0, moved=[None] * len(MOVES), moved_max=0.0, n_moved=0, seg_px=int(seg.sum()))
    if seg.sum() < MIN_PIXELS:
        return out
    _, _, bw, bh = cv2.boundingRect(seg.copy())
    bd = bandpass(dval, *BP_SIGMAS)
    ones = np.ones_like(pval)
    res = []
    for sx, sy in [(0, 0)] + [(mx * 0.5 * bw, my * 0.5 * bh) for mx, my in MOVES]:
        A2 = np.array(A, np.float64).copy()
        A2[0, 2] += sx
        A2[1, 2] += sy
        wp = cv2.warpAffine(pval.copy(), A2, (w, h), flags=cv2.INTER_LINEAR, borderMode=cv2.BORDER_CONSTANT,
                            borderValue=-1)
        inside = cv2.warpAffine(ones.copy(), A2, (w, h), flags=cv2.INTER_NEAREST, borderValue=0) > 0
        m = (seg > 0) & inside
        if m.sum() < MIN_PIXELS:
            res.append(None)
            continue
        wpf = np.where(inside, wp, float(pval.mean()))
        res.append(ncc(bd, bandpass(wpf, *BP_SIGMAS), m))
    moved = [None if v is None else round(v, 4) for v in res[1:]]
    got = [v for v in res[1:] if v is not None]
    out.update(ncc=res[0] if res[0] is not None else 0.0, moved=moved, moved_max=max(got) if got else 0.0,
               n_moved=len(got))
    return out


def score_of(n, dc):
    """Score = inliers x max(0, NCC at the placement - the largest NCC with the placement moved)."""
    return n * max(0.0, dc['ncc'] - dc['moved_max'])


# ----------------------------------------------------------------------------------------------------
# One frame against the forms of the crop
# ----------------------------------------------------------------------------------------------------

def crop_features(matcher, value):
    """SuperPoint keypoints of one form of the crop (blur 2 px, stretch, CLAHE; the strongest 512)."""
    img = prep_value(value, None, pre_sigma=PHOTO_PRE_SIGMA)
    xy, sc, de = matcher.detect(img, max_kp=CROP_KP)
    return dict(xy=xy, de=de, size=(value.shape[1], value.shape[0]), n_kp=int(len(xy)))


def frame_features(matcher, val, valid):
    """Keypoints of one frame at each reduction d, with the reduced value and mask (for the dense check)."""
    fs = []
    h, w = val.shape
    for d in SCALES:
        v2, m2 = scaled(val, valid, d)
        f = dict(d=d, size=(v2.shape[1], v2.shape[0]), v=v2, m=m2, xy=np.zeros((0, 2), np.float32),
                 de=np.zeros((0, 256), np.float32), w=w, h=h, kx=w / v2.shape[1], ky=h / v2.shape[0])
        if m2.sum() >= 400:
            img = prep_value(v2, m2, pre_sigma=DRONE_PRE_SIGMA)
            f['xy'], _, f['de'] = matcher.detect(img, max_kp=DRONE_KP, valid=cv2.erode(m2.copy(), _ERODE))
        fs.append(f)
    return fs


def match_form(matcher, fs, cf, cval, form):
    """Every model of one form of the crop in one frame (all three reductions). Each model: its score, inliers,
    NCC, moved NCCs, place in the photo (center of its inliers, L pixels), scale and turn."""
    cands = []
    crop_w = cval.shape[1]
    for f in fs:
        if len(f['xy']) < 8 or len(cf['xy']) < 8:
            continue
        ia, ib, sc = matcher.match(cf['xy'], cf['de'], cf['size'], f['xy'], f['de'], f['size'])
        if len(ia) < MIN_INLIERS:
            continue
        P = cf['xy'][ia]
        D = f['xy'][ib]
        for m in local_models(P, D, sc):
            Dp = D[m['inl']]
            dc = dense_check(f['v'], f['m'], cval, m['A'], Dp)
            px, py = crop_to_photo(P[m['inl'], 0], P[m['inl'], 1], form, crop_w)
            # where the placement puts the center of the inliers in the frame (pixels of the full video frame)
            dx, dy = Dp[:, 0].mean(), Dp[:, 1].mean()
            A = np.array(m['A'], np.float64)
            # the photo point (L pixels) that the model puts at the center of the picture (active columns): it does
            # not depend on which part of the frame the inliers cover
            cr = np.array([(f['w'] / 2.0) / f['kx'] - 0.5, (f['h'] / 2.0) / f['ky'] - 0.5, 1.0])
            pc = np.linalg.solve(np.vstack([A, [0.0, 0.0, 1.0]]), cr)
            cx, cy = crop_to_photo(pc[0], pc[1], form, crop_w)
            cands.append(dict(form=form, d=f['d'], lg_matches=int(len(ia)), n=m['n'], ncc=round(dc['ncc'], 4),
                              moved_max=round(dc['moved_max'], 4), n_moved=dc['n_moved'], moved=dc['moved'],
                              seg_px=dc['seg_px'], score=round(score_of(m['n'], dc), 3),
                              photo_x=round(float(px.mean()), 1), photo_y=round(float(py.mean()), 1),
                              center_x=round(float(cx), 1), center_y=round(float(cy), 1),
                              box=[int(np.floor(px.min())), int(np.floor(py.min())), int(np.ceil(px.max())),
                                   int(np.ceil(py.max()))],
                              video_px_per_photo_px=round(float(np.sqrt(f['kx'] * f['ky'] * m['s1'] * m['s2'])), 3),
                              turn_deg=round(m['rot'], 2),
                              frame_x=round(float((dx + 0.5) * f['kx'] - 0.5 + X0), 1),
                              frame_y=round(float((dy + 0.5) * f['ky'] - 0.5), 1),
                              kx=f['kx'], ky=f['ky'], A=np.round(A, 6).tolist(), D=np.round(Dp, 2).tolist()))
    cands.sort(key=lambda c: -c['score'])
    return cands
