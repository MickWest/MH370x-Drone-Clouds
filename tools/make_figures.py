"""Make the figures of this repository from your own copy of the photo and a video.

    python3 tools/make_figures.py                       # all six, from the included photo and video
    python3 tools/make_figures.py --photo TCom_Aerials0022_L.jpg   # the L size of the photo, if you have it
    python3 tools/make_figures.py --only 4,5,6          # the charts: no photo and no video needed

Figures (written to --out, default figures/):
  1  fig1_frames_and_photo.png   three frames of the video, and beside each the same part of the photo, placed with the
                                 fitted map and recolored with the palette of the video
  2  fig2_where_in_photo.png     a thumbnail of the whole photo (800 px wide) with the matched cloud group boxed, and a
                                 recolored crop of the cloud group
  3  fig3_context.png            a wide frame of the opening, with the matched area and the views of the frames of
                                 figure 1
  4  fig4_scores.png             the main search: the photo against the 20 control photos
  5  fig5_dense_check.png        test T7 of the dense cross-check, frames 280-416
  6  fig6_timeline.png           the dated items of the photo before the drone video

The placements, the frame choice, the scores and the dates come from data/figure_inputs.json (the records of the
first search and of the dense cross-check). This tool does not search: it draws the recorded placements. As a check
of your inputs it measures, for each frame of figure 1, the band-passed correlation between the frame and the placed
photo at the placement and with the placement moved by half the matched area in 8 directions, and it writes these
numbers to figures_manifest.json beside the figures, with the SHA-256 of every input and output.

The photo is in this repository: photo/TCom_Aerials0022_XL.jpg (4500 x 2943), included with permission from
Textures.com and not under the MIT License (photo/README.md). The tool also accepts the L file (3000 x 1962) of
Textures.com Aerials0022; it works in the pixels of the file that you give (x_XL = 1.5 x_L + 0.25).

Needs numpy, opencv-python-headless and matplotlib (Pillow comes with matplotlib).
"""
import argparse
import datetime as dt
import hashlib
import json
import math
import os
import sys
import textwrap

import numpy as np
import cv2
import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt                       # noqa: E402
import matplotlib.patheffects as pe                   # noqa: E402
from matplotlib.lines import Line2D                   # noqa: E402

cv2.setNumThreads(3)

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(HERE)

# Chart colors: slots 1-3 of the reference categorical palette (blue, orange, aqua; checked for color-vision
# deficiency on a white surface), a neutral gray for context, and two inks.
BLUE, ORANGE, AQUA, GRAY = '#257de0', '#f47230', '#00b894', '#8c8c8c'
INK, INK2, GRID = '#191919', '#666666', '#e7e7e7'
SAMPLE_COLORS = {'1': BLUE, '2': ORANGE, '3': AQUA}
MAX_BYTES = 1_450_000


# ----------------------------------------------------------------------------------------------- small helpers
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


def say(*a):
    print(*a, flush=True)


def wrap_px(s, width_px, font_px):
    """Wrap text to a width in pixels (DejaVu Sans: about 0.57 font size per character on average)."""
    return textwrap.wrap(s, max(10, int(width_px / (0.57 * font_px))))


def shrink_png(path):
    """Save the PNG as opaque RGB and keep it under MAX_BYTES: a lossless re-save first, then 256 colors without
    dithering only if it is still too large."""
    from PIL import Image
    im = Image.open(path).convert('RGB')
    im.save(path, optimize=True)
    if os.path.getsize(path) <= MAX_BYTES:
        return 'RGB, lossless'
    q = im.quantize(colors=256, method=Image.Quantize.MEDIANCUT, dither=Image.Dither.NONE)
    q.save(path, optimize=True)
    return '256 colors'


class Canvas:
    """A figure of exact pixel size. Coordinates in pixels, x to the right, y down. Images are placed 1:1."""

    def __init__(self, w, h, dpi=100):
        self.w, self.h, self.dpi = int(w), int(h), dpi
        self.fig = plt.figure(figsize=(self.w / dpi, self.h / dpi), dpi=dpi)
        self.fig.patch.set_facecolor('white')
        self.ax = self.fig.add_axes([0, 0, 1, 1])
        self.ax.set_xlim(0, self.w)
        self.ax.set_ylim(self.h, 0)
        self.ax.axis('off')
        self.ax.patch.set_alpha(0)
        self.ax.set_zorder(10)            # lines and text above the images (figimage)

    def image(self, bgr, x, y):
        rgb = np.ascontiguousarray(bgr[..., ::-1])
        h = rgb.shape[0]
        self.fig.figimage(rgb, xo=int(x), yo=int(self.h - y - h), origin='upper', zorder=1)

    def text(self, x, y, s, px=18, color=INK, weight='normal', ha='left', va='top', style='normal', halo=None,
             **kw):
        t = self.ax.text(x, y, s, fontsize=px * 72.0 / self.dpi, color=color, weight=weight, ha=ha, va=va,
                         style=style, zorder=5, **kw)
        if halo:
            t.set_path_effects([pe.withStroke(linewidth=3, foreground=halo)])
        return t

    def poly(self, pts, color='white', lw=2.0, ls='-', closed=True, alpha=1.0, halo=None):
        p = np.asarray(pts, float)
        if closed:
            p = np.vstack([p, p[:1]])
        if halo:
            self.ax.plot(p[:, 0], p[:, 1], color=halo, lw=lw + 2.0, ls='-', alpha=alpha * 0.8, zorder=3,
                         solid_capstyle='round')
        self.ax.plot(p[:, 0], p[:, 1], color=color, lw=lw, ls=ls, alpha=alpha, zorder=4, solid_capstyle='round')

    def save(self, path):
        self.fig.savefig(path, dpi=self.dpi, facecolor='white')
        plt.close(self.fig)
        return shrink_png(path)


