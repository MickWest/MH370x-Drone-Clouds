"""Shared code of the tools of this repository.

What is here:
  - the paths of the repository, and the SHA-256 values of the inputs and of the weights;
  - the SHA-256 of a file, the versions of the libraries, a JSON writer;
  - frames of a video in decode order (OpenCV reads every frame in turn; it never seeks);
  - the palette of the drone video, for figures;
  - the search of the first run: SuperPoint + LightGlue, local affine models and the dense check.
    It is a port of the code of that run, with no change of method (the settings are the constants
    in the section "The search").

torch, transformers and matplotlib are imported only by the functions that need them. So the check of
the inputs runs without them.

All places in the photo are in pixels of the L size of the photo (3000 x 1962). The included photo,
photo/TCom_Aerials0022_XL.jpg (the XL size, 4500 x 2943), is reduced to width 3000 first, as the first
run did with any photo that was not 3000 pixels wide. An L file is used as it is.
"""
import hashlib
import json
import os
import platform
import sys
import time
from pathlib import Path

import numpy as np
import cv2

# ----------------------------------------------------------------------------------------------------
# Paths and known files
# ----------------------------------------------------------------------------------------------------

ROOT = Path(__file__).resolve().parents[1]          # the repository folder
TOOLS = ROOT / 'tools'
DATA = ROOT / 'data'
OUT = ROOT / 'out'                                   # run outputs (the .gitignore excludes out/)
SCRATCH = OUT / 'scratch'                            # working files made from the photo (out/ is not committed)
VIDEO = ROOT / 'videos' / 'stabilized_cleaned.mp4'  # the included video
PHOTO = ROOT / 'photo' / 'TCom_Aerials0022_XL.jpg'   # the included photo (with permission from Textures.com;
                                                     # not under the MIT License: photo/README.md)
MODEL_DIR = ROOT / 'models' / 'lightglue_superpoint'  # the weights (the .gitignore excludes models/)
MODEL_CACHE = ROOT / 'models' / '.hf_cache'          # the download cache of huggingface_hub

VIDEO_SHA256 = 'd1cee423a270b67d9265696af7efb3d080b85050f176c8ec36afbb0fd022b16e'
VIDEO_PROPS = dict(width=1280, height=720, fps=24.0, frames=1489)

PHOTO_NAME = 'Textures.com Aerials0022'
PHOTO_URL = 'https://www.textures.com/download/aerials-0022/53163'
# The copies of the photo that the tools know, by SHA-256. Both sizes have the same framing.
PHOTO_SHA256 = {
    '1ca23ee5198801f20267cc5ac64590361b757627f9c8c6915a201e30dcfa7b8b':
        dict(size='L', width=3000, height=1962, bytes=2226928, file='TCom_Aerials0022_L.jpg'),
    '3448b4eced725cbe8c4db279b2c071a68c43f06711cd10b59fd3e172075a890d':
        dict(size='XL', width=4500, height=2943, bytes=3909179, file='TCom_Aerials0022_XL.jpg'),
}
PHOTO_SIZES = {(3000, 1962): 'L', (4500, 2943): 'XL'}   # (width, height) -> size name

MODEL_REPO = 'ETH-CVG/lightglue_superpoint'
MODEL_REVISION = '5f5f626efee99f37dbc9eafea879d24d297aeab8'
MODEL_URL = 'https://huggingface.co/ETH-CVG/lightglue_superpoint'
MODEL_FILES = {   # file -> (bytes, SHA-256), recorded from the copy that the first search used
    'config.json': (898, 'adea6db482a567b4f01c342b5771f18a0cdcdef047a44974f22e3bf490714471'),
    'model.safetensors': (55016112, '320864fabf972cd00ce314e889cf89039e44c238e08d74d2b42d9cf2e80fc867'),
    'preprocessor_config.json': (234, '481e9a7a4b07cf0230870bf7f5cec1eda3303248e13e2a56bee94825448ff8e0'),
}
MODEL_LICENSE_NOTE = (
    'License of the weights. The weights are not part of this repository, and its MIT license does not '
    'cover them. LightGlue (code and weights) is under the Apache-2.0 license. The SuperPoint weights carry '
    'the license of Magic Leap: "ACADEMIC OR NON-PROFIT ORGANIZATION NONCOMMERCIAL RESEARCH USE ONLY". '
    'The model card of ' + MODEL_REPO + ' says which license applies to the combined model: read it at '
    + MODEL_URL + ' before you download. If you download the weights, you accept that license.')


