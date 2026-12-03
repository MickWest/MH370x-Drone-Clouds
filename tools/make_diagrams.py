"""Draw the two explanatory diagrams of the README.

    python3 tools/make_diagrams.py                 # both diagrams, written to figures/
    python3 tools/make_diagrams.py --only 2        # one diagram
    python3 tools/make_diagrams.py --out /some/folder

Diagrams:
  1  diagram1_blind_search.png   how the first (blind) search found the photo: the drone images, the 21 photos in
                                 8 forms, the point pairs and the placement, the fine-detail check, the score and
                                 the ranking
  2  diagram2_layers.png         what the drone video is made of: frame 288 pulled apart into its parts, each with
                                 what is known about it and where that is shown

Inputs (all relative to the repository root):
  videos/stabilized_cleaned.mp4          frames 288 and 654
  photo/TCom_Aerials0022_XL.jpg          the stock photo (not under the MIT license; see LICENSE)
  data/diagram_inputs.json               the numbers of the first search (with the IDs of the fact sheet), the record
                                         of its best drone image, one placement on frame 288, the control scores
  data/diagram_mosaic_0227_0326_color.png  the mosaic of frames 227-326 of the grain-removed video, quarter size
  data/diagram_window_0227_0326.png      the searched piece of that mosaic (x 801-1760, y 0-719), half size, as the
                                         search read it (enhanced blue value; alpha = covered)
  data/diagram_grain_0288.png            the computed grain of frame 288 (grain repository, out/clean/grain.mp4:
                                         mid-gray = 0, 20 gray levels for each level of Cb)
  data/diagram_shake_offsets.csv         the shake offsets of every frame (shake repository, offsets.csv)

The tool draws recorded numbers. It does not search, and it prints no number that it measures itself.
Needs numpy, opencv-python-headless, Pillow and matplotlib, and ffmpeg on the PATH.
"""
import argparse
import csv
import hashlib
import json
import os
import subprocess
import textwrap

import numpy as np
import cv2
import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt                       # noqa: E402
import matplotlib.patheffects as pe                   # noqa: E402
from matplotlib.patches import FancyBboxPatch, Polygon, FancyArrowPatch, Circle, Rectangle   # noqa: E402

cv2.setNumThreads(2)
plt.rcParams['font.family'] = 'DejaVu Sans'

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(HERE)

# The colors of the other figures: blue for Aerials0022, gray for the controls, two inks. Status colors of diagram 2:
# blue = this repository, aqua = another public repository, orange = open, gray = not covered here. Diagram 1 marks
# the drone images in magenta, a color that diagram 2 does not use.
BLUE, ORANGE, AQUA, GRAY = '#257de0', '#f47230', '#00a383', '#8c8c8c'
INK, INK2, LIGHT = '#191919', '#5c5c5c', '#efefef'
MAGENTA = '#c2309a'
PURPLE, RED = '#7a4fd0', '#d93a5e'
# Darker shades of the status colors for the chips and links of diagram 2: white text on them, and the links on white,
# keep a contrast of at least 4.5 to 1.
S_BLUE, S_AQUA, S_ORANGE, S_GRAY = '#1f6dc4', '#007a65', '#b9481a', '#6b6b6b'
NBSP = '\u00a0'                     # a space at which a line must not break
MAX_BYTES = 1_000_000
W = 1700


# ----------------------------------------------------------------------------------------------- small helpers
def sha256(path):
    h = hashlib.sha256()
    with open(path, 'rb') as fh:
        for b in iter(lambda: fh.read(1 << 20), b''):
            h.update(b)
    return h.hexdigest()


def need(path):
    if not os.path.exists(path):
        raise SystemExit('missing input: %s (run from the repository root, or give --root)' % path)
    return path


def read_frames(video, frames, size=(1280, 720)):
    """Decode the named frames (0-based, decode order) with ffmpeg's select filter."""
    frames = sorted(set(int(f) for f in frames))
    sel = '+'.join("eq(n\\,%d)" % f for f in frames)
    out = subprocess.run(['ffmpeg', '-v', 'error', '-threads', '2', '-i', video, '-vf', "select='%s'" % sel,
                          '-fps_mode', 'vfr', '-f', 'rawvideo', '-pix_fmt', 'bgr24', '-'],
                         capture_output=True, check=True).stdout
    w, h = size
    arr = np.frombuffer(out, np.uint8)
    assert arr.size == len(frames) * w * h * 3, 'ffmpeg returned %d bytes' % arr.size
    return dict(zip(frames, arr.reshape(len(frames), h, w, 3)))


def background_mask(bgr, grow=15):
    """The mask of docs/METHOD.md: green above 3, red above 60, blue below 40 or above 235, grown by 15 pixels."""
    b, g, r = (bgr[..., i].astype(int) for i in range(3))
    m = ((g > 3) | (r > 60) | (b < 40) | (b > 235)).astype(np.uint8)
    if grow:
        m = cv2.dilate(m, cv2.getStructuringElement(cv2.MORPH_ELLIPSE, (2 * grow + 1, 2 * grow + 1)))
    return m > 0


def fit(img, w, h):
    return cv2.resize(img, (int(w), int(h)), interpolation=cv2.INTER_AREA)


def gray3(g):
    g = np.clip(g, 0, 255).astype(np.uint8)
    return np.dstack([g, g, g])


def L_to_XL(p):
    return 1.5 * np.asarray(p, float) + 0.25


def apply(A, pts):
    A = np.asarray(A, float)
    pts = np.asarray(pts, float).reshape(-1, 2)
    return pts @ A[:, :2].T + A[:, 2]