# ----------------------------------------------------------------------------------------------- inputs
def load_photo(path, data):
    im = cv2.imread(path, cv2.IMREAD_COLOR)
    if im is None:
        sys.exit('cannot read the photo: %s' % path)
    h, w = im.shape[:2]
    digest = sha256(path)
    size = None
    for k in ('L', 'XL'):
        if (w, h) == (data['photo'][k]['width'], data['photo'][k]['height']):
            size = k
    if size is None:
        sys.exit('the photo is %d x %d; this tool needs the L (3000 x 1962) or XL (4500 x 2943) file of Aerials0022'
                 % (w, h))
    known = digest == data['photo'][size]['sha256']
    if not known:
        say('WARNING: the SHA-256 of your %s file differs from the one that the records used (%s...). The figures can '
            'still be right if it is the same picture; the check numbers in figures_manifest.json tell.'
            % (size, data['photo'][size]['sha256'][:12]))
    # map from file px to L px
    s, off = (1.0, 0.0) if size == 'L' else (1.5, 0.25)
    file_to_L = np.array([[1 / s, 0, -off / s], [0, 1 / s, -off / s]])
    return dict(bgr=im, size=size, sha256=digest, known=known, file_to_L=file_to_L, scale=s, offset=off,
                path=os.path.basename(path))


def load_video_frames(path, frames):
    want = sorted(set(int(f) for f in frames))
    out = {}
    cap = cv2.VideoCapture(path)
    if not cap.isOpened():
        sys.exit('cannot read the video: %s' % path)
    f = 0
    while f <= want[-1]:              # decode in sequence: no seeking
        ok, fr = cap.read()
        if not ok:
            break
        if f in want:
            out[f] = fr
        f += 1
    cap.release()
    miss = [f for f in want if f not in out]
    if miss:
        sys.exit('the video has no frame %s' % miss)
    return out


def video_kind(digest, data, forced):
    if forced:
        return forced
    for k, v in data['videos'].items():
        if v['sha256'] == digest:
            return k
    say('WARNING: unknown video (SHA-256 %s...). The placements of the included video are used; check the numbers in '
        'figures_manifest.json, or give --video-kind.' % digest[:12])
    return 'included'


# ----------------------------------------------------------------------------------------------- the palette
class Palette:
    """The cloud palette of the drone video: value (the blue level, 82.8-239.1 on the purple to violet-blue branch,
    then above 239.1 toward cyan) to RGB."""

    def __init__(self, p):
        self.v = np.asarray(p['value'], float)
        self.rgb = np.stack([np.asarray(p[c], float) for c in ('R', 'G', 'B')], 1)
        self.joint = float(p['joint_value'])
        self.lo = float(self.v[0])

    def bgr(self, value):
        v = np.asarray(value, float)
        out = np.stack([np.interp(v, self.v, self.rgb[:, k]) for k in (2, 1, 0)], -1)
        return np.clip(np.round(out), 0, 255).astype(np.uint8)


def background_mask(bgr, dilate=15):
    """Background pixels of the drone video (the rule of the first search): not hot (G > 3, R > 60), not black,
    not overexposed; foreground dilated by `dilate` px."""
    b = bgr[..., 0].astype(np.int16)
    g = bgr[..., 1].astype(np.int16)
    r = bgr[..., 2].astype(np.int16)
    fg = (g > 3) | (r > 60) | (b < 40) | (b > 235)
    if dilate:
        fg = cv2.dilate(fg.astype(np.uint8), cv2.getStructuringElement(cv2.MORPH_ELLIPSE, (dilate, dilate))) > 0
    return ~fg


def segment_mask(shape, pts, dil):
    m = np.zeros(shape[:2], np.uint8)
    hull = cv2.convexHull(np.asarray(pts, np.float32)).astype(np.int32)
    cv2.fillConvexPoly(m, hull, 1)
    k = 2 * int(round(dil)) + 1
    m = cv2.dilate(m, cv2.getStructuringElement(cv2.MORPH_ELLIPSE, (k, k)))
    return m > 0


def outline(mask):
    cnts, _ = cv2.findContours(mask.astype(np.uint8), cv2.RETR_EXTERNAL, cv2.CHAIN_APPROX_SIMPLE)
    c = max(cnts, key=cv2.contourArea)
    return c[:, 0, :].astype(float)


def bandpass(v, w, s1, s2):
    v = v.astype(np.float32)
    w = w.astype(np.float32)

    def nc(s):
        return cv2.GaussianBlur(v * w, (0, 0), s) / np.maximum(cv2.GaussianBlur(w, (0, 0), s), 1e-3)
    return (nc(s1) - nc(s2)).astype(np.float32)


def ncc(a, b, m):
    x = a[m].astype(np.float64)
    y = b[m].astype(np.float64)
    if x.size < 100:
        return float('nan')
    x -= x.mean()
    y -= y.mean()
    d = math.sqrt((x * x).sum() * (y * y).sum())
    return float((x * y).sum() / d) if d > 0 else float('nan')


def farthest_points(pts, k):
    pts = np.asarray(pts, float)
    if len(pts) <= k:
        return list(range(len(pts)))
    sel = [int(np.argmin(pts[:, 0]))]
    d = np.linalg.norm(pts - pts[sel[0]], axis=1)
    while len(sel) < k:
        i = int(np.argmax(d))
        sel.append(i)
        d = np.minimum(d, np.linalg.norm(pts - pts[i], axis=1))
    return sorted(sel, key=lambda i: pts[i, 0])