# ----------------------------------------------------------------------------------------------------
# Small helpers
# ----------------------------------------------------------------------------------------------------

def say(*args):
    """Print a progress line at once."""
    print(*args, flush=True)


def rel(path):
    """A path for printing: relative to the repository folder when it is inside it, so that no output
    holds the name of a machine folder."""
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


OPENCV_PACKAGES = ('opencv-python-headless', 'opencv-python', 'opencv-contrib-python', 'opencv-contrib-python-headless')


def versions(full=True):
    """Versions of Python and of the libraries that a result depends on. A library that is loaded gives its own
    version; the others give the version of the installed package (so nothing is imported here)."""
    from importlib import metadata

    def dist(name):
        try:
            return metadata.version(name)
        except metadata.PackageNotFoundError:
            return None

    v = dict(python=platform.python_version(), platform=platform.platform(terse=True),
             machine=platform.machine(), numpy=np.__version__, opencv=cv2.__version__)
    v['opencv_packages'] = {n: dist(n) for n in OPENCV_PACKAGES if dist(n)}
    if full:
        for key, mod, pkg in (('scipy', 'scipy', 'scipy'), ('pillow', 'PIL', 'pillow'), ('torch', 'torch', 'torch'),
                              ('transformers', 'transformers', 'transformers'),
                              ('huggingface_hub', 'huggingface_hub', 'huggingface-hub'),
                              ('safetensors', 'safetensors', 'safetensors'), ('matplotlib', 'matplotlib', 'matplotlib')):
            m = sys.modules.get(mod)
            v[key] = getattr(m, '__version__', None) if m is not None else dist(pkg)
    return v


def opencv_clash_note(v=None):
    """A warning line when more than one OpenCV package is installed (they share the cv2 module and clash)."""
    v = v or versions(full=False)
    if len(v['opencv_packages']) > 1:
        return ('NOTE: more than one OpenCV package is installed (%s). They clash in one environment: use a fresh '
                'environment with opencv-python-headless only (requirements.txt).'
                % ', '.join('%s %s' % kv for kv in v['opencv_packages'].items()))
    return None


def write_json(path, obj):
    path = Path(path)
    path.parent.mkdir(parents=True, exist_ok=True)
    with open(path, 'w') as f:
        json.dump(obj, f, indent=1)
        f.write('\n')


def parse_range(text):
    """'280-416' -> (280, 416); '336' -> (336, 336)."""
    t = text.replace(' ', '')
    if '-' in t:
        a, b = t.split('-', 1)
        return int(a), int(b)
    return int(t), int(t)


def set_threads(n):
    """Threads of torch and OpenCV. Set OMP_NUM_THREADS etc. before numpy loads (see the tools)."""
    cv2.setNumThreads(int(n))
    try:
        import torch
        torch.set_num_threads(int(n))
    except ImportError:
        pass


def thread_env(n):
    """Environment values for the number of threads; a tool sets them before it imports numpy."""
    return {k: str(n) for k in ('OMP_NUM_THREADS', 'VECLIB_MAXIMUM_THREADS', 'OPENBLAS_NUM_THREADS',
                                'MKL_NUM_THREADS')}


# ----------------------------------------------------------------------------------------------------
# Video
# ----------------------------------------------------------------------------------------------------

def video_props(path, count=False):
    """Width, height, frame rate and frame count (from the file header; with count=True, by reading every
    frame in turn)."""
    cap = cv2.VideoCapture(str(path))
    if not cap.isOpened():
        raise OSError('cannot open the video ' + rel(path))
    p = dict(width=int(cap.get(cv2.CAP_PROP_FRAME_WIDTH)), height=int(cap.get(cv2.CAP_PROP_FRAME_HEIGHT)),
             fps=round(float(cap.get(cv2.CAP_PROP_FPS)), 3), frames_header=int(cap.get(cv2.CAP_PROP_FRAME_COUNT)))
    if count:
        n = 0
        while cap.grab():
            n += 1
        p['frames'] = n
    cap.release()
    return p


