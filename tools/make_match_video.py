#!/usr/bin/env python3
"""Make the match video and the animated GIF: the distant clouds of the drone video beside the stock photo
Textures.com Aerials0022, frame by frame.

    python3 tools/make_match_video.py                  # measure every frame, then write the video and the GIF
    python3 tools/make_match_video.py --maps data/match_video_maps.json   # skip the measurement: use these maps
    python3 tools/make_match_video.py --no-video       # only the measurement, the tables and the GIF

Run it from the repository root. It reads
    videos/stabilized_cleaned.mp4          the drone video with the grain and the shake removed (the included video)
    photo/TCom_Aerials0022_XL.jpg          the stock photo (or the L file, 3000 x 1962; --photo PATH)
    data/match_video_seeds.json            three placements of the photo from the search (the start points)
and writes to out/match_video/:
    match_video.mp4         1920 x 1080, H.264, about 58 s: where the frame is in the photo, the frame beside the
                            placed photo, a blink between the two, a moving swipe line, and the fit numbers
    match_blink.gif         about 860 px wide: two frames, each blinking between the video and the placed photo
    match_video_maps.json   the measured map of every frame (photo pixels -> video pixels) and its numbers
    match_video_frames.csv  the same numbers as a table
    summary.json            inputs, settings, SHA-256 of every input and output, file sizes
    stills/                 PNG stills of the video, for a look without a player

What it does, in short:
  1. It reads the frames of the video in order (no seeking).
  2. MEASURE. For each frame it finds the map (an affine map: scale, turn, shear, shift) that puts the photo's
     matched cloud group onto the frame. It registers the photo into the frame with OpenCV's ECC method
     (findTransformECCWithMask, which maximizes the correlation of the two images), on band-passed images, first a
     coarse band, then a fine band. Frame 288 starts from the placement that the search found; each next frame
     starts from the map of the frame before it, and from that map moved on by the last step (and, at frames 352
     and 384, also from the search's placement); the best result counts. The tool goes forward from 288 to the last
     frame and backward to the first frame.
  3. CHECK. For each map it measures the band-passed correlation (NCC) between the frame and the placed photo inside
     the matched region, and again with the placement moved by half the region in 8 directions (a control). A frame
     gets a "measured placement" only if NCC >= 0.20, NCC - (largest moved NCC) >= 0.10, at least 4 moved
     placements could be computed, and the map is close to a turn and zoom (skew <= 10 degrees, ratio of the largest
     to the smallest stretch <= 1.3; a broken map, as at frame 448, has 19.5 degrees and 1.49). Other frames show
     the video only, marked "no measured placement".
  4. DRAW. The photo is drawn only inside the matched cloud group (photo x 1775-2650, y 286-451, pixels of the L
     size): the bounding box of the matched points of the search. Outside it, both panels show the video. The photo
     is recolored with the video's false-color palette, blurred to the sharpness of the video (a Gaussian blur; its
     size is measured: the size that makes the photo most like the frames), and its brightness is matched to the
     video inside the region (one gain for all frames: the median ratio of the spreads; for each frame an offset
     that makes the medians equal). Both sides then go through the SAME contrast stretch. The airliner and other
     things with non-cloud colors (green > 20 or red > 60) are video pixels on both sides. The overlay marks (four
     corner brackets and a center cross, found from the video itself) are drawn as the same gray lines on both
     sides. They are foreground, not cloud. From about frame 360 a near cloud (not in the photo) rises into the
     lower part of the cloud group; the photo is drawn there too, and the mismatch is shown as it is.

No pixel of the photo is moved by hand. Every placement in the video comes from step 2 and passes step 3.

Needs Python 3 with numpy, opencv-python-headless, Pillow and matplotlib (for its DejaVu font and the plot), and
ffmpeg on the PATH. Uses 2 threads by default (--threads).
"""
import argparse
import csv
import datetime as dt
import hashlib
import json
import math
import os
import platform
import shutil
import subprocess
import sys
import time

import numpy as np
import cv2
from PIL import Image, ImageDraw, ImageFont

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(HERE)

# ----------------------------------------------------------------------------------------------- fixed values
VIDEO_SHA256 = 'd1cee423a270b67d9265696af7efb3d080b85050f176c8ec36afbb0fd022b16e'
PHOTO_SHA256 = {'1ca23ee5198801f20267cc5ac64590361b757627f9c8c6915a201e30dcfa7b8b': 'L',
                '3448b4eced725cbe8c4db279b2c071a68c43f06711cd10b59fd3e172075a890d': 'XL'}
CROP_PIXELS_SHA256 = '36b59f770a2495e351e2078ac1d54f9c879b28e5a0f3bd1faeedeb8f4b077974'
L_SIZE, XL_SIZE = (3000, 1962), (4500, 2943)        # x_XL = 1.5 x_L + 0.25 (pixel centers)
FW, FH, FPS = 1280, 720, 24.0
PIC_X0, PIC_X1 = 160, 1120                           # the picture: columns 160-1119 of the video frame
# The photo, in pixels of the L size. BOX: the part that the tool reads (the box of data/aerials0022_crop.png).
# REGION: the matched cloud group (the bounding box of the matched points of the 19 best images of the search); the
# photo is drawn only inside it, and only it enters the registration.
BOX = (1775, 250, 2650, 470)
REGION = (1775, 286, 2650, 451)
BAND = (1450, -60, 2950, 760)                         # the photo part shown in part 1 (L pixels; above y 0 is
                                                      # outside the photo and stays dark)
MATCH_SPAN = (280, 416)
NEAR_CLOUD_FROM = 360          # from about this frame a near cloud (not in the photo) rises into the lower part of the
                               # cloud group (seen in the frames; it only changes a note on the screen)                               # frames where the search found the match in every sampled frame
START_FRAME = 288                                     # the registration starts here (a placement of the search)
# The palette of the drone video's clouds (purple to violet-blue): (blue, red, green) at 36 points; red and green are
# functions of blue. Measured on the grain-removed video; the same table is in data/aerials0022_crop.json.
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
# Registration: two bands (difference of Gaussians), in photo pixels of the L size.
ECC_BANDS = ((4.0, 16.0), (1.5, 6.0))
# Check: the band of the dense cross-check (1.5 and 6 photo pixels), and the rule for a measured placement.
CHECK_BAND = (1.5, 6.0)
RULE = dict(ncc_min=0.20, margin_min=0.10, moved_min=4, skew_max_deg=10.0, axis_ratio_max=1.3)
MOVES = ((1, 0), (1, 1), (0, 1), (-1, 1), (-1, 0), (-1, -1), (0, -1), (1, -1))

# Colors of the drawing (BGR)
WHITE, BLACK, YELLOW, ORANGE, CYAN, GRAY = (255, 255, 255), (0, 0, 0), (40, 215, 255), (48, 114, 244), \
    (230, 200, 40), (150, 150, 150)
BG = (24, 18, 16)


def say(*a):
    print(*a, flush=True)


def sha256(path):
    h = hashlib.sha256()
    with open(path, 'rb') as fh:
        for b in iter(lambda: fh.read(1 << 20), b''):
            h.update(b)
    return h.hexdigest()


def h3(A):
    return np.vstack([np.asarray(A, float), [0.0, 0.0, 1.0]])


def apply(A, pts):
    pts = np.asarray(pts, float).reshape(-1, 2)
    return (np.asarray(A, float)[:, :2] @ pts.T).T + np.asarray(A, float)[:, 2]


def scale_of(A):
    return float(math.sqrt(abs(np.linalg.det(np.asarray(A, float)[:, :2]))))


def rel(p):
    """A path for printing: relative to the repository root when it is inside it."""
    p = os.path.abspath(p)
    return os.path.relpath(p, ROOT) if p.startswith(ROOT + os.sep) else os.path.basename(p)


# ----------------------------------------------------------------------------------------------- inputs
def load_photo(args):
    """The photo value in the BOX (L pixels; float32, larger = brighter) and, if the photo file is there, the
    natural-color band of part 1. Falls back to the recolored crop of data/ when no photo is given."""
    path = args.photo
    if path and os.path.exists(path):
        im = cv2.imread(path, cv2.IMREAD_COLOR)
        if im is None:
            sys.exit('cannot read the photo: %s' % path)
        h, w = im.shape[:2]
        if (w, h) == XL_SIZE:
            size = 'XL'
            L = cv2.resize(im, L_SIZE, interpolation=cv2.INTER_AREA)
        elif (w, h) == L_SIZE:
            size, L = 'L', im
        else:
            sys.exit('the photo is %d x %d; this tool needs the XL (4500 x 2943) or L (3000 x 1962) file of '
                     'Textures.com Aerials0022' % (w, h))
        digest = sha256(path)
        if PHOTO_SHA256.get(digest) != size:
            say('WARNING: the SHA-256 of the photo (%s...) is not the one of the records. The numbers in '
                'match_video_frames.csv tell whether it is the same picture.' % digest[:12])
        lum = cv2.cvtColor(L, cv2.COLOR_BGR2GRAY).astype(np.float32)
        x0, y0, x1, y1 = BOX
        value = lum[y0:y1, x0:x1].copy()
        # the natural-color band of part 1, from the file itself (XL pixels when the XL file is given)
        s, off = (1.5, 0.25) if size == 'XL' else (1.0, 0.0)
        bx0, by0, bx1, by1 = BAND
        band = crop_padded(im, *[int(round(v * s + off)) for v in (bx0, by0, bx1, by1)])
        return dict(kind='photo', file=rel(path), size=size, sha256=digest, value=value, band=band.copy(),
                    band_box=BAND, band_note='the photo in its own colors')
    crop = args.crop
    if crop and os.path.exists(crop):
        im = cv2.imread(crop, cv2.IMREAD_COLOR)
        if im is None or im.shape[:2] != (BOX[3] - BOX[1], BOX[2] - BOX[0]):
            sys.exit('cannot read the crop %s, or it is not %d x %d' % (crop, BOX[2] - BOX[0], BOX[3] - BOX[1]))
        say('No photo at %s: using the recolored crop %s (blue rises linearly with the photo brightness).'
            % (path, rel(crop)))
        pix = hashlib.sha256(np.ascontiguousarray(im).tobytes()).hexdigest()   # BGR order, as in the records
        if pix != CROP_PIXELS_SHA256:
            say('WARNING: the pixels of the crop are not the ones of the records (SHA-256 %s...).' % pix[:12])
        return dict(kind='crop', file=rel(crop), size='L', sha256=sha256(crop), pixels_sha256=pix,
                    value=im[..., 0].astype(np.float32), band=im.copy(), band_box=BOX,
                    band_note='the recolored crop (no photo file was given)')
    sys.exit('no photo: put the stock photo at photo/TCom_Aerials0022_XL.jpg, or give --photo PATH')