# ----------------------------------------------------------------------------------------------- figure 1
def render_pair(photo, frame_bgr, pl, vk, pal, margin=(0.08, 0.15)):
    """The video crop around the matched area and the photo placed into the same crop, both drawn in the palette
    with one contrast stretch. Returns images and numbers."""
    A_L = np.asarray(pl[vk]['model_L_to_frame'], float)             # L px -> frame px
    A = (h3(A_L) @ h3(photo['file_to_L']))[:2]                      # file px -> frame px
    pts_v = np.asarray(pl[vk]['inliers_frame'], float)
    seg_full = segment_mask(frame_bgr.shape, pts_v, pl['segment_dilation_px'])
    ys, xs = np.nonzero(seg_full)
    x0, x1, y0, y1 = xs.min(), xs.max(), ys.min(), ys.max()
    mx, my = int(margin[0] * (x1 - x0)), int(margin[1] * (y1 - y0))
    # stay inside the picture: the included video moves each frame, so black edges come and go
    cols = np.nonzero(frame_bgr.max(axis=(0, 2)) > 12)[0]
    rws = np.nonzero(frame_bgr.max(axis=(1, 2)) > 12)[0]
    x0, x1 = max(int(cols.min()) + 2, x0 - mx), min(int(cols.max()) - 2, x1 + mx)
    y0, y1 = max(int(rws.min()) + 2, y0 - my), min(int(rws.max()) - 2, y1 + my)
    crop = frame_bgr[y0:y1 + 1, x0:x1 + 1].copy()
    seg = seg_full[y0:y1 + 1, x0:x1 + 1]
    T = np.array([[1, 0, -x0], [0, 1, -y0]], float)
    Ac = (h3(T) @ h3(A))[:2]
    lum = cv2.cvtColor(photo['bgr'], cv2.COLOR_BGR2GRAY).astype(np.float32)
    size = (crop.shape[1], crop.shape[0])
    lw = cv2.warpAffine(lum, Ac, size, flags=cv2.INTER_LINEAR, borderMode=cv2.BORDER_CONSTANT, borderValue=0)
    inside = cv2.warpAffine(np.ones_like(lum), Ac, size, flags=cv2.INTER_NEAREST, borderMode=cv2.BORDER_CONSTANT,
                            borderValue=0) > 0.5
    bg = background_mask(crop)
    vval = crop[..., 0].astype(np.float32)                        # palette value = blue level on this branch
    m = seg & bg & inside
    r = float(np.corrcoef(vval[m], lw[m])[0, 1])
    b = float(vval[m].std() / lw[m].std()) * (1.0 if r >= 0 else -1.0)
    a = float(vval[m].mean() - b * lw[m].mean())
    lo, hi = (float(x) for x in np.percentile(vval[m], [1, 99]))
    lo_d, hi_d = 86.0, 236.0

    def stretch(v):
        return np.clip(lo_d + (v - lo) * (hi_d - lo_d) / max(hi - lo, 1e-3), pal.lo, pal.joint)
    raw_fg = ~background_mask(crop, dilate=0)
    vid = pal.bgr(stretch(vval))
    vid[raw_fg] = crop[raw_fg]                                     # aircraft, overlay and black edges as they are
    pho = pal.bgr(stretch(a + b * lw))
    pho[~inside] = 0
    # check: band-passed correlation at the placement and with the placement moved (half the matched area)
    s = math.sqrt(abs(np.linalg.det(A_L[:, :2])))                  # video px per L px
    s1, s2 = 1.5 * s, 6.0 * s           # the band b1 of the dense cross-check: 1.5 and 6 photo px (L)
    wv = (bg & inside).astype(np.float32)
    bv = bandpass(vval, wv, s1, s2)
    bp = bandpass(lw, inside.astype(np.float32), s1, s2)
    r0 = ncc(bv, bp, m)
    hw, hh = 0.5 * (xs.max() - xs.min()), 0.5 * (ys.max() - ys.min())
    moved = []
    for dx, dy in ((1, 0), (1, 1), (0, 1), (-1, 1), (-1, 0), (-1, -1), (0, -1), (1, -1)):
        Am = Ac.copy()
        Am[0, 2] += dx * hw
        Am[1, 2] += dy * hh
        lm = cv2.warpAffine(lum, Am, size, flags=cv2.INTER_LINEAR, borderMode=cv2.BORDER_CONSTANT, borderValue=0)
        im_ = cv2.warpAffine(np.ones_like(lum), Am, size, flags=cv2.INTER_NEAREST, borderMode=cv2.BORDER_CONSTANT,
                             borderValue=0) > 0.5
        bm = bandpass(lm, im_.astype(np.float32), s1, s2)
        mm = seg & bg & im_
        moved.append(ncc(bv, bm, mm) if mm.sum() > 0.5 * m.sum() else float('nan'))
    # matched points: video positions from the search, photo positions through the map
    pts_p = apply(A_L, pl['inliers_photo_L'])                     # in frame px
    sel = farthest_points(pts_v, 4)
    marks = [(pts_v[i] - [x0, y0], pts_p[i] - [x0, y0]) for i in sel]
    info = dict(crop_frame_px=[int(x0), int(y0), int(x1), int(y1)], fit_value=dict(a=round(a, 3), b=round(b, 4)),
                raw_correlation=round(r, 4), stretch_value=[round(lo, 2), round(hi, 2)],
                check_bandpassed_ncc=dict(at_placement=round(r0, 4),
                                          moved=[None if not np.isfinite(x) else round(x, 4) for x in moved],
                                          best_moved=round(float(np.nanmax(moved)), 4) if np.isfinite(
                                              np.nanmax(moved)) else None),
                video_px_per_L_px=round(s, 3))
    return dict(video=vid, photo=pho, seg=seg, marks=marks, info=info)