def chars(width_px, font_px):
    return max(12, int(width_px / (0.56 * font_px)))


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
        self.ax.set_zorder(10)

    def image(self, bgr, x, y):
        rgb = np.ascontiguousarray(bgr[..., ::-1]) if bgr.ndim == 3 else gray3(bgr)
        self.fig.figimage(rgb, xo=int(round(x)), yo=int(round(self.h - y - rgb.shape[0])), origin='upper', zorder=1)

    def text(self, x, y, s, px=25, color=INK, weight='normal', ha='left', va='top', halo=None, **kw):
        t = self.ax.text(x, y, s, fontsize=px * 72.0 / self.dpi, color=color, weight=weight, ha=ha, va=va,
                         zorder=6, linespacing=1.3, **kw)
        if halo:
            t.set_path_effects([pe.withStroke(linewidth=4, foreground=halo)])
        return t

    def para(self, x, y, s, width, px=25, color=INK, weight='normal', gap=1.32):
        """Wrapped text; returns the y below it."""
        lines = []
        for part in s.split('\n'):
            lines += textwrap.wrap(part, chars(width, px)) or ['']
        for i, ln in enumerate(lines):
            self.text(x, y + i * px * gap, ln, px=px, color=color, weight=weight)
        return y + len(lines) * px * gap

    def line(self, xs, ys, color=INK, lw=2.0, ls='-', alpha=1.0, z=4):
        self.ax.plot(xs, ys, color=color, lw=lw, ls=ls, alpha=alpha, zorder=z, solid_capstyle='round')

    def poly(self, pts, color=INK, lw=2.0, ls='-', fill=None, alpha=1.0, z=4):
        self.ax.add_patch(Polygon(np.asarray(pts, float), closed=True, fill=fill is not None,
                                  facecolor=fill if fill else 'none', edgecolor=color, lw=lw, ls=ls, alpha=alpha,
                                  zorder=z))

    def rect(self, x, y, w, h, color=INK, lw=2.0, fill=None, z=4, ls='-'):
        self.ax.add_patch(Rectangle((x, y), w, h, fill=fill is not None, facecolor=fill if fill else 'none',
                                    edgecolor=color, lw=lw, zorder=z, ls=ls))

    def chip(self, x, y, s, color, px=19):
        """A small rounded label with white bold text; returns its width."""
        w = 0.71 * px * len(s) + 30
        self.ax.add_patch(FancyBboxPatch((x, y), w, px * 1.55, boxstyle='round,pad=0,rounding_size=8',
                                         facecolor=color, edgecolor='none', zorder=5))
        self.text(x + w / 2, y + px * 0.78, s, px=px, color='white', weight='bold', ha='center', va='center')
        return w

    def arrow(self, x0, y0, x1, y1, color=INK2, lw=3.0, head=22):
        self.ax.add_patch(FancyArrowPatch((x0, y0), (x1, y1), arrowstyle='-|>,head_length=%g,head_width=%g'
                                          % (head / 2.2, head / 3.6), mutation_scale=2.2, color=color, lw=lw,
                                          zorder=5, shrinkA=0, shrinkB=0))

    def badge(self, cx, cy, n, r=27, color=INK):
        self.ax.add_patch(Circle((cx, cy), r, facecolor=color, edgecolor='none', zorder=5))
        self.text(cx, cy + 1, str(n), px=30, color='white', weight='bold', ha='center', va='center')

    def axes(self, x, y, w, h):
        return self.fig.add_axes([x / self.w, 1 - (y + h) / self.h, w / self.w, h / self.h], zorder=11)

    def save(self, path):
        self.fig.savefig(path, dpi=self.dpi, facecolor='white')
        plt.close(self.fig)
        from PIL import Image
        im = Image.open(path).convert('RGB')
        im.save(path, optimize=True)
        if os.path.getsize(path) > MAX_BYTES:
            im.quantize(colors=256, method=Image.Quantize.MEDIANCUT, dither=Image.Dither.NONE).save(path,
                                                                                                    optimize=True)
        return os.path.getsize(path)


def load_photo(root):
    xl = cv2.imread(need(os.path.join(root, 'photo', 'TCom_Aerials0022_XL.jpg')))
    assert xl is not None and xl.shape[:2] == (2943, 4500), 'photo/TCom_Aerials0022_XL.jpg: expected 4500 x 2943'
    return xl