def crop_padded(im, x0, y0, x1, y1):
    """im[y0:y1, x0:x1]; the parts outside the image are dark."""
    out = np.zeros((y1 - y0, x1 - x0, 3), np.uint8)
    out[:] = BG
    h, w = im.shape[:2]
    a0, b0, a1, b1 = max(x0, 0), max(y0, 0), min(x1, w), min(y1, h)
    if a1 > a0 and b1 > b0:
        out[b0 - y0:b1 - y0, a0 - x0:a1 - x0] = im[b0:b1, a0:a1]
    return out


def read_frames(path, first, last):
    """Frames first..last of the video, read in decode order (OpenCV reads one frame after the other)."""
    cap = cv2.VideoCapture(path)
    if not cap.isOpened():
        sys.exit('cannot read the video: %s' % path)
    out, f = {}, 0
    while f <= last:
        ok, fr = cap.read()
        if not ok:
            break
        if fr.shape[:2] != (FH, FW):
            sys.exit('the video must be %d x %d' % (FW, FH))
        if f >= first:
            out[f] = fr
        f += 1
    cap.release()
    if last not in out:
        sys.exit('the video ends at frame %d; it needs frame %d' % (f - 1, last))
    return out


# ----------------------------------------------------------------------------------------------- masks
def foreground(bgr, dil=0):
    """Hot objects (the airliner, its edges: green > 3 or red > 60), black borders (blue < 40) and overexposed
    pixels (blue > 235): the rule of the search. Grown by `dil` px."""
    b = bgr[..., 0].astype(np.int16)
    g = bgr[..., 1].astype(np.int16)
    r = bgr[..., 2].astype(np.int16)
    fg = ((g > 3) | (r > 60) | (b < 40) | (b > 235)).astype(np.uint8)
    if dil:
        fg = cv2.dilate(fg, cv2.getStructuringElement(cv2.MORPH_ELLIPSE, (dil, dil)))
    return fg > 0


def hot_objects(bgr, dil=0):
    """Hot objects only, for the drawing (the airliner, its exhaust, the small orbs): green > 20 or red > 60, grown by
    `dil` px. (The cloud palette itself reaches green 5 at its bright end, so the search's rule green > 3 also takes
    the brightest cloud.)"""
    m = ((bgr[..., 1] > 20) | (bgr[..., 2] > 60)).astype(np.uint8)
    if dil:
        m = cv2.dilate(m, cv2.getStructuringElement(cv2.MORPH_ELLIPSE, (dil, dil)))
    return m > 0


def border_shift(bgr):
    """The shift of the picture by the stabilization, from its black borders (whole pixels; the encoder rounds the
    edges to 2 px). The picture of the grain-removed video fills columns 160-1119 and all rows."""
    lit = bgr.max(axis=2) > 12
    c = np.nonzero(lit.mean(0) > 0.5)[0]
    r = np.nonzero(lit.mean(1) > 0.5)[0]
    dx = 0.5 * ((c[0] - PIC_X0) + (c[-1] - (PIC_X1 - 1)))
    dy = float(r[0]) if r[0] > 0 else -float((FH - 1) - r[-1])
    return float(dx), dy


def overlay_reference(frames):
    """The overlay marks (four corner brackets and a center cross) in the coordinates of the unshifted picture. They
    stay at fixed screen pixels while the clouds move, so the median of the high-passed luma over many frames (each
    moved back by its border shift) keeps them and loses the clouds. Threshold: 8 robust standard deviations; parts
    of fewer than 40 px are dropped; grown by 9 px (the mask for the measurement). The lines themselves are the lobe
    of one sign with fewer pixels (a thin line has wider halos of the other sign): the mask for the drawing."""
    stack = []
    for f in sorted(frames)[::2]:
        fr = frames[f]
        dx, dy = border_shift(fr)
        Y = cv2.cvtColor(fr, cv2.COLOR_BGR2GRAY).astype(np.float32)
        hp = Y - cv2.GaussianBlur(Y, (0, 0), 3)
        hp = cv2.warpAffine(hp, np.float32([[1, 0, -dx], [0, 1, -dy]]), (FW, FH))
        stack.append(np.clip(np.round(hp * 256), -32000, 32000).astype(np.int16))   # 1/256 gray-level steps
    med = np.median(np.array(stack), axis=0).astype(np.float32) / 256.0
    pic = med[:, PIC_X0 + 20:PIC_X1 - 20]
    sd = 1.4826 * float(np.median(np.abs(pic - np.median(pic))))
    def parts(m):
        m = m.astype(np.uint8)
        m[:, :PIC_X0 + 16] = 0
        m[:, PIC_X1 - 16:] = 0
        m[:12] = 0
        m[-12:] = 0
        n, lab, st, _ = cv2.connectedComponentsWithStats(m)
        out = np.zeros_like(m)
        for i in range(1, n):
            if st[i, cv2.CC_STAT_AREA] >= 40:
                out[lab == i] = 1
        return out
    keep = parts(np.abs(med) > 8 * sd)
    lobes = [parts(med > 8 * sd), parts(med < -8 * sd)]
    core = min(lobes, key=lambda x: x.sum() if x.any() else 1e12)      # thin lines, for the drawing only
    keep = cv2.dilate(keep, cv2.getStructuringElement(cv2.MORPH_ELLIPSE, (9, 9)))
    return keep, core, dict(frames_used=len(stack), robust_sd=round(sd, 4), pixels=int(keep.sum()),
                            line_pixels=int(core.sum()))


def overlay_mask(ref, bgr):
    dx, dy = border_shift(bgr)
    return cv2.warpAffine(ref, np.float32([[1, 0, dx], [0, 1, dy]]), (FW, FH), flags=cv2.INTER_NEAREST) > 0


def region_polygon(M):
    """The matched cloud group (REGION) in frame pixels, for the map M (BOX pixels -> frame pixels)."""
    x0, y0, x1, y1 = REGION
    pts = np.array([[x0, y0], [x1, y0], [x1, y1], [x0, y1]], float) - [BOX[0], BOX[1]]
    return apply(M, pts)


def poly_mask(poly, shape=(FH, FW)):
    m = np.zeros(shape, np.uint8)
    cv2.fillConvexPoly(m, np.round(np.asarray(poly) * 16).astype(np.int32), 1, lineType=cv2.LINE_8, shift=4)
    return m > 0


# ----------------------------------------------------------------------------------------------- measurement
def nconv(v, m, s):
    """Gaussian blur by normalized convolution: only pixels with m > 0 count."""
    return cv2.GaussianBlur(v * m, (0, 0), s) / np.maximum(cv2.GaussianBlur(m, (0, 0), s), 1e-3)


H_HALF = np.array([[2.0, 0.0, 0.5], [0.0, 2.0, 0.5], [0.0, 0.0, 1.0]])   # half-size pixels -> frame pixels