def fig1(data, photo, frames, vk, pal, out):
    sel = data['headline']['frames']
    rows = [render_pair(photo, frames[f], data['placements'][str(f)], vk, pal) for f in sel]
    PW, GAP, M, TOP = 780, 16, 12, 92
    heads = 50
    hs = [int(round(PW * r['video'].shape[0] / r['video'].shape[1])) for r in rows]
    W = 2 * PW + GAP + 2 * M
    note = ('Both sides go through the same contrast stretch in the palette of the video (the frames themselves have '
            'less contrast; figure 3 shows a frame as decoded). White outline: the matched area around the matched points. '
            '1-4: four matched points, where the search found them in the frame (left) and where the fitted map puts '
            'the same points of the photo (right). The green shape is the airliner of the video; the photo has none.')
    note_lines = wrap_px(note, W - 2 * M, 19)
    H = TOP + sum(heads + h for h in hs) + 24 + 24 * len(note_lines)
    cv = Canvas(W, H)
    vname = 'Included video (grain and shake removed)' if vk == 'included' else 'Grain-removed video'
    cv.text(M, 14, vname, px=26, weight='bold')
    cv.text(M + PW + GAP, 14, 'Photo Aerials0022, placed and recolored', px=26, weight='bold')
    cv.text(M, 50, 'single frames; contrast raised (see the note below)', px=20, color=INK2)
    cv.text(M + PW + GAP, 50, 'warped with the fitted map, drawn in the palette of the video', px=20, color=INK2)
    y = TOP
    infos = []
    for f, r, h in zip(sel, rows, hs):
        pl = data['placements'][str(f)]
        cv.text(M, y + 12, 'Frame %d  (%.1f s into the video)' % (f, f / 24.0), px=24, weight='bold')
        cv.text(M + PW + GAP, y + 12, 'enlarged about %.1f times (video pixels per photo pixel)'
                % pl['scale_video_px_per_L_px'], px=22, color=INK2)
        y += heads
        k = PW / r['video'].shape[1]
        interp = cv2.INTER_AREA if k < 1 else cv2.INTER_CUBIC
        for j, img in enumerate((r['video'], r['photo'])):
            x = M + j * (PW + GAP)
            cv.image(cv2.resize(img, (PW, h), interpolation=interp), x, y)
            o = outline(r['seg']) * k + [x, y]
            cv.poly(o, color='white', lw=1.6, halo='#0b0b0b')
            for n, (pv, pp) in enumerate(r['marks']):
                p = (pv if j == 0 else pp) * k + [x, y]
                cv.ax.add_patch(plt.Circle(p, 9, fill=False, ec='white', lw=2.0, zorder=6,
                                           path_effects=[pe.withStroke(linewidth=4, foreground='#0b0b0b')]))
                cv.text(p[0] + 11, p[1] - 9, str(n + 1), px=20, color='white', weight='bold', va='bottom',
                        halo='#0b0b0b')
        y += h
        infos.append(dict(frame=f, **r['info']))
    for i, line in enumerate(note_lines):
        cv.text(M, y + 12 + 24 * i, line, px=19, color=INK2)
    path = os.path.join(out, 'fig1_frames_and_photo.png')
    how = cv.save(path)
    return path, dict(rows=infos, png=how)


# ----------------------------------------------------------------------------------------------- figure 2
def recolor_crop(lum, pal, pct=(0.5, 99.5)):
    lo, hi = np.percentile(lum, pct)
    t = np.clip((lum - lo) / max(hi - lo, 1e-3), 0, 1)
    return pal.bgr(pal.lo + t * (pal.joint - pal.lo)), (float(lo), float(hi))


def fig2(data, photo, pal, out):
    TW = 800
    im = photo['bgr']
    th = int(round(im.shape[0] * TW / im.shape[1]))
    thumb = cv2.resize(im, (TW, th), interpolation=cv2.INTER_AREA)
    kL = TW / 3000.0                                                  # thumbnail px per L px
    # recolored crop of the cloud group, from the photo at its own size
    x0, y0, x1, y1 = data['crop_box_L']
    s, off = photo['scale'], photo['offset']
    fx0, fy0, fx1, fy1 = (int(round(v * s + off)) for v in (x0, y0, x1, y1))
    lum = cv2.cvtColor(im[fy0:fy1, fx0:fx1], cv2.COLOR_BGR2GRAY).astype(np.float32)
    CW = 1000
    ch = int(round(lum.shape[0] * CW / lum.shape[1]))
    rc, levels = recolor_crop(lum, pal)
    rc = cv2.resize(rc, (CW, ch), interpolation=cv2.INTER_AREA)
    kC = CW / float(x1 - x0)                                          # crop px per L px

    M, TOP = 20, 70
    W = CW + 2 * M
    gx0, gy0, gx1, gy1 = data['cloud_group_box_L']
    pr = data['path']['rows']
    cap1 = wrap_px('Thumbnail of the whole photo, 800 pixels wide (the L file is 3000 x 1962 pixels). Yellow box: '
                   'the matched points of the 19 best drone images of the main search lie in it (photo x %d-%d, '
                   'y %d-%d, pixels of the L file).' % (gx0, gx1, gy0, gy1), W - 2 * M, 18)
    note = ('White dots: the center of the matched points in each sampled frame from %d to %d (every 8th frame) '
            'that scored above the chance level of the whole-video scan; the place moves across the photo as the '
            'video zooms and pans. Colored outlines: the matched points of '
            'frames %s (figure 1), drawn in the photo. Recolor: the brightness of the photo, stretched from its '
            '0.5th to its 99.5th percentile, drawn in the palette of the video.'
            % (pr[0]['frame'], pr[-1]['frame'], ', '.join(str(f) for f in data['headline']['frames'])))
    cap2 = wrap_px(note, W - 2 * M, 18)
    cy = TOP + th + 14 + 24 * len(cap1) + 70
    H = cy + ch + 16 + 24 * len(cap2) + 10
    cv = Canvas(W, H)
    cv.text(M, 16, 'Where the match is in the photo Aerials0022', px=26, weight='bold')
    tx = M + (CW - TW) // 2
    cv.image(thumb, tx, TOP)
    box = np.array([[gx0, gy0], [gx1, gy0], [gx1, gy1], [gx0, gy1]], float)
    cv.poly(box * kL + [tx, TOP], color='#ffd400', lw=2.4, halo='#0b0b0b')
    cv.text(tx + gx0 * kL - 6, TOP + gy0 * kL - 6, 'the matched cloud group', px=20, color='white', weight='bold',
            ha='right', va='bottom', halo='#0b0b0b')
    for i, line in enumerate(cap1):
        cv.text(M, TOP + th + 10 + 24 * i, line, px=18, color=INK2)
    # crop panel
    cv.text(M, cy - 40, 'The cloud group, recolored like the video (photo x %d-%d, y %d-%d)' % (x0, x1, y0, y1),
            px=22, weight='bold')
    cv.image(rc, M, cy)
    # where each sampled frame of 280-416 matched (centers of the matched points)
    pth = np.array([[r['photo_cx_L'], r['photo_cy_L']] for r in pr], float)
    pc = (pth - [x0, y0]) * kC + [M, cy]
    cv.ax.plot(pc[:, 0], pc[:, 1], 'o', ms=5.5, mfc='white', mec='#0b0b0b', mew=1.0, zorder=5, ls='')
    # matched areas of the frames of figure 1, in photo px
    for n, f in enumerate(data['headline']['frames']):
        pl = data['placements'][str(f)]
        P = np.asarray(pl['inliers_photo_L'], float)
        hull = cv2.convexHull(P.astype(np.float32))[:, 0, :]
        c = (hull - [x0, y0]) * kC + [M, cy]
        col = SAMPLE_COLORS[str(n + 1)]
        cv.poly(c, color=col, lw=2.2, halo='white')
        top = c[np.argmin(c[:, 1])]
        cv.text(top[0], top[1] - 4, 'frame %d' % f, px=18, color=col, weight='bold', ha='center', va='bottom',
                halo='white')
    for i, line in enumerate(cap2):
        cv.text(M, cy + ch + 10 + 24 * i, line, px=18, color=INK2)
    path = os.path.join(out, 'fig2_where_in_photo.png')
    how = cv.save(path)
    return path, dict(thumbnail_px=[TW, th], crop_box_L=data['crop_box_L'], recolor_levels=levels, png=how)