def iter_frames(path, wanted):
    """Yield (frame number, BGR frame) for each frame number in `wanted`, in decode order.

    OpenCV reads the frames one after another from frame 0 (grab() for a frame that is not wanted), as the
    first run did. It never seeks: a seek can land on the wrong frame."""
    wanted = sorted(set(int(f) for f in wanted))
    if not wanted:
        return
    last = wanted[-1]
    todo = set(wanted)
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
            else:
                if not cap.grab():
                    break
            f += 1
    finally:
        cap.release()


# ----------------------------------------------------------------------------------------------------
# The palette of the drone video (for figures only)
# ----------------------------------------------------------------------------------------------------

# The cloud background of the drone video runs along one curve of colors, from purple to violet-blue.
# On it, red and green are functions of blue. The table holds (blue, red, green) at 36 points of the
# curve, measured on the grain-removed video (green below 0 is clipped when a picture is drawn).
PALETTE_BRG = np.array([
    (82.77, 34.82, -6.2), (87.22, 33.93, -5.92), (91.66, 33.04, -5.63), (96.11, 32.16, -5.35),
    (100.55, 31.28, -5.05), (105.01, 30.4, -4.76), (109.46, 29.52, -4.47), (113.91, 28.65, -4.17),
    (118.37, 27.78, -3.87), (122.83, 26.91, -3.57), (127.29, 26.04, -3.27), (131.76, 25.18, -2.96),
    (136.22, 24.31, -2.66), (140.69, 23.45, -2.35), (145.16, 22.59, -2.04), (149.63, 21.73, -1.73),
    (154.1, 20.87, -1.42), (158.57, 20.01, -1.1), (163.04, 19.15, -0.79), (167.51, 18.29, -0.47),
    (171.99, 17.44, -0.15), (176.46, 16.58, 0.17), (180.94, 15.72, 0.49), (185.42, 14.86, 0.81),
    (189.89, 14.0, 1.13), (194.37, 13.14, 1.45), (198.85, 12.28, 1.77), (203.32, 11.42, 2.1),
    (207.8, 10.56, 2.42), (212.28, 9.69, 2.75), (216.76, 8.83, 3.07), (221.23, 7.96, 3.4),
    (225.71, 7.09, 3.73), (230.19, 6.21, 4.06), (234.66, 5.34, 4.38), (239.14, 4.46, 4.71)], np.float64)


def palette_rgb_from_blue(blue):
    """An image of blue levels (any shape) -> RGB uint8 in the palette of the drone video. Blue is first
    clipped to the range of the palette's cloud part (about 83 to 239)."""
    b = np.clip(np.asarray(blue, np.float64), PALETTE_BRG[0, 0], PALETTE_BRG[-1, 0])
    r = np.interp(b, PALETTE_BRG[:, 0], PALETTE_BRG[:, 1])
    g = np.interp(b, PALETTE_BRG[:, 0], PALETTE_BRG[:, 2])
    rgb = np.stack([r, np.maximum(g, 0.0), b], -1)
    return np.clip(np.rint(rgb), 0, 255).astype(np.uint8)


def palette_rgb_from_unit(t):
    """Values 0..1 -> RGB uint8 along the palette (0 = the darkest purple, 1 = the brightest violet-blue)."""
    t = np.clip(np.asarray(t, np.float64), 0.0, 1.0)
    return palette_rgb_from_blue(PALETTE_BRG[0, 0] + t * (PALETTE_BRG[-1, 0] - PALETTE_BRG[0, 0]))


# ----------------------------------------------------------------------------------------------------
# The photo
# ----------------------------------------------------------------------------------------------------

def photo_identity(path):
    """SHA-256, size name and dimensions of a photo file. size is 'L' or 'XL' for a known copy, else the
    name that the dimensions give, else None."""
    sha = sha256_file(path)
    im = cv2.imread(str(path), cv2.IMREAD_UNCHANGED)
    if im is None:
        raise OSError('cannot read the image ' + rel(path))
    h, w = im.shape[:2]
    known = PHOTO_SHA256.get(sha)
    return dict(sha256=sha, bytes=os.path.getsize(path), width=w, height=h, known=known is not None,
                size=(known['size'] if known else PHOTO_SIZES.get((w, h))))


def fingerprint(bgr):
    """30 x 20 luminance thumbnail of a whole photo, from the copy at width 3000 (any copy of the same
    framing gives nearly the same values)."""
    g = cv2.cvtColor(bgr.copy(), cv2.COLOR_BGR2GRAY).astype(np.float32)
    return cv2.resize(g, (30, 20), interpolation=cv2.INTER_AREA)