# ----------------------------------------------------------------------------------------------- diagram 1
def diagram1(root, out):
    D = json.load(open(need(os.path.join(root, 'data', 'diagram_inputs.json'))))
    N, top = D['numbers'], D['top_image']
    video = need(os.path.join(root, 'videos', 'stabilized_cleaned.mp4'))
    xl = load_photo(root)
    L = cv2.resize(xl, (3000, 1962), interpolation=cv2.INTER_AREA)          # the photo at the width of the L file
    mosaic = cv2.imread(need(os.path.join(root, 'data', 'diagram_mosaic_0227_0326_color.png')), cv2.IMREAD_UNCHANGED)
    win = cv2.imread(need(os.path.join(root, 'data', 'diagram_window_0227_0326.png')), cv2.IMREAD_UNCHANGED)
    win_g = win[..., 0].astype(np.float32)          # read as BGRA: gray in 0-2, coverage in 3
    win_a = win[..., 3] > 0
    frame = read_frames(video, [654])[654]

    H = 1990
    c = Canvas(W, H)
    c.text(40, 26, 'How the blind search works', px=44, weight='bold')
    c.para(40, 86, 'A similarity was noticed between the distant clouds of the video and the photo Aerials0022. The '
                   'search had no hint of where to look in either, and it searched %d control photos with the same '
                   'code and the same freedom. Step 5 compares their scores.' % N['controls'], W - 80, px=26, color=INK2)

    XT, TW = 112, 545          # text column of each step
    XR = 715                   # left edge of the pictures
    bands = [(196, 310), (536, 310), (876, 330), (1236, 300), (1566, 320)]

    def step(i, title, body):
        y = bands[i][0]
        c.badge(70, y + 22, i + 1)
        c.text(XT, y + 2, title, px=29, weight='bold')
        c.para(XT, y + 52, body, TW, px=24)
        if i < len(bands) - 1:
            c.arrow(70, y + 60, 70, bands[i + 1][0] - 12, color='#b5b5b5', lw=3.0)

    def label(x, y, s, px=23, color=INK2, weight='normal', ha='left'):
        c.text(x, y, s, px=px, color=color, weight=weight, ha=ha)

    # ---- 1. the drone images
    step(0, 'Background images of the video',
         '%d drone images: %d single frames, and %d frame-sized pieces of %d mosaics. A mosaic joins many frames '
         'into one big picture of the sky. Gray marks what the search leaves out: the airliner, the orbs, the '
         'aiming marks and the black edges. The search reads only the blue value of each pixel.'
         % (N['drone_images'], N['single_frames'], N['mosaic_windows'], N['mosaics']))
    y0 = bands[0][0] + 44
    pic = frame[:, 160:1120].copy()
    m = background_mask(pic)
    pic[m] = (150, 150, 150)
    fw, fh = 280, 210
    label(XR, y0 - 34, 'a single frame (654)')
    c.image(fit(pic, fw, fh), XR, y0)
    mx = XR + fw + 24
    mh = fh
    mw = int(round(mosaic.shape[1] * mh / mosaic.shape[0]))
    a = mosaic[..., 3:4].astype(np.float32) / 255
    mos = (mosaic[..., :3] * a + 255 * (1 - a)).astype(np.uint8)
    c.image(fit(mos, mw, mh), mx, y0)
    label(mx, y0 - 34, 'mosaic of frames 227-326')
    k = mh / mosaic.shape[0] / 4.0                          # mosaic px (full size) to display px
    wx, wy = mx + top['window_xy'][0] * k, y0 + top['window_xy'][1] * k
    c.rect(wx, wy, top['window_wh'][0] * k, top['window_wh'][1] * k, color=MAGENTA, lw=3.5)
    label(wx + 8, y0 + mh + 8, 'one piece', color=INK, weight='bold')
    px_ = mx + mw + 44
    wg = np.where(win_a, win_g, 255)
    c.image(fit(gray3(wg), fw, fh), px_, y0)
    c.rect(px_, y0, fw, fh, color=MAGENTA, lw=3.5)
    label(px_, y0 - 34, 'that piece, as searched')
    label(px_, y0 + fh + 8, 'blue value, contrast raised')

    # ---- 2. the photos and their forms
    step(1, '%d photos, each in %d forms' % (N['photos'], N['forms']),
         'Aerials0022, and %d control photos: aerial cloud photos taken on another flight (25 January 2012), so '
         'they should not show the video\'s clouds. Their scores show what chance gives. Each photo is tried as '
         'brightness or blue value, normal or inverted (dark and light swapped), as it is or mirrored.'
         % N['controls'])
    y0 = bands[1][0] + 44
    tw = 280
    th = int(round(xl.shape[0] * tw / xl.shape[1]))
    thumb = fit(xl, tw, th).astype(np.float32)
    band_px = int(round((N['band_rows_L'][1] + 1) * th / 1962.0))
    thumb[band_px:] = thumb[band_px:] * 0.35 + 255 * 0.65
    c.image(thumb.astype(np.uint8), XR, y0)
    c.rect(XR, y0, tw, band_px, color=BLUE, lw=3.5)
    label(XR, y0 - 34, 'Aerials0022', color=BLUE, weight='bold')
    label(XR, y0 + th + 8, 'box: the part searched')
    label(XR, y0 + th + 36, '(rows %d-%d)' % tuple(N['band_rows_L']))
    # the 8 forms of one part of the band
    crop = L[200:750, 1850:2950]                    # a part of the band with clouds on one side
    lum = cv2.cvtColor(crop, cv2.COLOR_BGR2GRAY)
    blu = crop[..., 0]

    def stretch(v):
        lo, hi = np.percentile(v, (1, 99))
        return np.clip((v.astype(np.float32) - lo) * 255.0 / max(hi - lo, 1), 0, 255)
    cw, ch, g1, g2 = 112, 56, 8, 22
    gx = XR + tw + 150
    hdr = y0 - 34
    cols = [(lum, False), (lum, True), (blu, False), (blu, True)]
    xs = [gx, gx + cw + g1, gx + 2 * cw + g1 + g2, gx + 3 * cw + 2 * g1 + g2]
    label((xs[0] + xs[1] + cw) / 2, hdr, 'brightness', color=INK, ha='center')
    label((xs[2] + xs[3] + cw) / 2, hdr, 'blue value', color=INK, ha='center')
    for j, (img, mir) in enumerate(cols):
        label(xs[j] + cw / 2, hdr + 30, 'mirrored' if mir else 'as it is', px=22, ha='center')
        for r, inv in enumerate((False, True)):
            v = stretch(img[:, ::-1] if mir else img)
            v = 255 - v if inv else v
            yy = hdr + 62 + r * (ch + g1)
            c.image(fit(gray3(v), cw, ch), xs[j], yy)
    label(gx - 14, hdr + 62 + ch / 2 - 12, 'normal', color=INK, ha='right')
    label(gx - 14, hdr + 62 + ch + g1 + ch / 2 - 12, 'inverted', color=INK, ha='right')
    # the 20 control photos (stand-ins: no pixels of the controls)
    cy = hdr + 62 + 2 * ch + g1 + 22
    label(gx - 140, cy, '+ %d control photos (gray boxes), in the same %d forms' % (N['controls'], N['forms']))
    for j in range(N['controls']):
        c.rect(gx - 140 + j * 31, cy + 34, 25, 18, color='none', lw=0, fill=GRAY)

    # ---- 3. point pairs and one placement
    step(2, 'Matching points, one placement',
         'A program (SuperPoint + LightGlue) finds small features that look alike in a drone image and a photo. '
         'Then it fits one placement: a shift, a size, a turn and a slant that lay the photo over the image. Only '
         'pairs that agree with it to within %d pixels count, and at least %d must. In the best image, %d pairs '
         'agree (lines).' % (N['inlier_px'], N['min_inliers'], top['n']))
    y0 = bands[2][0] + 44
    wx0, wy0, wx1, wy1 = 0, 225, 330, 355                                 # the lower part of the piece (half size)
    ww = 420
    k3 = ww / float(wx1 - wx0)
    wh = int(round((wy1 - wy0) * k3))
    wimg = np.where(win_a, win_g, 255)[wy0:wy1, wx0:wx1]
    c.image(fit(gray3(wimg), ww, wh), XR, y0 + 20)
    c.rect(XR, y0 + 20, ww, wh, color=MAGENTA, lw=3.5)
    label(XR, y0 - 14, 'drone image (lower part of the piece)')
    A3 = np.asarray(top['A_L_to_reduced_window'], float)
    s3 = k3 * top['d'] / 2.0 * np.sqrt(abs(np.linalg.det(A3[:, :2])))      # display px per photo L px
    bxL0, byL0 = 2030.0, 270.0                                            # photo L px of the crop corner
    pw = 420
    bxL1 = bxL0 + pw / s3
    byL1 = byL0 + wh / s3
    bx0, by0 = (int(round(v)) for v in L_to_XL([bxL0, byL0]))
    bx1, by1 = (int(round(v)) for v in L_to_XL([bxL1, byL1]))
    pcrop = xl[by0:by1, bx0:bx1]
    ph = int(round(pcrop.shape[0] * pw / pcrop.shape[1]))
    px0, py0 = XR + ww + 80, y0 + 20
    c.image(fit(pcrop, pw, ph), px0, py0)
    c.rect(px0, py0, pw, ph, color=BLUE, lw=3.5)
    label(px0, y0 - 14, 'Aerials0022 (a small part of it)', color=BLUE, weight='bold')
    dpt = (np.asarray(top['D_reduced_window'], float) * top['d'] / 2.0 - [wx0, wy0]) * k3 + [XR, y0 + 20]
    ppt = (L_to_XL(top['P_photo_L']) - [bx0, by0]) * (pw / pcrop.shape[1]) + [px0, py0]
    for (xa, ya), (xb, yb) in zip(dpt, ppt):
        c.line([xa, xb], [ya, yb], color=MAGENTA, lw=1.2, alpha=0.6, z=4)
    c.ax.scatter(np.r_[dpt[:, 0], ppt[:, 0]], np.r_[dpt[:, 1], ppt[:, 1]], s=24, color=MAGENTA, edgecolors=INK,
                 linewidths=0.8, zorder=5)
    c.text(XR, y0 + 20 + max(wh, ph) + 14, '%d point pairs agree with one placement' % top['n'], px=24, color=INK,
           weight='bold')

    # ---- 4. the fine-detail check
    step(3, 'Check the fine detail',
         'Lay the photo on the image at the placement, and compare only the fine detail. Then move the photo '
         'away by half the size of the compared area, in %d directions, and compare again. A match of 1 means the '
         'same detail; 0 means no likeness. A true match is high in place and falls when the photo is moved.' % 8)
    y0 = bands[3][0] + 44
    A = np.asarray(top['A_L_to_reduced_window'], float) * (top['d'] / 2.0)   # photo L px -> half-size window px
    lum_L = cv2.cvtColor(L, cv2.COLOR_BGR2GRAY).astype(np.float32)

    def bp(x):              # the band-pass of the dense check, 1.2 and 6 px at the search size, here at half size
        s = top['d'] / 2.0
        return cv2.GaussianBlur(x, (0, 0), 1.2 * s) - cv2.GaussianBlur(x, (0, 0), 6.0 * s)

    dh = np.asarray(top['D_reduced_window'], float) * top['d'] / 2.0
    seg = np.zeros(win_g.shape, np.uint8)
    cv2.fillConvexPoly(seg, cv2.convexHull(dh.astype(np.float32)).astype(np.int32), 1)
    r = int(round(10 * top['d'] / 2.0))
    seg = cv2.dilate(seg, cv2.getStructuringElement(cv2.MORPH_ELLIPSE, (2 * r + 1, 2 * r + 1))) > 0
    seg &= win_a
    sx, sy, sw, sh = cv2.boundingRect(seg.astype(np.uint8))
    vid = bp(win_g)
    placed = bp(cv2.warpAffine(lum_L, A, win_g.shape[::-1], flags=cv2.INTER_LINEAR))
    Am = A.copy()
    Am[0, 2] += sw / 2.0                                                     # moved by half the segment width
    moved = bp(cv2.warpAffine(lum_L, Am, win_g.shape[::-1], flags=cv2.INTER_LINEAR))

    def show(v):
        z = v[sy:sy + sh, sx:sx + sw]
        mm = seg[sy:sy + sh, sx:sx + sw]
        s = 2.5 * z[mm].std()
        g = 128 + 127 * np.clip(z / s, -1, 1)
        g = np.where(mm, g, 0.25 * g + 0.75 * 255)
        return gray3(g)

    pw4 = 290
    ph4 = int(round(sh * pw4 / sw))
    titles = ['the drone image', 'the photo, in place', 'the photo, moved right']
    for j, v in enumerate((vid, placed, moved)):
        x = XR + j * 320
        c.image(fit(show(v), pw4, ph4), x, y0 + 8)
        c.rect(x, y0 + 8, pw4, ph4, color=MAGENTA if j == 0 else BLUE, lw=3)
        label(x, y0 - 30, titles[j], color=INK)
    c.text(XR + 320 + pw4 / 2, y0 + ph4 + 30, 'match %.3f' % top['ncc'], px=30, weight='bold', color=BLUE,
           ha='center')
    c.text(XR + 320 + pw4 / 2, y0 + ph4 + 72, 'alike', px=23, color=INK2, ha='center')
    c.text(XR + 640 + pw4 / 2, y0 + ph4 + 30, 'match %.3f' % top['shift_max'], px=30, weight='bold', color=INK,
           ha='center')
    c.text(XR + 640 + pw4 / 2, y0 + ph4 + 72, 'the best of the %d moves' % 8, px=23, color=INK2, ha='center')
    c.text(XR + 640 + pw4 / 2, y0 + ph4 + 102, '(one move is shown)', px=23, color=INK2, ha='center')
    c.text(XR + pw4 / 2, y0 + ph4 + 30, 'fine detail only', px=23, color=INK2, ha='center')
    c.arrow(XR + 640 + pw4 / 2 - 50, y0 + ph4 / 2 + 8, XR + 640 + pw4 / 2 + 50, y0 + ph4 / 2 + 8, color=INK,
            lw=4, head=26)

    # ---- 5. score and rank
    step(4, 'Score, then rank all 21 photos',
         'Score = agreeing pairs \u00d7 (match in place' + NBSP + '\u2212' + NBSP + 'best match moved). Each '
         'photo keeps its best score. The controls show what chance gives: at most %.2f. Aerials0022 scores %.1f '
         'times that. And %d drone images agree on one place in Aerials0022 (within %d photo pixels); in each '
         'control photo, at most %d.'
         % (N['best_control'], N['ratio'], N['consensus_photo'], N['consensus_radius_px'],
            N['consensus_controls_max']))
    y0 = bands[4][0] + 6
    c.text(XR, y0, '%d \u00d7 (%.3f \u2212 %.3f) = %.1f' % (top['n'], top['ncc'], top['shift_max'], top['score']),
           px=30, weight='bold', color=BLUE)
    label(XR, y0 + 42, 'the best drone image, against Aerials0022')

    def style(ax, ymax, ticks):
        ax.set_ylim(0, ymax)
        ax.set_yticks(ticks)
        ax.tick_params(axis='y', labelsize=17, colors=INK2, length=0)
        ax.set_xticks([])
        for sp in ('top', 'right'):
            ax.spines[sp].set_visible(False)
        for sp in ('left', 'bottom'):
            ax.spines[sp].set_color('#bbbbbb')
        ax.grid(axis='y', color='#e7e7e7', lw=1)
        ax.set_axisbelow(True)

    sc = D['scores']
    vals = [sc['photo']['best_score']] + [k['best_score'] for k in sc['controls']]
    cx0, cy0, cw5, ch5 = XR + 60, y0 + 118, 520, 150
    ax = c.axes(cx0, cy0, cw5, ch5)
    ax.bar(np.arange(len(vals)), vals, width=0.72, color=[BLUE] + [GRAY] * (len(vals) - 1))
    ax.axhline(N['best_control'], color=INK, ls='--', lw=1.6)
    style(ax, 31, [0, 10, 20, 30])
    ax.set_xlim(-0.7, len(vals) - 0.3)
    ax.text(0.5, vals[0] - 1.0, '%.1f' % vals[0], fontsize=18, weight='bold', color=INK, va='top', ha='left')
    ax.text(len(vals) - 0.5, N['best_control'] + 1.2, 'chance: best control %.2f' % N['best_control'],
            fontsize=17, color=INK, ha='right', va='bottom')
    label(cx0 - 50, cy0 - 36, 'best score of each photo', px=23, color=INK)
    label(cx0 - 6, cy0 + ch5 + 14, 'Aerials0022', px=23, color=BLUE, weight='bold')
    label(cx0 + cw5 * 12.5 / 21.0, cy0 + ch5 + 14, 'the %d control photos' % N['controls'], px=23, ha='center')
    ax2x, aw2 = XR + 660, 300
    ax2 = c.axes(ax2x, cy0, aw2, ch5)
    ax2.bar([0, 1], [N['consensus_photo'], N['consensus_controls_max']], width=0.6, color=[BLUE, GRAY])
    style(ax2, 15, [0, 5, 10, 15])
    ax2.set_xlim(-0.6, 1.6)
    ax2.text(0, N['consensus_photo'] + 0.3, str(N['consensus_photo']), fontsize=18, weight='bold', ha='center',
             va='bottom', color=INK)
    ax2.text(1, N['consensus_controls_max'] + 0.3, 'at most %d' % N['consensus_controls_max'], fontsize=17,
             weight='bold', ha='center', va='bottom', color=INK)
    label(ax2x - 50, cy0 - 64, 'drone images that agree', px=23, color=INK)
    label(ax2x - 50, cy0 - 36, 'on one place', px=23, color=INK)
    label(ax2x + aw2 * 0.6 / 2.2, cy0 + ch5 + 14, 'Aerials0022', px=23, color=BLUE, weight='bold', ha='center')
    label(ax2x + aw2 * 1.6 / 2.2, cy0 + ch5 + 14, 'controls', px=23, ha='center')

    c.para(40, H - 92, 'Numbers: the first search, 2 December 2026 (docs/RESULTS.md, docs/METHOD.md). Pictures: '
                       'frame 654 of the included video, the mosaic of frames 227-326 of the grain-removed video, '
                       'and the photo.', W - 80, px=24, color=INK2)
    path = os.path.join(out, 'diagram1_blind_search.png')
    return path, c.save(path)