# ----------------------------------------------------------------------------------------------- figure 3
def fig3(data, frames, vk, out):
    f0 = data['context']['frame']
    fr = frames[f0]
    pl0 = data['placements'][str(f0)]
    A0 = np.asarray(pl0[vk]['model_L_to_frame'], float)
    # the picture area of this video frame (the included video moves each frame; black edges stay out of the crop)
    cols = np.nonzero(fr.max(axis=(0, 2)) > 12)[0]
    cx0, cx1 = int(cols.min()), int(cols.max())
    pic = fr[:, cx0:cx1 + 1]
    seg = segment_mask(fr.shape, pl0[vk]['inliers_frame'], pl0['segment_dilation_px'])[:, cx0:cx1 + 1]
    M, TOP, MW = 16, 64, 360
    W = pic.shape[1] + 2 * M + MW
    note = wrap_px('The frame as decoded from the %s, with no change. The colored boxes are drawn through the fitted '
                   'maps of the distant cloud layer, so away from the matched area they are approximate.'
                   % ('included video' if vk == 'included' else 'grain-removed video'), W - 2 * M, 18)
    H = TOP + pic.shape[0] + 14 + 24 * len(note) + 8
    cv = Canvas(W, H)
    cv.text(M, 14, 'Frame %d (%.1f s into the video): the wide view at the start' % (f0, f0 / 24.0), px=26,
            weight='bold')
    cv.image(pic, M, TOP)
    pw, ph = pic.shape[1], pic.shape[0]

    def clip_poly(p):
        """Clip a convex polygon (picture px) to the picture rectangle."""
        def clip(pts, keep, inter):
            out = []
            for i in range(len(pts)):
                a, b = pts[i - 1], pts[i]
                if keep(b):
                    if not keep(a):
                        out.append(inter(a, b))
                    out.append(b)
                elif keep(a):
                    out.append(inter(a, b))
            return out
        pts = [np.asarray(q, float) for q in p]
        for axis, lim, side in ((0, 0.0, 1), (0, pw - 1.0, -1), (1, 0.0, 1), (1, ph - 1.0, -1)):
            if not pts:
                break
            pts = clip(pts, lambda q: side * (q[axis] - lim) >= 0,
                       lambda a, b: a + (b - a) * ((lim - a[axis]) / (b[axis] - a[axis])))
        return np.array(pts)

    o = outline(seg)
    cv.poly(o + [M, TOP], color='white', lw=2.4, halo='#0b0b0b')
    # views of the frames of figure 1, mapped through the photo (the maps of the distant layer)
    for n, f in enumerate(data['headline']['frames']):
        pl = data['placements'][str(f)]
        Af = np.asarray(pl[vk]['model_L_to_frame'], float)
        fr_f = frames[f]
        c2 = np.nonzero(fr_f.max(axis=(0, 2)) > 12)[0]
        r2 = np.nonzero(fr_f.max(axis=(1, 2)) > 12)[0]
        corners = np.array([[c2.min(), r2.min()], [c2.max(), r2.min()], [c2.max(), r2.max()], [c2.min(), r2.max()]],
                           float)
        inL = apply(np.linalg.inv(h3(Af))[:2], corners)
        in0 = clip_poly(apply(A0, inL) - [cx0, 0])
        col = SAMPLE_COLORS[str(n + 1)]
        cv.poly(in0 + [M, TOP], color=col, lw=2.0, halo='#0b0b0b')
        tl = in0[np.argmin(in0[:, 0] + in0[:, 1])] + [M, TOP]
        cv.text(tl[0] + 5, tl[1] + 3, '%d' % f, px=19, color='white', weight='bold', va='top', halo='#0b0b0b')
    # labels in the margin at the right, with leader lines
    xr = M + pw + 22

    def side_label(y, s, color=INK, weight='normal', target=None):
        lines = wrap_px(s, MW - 30, 19)
        for i, line in enumerate(lines):
            cv.text(xr, y + 23 * i, line, px=19, color=color, weight=weight)
        if target is not None:
            tx_, ty_ = target
            cv.ax.plot([xr - 6, M + tx_], [y + 10, TOP + ty_], color='#0b0b0b', lw=1.0, zorder=6,
                       path_effects=[pe.withStroke(linewidth=2.6, foreground='white')])
            cv.ax.plot([M + tx_], [TOP + ty_], 'o', ms=4, color='#0b0b0b', mec='white', zorder=7)
        return y + 23 * len(lines)

    right = o[np.argmax(o[:, 0])]
    y = side_label(TOP + 150, 'White outline: where this frame matches the photo, in the distant cloud layer '
                   '(the cloud group of Aerials0022)', weight='bold', target=(right[0] - 2, right[1]))
    y = side_label(y + 40, 'Colored boxes: what frames %s of figure 1 show, as the video zooms in'
                   % ', '.join(str(f) for f in data['headline']['frames']), color=INK2)
    lowc = (int(0.62 * pw), int(0.86 * ph))
    side_label(max(y + 60, TOP + 420), 'Large near clouds: they do not match the photo within the limits of the '
               'search; their source is open', target=lowc)
    for i, line in enumerate(note):
        cv.text(M, TOP + ph + 12 + 24 * i, line, px=18, color=INK2)
    path = os.path.join(out, 'fig3_context.png')
    how = cv.save(path)
    return path, dict(frame=f0, picture_columns=[cx0, cx1], png=how)