# ----------------------------------------------------------------------------------------------------
# The search (a port of the first run's code; the constants are its settings)
# ----------------------------------------------------------------------------------------------------

X0, X1 = 160, 1120          # the active columns of the drone video (the picture between the black bars)
REGION_H = 760              # height of the photo band that the search gets, at width 3000
PHOTO_W = 3000              # the photo is used at this width (the L size)
TILE_PX = 96                # CLAHE tile size in pixels
CLAHE_CLIP = 3.0
SCALES = (1.5, 2.25, 3.4)   # reductions d of the drone frame: d is about the drone px per photo px of a match
VARIANTS = [(ch, inv, mir) for ch in ('L', 'B') for inv in (0, 1) for mir in (0, 1)]   # 8 forms of the photo
TILE_W, TILE_STEP = 1000, 500
TILE_X0 = list(range(0, PHOTO_W - TILE_W + 1, TILE_STEP))      # 0, 500, 1000, 1500, 2000
PHOTO_TILE_KP = 512         # keypoints per photo tile (the strongest)
DRONE_KP = 512              # keypoints per drone image and reduction
KP_THRESHOLD = 0.0015       # SuperPoint keypoint threshold
PHOTO_PRE_SIGMA = 2.0       # Gaussian blur of the photo value before the stretch and CLAHE
DRONE_PRE_SIGMA = 1.0       # the same for the drone value
TOP_M = 6                   # pairs (reduction, tile form) per frame that go to LightGlue
SCREEN_RATIO = 0.95         # ratio test of the mutual nearest neighbours of the screen
LG_MIN_SCORE = 0.1          # LightGlue match score
MAX_ROT_DEG = 40.0          # limits of a local model
MIN_SV, MAX_SV, MAX_ANISO = 0.33, 3.0, 3.5
BP_SIGMAS = (1.2, 6.0)      # band-pass of the dense check (difference of Gaussians)
CONSENSUS_MIN_SCORE, CONSENSUS_RADIUS = 2.0, 150.0
_ERODE = cv2.getStructuringElement(cv2.MORPH_ELLIPSE, (9, 9))
_clahe_cache = {}


def vname(v):
    """Name of a form of the photo: L or B (luminance or blue), p or i (normal or inverted),
    n or m (as it is or mirrored). Lpn = luminance, normal polarity, not mirrored."""
    return '%s%s%s' % (v[0], 'i' if v[1] else 'p', 'm' if v[2] else 'n')


def describe_variant(name):
    ch = {'L': 'luminance', 'B': 'blue'}[name[0]]
    return '%s, %s, %s' % (ch, 'inverted' if name[1] == 'i' else 'normal polarity',
                           'mirrored' if name[2] == 'm' else 'not mirrored')


def clahe(img, tile=TILE_PX, clip=CLAHE_CLIP):
    h, w = img.shape
    g = (max(1, round(h / tile)), max(1, round(w / tile)))
    key = (g, clip)
    if key not in _clahe_cache:
        _clahe_cache[key] = cv2.createCLAHE(clipLimit=clip, tileGridSize=(g[1], g[0]))
    return _clahe_cache[key].apply(img)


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
        v = cv2.GaussianBlur(v, (0, 0), pre_sigma)
    if valid is None or (valid > 0).sum() > 100:
        lo, hi = np.percentile(v if valid is None else v[valid > 0], [0.5, 99.5])
    else:
        lo, hi = 0, 255
    v = np.clip((v - lo) / max(hi - lo, 1e-3) * 255, 0, 255).astype(np.uint8)
    return clahe(v)


def photo_value(bgr, channel):
    if channel == 'L':
        return cv2.cvtColor(bgr.copy(), cv2.COLOR_BGR2GRAY).astype(np.float32)
    return bgr[..., {'B': 0, 'G': 1, 'R': 2}[channel]].astype(np.float32)


def load_photo(path):
    """The photo at width 3000 (BGR). A larger copy is reduced with INTER_AREA, a smaller one enlarged with
    INTER_CUBIC; a portrait photo is turned to landscape first. These are the rules of the first run."""
    im = cv2.imread(str(path))
    if im is None:
        raise OSError('cannot read the image ' + rel(path))
    if im.shape[0] > im.shape[1]:
        im = cv2.rotate(im, cv2.ROTATE_90_CLOCKWISE)
    if im.shape[1] != PHOTO_W:
        s = PHOTO_W / im.shape[1]
        im = cv2.resize(im, (PHOTO_W, round(im.shape[0] * s)),
                        interpolation=cv2.INTER_AREA if s < 1 else cv2.INTER_CUBIC)
    return im