# ----------------------------------------------------------------------------------------------- diagram 2
def mark_segments(x0, y0, w=412, h=362, arm=45, cross=49):
    """The aiming marks of the drone video: four corner brackets and a cross at their middle, as line segments."""
    cx, cy = x0 + w / 2.0, y0 + h / 2.0
    segs = []
    for px_, py_, dx, dy in ((x0, y0, 1, 1), (x0 + w, y0, -1, 1), (x0, y0 + h, 1, -1), (x0 + w, y0 + h, -1, -1)):
        segs += [((px_, py_), (px_ + dx * arm, py_)), ((px_, py_), (px_, py_ + dy * arm))]
    return segs + [((cx - cross, cy), (cx + cross, cy)), ((cx, cy - cross), (cx, cy + cross))]


def draw_segments(shape, segs, thick):
    m = np.zeros(shape, np.uint8)
    for a, b in segs:
        cv2.line(m, tuple(int(round(v)) for v in a), tuple(int(round(v)) for v in b), 1, int(thick))
    return m > 0


def find_marks(pic, hint=(274, 181), search=40, w=412, h=362):
    """Find the faint aiming marks near the hint: the green value minus its local median, summed along the marks."""
    g = pic[..., 1]
    hp = g.astype(np.float32) - cv2.medianBlur(g, 9).astype(np.float32)
    pad = 2
    T = draw_segments((h + 2 * pad + 1, w + 2 * pad + 1), mark_segments(pad, pad, w, h), 1).astype(np.float32)
    x0, y0 = hint[0] - search - pad, hint[1] - search - pad
    region = hp[y0:y0 + h + 2 * (search + pad) + 1, x0:x0 + w + 2 * (search + pad) + 1]
    res = cv2.matchTemplate(region, T, cv2.TM_CCORR) / T.sum()
    _, best, _, (bx, by) = cv2.minMaxLoc(res)
    if best < np.median(res) + 6 * res.std():
        raise SystemExit('the aiming marks were not found in frame 288')
    return mark_segments(x0 + bx + pad, y0 + by + pad, w, h)