# ----------------------------------------------------------------------------------------------- figure 4
def style_axes(ax):
    for s in ('top', 'right'):
        ax.spines[s].set_visible(False)
    for s in ('left', 'bottom'):
        ax.spines[s].set_color('#c2c2c2')
    ax.tick_params(colors=INK2, labelsize=11)
    ax.xaxis.label.set_color(INK2)
    ax.yaxis.label.set_color(INK2)


def fig4(data, out):
    sc = data['scores']
    names = ['Aerials0022'] + [c['name'] for c in sc['controls']]
    best = [sc['photo']['best_score']] + [c['best_score'] for c in sc['controls']]
    cons = [sc['photo']['consensus']] + [c['consensus'] for c in sc['controls']]
    cols = [BLUE] + [GRAY] * len(sc['controls'])
    n = len(names)
    fig, (a1, a2) = plt.subplots(1, 2, figsize=(9.0, 7.2), dpi=200, sharey=True,
                                 gridspec_kw=dict(width_ratios=[1.55, 1.0], wspace=0.08))
    y = np.arange(n)
    a1.barh(y, best, color=cols, height=0.7)
    a2.barh(y, cons, color=cols, height=0.7)
    a1.set_yticks(y)
    a1.set_yticklabels(names)
    a1.invert_yaxis()
    a1.axvline(sc['chance_level'], color=INK, lw=1.0, ls=(0, (4, 3)))
    a1.text(sc['chance_level'] + 0.4, n - 0.6, 'best control photo: %.2f' % sc['chance_level'], color=INK, fontsize=10,
            va='bottom')
    a1.text(best[0] + 0.3, 0, '%.1f' % best[0], va='center', fontsize=11, color=INK, weight='bold')
    a2.text(cons[0] + 0.2, 0, '%d' % cons[0], va='center', fontsize=11, color=INK, weight='bold')
    a1.set_xlim(0, max(best) * 1.15)
    a2.set_xlim(0, max(cons) * 1.25)
    a2.set_xticks(range(0, int(max(cons)) + 2, 2))
    a1.set_xlabel('Best score in the whole search')
    a2.set_xlabel('Drone images that agree on one place')
    for ax in (a1, a2):
        style_axes(ax)
        ax.grid(axis='x', color=GRID, lw=0.8)
        ax.set_axisbelow(True)
    a2.tick_params(axis='y', length=0)
    a1.get_yticklabels()[0].set_fontweight('bold')
    a1.get_yticklabels()[0].set_color(INK)
    fig.suptitle('Main search: the photo and 20 control photos, searched in the same way', x=0.02,
                 ha='left', fontsize=13, weight='bold', color=INK)
    fig.text(0.02, 0.928, 'Blue: Aerials0022. Gray: the control photos (20 aerial cloud photos of another flight).',
             fontsize=10.5, color=INK2, ha='left')
    fig.text(0.02, 0.902, 'Right: the largest number of drone images whose best placement lands within 150 photo '
             'pixels of one place.', fontsize=10.5, color=INK2, ha='left')
    fig.subplots_adjust(left=0.15, right=0.98, top=0.87, bottom=0.08)
    path = os.path.join(out, 'fig4_scores.png')
    fig.savefig(path, dpi=200, facecolor='white')
    plt.close(fig)
    return path, dict(png=shrink_png(path))