def photo_band(im, band='top'):
    """The band of the photo that the search gets, and its first row.

    top:      rows 0-759 at width 3000 (the band of the first run for Aerials0022: the sky, the clouds and
              the horizon; the rest of that photo is sea). It says nothing about where in the band to look.
    textured: the 760 rows with the largest band-pass energy (step 20 rows): the rule of the first run for
              the control photos, which gives a control photo the most texture that it has."""
    if band == 'top':
        return im[0:REGION_H].copy(), 0
    if band != 'textured':
        raise ValueError('band must be top or textured')
    L = cv2.cvtColor(im.copy(), cv2.COLOR_BGR2GRAY).astype(np.float32)
    bp = np.abs(cv2.GaussianBlur(L.copy(), (0, 0), 2) - cv2.GaussianBlur(L, (0, 0), 8))
    rows = bp.mean(1)
    cs = np.concatenate([[0], np.cumsum(rows)])
    best = max(range(0, im.shape[0] - REGION_H + 1, 20), key=lambda y: cs[y + REGION_H] - cs[y])
    return im[best:best + REGION_H].copy(), int(best)


def drone_valid_from_bgr(bgr_active):
    """Valid pixels of the cloud background in a BGR frame (active columns). Not valid: hot objects
    (green > 3 or red > 60), gray reticle and text, black bars and borders (blue < 40), bright orbs
    (blue > 235), each grown by 15 px."""
    b = bgr_active[..., 0].astype(np.int16)
    g = bgr_active[..., 1].astype(np.int16)
    r = bgr_active[..., 2].astype(np.int16)
    fg = (g > 3) | (r > 60) | (b < 40) | (b > 235)
    fg = cv2.dilate(fg.astype(np.uint8), cv2.getStructuringElement(cv2.MORPH_ELLIPSE, (15, 15)))
    return (fg == 0).astype(np.uint8)


def frame_to_drone(bgr):
    """Full BGR frame -> (blue value of the active columns as uint8, validity mask)."""
    act = bgr[:, X0:X1] if bgr.shape[1] == 1280 else bgr
    return act[..., 0].copy(), drone_valid_from_bgr(act)


def bandpass(x, s1, s2):
    x = x.astype(np.float32)
    return cv2.GaussianBlur(x.copy(), (0, 0), s1) - cv2.GaussianBlur(x, (0, 0), s2)


# ---------------- SuperPoint + LightGlue (transformers) ----------------

def check_model_files(model_dir=None):
    """[(name, bytes, sha256 or None, ok)] for the files of the pinned revision."""
    d = Path(model_dir or MODEL_DIR)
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
    """SuperPoint keypoints and LightGlue matches, with the keypoints of each image normalized by its own
    size (the transformers code normalizes both images with one size). One pair of images per call:
    pairs padded into one call gave far fewer matches in transformers 4.53."""

    def __init__(self, model_dir=None, threads=4):
        import torch
        from transformers import LightGlueForKeypointMatching
        self.torch = torch
        torch.set_num_threads(int(threads))
        self.model_dir = Path(model_dir or MODEL_DIR)
        self.net = LightGlueForKeypointMatching.from_pretrained(str(self.model_dir), local_files_only=True).eval()

    def detect(self, gray, max_kp=2048, thr=0.005, valid=None):
        """gray: uint8 HxW; valid: optional uint8 mask (keypoints outside it are dropped).
        Returns xy (N, 2 float32 pixel coordinates), scores (N,), descriptors (N, 256 float32)."""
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
            o = np.argsort(-sc)[:max_kp]
            o.sort()
            xy, sc, de = xy[o], sc[o], de[o]
        return xy, sc, de

    @staticmethod
    def _norm(xy, w, h):
        size = np.array([w, h], np.float32)
        return (xy - size / 2) / (max(w, h) / 2)

    def match(self, xa, da, sa, xb, db, sb, min_score=LG_MIN_SCORE):
        """LightGlue matches of one pair. Returns (indices in A, indices in B, scores)."""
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
            matches, scores, *_ = self.net._match_image_pair(K, D, 2, 2, mask=M, output_attentions=False,
                                                             output_hidden_states=False)
            idx = matches[0, 0, :len(xa)].numpy()
            sc = scores[0, 0, :len(xa)].numpy()
        keep = (idx >= 0) & (idx < len(xb)) & (sc >= min_score)
        return np.nonzero(keep)[0], idx[keep], sc[keep]