def diagram2(root, out):
    D = json.load(open(need(os.path.join(root, 'data', 'diagram_inputs.json'))))
    N, P = D['numbers'], D['frame288']
    video = need(os.path.join(root, 'videos', 'stabilized_cleaned.mp4'))
    xl = load_photo(root)
    frame = read_frames(video, [288])[288]
    grain = cv2.imread(need(os.path.join(root, 'data', 'diagram_grain_0288.png')), cv2.IMREAD_GRAYSCALE)
    rows = list(csv.DictReader(open(need(os.path.join(root, 'data', 'diagram_shake_offsets.csv')))))
    sx = np.array([float(r['offset_x_px']) for r in rows])
    sy = np.array([float(r['offset_y_px']) for r in rows])

    X0, X1 = 160, 1120                     # the picture area of the frame (960 x 720)
    pic = frame[:, X0:X1].copy()
    hgt, wid = pic.shape[:2]
    b, g, r = (pic[..., i].astype(int) for i in range(3))

    # The parts. Objects: the hot (green) pixels, which in this frame are the airliner, and the aiming marks.
    # Clouds: split by a line drawn by eye along the lower edge of the dark distant band. The airliner and the marks
    # are taken out of the clouds and filled in from the clouds around them.
    obj = (g > 20) & (g > 0.5 * b)
    obj_big = cv2.dilate(obj.astype(np.uint8), np.ones((9, 9), np.uint8)) > 0
    obj_out = cv2.dilate(obj.astype(np.uint8), cv2.getStructuringElement(cv2.MORPH_ELLIPSE, (31, 31))) > 0
    marks = find_marks(pic)
    marks_big = draw_segments((hgt, wid), marks, 9)
    removed = obj_out | marks_big
    split = np.interp(np.arange(wid), [0, 230, 480, 959], [315, 360, 385, 405])
    yy = np.arange(hgt)[:, None]
    far_a = np.clip((split[None, :] + 12 - yy) / 24.0, 0, 1)                 # soft edge, 24 px
    near_a = 1 - far_a
    clouds = cv2.inpaint(pic, removed.astype(np.uint8), 7, cv2.INPAINT_TELEA)

    PWD, PHT, SK = 660, 236, 120          # plane width, height (the 495 px picture squashed to about half), skew
    sc = PWD / float(wid)

    def plane(rgb, alpha):
        """Lay the picture flat: scale, squash, slant. Transparent parts show as a light sheet."""
        a = alpha.astype(np.float32)[..., None]
        sheet = np.full(rgb.shape, 244, np.float32)
        img = (rgb.astype(np.float32) * a + sheet * (1 - a)).astype(np.uint8)
        img = fit(img, PWD, int(round(hgt * sc)))
        M = np.float32([[1, -SK / float(img.shape[0]), SK], [0, PHT / float(img.shape[0]), 0]])
        outw = PWD + SK
        warped = cv2.warpAffine(img, M, (outw, PHT), flags=cv2.INTER_AREA, borderValue=(255, 255, 255))
        msk = cv2.warpAffine(np.full(img.shape[:2], 255, np.uint8), M, (outw, PHT), flags=cv2.INTER_LINEAR)
        return warped, msk, M

    def to_plane(M, pts):
        return apply(M, np.asarray(pts, float) * sc)

    H = 1990
    c = Canvas(W, H)
    c.text(40, 26, 'What the drone video is made of', px=44, weight='bold')
    c.para(40, 86, 'Frame 288 of the drone video, pulled apart into its parts. Each label says what is known about '
                   'the part, and where that is shown.', W - 80, px=26, color=INK2)
    lx = 40
    for s, col in (('this repository', S_BLUE), ('another public repository', S_AQUA),
                   ('open: source not known', S_ORANGE), ('not covered here', S_GRAY)):
        lx += c.chip(lx, 160, s, col, px=21) + 18

    PX = 50                                # left edge of the planes
    CX = PX + PWD + SK + 50                # left edge of the label cards
    CW = W - CX - 30
    tops = [236, 536, 806, 1076]       # grain, objects, near clouds, distant clouds (nearest the viewer first)
    quads = []                             # the outline of each plane on the canvas

    def place(img, msk, y):
        a = (msk.astype(np.float32) / 255.0)[..., None]
        c.image((img * a + 255 * (1 - a)).astype(np.uint8), PX, y)

    def outline(M, y):
        corners = to_plane(M, [[0, 0], [wid, 0], [wid, hgt], [0, hgt]]) + [PX, y]
        c.poly(corners, color='#9a9a9a', lw=1.8)
        quads.append(corners)
        return corners

    def card(y, chip_text, color, title, body, where='', width=None):
        c.chip(CX, y, chip_text, color, px=19)
        c.text(CX, y + 42, title, px=30, weight='bold')
        yb = c.para(CX, y + 88, body, width or CW, px=24)
        if where:
            c.text(CX, yb + 4, where, px=23, color=color, weight='bold')
            yb += 34
        return yb

    # plane 1: the grain
    gq = grain[:, X0 // 2:X1 // 2]
    gq = cv2.resize(gq, (wid, hgt), interpolation=cv2.INTER_CUBIC)
    img, msk, M = plane(gray3(gq), np.ones((hgt, wid)))
    place(img, msk, tops[0])
    outline(M, tops[0])
    card(tops[0] - 4, 'ANOTHER PUBLIC REPOSITORY', S_AQUA, 'Grain',
         'Fine speckle over the whole picture that changes from frame to frame and repeats every 32 frames. It '
         'matches the speckle that '
         'the Add Grain effect of After Effects (Adobe\'s program for video effects) makes. Drawn here %d times '
         'stronger.' % N['grain_gray_per_cb_level'],
         'github.com/MickWest/MH370-Noise-Generator')

    # plane 2: the objects. The airliner as its pixels; the aiming marks (very faint in the video) as lines.
    img, msk, M = plane(pic, obj_big.astype(np.float32))
    place(img, msk, tops[1])
    outline(M, tops[1])
    for a_, b_ in marks:
        q = to_plane(M, [a_, b_]) + [PX, tops[1]]
        c.line(q[:, 0], q[:, 1], color='#4a4a4a', lw=2.4, z=5)
    bl = to_plane(M, [marks[4][0]])[0] + [PX, tops[1]]                    # the lower left bracket
    c.text(bl[0] + 4, bl[1] + 10, 'aiming marks', px=22, color=INK, weight='bold', va='top')
    ys, xs = np.nonzero(obj)
    ax_, ay = xs.mean(), ys.mean()
    tip = to_plane(M, [[ax_, ay]])[0] + [PX, tops[1]]
    c.ax.add_patch(Circle(tip, 17, fill=False, edgecolor=INK, lw=2.4, zorder=6))
    c.text(tip[0] - 6, tip[1] - 22, 'airliner', px=22, color=INK, weight='bold', halo='white', ha='right',
           va='bottom')
    card(tops[1] - 4, 'NOT COVERED HERE', S_GRAY, 'The airliner and other objects',
         'The airliner (only a few pixels across in this frame), the aiming marks, and everything else, such as '
         'the orbs later in the video. This repository makes no claim about them.')

    # plane 3: the near clouds
    img, msk, M = plane(clouds, near_a)
    place(img, msk, tops[2])
    outline(M, tops[2])
    card(tops[2] - 4, 'OPEN', S_ORANGE, 'Large near clouds',
         'Where these came from is not known. (The line between the near and the distant clouds is drawn by eye.)')

    # plane 4: the distant cloud layer, with the matched area
    img, msk, M = plane(clouds, far_a)
    place(img, msk, tops[3])
    outline(M, tops[3])
    ip = np.asarray(P['inliers_frame'], float) - [X0, 0]
    seg = np.zeros((hgt, wid), np.uint8)
    cv2.fillConvexPoly(seg, cv2.convexHull(ip.astype(np.float32)).astype(np.int32), 1)
    seg = cv2.dilate(seg, cv2.getStructuringElement(cv2.MORPH_ELLIPSE, (45, 45)))
    cnt = max(cv2.findContours(seg, cv2.RETR_EXTERNAL, cv2.CHAIN_APPROX_SIMPLE)[0], key=cv2.contourArea)
    c.poly(to_plane(M, cnt.reshape(-1, 2).astype(float)) + [PX, tops[3]], color=BLUE, lw=3.5, z=5)
    yb = card(tops[3] - 4, 'THIS REPOSITORY', S_BLUE, 'Distant cloud layer',
              'Part of it is the stock photo Textures.com Aerials0022 (a photo offered for use in other people\'s '
              'work). The blue outline marks the part that the search matched.')
    bx, by, bw, bh = cv2.boundingRect(seg)
    Af = np.asarray(P['model_L_to_frame'], float)                 # photo L px -> frame px
    Mxl = np.hstack([Af[:, :2] / 1.5, (Af[:, 2] - Af[:, :2] @ np.array([0.25, 0.25]) / 1.5 - [X0, 0])[:, None]])
    placed = cv2.warpAffine(xl, Mxl, (wid, hgt), flags=cv2.INTER_AREA)
    cut = removed[by:by + bh, bx:bx + bw]
    vid = pic[by:by + bh, bx:bx + bw].copy()
    vid[cut] = (150, 150, 150)
    blue = pic[..., 0].astype(np.float32)[by:by + bh, bx:bx + bw]
    lo, hi = np.percentile(blue[~cut], (1, 99))
    raised = gray3((blue - lo) * 255.0 / max(hi - lo, 1))
    raised[cut] = (150, 150, 150)
    iw = (CW - 2 * 18) // 3
    ih = int(round(bh * iw / bw))
    yi = yb + 6
    for j, (src, lab) in enumerate(((vid, 'the video'), (raised, 'blue value, stretched'),
                                    (placed[by:by + bh, bx:bx + bw], 'the photo, placed'))):
        x = CX + j * (iw + 18)
        c.text(x, yi, lab, px=22, color=INK2)
        c.image(fit(src, iw, ih), x, yi + 32)
        c.rect(x, yi + 32, iw, ih, color=BLUE, lw=3)
    ye = c.para(CX, yi + 42 + ih, 'Gray: the airliner and the aiming marks, left out by the search.', CW, px=22,
                color=INK2)

    # dashed lines that join the corners of the planes into one stack; a part behind a plane is not drawn
    def inside(x, y, qd):
        (x0, y0), (x1, _), (x2, y2), (x3, _) = qd                           # TL, TR, BR, BL
        t = (y - y0) / (y2 - y0)
        return (y > y0 + 1) & (y < y2 - 1) & (x > x0 + (x3 - x0) * t + 1) & (x < x1 + (x2 - x1) * t - 1)

    for qa, qb in zip(quads[:-1], quads[1:]):
        for k in range(4):
            ys_ = np.linspace(qa[k][1], qb[k][1], 400)
            xs_ = np.linspace(qa[k][0], qb[k][0], 400)
            vis = np.ones(len(ys_), bool)
            for qd in quads:
                vis &= ~inside(xs_, ys_, qd)
            edges = np.flatnonzero(np.diff(np.r_[0, vis.astype(int), 0]))
            for s0, s1 in zip(edges[::2], edges[1::2]):
                if s1 - s0 > 2:
                    c.line(xs_[s0:s1], ys_[s0:s1], color='#bdbdbd', lw=1.5, ls=(0, (4, 4)), z=3)

    # the shake: it moves the scene, not the overlay or the grain
    ys0 = max(tops[3] + PHT + 36, ye + 40)
    c.text(PX, ys0, 'Camera shake in pixels (dotted line: frame 288)', px=23, color=INK2)
    pw_, ph_ = PWD + SK - 70, 96
    f = np.arange(len(sx))
    for j, (v, col, name) in enumerate(((sx, PURPLE, 'sideways'), (sy, RED, 'up and down'))):
        ay0 = ys0 + 44 + j * (ph_ + 30)
        ax = c.axes(PX + 62, ay0, pw_, ph_)
        ax.plot(f, v, color=col, lw=1.0)
        ax.axvline(288, color=INK, lw=1.2, ls=':')
        ax.set_xlim(0, len(sx) - 1)
        ax.set_ylim(-100, 100)
        ax.set_yticks([-100, 0, 100])
        ax.set_xticks([250, 500, 750, 1000, 1250])
        ax.tick_params(labelsize=16, colors=INK2, length=0)
        if j == 0:
            ax.set_xticklabels([])
        for sp in ('top', 'right'):
            ax.spines[sp].set_visible(False)
        for sp in ('left', 'bottom'):
            ax.spines[sp].set_color('#bbbbbb')
        ax.grid(axis='y', color='#e7e7e7', lw=1)
        ax.text(0.02, 0.97, name, transform=ax.transAxes, fontsize=16, color=col, weight='bold', va='top')
    c.text(PX + 62 + pw_ / 2, ys0 + 44 + 2 * ph_ + 30 + 30, 'frame of the video', px=22, color=INK2, ha='center')
    yc = card(ys0 - 6, 'ANOTHER PUBLIC REPOSITORY', S_AQUA, 'Camera shake',
              'Two wiggle() commands make the shake: wiggle() is a built-in command of After Effects that makes a '
              'random wobble. The shake moves the scene (the clouds and the airliner), not the aiming marks or the '
              'grain. It is largest in the zoomed-in frames: up to about %d pixels sideways and %d up and down.' % (round(N['shake_max_x_px'], -1), round(N['shake_max_y_px'] / 5) * 5),
              'github.com/MickWest/MH370x-Camera-Shake')

    yf = max(yc, ys0 + 44 + 2 * ph_ + 30 + 60) + 30
    assert yf + 4 * 24 * 1.32 < H - 10, 'diagram 2: the footer does not fit (%d)' % yf
    c.para(40, yf, 'The parts are drawn apart so that each can be seen, the nearest at the top; the order in which '
                   'the maker stacked them is not known. The airliner and the aiming marks are taken out of the two '
                   'cloud parts and filled in from the clouds around them. Pictures: frame 288 of '
                   'videos/stabilized_cleaned.mp4 (the grain and the shake already taken out) and the computed grain '
                   'of the same frame.', W - 80, px=24, color=INK2)
    path = os.path.join(out, 'diagram2_layers.png')
    return path, c.save(path)


def main():
    ap = argparse.ArgumentParser(description=__doc__.split('\n\n')[0])
    ap.add_argument('--root', default=ROOT, help='the repository root (default: the folder above tools/)')
    ap.add_argument('--out', default=None, help='output folder (default: <root>/figures)')
    ap.add_argument('--only', default='1,2', help='which diagrams: 1, 2 or 1,2')
    a = ap.parse_args()
    out = a.out or os.path.join(a.root, 'figures')
    os.makedirs(out, exist_ok=True)
    for k in a.only.split(','):
        path, n = {'1': diagram1, '2': diagram2}[k.strip()](a.root, out)
        print('%s  %d bytes  sha256 %s' % (path, n, sha256(path)[:16]), flush=True)


if __name__ == '__main__':
    main()