# ----------------------------------------------------------------------------------------------- figure 5
def fig5(data, out):
    rows = data['t7']['rows']
    sel = set(data['headline']['frames'])
    fig, ax = plt.subplots(figsize=(9.0, 6.6), dpi=200)
    for i, r in enumerate(rows):
        ctrl = np.array(list(r['controls'].values()), float)
        ax.plot(ctrl, np.full(ctrl.size, i), 'o', ms=4.2, color=GRAY, alpha=0.75, mec='none', zorder=2)
        ax.plot([r['photo_elsewhere']], [i], 'o', ms=7.5, mfc='white', mec=ORANGE, mew=2.0, zorder=3)
        ax.plot([r['r_place']], [i], 'o', ms=8.5, color=BLUE, mec='white', mew=1.2, zorder=4)
    ax.set_yticks(range(len(rows)))
    ax.set_yticklabels(['%d' % r['frame'] for r in rows])
    ax.invert_yaxis()
    lo = min(min(r['controls'].values()) for r in rows)
    ax.set_xlim(min(0.3, math.floor(lo * 20) / 20.0), 1.0)
    ax.set_xlabel('Correlation of the band-passed pixels (1 = the same pattern)')
    ax.set_ylabel('Frame')
    style_axes(ax)
    for t, r in zip(ax.get_yticklabels(), rows):
        if r['frame'] in sel:
            t.set_fontweight('bold')
            t.set_color(INK)
    ax.grid(axis='x', color=GRID, lw=0.8)
    ax.set_axisbelow(True)
    h = [Line2D([], [], ls='', marker='o', ms=8.5, color=BLUE, mec='white', label='Aerials0022, the matched place'),
         Line2D([], [], ls='', marker='o', ms=7.5, mfc='white', mec=ORANGE, mew=2.0,
                label='Aerials0022, best place elsewhere'),
         Line2D([], [], ls='', marker='o', ms=4.2, color=GRAY, label='each control photo, its best place')]
    fig.legend(handles=h, loc='upper left', bbox_to_anchor=(0.015, 0.905), ncol=3, fontsize=9.5, frameon=False,
               handletextpad=0.2, columnspacing=1.0)
    fig.suptitle('Dense cross-check (test T7): the matched area of each frame, searched in every photo',
                 x=0.02, ha='left', fontsize=12.5, weight='bold', color=INK)
    fig.text(0.02, 0.928, 'Every 8th frame from 280 to 416 of the grain-removed video (frame 400 was not tested). '
             'Bold: the frames of figure 1.', fontsize=10, color=INK2, ha='left')
    fig.subplots_adjust(left=0.10, right=0.98, top=0.85, bottom=0.09)
    path = os.path.join(out, 'fig5_dense_check.png')
    fig.savefig(path, dpi=200, facecolor='white')
    plt.close(fig)
    return path, dict(png=shrink_png(path))


# ----------------------------------------------------------------------------------------------- figure 6
KINDS = {
    'pixels': (BLUE, 'o', 'Archived picture, checked: it is this photo'),
    'page': (AQUA, 's', 'Archived page or index entry, with no picture'),
    'record': (ORANGE, 'D', 'Date kept by a website or publisher (it can be changed)'),
    'metadata': (GRAY, '^', 'Date that a file states about itself (self-reported)'),
}


def year_frac(s):
    d = dt.date.fromisoformat(s)
    y0 = dt.date(d.year, 1, 1)
    return d.year + (d - y0).days / float((dt.date(d.year + 1, 1, 1) - y0).days)


def fig6(data, out):
    """One row for each dated item, on one time axis (left), with its text (right)."""
    items = sorted(data['timeline'], key=lambda it: it['date'])
    W_IN, DPI = 9.6, 180
    rows = []
    for it in items:
        d = dt.date.fromisoformat(it['date'])
        body = textwrap.wrap(it['text'], 56)
        rows.append((it, d, body))
    LINE = 0.18                                    # inches for one text line
    hts = [LINE * (len(b) + (0 if it['kind'] == 'event' else 1)) + 0.14 for it, d, b in rows]
    head, foot = 1.72, 0.55
    H_IN = head + sum(hts) + foot
    fig = plt.figure(figsize=(W_IN, H_IN), dpi=DPI)
    fy = lambda y_in: 1.0 - y_in / H_IN            # inches from the top -> figure fraction
    x_ax0, x_ax1 = 0.035, 0.36                     # time axis (figure fraction)
    x_txt = 0.385
    T0, T1 = 2010.0, 2014.62
    tx = lambda t: x_ax0 + (t - T0) / (T1 - T0) * (x_ax1 - x_ax0)
    ax = fig.add_axes([0, 0, 1, 1])
    ax.set_xlim(0, 1)
    ax.set_ylim(0, 1)
    ax.axis('off')
    y_top, y_bot = head - 0.12, H_IN - foot + 0.05
    for yr in range(2010, 2015):
        ax.plot([tx(yr), tx(yr)], [fy(y_top), fy(y_bot)], color=GRID, lw=1.0, zorder=1)
        ax.text(tx(yr), fy(y_top - 0.04), str(yr), ha='center', va='bottom', fontsize=10, color=INK2)
    for it in items:
        if it['kind'] == 'event':
            ax.plot([tx(year_frac(it['date']))] * 2, [fy(y_top), fy(y_bot)], color=INK, lw=1.1, ls=(0, (4, 3)),
                    zorder=2)
    y = head
    for (it, d, body), h in zip(rows, hts):
        yc = y + 0.1 + LINE * 0.5
        t = year_frac(it['date'])
        if it['kind'] == 'event':
            ax.plot([tx(t)], [fy(yc)], marker='o', ms=7, color=INK, zorder=4)
            ax.text(x_txt, fy(y + 0.1), '%s  %s' % (d.strftime('%-d %b %Y'), body[0]), ha='left', va='top',
                    fontsize=10.5, weight='bold', color=INK)
        else:
            col, mk, lab = KINDS[it['kind']]
            ax.plot([x_ax0, x_ax1], [fy(yc), fy(yc)], color='#f1f1f1', lw=0.8, zorder=1)
            ax.plot([tx(t)], [fy(yc)], marker=mk, ms=8.5, color=col, mec='white', mew=0.8, zorder=4)
            ax.text(x_txt, fy(y + 0.1), d.strftime('%-d %b %Y'), ha='left', va='top', fontsize=10.2,
                    weight='bold', color=INK)
            ax.text(x_txt + 0.115, fy(y + 0.1), '\n'.join(body), ha='left', va='top', fontsize=10.2, color=INK,
                    linespacing=1.32)
            ax.text(x_txt + 0.115, fy(y + 0.1 + LINE * len(body)), lab, ha='left', va='top', fontsize=9.0,
                    color=INK2, style='italic')
        y += h
    fig.text(0.035, fy(0.18), 'The photo Aerials0022 before the drone video', fontsize=14.5, weight='bold',
             color=INK, va='top')
    fig.text(0.035, fy(0.52), 'Each row: one dated record, placed on the time line at the left. The stock site was '
             'then called CGTextures; it is now Textures.com.', fontsize=9.6, color=INK2, va='top')
    hnd = [Line2D([], [], ls='', marker=m, ms=8.5, color=c, mec='white', label=l) for c, m, l in KINDS.values()]
    fig.legend(handles=hnd, loc='upper left', bbox_to_anchor=(0.03, fy(0.78)), ncol=2, fontsize=9.4,
               frameon=False, handletextpad=0.25, columnspacing=1.4)
    fig.text(0.035, fy(H_IN - 0.3), 'Dashed lines: MH370 is lost (8 March 2014); the drone video is posted '
             '(12 June 2014).', fontsize=9.4, color=INK2, va='top')
    path = os.path.join(out, 'fig6_timeline.png')
    fig.savefig(path, dpi=DPI, facecolor='white')
    plt.close(fig)
    return path, dict(png=shrink_png(path))