def mnn(da, db, ratio=0.9):
    """Mutual nearest neighbours of L2-normalized descriptors, with a ratio test on A -> B."""
    if len(da) < 2 or len(db) < 2:
        return np.zeros(0, int), np.zeros(0, int), np.zeros(0, np.float32)
    S = da @ db.T
    j = S.argmax(1)
    i2 = S.argmax(0)
    a = np.arange(len(da))
    mutual = i2[j] == a
    top2 = np.partition(S, -2, axis=1)[:, -2:]
    d1 = np.sqrt(np.maximum(2 - 2 * top2[:, 1], 0))      # distance = sqrt(2 - 2 s)
    d2 = np.sqrt(np.maximum(2 - 2 * top2[:, 0], 1e-9))
    ok = mutual & (d1 < ratio * d2)
    return a[ok], j[ok], S[a[ok], j[ok]]


# ---------------- features ----------------

def photo_tiles(matcher, band):
    """Keypoints of the 8 forms of the photo band, split into the 5 tiles 1000 x 760 (step 500).
    loc: tile coordinates of the form (the input of LightGlue); pxy: band coordinates, not mirrored (the
    geometry)."""
    tiles = []
    for v in VARIANTS:
        val = photo_value(band, v[0])
        if v[1]:
            val = 255 - val
        if v[2]:
            val = val[:, ::-1]
        img = prep_value(val, None, pre_sigma=PHOTO_PRE_SIGMA)
        xy, sc, de = matcher.detect(img, max_kp=0, thr=KP_THRESHOLD)
        for x0 in TILE_X0:
            sel = (xy[:, 0] >= x0) & (xy[:, 0] < x0 + TILE_W)
            txy, tsc, tde = xy[sel], sc[sel], de[sel]
            if len(tsc) > PHOTO_TILE_KP:
                o = np.sort(np.argsort(-tsc)[:PHOTO_TILE_KP])
                txy, tsc, tde = txy[o], tsc[o], tde[o]
            loc = txy - np.array([x0, 0], np.float32)
            pxy = txy.copy()
            if v[2]:
                pxy[:, 0] = PHOTO_W - 1 - pxy[:, 0]
            tiles.append(dict(variant=vname(v), ch=v[0], inv=v[1], mirror=v[2], x0=x0, size=(TILE_W, REGION_H),
                              loc=loc.astype(np.float32), pxy=pxy.astype(np.float32), de=tde.astype(np.float32)))
    return tiles


def scaled(val, valid, d):
    """The drone value and mask reduced by d (INTER_AREA); a pixel stays valid only if all of it was."""
    h, w = val.shape
    sz = (max(8, round(w / d)), max(8, round(h / d)))
    v2 = cv2.resize(val.astype(np.float32), sz, interpolation=cv2.INTER_AREA)
    m2 = (cv2.resize(valid.astype(np.float32), sz, interpolation=cv2.INTER_AREA) > 0.999).astype(np.uint8)
    return v2, m2


def drone_features(matcher, val, valid):
    """Keypoints of one drone image at each reduction d."""
    fs = []
    h, w = val.shape
    for d in SCALES:
        sz = (max(8, round(w / d)), max(8, round(h / d)))
        v2, m2 = scaled(val, valid, d)
        if m2.sum() < 400:
            fs.append(dict(d=d, size=sz, xy=np.zeros((0, 2), np.float32), de=np.zeros((0, 256), np.float32)))
            continue
        img = prep_value(v2, m2, pre_sigma=DRONE_PRE_SIGMA)
        xy, sc, de = matcher.detect(img, max_kp=DRONE_KP, thr=KP_THRESHOLD, valid=cv2.erode(m2.copy(), _ERODE))
        fs.append(dict(d=d, size=sz, xy=xy, de=de))
    return fs


# ---------------- geometry ----------------

def hull_area(pts):
    if len(pts) < 3:
        return 0.0
    return float(cv2.contourArea(cv2.convexHull(pts.astype(np.float32))))