class Registrar:
    def __init__(self, value, overlay_ref):
        self.value = value.astype(np.float32)
        self.rmask = np.zeros(self.value.shape, np.uint8)
        self.rmask[REGION[1] - BOX[1]:REGION[3] - BOX[1] + 1, REGION[0] - BOX[0]:REGION[2] - BOX[0]] = 1
        self.overlay_ref = overlay_ref

    def frame_input(self, bgr):
        """Half-size blue channel of the frame (the chroma grid of the video, where the cloud signal is) and its
        mask: background pixels only (not foreground grown by 9 px, not the overlay marks)."""
        v = bgr[..., 0].astype(np.float32)
        ok = ~(foreground(bgr, 9) | overlay_mask(self.overlay_ref, bgr))
        ok[:, :PIC_X0] = False
        ok[:, PIC_X1:] = False
        vh = cv2.resize(v, (FW // 2, FH // 2), interpolation=cv2.INTER_AREA)
        mh = (cv2.resize(ok.astype(np.float32), (FW // 2, FH // 2), interpolation=cv2.INTER_AREA) > 0.999)
        return vh, mh.astype(np.float32)

    def ecc(self, vh, mh, M, band):
        """One ECC run in one band. M: BOX pixels -> frame pixels. Returns (new M, correlation) or (None, nan)."""
        s = scale_of(M) / 2.0                      # half-size frame pixels per photo pixel
        s1, s2 = band
        t = (nconv(vh, mh, max(1.0, s1 * s)) - nconv(vh, mh, s2 * s)).astype(np.float32)
        p = (cv2.GaussianBlur(self.value, (0, 0), max(s1, 0.5 / s)) -
             cv2.GaussianBlur(self.value, (0, 0), s2)).astype(np.float32)
        W = (np.linalg.inv(h3(M)) @ H_HALF)[:2].astype(np.float32)        # half-size frame -> BOX pixels
        crit = (cv2.TERM_CRITERIA_COUNT | cv2.TERM_CRITERIA_EPS, 200, 1e-6)
        try:
            r, W = cv2.findTransformECCWithMask(t, p, (mh > 0).astype(np.uint8), self.rmask, W,
                                                cv2.MOTION_AFFINE, crit, 1)
        except cv2.error:
            return None, float('nan')
        Mn = np.linalg.inv(h3(W.astype(float)) @ np.linalg.inv(H_HALF))[:2]
        return Mn, float(r)

    def register(self, bgr, starts):
        """ECC from each start (coarse band, then fine band); the result with the higher fine correlation wins."""
        vh, mh = self.frame_input(bgr)
        best = None
        for name, M0 in starts:
            M1, r1 = self.ecc(vh, mh, M0, ECC_BANDS[0])
            if M1 is None or not (0.2 < scale_of(M1) < 20):
                continue
            M2, r2 = self.ecc(vh, mh, M1, ECC_BANDS[1])
            if M2 is None or not (0.2 < scale_of(M2) < 20):
                continue
            if best is None or r2 > best['ecc_fine']:
                best = dict(M=M2, ecc_coarse=r1, ecc_fine=r2, start=name)
        return best

    def check(self, bgr, M):
        """Band-passed NCC (the band of the dense cross-check: 1.5 and 6 photo pixels) between the frame and the
        placed photo, over the region's background pixels in the picture; and the same with the placement moved by
        half the region's extent in the picture, in 8 directions. A moved placement counts if it still covers at
        least 40 % as many pixels."""
        s = scale_of(M)
        v = bgr[..., 0].astype(np.float32)
        ok = ~(foreground(bgr, 15) | overlay_mask(self.overlay_ref, bgr))
        ok[:, :PIC_X0] = False
        ok[:, PIC_X1:] = False
        okf = ok.astype(np.float32)
        s1, s2 = max(1.0, CHECK_BAND[0] * s), CHECK_BAND[1] * s
        bv = nconv(v, okf, s1) - nconv(v, okf, s2)
        m0 = poly_mask(region_polygon(M)) & ok
        n0 = int(m0.sum())
        if n0 < 2000:
            return dict(ncc=float('nan'), moved=[None] * 8, moved_max=float('nan'), n_moved=0, pixels=n0)
        ys, xs = np.nonzero(m0)
        hw, hh = 0.5 * float(xs.max() - xs.min()), 0.5 * float(ys.max() - ys.min())
        res = []
        for k, (dx, dy) in enumerate(((0, 0),) + MOVES):
            Mm = np.array(M, float).copy()
            Mm[0, 2] += dx * hw
            Mm[1, 2] += dy * hh
            reg = poly_mask(region_polygon(Mm))
            mm = reg & ok
            if k and mm.sum() < 0.4 * n0:
                res.append(None)
                continue
            pw = cv2.warpAffine(self.value, Mm, (FW, FH), flags=cv2.INTER_LINEAR, borderMode=cv2.BORDER_REFLECT)
            rf = reg.astype(np.float32)
            bp = nconv(pw, rf, s1) - nconv(pw, rf, s2)
            x = bv[mm].astype(np.float64)
            y = bp[mm].astype(np.float64)
            x -= x.mean()
            y -= y.mean()
            d = math.sqrt(float((x * x).sum() * (y * y).sum()))
            res.append(float((x * y).sum() / d) if d > 0 else None)
        moved = res[1:]
        got = [x for x in moved if x is not None]
        return dict(ncc=res[0] if res[0] is not None else float('nan'), moved=moved,
                    moved_max=max(got) if got else float('nan'), n_moved=len(got), pixels=n0)


def photo_center(M):
    """The photo point (L pixels) at the center of the picture (frame x 639.5, y 359.5)."""
    p = np.linalg.solve(h3(M), [639.5, 359.5, 1.0])
    return float(p[0] + BOX[0]), float(p[1] + BOX[1])


def turn_deg(M):
    A = np.asarray(M, float)[:, :2]
    return float(math.degrees(math.atan2(A[1, 0] - A[0, 1], A[0, 0] + A[1, 1])))


def measure(frames, reg, seeds, first, last):
    """The map of every frame first..last: forward from START_FRAME, then backward."""
    seed = {int(s['frame']): (h3(s['model_L_to_frame']) @ np.array([[1, 0, BOX[0]], [0, 1, BOX[1]], [0, 0, 1.0]]))[:2]
            for s in seeds['seeds']}
    if START_FRAME not in seed:
        sys.exit('the seed file has no placement for frame %d' % START_FRAME)
    out = {}
    t0 = time.time()
    for direction in (+1, -1):
        rng = range(START_FRAME, last + 1) if direction > 0 else range(START_FRAME - 1, first - 1, -1)
        hist = [seed[START_FRAME]]
        for f in rng:
            starts = []
            if len(hist) >= 2:   # constant motion: the step from the frame before last to the last frame, once more
                D = h3(hist[-1]) @ np.linalg.inv(h3(hist[-2]))
                starts.append(('neighbour (constant motion)', (D @ h3(hist[-1]))[:2]))
            starts.append(('neighbour' if f != START_FRAME else 'search placement', hist[-1]))
            if f in seed and f != START_FRAME:
                starts.append(('search placement', seed[f]))
            r = reg.register(frames[f], starts)
            if r is None:
                say('  frame %d: the registration failed' % f)
                continue
            hist.append(r['M'])
            hist = hist[-2:]
            out[f] = r
            if f % 20 == 0:
                say('  frame %d: correlation %.3f (coarse %.3f), %.2f video px per photo px, %.0f s'
                    % (f, r['ecc_fine'], r['ecc_coarse'], scale_of(r['M']), time.time() - t0))
    return out


def shape_of(M):
    """How far the map is from a plain turn and zoom: the skew (the angle between the images of the photo's x and y
    axes, less 90 degrees) and the axis ratio (largest / smallest stretch)."""
    A = np.asarray(M, float)[:, :2]
    ax = math.degrees(math.atan2(A[1, 0], A[0, 0]))
    ay = math.degrees(math.atan2(-A[0, 1], A[1, 1]))
    sv = np.linalg.svd(A, compute_uv=False)
    return abs(ax - ay), float(sv[0] / sv[1])


def accepted(q):
    return (np.isfinite(q['ncc']) and q['n_moved'] >= RULE['moved_min'] and q['ncc'] >= RULE['ncc_min'] and
            q['ncc'] - q['moved_max'] >= RULE['margin_min'] and q['skew_deg'] <= RULE['skew_max_deg'] and
            q['axis_ratio'] <= RULE['axis_ratio_max'])


# ----------------------------------------------------------------------------------------------- drawing helpers
FONT_CACHE = {}


def font(px, bold=False):
    key = (px, bold)
    if key not in FONT_CACHE:
        path = None
        try:
            from matplotlib import font_manager
            path = font_manager.findfont(font_manager.FontProperties(family='DejaVu Sans',
                                                                     weight='bold' if bold else 'normal'))
        except Exception:
            path = None
        FONT_CACHE[key] = ImageFont.truetype(path, px) if path else ImageFont.load_default()
    return FONT_CACHE[key]


class Page:
    """One output picture: a numpy BGR canvas, and text drawn with Pillow at the end."""

    def __init__(self, w=1920, h=1080, color=BG):
        self.img = np.zeros((h, w, 3), np.uint8)
        self.img[:] = color
        self.texts = []

    def put(self, bgr, x, y):
        h, w = bgr.shape[:2]
        self.img[y:y + h, x:x + w] = bgr

    def text(self, x, y, s, px=26, color=WHITE, bold=False, anchor='la', halo=None, box=None):
        self.texts.append((x, y, s, px, color, bold, anchor, halo, box))

    def done(self):
        im = Image.fromarray(self.img[..., ::-1])
        d = ImageDraw.Draw(im)
        for x, y, s, px, color, bold, anchor, halo, box in self.texts:
            f = font(px, bold)
            if box is not None:
                l, t, r, b = d.textbbox((x, y), s, font=f, anchor=anchor)
                d.rectangle((l - 8, t - 6, r + 8, b + 6), fill=box[::-1])
            if halo is not None:
                d.text((x, y), s, font=f, fill=color[::-1], anchor=anchor, stroke_width=3, stroke_fill=halo[::-1])
            else:
                d.text((x, y), s, font=f, fill=color[::-1], anchor=anchor)
        return np.ascontiguousarray(np.asarray(im)[..., ::-1])


def polyline(img, pts, color, thick=2, closed=True, halo=True):
    p = np.round(np.asarray(pts, float) * 16).astype(np.int32).reshape(-1, 1, 2)
    if halo:
        cv2.polylines(img, [p], closed, BLACK, thick + 2, cv2.LINE_AA, shift=4)
    cv2.polylines(img, [p], closed, color, thick, cv2.LINE_AA, shift=4)


def marks(img, xs, ys, size=9):
    """Thin reference crosses at fixed pixels (the same in every state of a blink)."""
    for x in xs:
        for y in ys:
            x, y = int(round(x)), int(round(y))
            for c, t in ((BLACK, 3), (WHITE, 1)):
                cv2.line(img, (x - size, y), (x + size, y), c, t, cv2.LINE_AA)
                cv2.line(img, (x, y - size), (x, y + size), c, t, cv2.LINE_AA)


class Palette:
    def __init__(self):
        self.lo, self.hi = PALETTE_BRG[0, 0], PALETTE_BRG[-1, 0]
        v = np.linspace(self.lo, self.hi, 1024)
        bgr = np.stack([np.interp(v, PALETTE_BRG[:, 0], PALETTE_BRG[:, k]) for k in (0, 2, 1)], -1)
        self.lut = np.clip(np.round(bgr), 0, 255).astype(np.uint8)

    def __call__(self, value):
        i = np.clip(np.round((value - self.lo) / (self.hi - self.lo) * 1023), 0, 1023).astype(np.int32)
        return self.lut[i]


def running_median(vals, half):
    vals = np.asarray(vals, float)
    out = np.empty_like(vals)
    for i in range(len(vals)):
        w = vals[max(0, i - half):i + half + 1]
        w = w[np.isfinite(w)]
        out[i] = np.median(w) if len(w) else np.nan
    return out


BLUR_CANDIDATES = (0, 2, 4, 6, 8, 10, 12, 16)


def placed_photo(value, M, blur):
    pw = cv2.warpAffine(value, M, (FW, FH), flags=cv2.INTER_LINEAR, borderMode=cv2.BORDER_REFLECT)
    return cv2.GaussianBlur(pw, (0, 0), blur) if blur > 0 else pw


def measure_blur(frames, value, maps, quality, overlay_ref, step=8):
    """The sharpness of the video, for the drawing only. The photo is much sharper than the video. For every
    `step`-th frame with a measured placement, the placed photo is blurred by a Gaussian of 0-16 video pixels and
    compared with the frame (NCC over the region's background pixels, after the removal of structure larger than 12
    photo pixels). The blur with the highest mean NCC is used. The checks of the placements do not use it."""
    fs = [f for f in sorted(maps) if quality[f]['accepted']][::step]
    table = {b: [] for b in BLUR_CANDIDATES}
    for f in fs:
        M, bgr = maps[f], frames[f]
        hp = 12.0 * scale_of(M)
        ok = ~(foreground(bgr, 15) | overlay_mask(overlay_ref, bgr))
        ok[:, :PIC_X0] = False
        ok[:, PIC_X1:] = False
        mm = poly_mask(region_polygon(M)) & ok
        v = bgr[..., 0].astype(np.float32)
        x = (v - nconv(v, ok.astype(np.float32), hp))[mm].astype(np.float64)
        x -= x.mean()
        for b in BLUR_CANDIDATES:
            p = placed_photo(value, M, b)
            y = (p - cv2.GaussianBlur(p, (0, 0), hp))[mm].astype(np.float64)
            y -= y.mean()
            table[b].append(float((x * y).sum() / math.sqrt(float((x * x).sum() * (y * y).sum()))))
    mean = {b: float(np.mean(v)) for b, v in table.items()}
    best = max(mean, key=mean.get)
    return best, dict(frames=fs, candidates_video_px=list(BLUR_CANDIDATES),
                      mean_ncc={str(b): round(v, 4) for b, v in mean.items()},
                      per_frame={str(b): [round(x, 4) for x in v] for b, v in table.items()}, chosen_video_px=best)


# ----------------------------------------------------------------------------------------------- the renderer
class Renderer:
    """Makes the two panels of a frame: the video and the same frame with the placed photo, both through one stretch.
    """
    D_LO, D_HI = 86.0, 236.0     # display range of the stretch (inside the palette)

    def __init__(self, frames, photo, maps, quality, overlay_ref, overlay_core, blur):
        self.frames, self.photo, self.maps, self.q = frames, photo, maps, quality
        self.blur = blur
        self.overlay_core = overlay_core
        self.pal = Palette()
        self.overlay_ref = overlay_ref
        fl = sorted(frames)
        # contrast stretch: 1st and 99th percentile of the background of the whole picture (not of the region),
        # smoothed over +-12 frames so that it does not flicker; the same stretch for both panels
        lo, hi = [], []
        for f in fl:
            fr = frames[f]
            ok = ~foreground(fr, 9)
            ok[:, :PIC_X0] = False
            ok[:, PIC_X1:] = False
            v = fr[..., 0][ok]
            a, b = np.percentile(v, [1, 99]) if v.size > 1000 else (np.nan, np.nan)
            lo.append(a)
            hi.append(b)
        self.lo = dict(zip(fl, running_median(lo, 12)))
        self.hi = dict(zip(fl, running_median(hi, 12)))
        # brightness of the photo matched to the video inside the region: ONE gain for every frame (the median over the
        # frames of the ratio of the spreads), and for each frame the offset that makes the medians equal (smoothed
        # over +-6 frames). A near cloud that enters the region in late frames raises the spread of the video there;
        # the median gain and the median offset are not moved much by it.
        ga, gb, mv, mp = [], [], [], []
        for f in fl:
            a = b = np.nan
            if f in maps and quality[f]['accepted']:
                M = maps[f]
                fr = frames[f]
                ok = ~(foreground(fr, 9) | overlay_mask(overlay_ref, fr))
                ok[:, :PIC_X0] = False
                ok[:, PIC_X1:] = False
                m = poly_mask(region_polygon(M)) & ok
                if m.sum() > 2000:
                    pw = self.placed(M)
                    vv = fr[..., 0][m].astype(np.float64)
                    pp = pw[m].astype(np.float64)
                    b = vv.std() / max(pp.std(), 1e-6)
                    a = (float(np.median(vv)), float(np.median(pp)))
            gb.append(b)
            mv.append(a[0] if isinstance(a, tuple) else np.nan)
            mp.append(a[1] if isinstance(a, tuple) else np.nan)
        gb = np.array(gb, float)
        self.gain = float(np.nanmedian(gb)) if np.isfinite(gb).any() else 1.0
        off = np.array(mv) - self.gain * np.array(mp)
        self.ga = dict(zip(fl, running_median(off, 6)))
        self.gb = {f: self.gain for f in fl}
        self.gain_per_frame = {f: (None if not np.isfinite(g) else round(float(g), 4)) for f, g in zip(fl, gb)}

    def placed(self, M):
        """The photo value in frame pixels for the map M, blurred by the measured sharpness of the video."""
        return placed_photo(self.photo['value'], M, self.blur)

    def has_photo(self, f):
        return f in self.maps and self.q[f]['accepted'] and np.isfinite(self.ga[f])

    def panels(self, f):
        """Returns (video panel, photo panel, region polygon or None, hot-object mask), each 960 x 720 (the picture).
        In the photo panel the photo replaces the video inside the region, except on hot objects (the airliner, its
        exhaust and the orbs: green > 20 or red > 60, grown by 7 px) and the black border. The overlay marks are drawn the same
        gray on both panels."""
        fr = self.frames[f]
        lo, hi = self.lo[f], self.hi[f]
        k = (self.D_HI - self.D_LO) / max(hi - lo, 1e-3)

        def stretch(v):
            return self.pal(np.clip(self.D_LO + (v - lo) * k, self.pal.lo, self.pal.hi))
        v = fr[..., 0].astype(np.float32)
        hot = hot_objects(fr, 7)
        black = fr.max(axis=2) <= 12
        vid = stretch(v)
        vid[hot] = fr[hot]
        vid[black] = 0
        pho = vid.copy()
        poly = None
        if self.has_photo(f):
            M = self.maps[f]
            poly = region_polygon(M)
            pw = self.placed(M)
            inside = poly_mask(poly) & ~hot & ~black
            ph = stretch(self.ga[f] + self.gb[f] * pw)
            pho[inside] = ph[inside]
        lines = overlay_mask(self.overlay_core, fr) & ~black
        for img in (vid, pho):
            img[lines] = (0.45 * img[lines] + 0.55 * np.array(GRAY)).astype(np.uint8)
        c = slice(PIC_X0, PIC_X1)
        if poly is not None:
            poly = poly - [PIC_X0, 0]
        return vid[:, c].copy(), pho[:, c].copy(), poly, hot[:, c]


def airliner_box(hot, green):
    """The airliner: the hot part that holds the greenest pixel (it is drawn bright green), as (x, y, w, h) in
    picture pixels, or None."""
    if green.max() < 60:
        return None
    n, lab, st, _ = cv2.connectedComponentsWithStats(hot.astype(np.uint8))
    i = lab.flat[int(np.argmax(green))]
    if i == 0:
        return None
    return tuple(int(v) for v in st[i, :4])


def resize(img, w, h):
    return cv2.resize(img, (w, h), interpolation=cv2.INTER_AREA if w < img.shape[1] else cv2.INTER_CUBIC)


# ----------------------------------------------------------------------------------------------- the parts
def fmt_time(f):
    return '%.2f s' % (f / FPS)


def quality_plot(frames_list, q, w, h):
    """A small chart of the check numbers by frame (drawn once with matplotlib)."""
    import matplotlib
    matplotlib.use('Agg')
    import matplotlib.pyplot as plt
    fs = np.array(frames_list)
    ncc = np.array([q[f]['ncc'] if f in q else np.nan for f in fs])
    mv = np.array([q[f]['moved_max'] if f in q else np.nan for f in fs])
    acc = np.array([q[f]['accepted'] if f in q else False for f in fs])
    dpi = 100
    fig = plt.figure(figsize=(w / dpi, h / dpi), dpi=dpi)
    fig.patch.set_facecolor(tuple(c / 255 for c in BG[::-1]))
    ax = fig.add_axes([0.075, 0.30, 0.91, 0.52])
    ax.set_facecolor(tuple(c / 255 for c in BG[::-1]))
    ax.axvspan(MATCH_SPAN[0], MATCH_SPAN[1], color='#3a3a3a', zorder=0)
    ax.plot(fs, ncc, color='#ffd728', lw=2.0, label='at the measured placement')
    ax.plot(fs, mv, color='#9a9a9a', lw=1.6, label='best of 8 moved placements (control)')
    bad = ~acc
    if bad.any():
        ax.plot(fs[bad], np.where(np.isfinite(ncc[bad]), ncc[bad], 0), 'x', color='#f47230', ms=5,
                label='no measured placement')
    ax.set_xlim(fs[0], fs[-1])
    ax.set_ylim(-0.1, 1.0)
    ax.set_yticks([0, 0.25, 0.5, 0.75, 1.0])
    ax.axhline(0, color='#666666', lw=0.8)
    for s in ax.spines.values():
        s.set_color('#888888')
    ax.tick_params(colors='#cccccc', labelsize=11)
    ax.set_xlabel('frame', color='#cccccc', fontsize=11, labelpad=0)
    fig.text(0.075, 0.95, 'Band-passed correlation (NCC) of frame and placed photo', color='white', fontsize=13,
             ha='left', va='top')
    ax.text(0.5 * (MATCH_SPAN[0] + MATCH_SPAN[1]), 0.96, 'frames 280-416', color='#cccccc', fontsize=10,
            ha='center', va='top')
    leg = fig.legend(loc='lower center', fontsize=10, frameon=False, ncol=3, bbox_to_anchor=(0.53, -0.01))
    for t in leg.get_texts():
        t.set_color('#dddddd')
    fig.canvas.draw()
    rgba = np.asarray(fig.canvas.buffer_rgba())
    plt.close(fig)
    img = cv2.cvtColor(rgba[..., :3].copy(), cv2.COLOR_RGB2BGR)
    # data -> pixel transform for the cursor
    x0, x1 = fs[0], fs[-1]
    bb = ax.get_position()
    px0, px1 = bb.x0 * w, bb.x1 * w
    py0, py1 = (1 - bb.y1) * h, (1 - bb.y0) * h
    return img, (lambda f: px0 + (f - x0) / (x1 - x0) * (px1 - px0)), (py0, py1)


def footprint(M):
    """The picture rectangle of a frame in photo L pixels (inverse map)."""
    Mi = np.linalg.inv(h3(M))[:2]
    pts = np.array([[PIC_X0 - 0.5, -0.5], [PIC_X1 - 0.5, -0.5], [PIC_X1 - 0.5, FH - 0.5], [PIC_X0 - 0.5, FH - 0.5]])
    return apply(Mi, pts) + [BOX[0], BOX[1]]


def part_where(R, frames_list, write, nat_band, stills=()):
    """Part 1: the photo (in its own colors) with the outline of each frame moving across it, the video beside it."""
    bx0, by0, bx1, by1 = R.photo['band_box']
    PWD = 1400
    k = PWD / float(bx1 - bx0)                   # page px per L px
    BH = int(round((by1 - by0) * k))
    band = resize(nat_band, PWD, BH)
    xl, ytop = 20, 86
    xr, cw = xl + PWD + 24, 1920 - (xl + PWD + 24) - 20
    trail = []
    say('  part 1: %d frames' % len(frames_list))

    def page_pt(pts):
        return (np.asarray(pts, float) - [bx0, by0]) * k + [xl, ytop]
    rx0, ry0, rx1, ry1 = REGION
    rp = page_pt([[rx0, ry0], [rx1, ry0], [rx1, ry1], [rx0, ry1]])
    for f in frames_list:
        pg = Page()
        pg.put(band, xl, ytop)
        img = pg.img
        view = img[ytop:ytop + BH, xl:xl + PWD]     # drawing on this clips at the edges of the photo part
        polyline(view, rp - [xl, ytop], WHITE, 2)
        if by0 < 0:
            pg.text(xl + 10, ytop + int((0 - by0) * k) - 30, 'top edge of the photo', 20, color=GRAY)
        if R.has_photo(f):
            fp = page_pt(footprint(R.maps[f])) - [xl, ytop]
            trail.append(fp.mean(0))
            for p in trail[-80:]:
                cv2.circle(view, (int(p[0]), int(p[1])), 2, YELLOW, -1, cv2.LINE_AA)
            polyline(view, fp, YELLOW, 3)
        # the frame itself, at the right
        vid, _, poly, _ = R.panels(f)
        sw = cw
        sh = int(round(sw * 0.75))
        small = resize(vid, sw, sh)
        if poly is not None:
            polyline(small, poly * (sw / 960.0), WHITE, 2)
        cv2.rectangle(small, (0, 0), (sw - 1, sh - 1), YELLOW if R.has_photo(f) else GRAY, 3)
        pg.put(small, xr, ytop)
        pg.text(xl, 18, 'Where each frame of the drone video lies in the stock photo Aerials0022', 40, bold=True)
        y = ytop + sh + 20
        pg.text(xr, y, 'Frame %d' % f, 34, bold=True)
        pg.text(xr, y + 46, '%s into the video' % fmt_time(f), 24, color=(210, 210, 210))
        if R.has_photo(f):
            q = R.q[f]
            pg.text(xr, y + 88, 'enlargement %.2f' % scale_of(R.maps[f]), 24, color=(120, 230, 255))
            pg.text(xr, y + 120, 'NCC %.2f (best moved %.2f)' % (q['ncc'], q['moved_max']), 24,
                    color=(120, 230, 255))
        else:
            pg.text(xr, y + 88, 'no measured placement', 24, bold=True, color=(80, 150, 255))
        col = ['Yellow frame above: the video', 'frame, contrast raised.', '',
               'White outline: the matched', 'cloud group of the photo.']
        for i, t in enumerate(col):
            pg.text(xr, y + 180 + 30 * i, t, 22, color=(215, 215, 215))
        yb = ytop + BH + 18
        lines = ['Left: the stock photo in its own colors (part of it). White box: the matched cloud group '
                 '(photo x 1775-2650, y 286-451, L pixels).',
                 'Yellow outline: where this frame lies in the photo, by the measured map of the frame. '
                 'Yellow dots: its center in the frames before.',
                 'The video zooms in on the cloud group: the outline shrinks and moves across the photo.']
        for i, t in enumerate(lines):
            pg.text(xl, yb + 36 * i, t, 24, color=(225, 225, 225) if i < 2 else (170, 210, 255))
        write(pg.done(), ('part1_%d' % f) if f in stills else None)


def part_side(R, plan, write, plot, stills=()):
    """Part 2: the frame and the same frame with the placed photo, side by side."""
    pimg, xmap, (py0, py1) = plot
    PW, PH = 880, 660
    xl, xr, yt = 40, 1000, 104
    say('  part 2: %d output frames' % len(plan))
    cache = {}
    done = set()
    for f in plan:
        if f not in cache:
            cache.clear()
            vid, pho, poly, hot = R.panels(f)
            L = resize(vid, PW, PH)
            Rr = resize(pho, PW, PH)
            if poly is not None:
                polyline(L, poly * (PW / 960.0), WHITE, 2)
                polyline(Rr, poly * (PW / 960.0), WHITE, 2)
            cache[f] = (L, Rr, poly is not None and poly_mask(poly * (PW / 960.0), (PH, PW)).all())
        L, Rr, all_in = cache[f]
        pg = Page()
        pg.put(L, xl, yt)
        pg.put(Rr, xr, yt)
        pg.text(xl, 14, 'Drone video, frame %d (%s)' % (f, fmt_time(f)), 32, bold=True)
        pg.text(xr, 14, 'The same frame with the photo placed in', 32, bold=True)
        pg.text(xl, 60, 'grain and shake removed; contrast raised', 22, color=(200, 200, 200))
        pg.text(xr, 60, 'Aerials0022, recolored, blurred %d px; same stretch as the left' % R.blur, 22,
                color=(200, 200, 200))
        if all_in:
            pg.text(xr + 12, yt + 12, 'the whole picture is inside the outline', 20, color=WHITE, box=BLACK)
        q = R.q.get(f)
        y2 = yt + PH + 14
        if R.has_photo(f):
            pg.text(xl, y2, 'enlargement %.2f video px per photo px' % scale_of(R.maps[f]), 24,
                    color=(120, 230, 255))
            pg.text(xl, y2 + 34, 'NCC %.2f at the placement, %.2f best moved placement' % (q['ncc'], q['moved_max']),
                    24, color=(120, 230, 255))
        else:
            pg.text(xl, y2, 'no measured placement: the right panel shows the video only', 24, color=(80, 150, 255))
            if q is not None:
                pg.text(xl, y2 + 34, 'check: NCC %.2f, best moved %.2f, skew %.1f deg, axis ratio %.2f'
                        % (q['ncc'], q['moved_max'], q['skew_deg'], q['axis_ratio']), 24, color=(80, 150, 255))
        leg = ['White outline: the matched cloud group of the photo; the photo is drawn',
               'only inside it. Outside it, both panels show the video.',
               'The large near clouds at the bottom are not in the photo. From about frame',
               '360 one of them rises into the lower part of the outline.',
               'Airliner and other things with non-cloud colors: video pixels on both',
               'sides. Gray lines: the overlay marks.']
        for i, t in enumerate(leg):
            pg.text(xl, y2 + 84 + 30 * i, t, 21, color=(215, 215, 215))
        ph_, pw_ = pimg.shape[:2]
        px, pyy = 1920 - pw_ - 20, 1080 - ph_ - 6
        pg.put(pimg, px, pyy)
        cx = int(round(px + xmap(f)))
        cv2.line(pg.img, (cx, int(pyy + py0)), (cx, int(pyy + py1)), WHITE, 1, cv2.LINE_AA)
        img = pg.done()
        write(img, ('part2_%d' % f) if f in stills and f not in done else None)
        done.add(f)


def big_view(R, f, PW=1296, PH=972):
    vid, pho, poly, fg = R.panels(f)
    L = resize(vid, PW, PH)
    P = resize(pho, PW, PH)
    sc = PW / 960.0
    return L, P, (poly * sc if poly is not None else None), fg, sc


def ref_marks(poly, PW, PH, n=4):
    """Positions of the reference crosses: a grid inside the part of the region that is in the picture."""
    if poly is None:
        xs = np.linspace(PW * 0.15, PW * 0.85, n)
        ys = np.linspace(PH * 0.2, PH * 0.8, 3)
        return xs, ys
    m = poly_mask(poly, (PH, PW))
    ys, xs = np.nonzero(m)
    x0, x1 = np.percentile(xs, [8, 92])
    y0, y1 = np.percentile(ys, [12, 88])
    return np.linspace(x0, x1, n + 1), np.linspace(y0, y1, 3)


def part_blink(R, f, write, seconds=4.5, period=18):
    PW, PH = 1296, 972
    L, P, poly, hot, sc = big_view(R, f, PW, PH)
    xs, ys = ref_marks(poly, PW, PH)
    box = airliner_box(hot, R.frames[f][:, PIC_X0:PIC_X1, 1])
    all_in = poly is not None and poly_mask(poly, (PH, PW)).all()
    n = int(round(seconds * FPS))
    q = R.q[f]
    for i in range(n):
        state = (i // period) % 2           # 0 video, 1 photo
        pg = Page()
        img = (P if state else L).copy()
        if poly is not None:
            polyline(img, poly, WHITE, 2)
        marks(img, xs, ys)
        pg.put(img, 32, 92)
        lab = ('drone video, frame %d' % f) if state == 0 else \
            'stock photo Aerials0022, placed, recolored and blurred'
        pg.text(32 + 16, 92 + 14, lab, 34, bold=True, color=WHITE if state == 0 else (40, 215, 255), box=BLACK)
        if box is not None:
            x, y, w, h = (np.array(box, float) * sc).astype(int)
            cv2.rectangle(pg.img, (32 + x - 10, 92 + y - 10), (32 + x + w + 10, 92 + y + h + 10), ORANGE, 2,
                          cv2.LINE_AA)
            pg.text(32 + x + w + 16, 92 + y - 6, 'airliner (video on both)', 22, color=(80, 170, 255), halo=BLACK)
        pg.text(32, 22, 'Blink: the same frame, video and photo in turn', 40, bold=True)
        tx = 32 + PW + 40
        pg.text(tx, 110, 'Frame %d' % f, 40, bold=True)
        pg.text(tx, 162, '%s into the video' % fmt_time(f), 28, color=(210, 210, 210))
        rows = [('enlargement', '%.2f video px per photo px' % scale_of(R.maps[f])),
                ('NCC at the placement', '%.2f' % q['ncc']),
                ('best moved placement', '%.2f' % q['moved_max'])]
        for j, (a, b) in enumerate(rows):
            pg.text(tx, 236 + 74 * j, a, 24, color=(180, 180, 180))
            pg.text(tx, 266 + 74 * j, b, 30, bold=True)
        notes = ['Every %.2f s the picture changes' % (period / FPS), 'between the video and the photo.', '',
                 'Watch the cloud shapes: where', 'the photo matches, they stay', 'in place when the picture', 'changes.',
                 '', 'The crosses are at the same', 'pixels in both states.', '']
        if all_in:
            notes += ['The whole picture lies inside', 'the matched cloud group.']
        else:
            notes += ['Outside the white outline the', 'video is shown in both.']
        if f >= NEAR_CLOUD_FROM:
            notes += ['', 'Bottom: a near cloud, not in', 'the photo, covers the lower', 'part of the cloud group.']
        for j, s in enumerate(notes):
            pg.text(tx, 470 + 31 * j, s, 24, color=(225, 225, 225))
        st = 'VIDEO' if state == 0 else 'PHOTO'
        pg.text(tx, 1010, st, 44, bold=True, color=WHITE if state == 0 else (40, 215, 255))
        tag = ('blink_%d_%s' % (f, 'video' if state == 0 else 'photo')) if i % period == period // 2 and \
            i < 2 * period else None
        write(pg.done(), tag)


def part_swipe(R, plan, write):
    PW, PH = 1296, 972
    say('  part 4: %d output frames' % len(plan))
    n = len(plan)
    cache = {}
    for i, f in enumerate(plan):
        if f not in cache:
            cache.clear()
            cache[f] = big_view(R, f, PW, PH)
        L, P, poly, hot, sc = cache[f]
        # the swipe line goes from left to right and back, once over the stretch
        ph_ = i / max(1, n - 1)
        x = int(round((0.5 - 0.5 * math.cos(2 * math.pi * ph_)) * (PW - 1)))
        img = L.copy()
        img[:, x:] = P[:, x:]
        if poly is not None:
            polyline(img, poly, WHITE, 2)
        cv2.line(img, (x, 0), (x, PH - 1), BLACK, 5)
        cv2.line(img, (x, 0), (x, PH - 1), (40, 215, 255), 2)
        pg = Page()
        pg.put(img, 32, 92)
        pg.text(32, 22, 'Swipe: video on the left of the line, photo on the right', 40, bold=True)
        if x > 260:
            pg.text(32 + x - 16, 92 + 14, 'video', 30, bold=True, anchor='ra', box=BLACK)
        if x < PW - 260:
            pg.text(32 + x + 16, 92 + 14, 'photo', 30, bold=True, color=(40, 215, 255), box=BLACK)
        tx = 32 + PW + 40
        pg.text(tx, 110, 'Frame %d' % f, 40, bold=True)
        pg.text(tx, 162, '%s, half speed' % fmt_time(f), 28, color=(210, 210, 210))
        if R.has_photo(f):
            q = R.q[f]
            pg.text(tx, 236, 'enlargement', 24, color=(180, 180, 180))
            pg.text(tx, 266, '%.2f video px per photo px' % scale_of(R.maps[f]), 30, bold=True)
            pg.text(tx, 310, 'NCC at the placement', 24, color=(180, 180, 180))
            pg.text(tx, 340, '%.2f (best moved %.2f)' % (q['ncc'], q['moved_max']), 30, bold=True)
        else:
            pg.text(tx, 236, 'no measured placement', 28, bold=True, color=(80, 150, 255))
        notes = ['Watch the cloud edges where', 'the line passes: where the', 'photo matches, they continue',
                 'across the line.', '',
                 'Inside the white outline: the', 'photo, placed by the measured', 'map of this frame.', '',
                 'Outside it: the video on', 'both sides of the line.']
        if f >= NEAR_CLOUD_FROM:
            notes += ['', 'Bottom: a near cloud, not in', 'the photo, rises into the', 'cloud group.']
        for j, s in enumerate(notes):
            pg.text(tx, 430 + 32 * j, s, 24, color=(225, 225, 225))
        write(pg.done(), ('swipe_%d' % i) if i in (n // 4, n // 2 + n // 8, 3 * n // 4) else None)


def part_card(lines, write, seconds, title=None, tag=None):
    pg = Page()
    y = 150
    if title:
        pg.text(96, 90, title, 46, bold=True)
        y = 190
    for s, px, color, bold in lines:
        pg.text(96, y, s, px, color=color, bold=bold)
        y += int(px * 1.55)
    img = pg.done()
    for i in range(int(round(seconds * FPS))):
        write(img, tag if i == 0 else None)


# ----------------------------------------------------------------------------------------------- outputs
class Encoder:
    def __init__(self, path, threads, maxrate_k):
        self.path = path
        cmd = ['ffmpeg', '-v', 'error', '-y', '-f', 'rawvideo', '-pix_fmt', 'bgr24', '-s', '1920x1080',
               '-r', '24', '-i', '-', '-c:v', 'libx264', '-preset', 'slow', '-crf', '20',
               '-maxrate', '%dk' % maxrate_k, '-bufsize', '%dk' % (2 * maxrate_k), '-pix_fmt', 'yuv420p',
               '-threads', str(threads), '-movflags', '+faststart', path]
        self.p = subprocess.Popen(cmd, stdin=subprocess.PIPE)
        self.n = 0
        self.stills = {}

    def __call__(self, img):
        assert img.shape == (1080, 1920, 3)
        self.p.stdin.write(img.tobytes())
        self.n += 1

    def close(self):
        self.p.stdin.close()
        if self.p.wait() != 0:
            sys.exit('ffmpeg failed')


def make_gif(R, frames_sel, path, width=860, hold_ms=800, cycles=2):
    """Blink GIF: each frame in turn, video and placed photo alternating."""
    imgs, durs = [], []
    for f in frames_sel:
        PW = width
        PH = int(round(width * 0.75))
        L, P, poly, fg, sc = big_view(R, f, PW, PH)
        xs, ys = ref_marks(poly, PW, PH)
        for state, base in ((0, L), (1, P)):
            img = base.copy()
            if poly is not None:
                polyline(img, poly, WHITE, 2)
            marks(img, xs, ys, size=7)
            pg = Page(PW, PH + 44, BG)
            pg.put(img, 0, 44)
            lab = ('drone video, frame %d' % f) if state == 0 else \
                'stock photo Aerials0022, placed, recolored, blurred'
            pg.text(10, 8, lab, 22, bold=True, color=WHITE if state == 0 else (40, 215, 255))
            pg.text(PW - 10, 12, 'frame %d' % f, 20, color=(190, 190, 190), anchor='ra')
            out = pg.done()
            imgs.append(Image.fromarray(out[..., ::-1]))
            durs.append(hold_ms)
    seq, sd = [], []
    for j in range(0, len(imgs), 2):
        for _ in range(cycles):
            seq += [imgs[j], imgs[j + 1]]
            sd += [durs[j], durs[j + 1]]
    # one shared palette for every frame (no dithering: the clouds are smooth)
    w, h = seq[0].size
    sheet = Image.new('RGB', (w, h * len(imgs)))
    for j, im in enumerate(imgs):
        sheet.paste(im, (0, h * j))
    pal = sheet.quantize(colors=255, method=Image.Quantize.MEDIANCUT, dither=Image.Dither.NONE)
    q = [im.quantize(palette=pal, dither=Image.Dither.NONE) for im in seq]
    q[0].save(path, save_all=True, append_images=q[1:], duration=sd, loop=0, optimize=True, disposal=1)
    return imgs


def probe(path):
    try:
        r = subprocess.run(['ffprobe', '-v', 'error', '-select_streams', 'v:0', '-count_frames', '-show_entries',
                            'stream=codec_name,profile,pix_fmt,width,height,r_frame_rate,nb_read_frames:'
                            'format=duration,size', '-of', 'json', path], capture_output=True, text=True, check=True)
        return json.loads(r.stdout)
    except Exception as e:
        return dict(error=str(e))


# ----------------------------------------------------------------------------------------------- main
def main():
    ap = argparse.ArgumentParser(
        description='Make the match video (out/match_video/match_video.mp4) and the blink GIF '
                    '(out/match_video/match_blink.gif): the drone video beside the stock photo Aerials0022, '
                    'placed into each frame by a measured map. Run from the repository root.',
        formatter_class=argparse.RawDescriptionHelpFormatter,
        epilog='The tool measures the map of every frame from --first to --last (about 3 minutes), checks each '
               'map, and draws the photo only where a frame has a measured placement (about 3 more minutes). With --maps it reads the '
               'maps from a file and skips the measurement (the checks still run). It needs ffmpeg on the PATH.')
    ap.add_argument('--video', default=os.path.join(ROOT, 'videos', 'stabilized_cleaned.mp4'),
                    help='the drone video with grain and shake removed (default: videos/stabilized_cleaned.mp4)')
    ap.add_argument('--photo', default=os.path.join(ROOT, 'photo', 'TCom_Aerials0022_XL.jpg'),
                    help='the stock photo, XL (4500 x 2943) or L (3000 x 1962) (default: '
                         'photo/TCom_Aerials0022_XL.jpg)')
    ap.add_argument('--crop', default=os.path.join(ROOT, 'data', 'aerials0022_crop.png'),
                    help='used only when there is no photo: the recolored crop of the cloud group '
                         '(default: data/aerials0022_crop.png)')
    ap.add_argument('--seeds', default=os.path.join(ROOT, 'data', 'match_video_seeds.json'),
                    help='the start placements and the check values (default: data/match_video_seeds.json)')
    ap.add_argument('--maps', default=None,
                    help='read the maps from this file (out/match_video/match_video_maps.json or '
                         'data/match_video_maps.json) and skip the measurement')
    ap.add_argument('--reference-maps', default=os.path.join(ROOT, 'data', 'match_video_maps.json'),
                    help='compare the new maps with these (default: data/match_video_maps.json, if it exists)')
    ap.add_argument('--out', default=os.path.join(ROOT, 'out', 'match_video'), help='output folder')
    ap.add_argument('--first', type=int, default=232, help='first frame (default 232)')
    ap.add_argument('--last', type=int, default=447,
                    help='last frame (default 447; the map of frame 448 is sheared and fails the check, and after '
                         'about frame 450 the video goes soft and has no cloud detail to compare)')
    ap.add_argument('--threads', type=int, default=2, help='threads for OpenCV and ffmpeg (default 2)')
    ap.add_argument('--no-video', action='store_true', help='skip the mp4 (the measurement, tables, GIF still run)')
    ap.add_argument('--no-gif', action='store_true', help='skip the GIF')
    ap.add_argument('--maxrate', type=int, default=3000,
                    help='largest video bit rate in kbit/s; it keeps the mp4 under about 25 MB (default 3000)')
    args = ap.parse_args()
    cv2.setNumThreads(max(1, args.threads))
    t_start = time.time()
    os.makedirs(args.out, exist_ok=True)
    if not (MATCH_SPAN[0] >= args.first and MATCH_SPAN[1] <= args.last and args.first < START_FRAME < args.last):
        sys.exit('--first must be at most %d and --last at least %d' % (MATCH_SPAN[0], MATCH_SPAN[1]))
    if not args.no_video and shutil.which('ffmpeg') is None:
        sys.exit('ffmpeg is not on the PATH (or give --no-video)')

    say('1/6 inputs')
    vdig = sha256(args.video)
    if vdig != VIDEO_SHA256:
        say('WARNING: the video is not the included video (SHA-256 %s...). The maps are measured again, so the '
            'tool still works; the numbers will differ a little.' % vdig[:12])
    photo = load_photo(args)
    say('  photo: %s (%s, SHA-256 %s...)' % (photo['file'], photo['kind'], photo['sha256'][:12]))
    with open(args.seeds) as fh:
        seeds = json.load(fh)
    frames = read_frames(args.video, args.first, args.last)
    say('  video: frames %d-%d read (%s)' % (args.first, args.last, rel(args.video)))

    say('2/6 overlay marks (from the video itself)')
    oref, ocore, oinfo = overlay_reference(frames)
    say('  %d px, from %d frames' % (oinfo['pixels'], oinfo['frames_used']))
    reg = Registrar(photo['value'], oref)

    say('3/6 maps')
    if args.maps:
        with open(args.maps) as fh:
            mj = json.load(fh)
        maps = {int(r['frame']): np.array(r['map_box_to_frame'], float) for r in mj['frames']
                if r.get('map_box_to_frame') is not None and args.first <= int(r['frame']) <= args.last}
        meas = {f: dict(start='file', ecc_coarse=float('nan'), ecc_fine=float('nan')) for f in maps}
        say('  %d maps read from %s' % (len(maps), rel(args.maps)))
    else:
        meas = measure(frames, reg, seeds, args.first, args.last)
        maps = {f: r['M'] for f, r in meas.items()}
        say('  %d of %d frames registered' % (len(maps), args.last - args.first + 1))

    say('4/6 checks')
    quality = {}
    for f in sorted(maps):
        qq = reg.check(frames[f], maps[f])
        qq['skew_deg'], qq['axis_ratio'] = shape_of(maps[f])
        qq['accepted'] = bool(accepted(qq))
        quality[f] = qq
    checks = {int(c['frame']): c for c in seeds.get('checks', [])}
    rows = []
    for f in range(args.first, args.last + 1):
        row = dict(frame=f, time_s=round(f / FPS, 4))
        if f in maps:
            M = maps[f]
            cx, cy = photo_center(M)
            qq = quality[f]
            row.update(measured=True, start=meas[f]['start'], ecc_coarse=round(meas[f]['ecc_coarse'], 4),
                       ecc_fine=round(meas[f]['ecc_fine'], 4), video_px_per_photo_px=round(scale_of(M), 4),
                       turn_deg=round(turn_deg(M), 3), skew_deg=round(qq['skew_deg'], 2),
                       axis_ratio=round(qq['axis_ratio'], 3), photo_center_x=round(cx, 2), photo_center_y=round(cy, 2),
                       ncc=round(qq['ncc'], 4), moved_max=round(qq['moved_max'], 4), n_moved=qq['n_moved'],
                       region_pixels=qq['pixels'], accepted=qq['accepted'],
                       moved=[None if v is None else round(v, 4) for v in qq['moved']],
                       map_box_to_frame=np.round(M, 6).tolist())
            if f in checks:
                c = checks[f]
                row.update(check_center_x=c['center_x'], check_center_y=c['center_y'], check_score=c['score'],
                           check_dx=round(cx - c['center_x'], 2), check_dy=round(cy - c['center_y'], 2))
        else:
            row.update(measured=False, accepted=False)
        rows.append(row)
    acc = [r['frame'] for r in rows if r['accepted']]
    rej = [r['frame'] for r in rows if not r['accepted']]
    inm = [r for r in rows if MATCH_SPAN[0] <= r['frame'] <= MATCH_SPAN[1] and r.get('measured')]
    say('  measured placement in %d of %d frames; none in %s' % (len(acc), len(rows), compress(rej) or '-'))
    if inm:
        say('  frames %d-%d: NCC %.2f-%.2f (median %.2f); best moved %.2f-%.2f (median %.2f)'
            % (MATCH_SPAN[0], MATCH_SPAN[1], min(r['ncc'] for r in inm), max(r['ncc'] for r in inm),
               np.median([r['ncc'] for r in inm]), min(r['moved_max'] for r in inm),
               max(r['moved_max'] for r in inm), np.median([r['moved_max'] for r in inm])))
    cc = [r for r in rows if 'check_dx' in r and r['check_score'] >= 5.0]
    if cc:
        dx = np.array([r['check_dx'] for r in cc])
        dy = np.array([r['check_dy'] for r in cc])
        say('  against the crop check (feature matching, %d frames with score >= 5): picture center differs by '
            'rms %.1f px (x), %.1f px (y), largest %.1f, %.1f photo px'
            % (len(cc), math.sqrt((dx ** 2).mean()), math.sqrt((dy ** 2).mean()), np.abs(dx).max(), np.abs(dy).max()))

    # tables
    mpath = os.path.join(args.out, 'match_video_maps.json')
    with open(mpath, 'w') as fh:
        json.dump(dict(
            about='The measured map of every frame of the drone video (included video) to the stock photo '
                  'Aerials0022. map_box_to_frame: 2 x 3 affine map from pixels of the photo box (L pixels minus '
                  '(%d, %d)) to pixels of the 1280 x 720 video frame. Made by tools/make_match_video.py.'
                  % (BOX[0], BOX[1]),
            box_L=BOX, region_L=REGION, rule=RULE, check_band_photo_px=CHECK_BAND, ecc_bands_photo_px=ECC_BANDS,
            frames=rows), fh, indent=1)
    cpath = os.path.join(args.out, 'match_video_frames.csv')
    cols = ['frame', 'time_s', 'measured', 'accepted', 'start', 'ecc_fine', 'video_px_per_photo_px', 'turn_deg',
            'skew_deg', 'axis_ratio', 'photo_center_x', 'photo_center_y', 'ncc', 'moved_max', 'n_moved', 'region_pixels', 'check_center_x',
            'check_center_y', 'check_score', 'check_dx', 'check_dy']
    with open(cpath, 'w') as fh:
        w = csv.writer(fh, lineterminator='\n')
        w.writerow(cols)
        for r in rows:
            w.writerow(['' if r.get(c) is None else r.get(c) for c in cols])
    ref_cmp = None
    if os.path.exists(args.reference_maps) and not args.maps:
        with open(args.reference_maps) as fh:
            ref = {int(r['frame']): r for r in json.load(fh)['frames']}
        d = [(abs(r['photo_center_x'] - ref[r['frame']]['photo_center_x']),
              abs(r['photo_center_y'] - ref[r['frame']]['photo_center_y']), abs(r['ncc'] - ref[r['frame']]['ncc']))
             for r in rows if r.get('measured') and ref.get(r['frame'], {}).get('measured')]
        same = sum(1 for r in rows if r['accepted'] == ref.get(r['frame'], {}).get('accepted'))
        if d:
            d = np.array(d)
            ref_cmp = dict(frames=len(d), center_dx_max=round(float(d[:, 0].max()), 2),
                           center_dy_max=round(float(d[:, 1].max()), 2), ncc_diff_max=round(float(d[:, 2].max()), 4),
                           same_accepted=same, rows=len(rows))
            say('  against %s: picture center differs by at most %.2f, %.2f photo px; NCC by at most %.4f; same '
                'decision in %d of %d frames' % (rel(args.reference_maps), ref_cmp['center_dx_max'],
                                                  ref_cmp['center_dy_max'], ref_cmp['ncc_diff_max'], same, len(rows)))

    say('5/6 drawing')
    blur, blur_info = measure_blur(frames, photo['value'], maps, quality, oref)
    say('  sharpness of the video: the photo is drawn with a Gaussian blur of %d video px (mean NCC %s at 0 px, %s at '
        '%d px, over %d frames)' % (blur, blur_info['mean_ncc']['0'], blur_info['mean_ncc'][str(blur)], blur,
                                     len(blur_info['frames'])))
    R = Renderer(frames, photo, maps, quality, oref, ocore, blur)
    outputs = {}
    stills_dir = os.path.join(args.out, 'stills')
    os.makedirs(stills_dir, exist_ok=True)
    for name in os.listdir(stills_dir):            # stills of an earlier run
        if name.endswith('.png'):
            os.remove(os.path.join(stills_dir, name))
    if not args.no_gif:
        gpath = os.path.join(args.out, 'match_blink.gif')
        gsel = [f for f in (352, 288) if R.has_photo(f)]
        if gsel:
            gimgs = make_gif(R, gsel, gpath)
            for j, im in enumerate(gimgs):
                im.save(os.path.join(stills_dir, 'gif_%d_%s.png' % (gsel[j // 2], 'video' if j % 2 == 0 else 'photo')))
            outputs['gif'] = gpath
            say('  %s: %.2f MB' % (rel(gpath), os.path.getsize(gpath) / 1e6))
        else:
            say('  no GIF: frames 288 and 352 have no measured placement')
    if not args.no_video:
        vpath = os.path.join(args.out, 'match_video.mp4')
        enc = Encoder(vpath, args.threads, args.maxrate)
        def write(img, tag=None):
            enc(img)
            if tag:
                cv2.imwrite(os.path.join(stills_dir, '%04d_%s.png' % (enc.n, tag)), img)
        fl = list(range(args.first, args.last + 1))
        part_card([('Part of the distant clouds in the 2014 MH370 "drone" video', 44, WHITE, True),
                   ('is the stock photo Textures.com Aerials0022.', 44, WHITE, True),
                   ('', 20, WHITE, False),
                   ('Frames %d-%d of the drone video (%s to %s), with the grain and the camera shake removed.'
                    % (args.first, args.last, fmt_time(args.first), fmt_time(args.last)), 30, (225, 225, 225), False),
                   ('Each frame was registered to the photo by a measured map; every map was checked against '
                    'moved placements.', 30, (225, 225, 225), False),
                   ('The photo is drawn only inside its matched cloud group. The near clouds below it are not '
                    'in the photo.', 30, (225, 225, 225), False),
                   ('', 20, WHITE, False),
                   ('1  Where each frame lies in the photo (real speed)', 30, (120, 230, 255), False),
                   ('2  Frame and placed photo side by side (half speed)', 30, (120, 230, 255), False),
                   ('3  Blink: frames 288, 352 and 384, video and photo in turn', 30, (120, 230, 255), False),
                   ('4  Swipe across frames 328-408 (half speed)', 30, (120, 230, 255), False)],
                  write, 5.0, tag='card_start')
        nomap = [f for f in fl if not R.has_photo(f)][:1]       # one still of a frame without a placement, if any
        part_where(R, fl, write, photo['band'], stills={fl[0], 288, 352, fl[-1], *nomap})
        plot = quality_plot(fl, quality, 860, 300)
        part_side(R, [f for f in fl for _ in range(2)], write, plot,
                  stills={fl[0], 264, 300, 352, 400, fl[-1], *nomap})
        for f in (288, 352, 384):
            if R.has_photo(f):
                part_blink(R, f, write)
        part_swipe(R, [f for f in range(328, 409) for _ in range(2)], write)
        rej_s = compress(rej) or 'none'
        part_card([('How the placements were measured', 36, WHITE, True),
                   ('The photo (luminance) was registered into each frame (blue channel) with OpenCV ECC, an '
                    'affine map,', 27, (225, 225, 225), False),
                   ('on band-passed images: first 4-16, then 1.5-6 photo pixels. Frame 288 starts from the '
                    'search\'s placement; every', 27, (225, 225, 225), False),
                   ('other frame starts from the frames before it (at 352 and 384 also from the search\'s placement; '
                    'the better fit counts).', 27, (225, 225, 225), False),
                   ('', 14, WHITE, False),
                   ('Check: band-passed NCC at the placement, and with the placement moved by half the region in 8 '
                    'directions.', 27, (225, 225, 225), False),
                   ('A frame shows the photo only if NCC >= %.2f and NCC - best moved >= %.2f, and the map is close '
                    'to a turn and zoom'
                    % (RULE['ncc_min'], RULE['margin_min']), 27, (225, 225, 225), False),
                   ('(skew <= %.0f degrees, axis ratio <= %.1f).' % (RULE['skew_max_deg'], RULE['axis_ratio_max']),
                    27, (225, 225, 225), False),
                   (('No measured placement: frames %s.' % rej_s) if rej else
                    ('Every frame from %d to %d has a measured placement.' % (args.first, args.last)), 27,
                    (120, 230, 255), False),
                   ('No map was interpolated or drawn by hand.', 27, (225, 225, 225), False),
                   ('', 14, WHITE, False),
                   ('Drawing: the photo is recolored with the video\'s palette and blurred by a Gaussian of %d video '
                    'px' % R.blur, 27, (225, 225, 225), False),
                   ('(the measured sharpness of the video). Brightness: one gain for all frames (%.2f, the median '
                    'ratio of the spreads),' % R.gain, 27, (225, 225, 225), False),
                   ('and for each frame the offset that makes the medians of video and photo in the region equal.',
                    27, (225, 225, 225), False),
                   ('Both sides use the same contrast stretch.', 27, (225, 225, 225), False),
                   ('', 14, WHITE, False),
                   ('Rebuild: python3 tools/make_match_video.py', 30, (120, 230, 255), True),
                   ('Numbers of every frame: out/match_video/match_video_frames.csv', 27, (225, 225, 225), False)],
                  write, 6.0, tag='card_end')
        enc.close()
        outputs['mp4'] = vpath
        pr = probe(vpath)
        say('  %s: %.2f MB, %d frames' % (rel(vpath), os.path.getsize(vpath) / 1e6, enc.n))
        if os.path.getsize(vpath) > 25e6:
            say('WARNING: the mp4 is larger than 25 MB; give a lower --maxrate')

    say('6/6 summary')
    summ = dict(tool='make_match_video.py', utc=dt.datetime.now(dt.timezone.utc).strftime('%Y-%m-%dT%H:%M:%SZ'),
                versions=dict(python=platform.python_version(), numpy=np.__version__, opencv=cv2.__version__,
                              pillow=Image.__version__, platform=platform.platform(), machine=platform.machine()),
                inputs=dict(video=dict(file=rel(args.video), sha256=vdig, included=vdig == VIDEO_SHA256),
                            photo={k: v for k, v in photo.items() if k in ('kind', 'file', 'size', 'sha256',
                                                                            'pixels_sha256')},
                            seeds=dict(file=rel(args.seeds), sha256=sha256(args.seeds)),
                            maps=dict(file=rel(args.maps), sha256=sha256(args.maps)) if args.maps else None),
                settings=dict(first=args.first, last=args.last, box_L=BOX, region_L=REGION, ecc_bands=ECC_BANDS,
                              check_band=CHECK_BAND, rule=RULE, threads=args.threads, maxrate_k=args.maxrate),
                overlay=oinfo, blur=blur_info,
                brightness=dict(gain=round(R.gain, 4), gain_per_frame=R.gain_per_frame,
                                offset_per_frame={f: round(float(v), 3) for f, v in R.ga.items() if np.isfinite(v)}),
                results=dict(frames=len(rows), measured=len(maps), accepted=len(acc), not_accepted=compress(rej),
                             reference_comparison=ref_cmp),
                outputs={})
    for k, p in [('maps', mpath), ('frames_csv', cpath)] + list(outputs.items()):
        summ['outputs'][k] = dict(file=rel(p), bytes=os.path.getsize(p), sha256=sha256(p))
    if 'mp4' in outputs:
        summ['outputs']['mp4']['ffprobe'] = pr
    with open(os.path.join(args.out, 'summary.json'), 'w') as fh:
        json.dump(summ, fh, indent=1)
    say('done in %.0f s; outputs in %s' % (time.time() - t_start, rel(args.out)))


def compress(fs):
    """[1,2,3,7,9,10] -> '1-3, 7, 9-10'."""
    fs = sorted(fs)
    out, i = [], 0
    while i < len(fs):
        j = i
        while j + 1 < len(fs) and fs[j + 1] == fs[j] + 1:
            j += 1
        out.append(str(fs[i]) if i == j else '%d-%d' % (fs[i], fs[j]))
        i = j + 1
    return ', '.join(out)


if __name__ == '__main__':
    main()