# ----------------------------------------------------------------------------------------------- main
def main():
    ap = argparse.ArgumentParser(description=__doc__.split('\n\n')[0],
                                 formatter_class=argparse.RawDescriptionHelpFormatter, epilog=__doc__)
    ap.add_argument('--photo', default=os.path.join(ROOT, 'photo', 'TCom_Aerials0022_XL.jpg'),
                    help='the photo: the included XL file (default) or the L file of Textures.com Aerials0022')
    ap.add_argument('--video', default=os.path.join(ROOT, 'videos', 'stabilized_cleaned.mp4'))
    ap.add_argument('--video-kind', choices=('included', 'grain_removed'),
                    help='which placements to use, if the SHA-256 of the video is not one of the two known videos')
    ap.add_argument('--data', default=os.path.join(ROOT, 'data', 'figure_inputs.json'))
    ap.add_argument('--out', default=os.path.join(ROOT, 'figures'))
    ap.add_argument('--only', default='1,2,3,4,5,6', help='comma-separated figure numbers')
    a = ap.parse_args()
    want = {int(x) for x in a.only.split(',') if x.strip()}
    data = json.load(open(a.data))
    os.makedirs(a.out, exist_ok=True)
    pal = Palette(data['palette'])
    man = dict(tool='tools/make_figures.py', utc=dt.datetime.now(dt.timezone.utc).strftime('%Y-%m-%dT%H:%M:%SZ'),
               versions=dict(python=sys.version.split()[0], numpy=np.__version__, opencv=cv2.__version__,
                             matplotlib=matplotlib.__version__),
               inputs=dict(data=dict(file=os.path.basename(a.data), sha256=sha256(a.data)),
                           tool_sha256=sha256(os.path.abspath(__file__))),
               figures={})
    photo = frames = vk = None
    if want & {1, 2}:
        if not a.photo or not os.path.exists(a.photo):
            sys.exit('figures 1 and 2 need the photo (%s not found; give --photo); figures 4-6 need nothing: '
                     '--only 4,5,6' % a.photo)
        photo = load_photo(a.photo, data)
        man['inputs']['photo'] = dict(file=photo['path'], size=photo['size'], sha256=photo['sha256'],
                                      same_as_records=photo['known'])
        say('photo: %s (%s), SHA-256 %s%s' % (photo['path'], photo['size'], photo['sha256'][:16],
                                               '' if photo['known'] else ' (not the file of the records)'))
    if want & {1, 3}:
        vd = sha256(a.video)
        vk = video_kind(vd, data, a.video_kind)
        need = list(data['headline']['frames']) + [data['context']['frame']]
        frames = load_video_frames(a.video, need)
        man['inputs']['video'] = dict(file=os.path.basename(a.video), sha256=vd, placements=vk)
        say('video: %s, SHA-256 %s, placements of the %s video' % (os.path.basename(a.video), vd[:16], vk))
    jobs = [(1, lambda: fig1(data, photo, frames, vk, pal, a.out)), (2, lambda: fig2(data, photo, pal, a.out)),
            (3, lambda: fig3(data, frames, vk, a.out)), (4, lambda: fig4(data, a.out)),
            (5, lambda: fig5(data, a.out)), (6, lambda: fig6(data, a.out))]
    for n, job in jobs:
        if n not in want:
            continue
        path, info = job()
        info.update(file=os.path.basename(path), sha256=sha256(path), bytes=os.path.getsize(path))
        man['figures'][str(n)] = info
        say('figure %d: %s (%d bytes)' % (n, os.path.basename(path), info['bytes']))
        if n == 1:
            for r in info['rows']:
                c = r['check_bandpassed_ncc']
                say('  frame %d: band-passed correlation %.3f at the placement, %.3f at best with the placement '
                    'moved' % (r['frame'], c['at_placement'], c['best_moved']))
    mpath = os.path.join(a.out, 'figures_manifest.json')
    old = {}
    if os.path.exists(mpath) and want != {1, 2, 3, 4, 5, 6}:
        try:
            old = json.load(open(mpath)).get('figures', {})
        except (OSError, ValueError):
            old = {}
    old.update(man['figures'])
    man['figures'] = dict(sorted(old.items()))
    with open(mpath, 'w') as fh:
        json.dump(man, fh, indent=1)
    say('manifest: %s' % mpath)


if __name__ == '__main__':
    main()