def affine_ok(A, mirror):
    """The limits of a local model: the sign of the determinant agrees with the mirror of the form;
    singular values 0.33-3 (relative to d); anisotropy at most 3.5; rotation at most 40 degrees."""
    M = A[:, :2]
    det = np.linalg.det(M)
    if (det < 0) != bool(mirror):
        return False, None
    s = np.linalg.svd(M, compute_uv=False)
    if s[1] < MIN_SV or s[0] > MAX_SV or s[0] / max(s[1], 1e-6) > MAX_ANISO:
        return False, None
    Mr = M.copy()
    if mirror:
        Mr[:, 0] = -Mr[:, 0]
    rot = np.degrees(np.arctan2(Mr[1, 0] - Mr[0, 1], Mr[0, 0] + Mr[1, 1]))
    if abs(rot) > MAX_ROT_DEG:
        return False, None
    return True, dict(s1=float(s[0]), s2=float(s[1]), rot=float(rot))


def local_models(P, D, conf, mirror, thr=5.0, min_inl=6, max_models=3):
    """Sequential RANSAC of affine maps photo -> reduced drone image, within the limits."""
    models = []
    idx = np.arange(len(P))
    for _ in range(max_models):
        if len(idx) < min_inl:
            break
        A, inl = cv2.estimateAffine2D(P[idx], D[idx], method=cv2.RANSAC, ransacReprojThreshold=thr,
                                      maxIters=3000, confidence=0.999, refineIters=10)
        if A is None:
            break
        inl = inl.ravel().astype(bool)
        n = int(inl.sum())
        if n < min_inl:
            break
        ok, geo = affine_ok(A, mirror)
        sel = idx[inl]
        if ok:
            models.append(dict(A=A, inl=sel, n=n, area=hull_area(D[sel]), conf=float(conf[sel].sum()), **geo))
        idx = idx[~inl]
    return models


# ---------------- the dense check ----------------

def ncc(a, b, m):
    a = a[m]
    b = b[m]
    a = a - a.mean()
    b = b - b.mean()
    den = np.sqrt((a * a).sum() * (b * b).sum())
    return float((a * b).sum() / den) if den > 0 else 0.0


SHIFTS = [(1, 0), (-1, 0), (0, 1), (0, -1), (0.7, 0.7), (-0.7, 0.7), (0.7, -0.7), (-0.7, -0.7)]


def dense_check(dval, dvalid, pval, A, Dpts):
    """Band-passed NCC between the drone segment (hull of the inliers + 10 px, valid pixels) and the photo
    value warped by the model A (photo -> reduced drone image), and the largest NCC of the same model moved by
    half the segment size in 8 directions. Returns (NCC, largest moved NCC, mean moved NCC, segment pixels)."""
    h, w = dval.shape
    hull = cv2.convexHull(Dpts.astype(np.float32)).astype(np.int32)
    seg = np.zeros((h, w), np.uint8)
    cv2.fillConvexPoly(seg, hull, 1)
    seg = cv2.dilate(seg, np.ones((21, 21), np.uint8))
    seg &= (dvalid > 0).astype(np.uint8)
    x, y, bw, bh = cv2.boundingRect(seg.copy())
    if seg.sum() < 300:
        return 0.0, 0.0, 0.0, int(seg.sum())
    bd = bandpass(dval, *BP_SIGMAS)
    res = []
    shifts = [(0, 0)] + [(sx * 0.5 * bw, sy * 0.5 * bh) for sx, sy in SHIFTS]
    for sx, sy in shifts:
        A2 = np.array(A, np.float64).copy()
        A2[0, 2] += sx
        A2[1, 2] += sy
        wp = cv2.warpAffine(pval.copy(), A2, (w, h), flags=cv2.INTER_LINEAR, borderMode=cv2.BORDER_CONSTANT,
                            borderValue=-1)
        inside = cv2.warpAffine(np.ones_like(pval), A2, (w, h), flags=cv2.INTER_NEAREST, borderValue=0) > 0
        m = (seg > 0) & inside
        if m.sum() < 300:
            res.append(np.nan)
            continue
        wpf = np.where(inside, wp, float(pval.mean()))
        bp = bandpass(wpf, *BP_SIGMAS)
        res.append(ncc(bd, bp, m))
    r0 = res[0] if np.isfinite(res[0]) else 0.0
    sh = np.array([v for v in res[1:] if np.isfinite(v)])
    return r0, (float(sh.max()) if len(sh) else 0.0), (float(sh.mean()) if len(sh) else 0.0), int(seg.sum())


# ---------------- one drone image against the photo ----------------

def photo_values(band):
    """The photo values that the dense check warps: L and B, normal and inverted (band coordinates)."""
    pvals = {}
    for ch in ('L', 'B'):
        v = photo_value(band, ch)
        pvals[(ch, 0)] = v
        pvals[(ch, 1)] = 255 - v
    return pvals


def search_image(matcher, tiles, pvals, val, valid, fs=None, item='image'):
    """The three stages of the first run for one drone image (val: uint8 blue value of the active columns,
    valid: mask). Returns (candidates, number of LightGlue pairs).

    Stage 1, the screen: every (reduction, tile form) pair: mutual nearest neighbours (ratio 0.95) and one
    affine RANSAC model (6 px); the 6 pairs with the most inliers go on.
    Stage 2: LightGlue matches, then up to 3 local affine models (5 px, at least 6 inliers) within the limits.
    Stage 3: the dense check of every model. Score = inliers x max(0, NCC - largest moved NCC)."""
    if fs is None:
        fs = drone_features(matcher, val, valid)
    pre = []
    for si, f in enumerate(fs):
        if len(f['xy']) < 8:
            continue
        for ti, t in enumerate(tiles):
            if len(t['de']) < 8:
                continue
            ia, ib, s = mnn(f['de'], t['de'], ratio=SCREEN_RATIO)
            best = 0
            if len(ia) >= 5:
                ms = local_models(t['pxy'][ib], f['xy'][ia], s, t['mirror'], thr=6, min_inl=4, max_models=1)
                best = ms[0]['n'] if ms else 0
            pre.append((best, len(ia), si, ti))
    pre.sort(key=lambda r: (-r[0], -r[1]))
    dcache = {}
    cands = []
    n_lg = 0
    for best, nm, si, ti in pre[:TOP_M]:
        f, t = fs[si], tiles[ti]
        ia, ib, sc = matcher.match(t['loc'], t['de'], t['size'], f['xy'], f['de'], f['size'])
        n_lg += 1
        if len(ia) < 6:
            continue
        P = t['pxy'][ia]
        D = f['xy'][ib]
        for m in local_models(P, D, sc, t['mirror']):
            if si not in dcache:
                dcache[si] = scaled(val, valid, f['d'])
            dv, dm = dcache[si]
            Dp = D[m['inl']]
            r0, rmax, rmean, npix = dense_check(dv, dm, pvals[(t['ch'], t['inv'])], m['A'], Dp)
            score = m['n'] * max(0.0, r0 - rmax)
            cands.append(dict(item=item, d=f['d'], size=list(f['size']), variant=t['variant'], x0=t['x0'],
                              pre_inl=best, pre_mnn=nm, lg_matches=int(len(ia)), n=m['n'], area=round(m['area'], 1),
                              s1=round(m['s1'], 3), s2=round(m['s2'], 3), rot=round(m['rot'], 2),
                              ncc=round(r0, 4), shift_max=round(rmax, 4), shift_mean=round(rmean, 4), seg_px=npix,
                              score=round(score, 3), A=np.round(m['A'], 6).tolist(),
                              P=np.round(P[m['inl']], 2).tolist(), D=np.round(Dp, 2).tolist()))
    return cands, n_lg


def centroid(c):
    return np.array(c['P'], np.float64).mean(0)


def consensus(best_by_item, min_score=CONSENSUS_MIN_SCORE, rad=CONSENSUS_RADIUS):
    """The largest number of different drone images whose best model (score >= 2) lands within 150 photo px
    of one place (the centroid of one of them; on a tie, the one with the highest score, as in the first run,
    which went through the candidates in order of score). Returns (count, place, members)."""
    good = [(k, c) for k, c in best_by_item.items() if c is not None and c['score'] >= min_score]
    good.sort(key=lambda kc: -kc[1]['score'])
    pts = [(k, centroid(c)) for k, c in good]
    top, where, members = 0, None, []
    for k, p in pts:
        mem = [k2 for k2, q in pts if np.linalg.norm(p - q) <= rad]
        if len(mem) > top:
            top, where, members = len(mem), p, mem
    return top, (None if where is None else [round(float(where[0])), round(float(where[1]))]), members
