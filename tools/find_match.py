#!/usr/bin/env python3
"""Search the drone video for a photo, one frame at a time. The search gets no hint of the place in the photo.

This is the search of the first run, ported with no change of method (tools/common.py, section "The search"):
  - the photo: the band of rows 0-759 at width 3000 (the sky, the clouds and the horizon of Aerials0022), in 8
    forms (luminance or blue; normal or inverted; as it is or mirrored), each cut into 5 tiles of 1000 x 760;
  - each frame: the blue value of the picture, with a mask of the overlays, reduced by d = 1.5, 2.25 and 3.4;
  - SuperPoint keypoints on both; a screen of all (reduction, tile form) pairs; LightGlue on the best 6 pairs;
    up to 3 local affine models per pair, within limits; the dense check;
  - score = inliers x max(0, NCC at the model - the largest NCC with the model moved by half the segment).
It reports, for each frame, the best model and its place in the photo (pixels of the L size, 3000 x 1962), and
the consensus: how many frames (score 2 or more) land within 150 photo pixels of one place.

Examples (from the repository folder):
  python3 tools/find_match.py                                   # the included photo, photo/TCom_Aerials0022_XL.jpg;
                                                                # frames 280-416, every 8th frame
  python3 tools/find_match.py --all-frames                      # all 1,489 frames, every 8th
  python3 tools/find_match.py --photo TCom_Aerials0022_L.jpg    # a copy of the L size (3000 x 1962) instead
  python3 tools/find_match.py --photo controls/IMG_1827.jpg --band textured --all-frames   # a control photo of yours

Outputs, in out/find_match/<tag>/: result.json (every number, the settings and the versions), frames.csv (one
line per frame) and figure.png (the best frame beside the matched part of the photo, shown in the drone video's
colors). Working files made from the photo (its keypoints) go to out/scratch/. out/ is not committed.

The first run of a photo needs about 10 GB of free memory (the SuperPoint pass on the photo band; 9.0 GB at the
peak on our computer). Later runs read the keypoints from out/scratch/ and need about 2.3 GB.

The last line is PASS or FAIL when tools/expected_find.json has values for this video, these frames and this
photo; otherwise it is NOT COMPARED.
"""
import argparse
import csv
import os
import sys
import time
from pathlib import Path

HERE = Path(__file__).resolve().parent
EXPECTED = HERE / 'expected_find.json'


def parse_args():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument('--photo', default=None,
                    help='the photo (default: the included photo, photo/TCom_Aerials0022_XL.jpg)')
    ap.add_argument('--video', default=None, help='the video (default: videos/stabilized_cleaned.mp4)')
    ap.add_argument('--frames', default='280-416', help='first-last frame, 0-based decode order (default: 280-416)')
    ap.add_argument('--step', type=int, default=8, help='search every n-th frame, from the first frame (default: 8)')
    ap.add_argument('--all-frames', action='store_true', help='search the whole video (frames 0 to the last)')
    ap.add_argument('--band', choices=('top', 'textured'), default='top',
                    help='band of the photo: top = rows 0-759 at width 3000 (the band of the first run for '
                         'Aerials0022); textured = the 760 rows with the most texture (the first run\'s rule for '
                         'the control photos). Default: top')
    ap.add_argument('--threads', type=int, default=4, help='CPU threads of torch and OpenCV (default: 4)')
    ap.add_argument('--model-dir', default=None, help='folder of the weights (default: models/lightglue_superpoint)')
    ap.add_argument('--out', default=None, help='output folder (default: out/find_match/<tag>)')
    ap.add_argument('--tag', default=None, help='name of the run (default: from the photo, video and frames)')
    ap.add_argument('--no-figure', action='store_true', help='do not draw figure.png')
    ap.add_argument('--no-compare', action='store_true', help='do not compare with tools/expected_find.json')
    ap.add_argument('--no-cache', action='store_true', help='do not use or write the keypoint cache in out/scratch')
    ap.add_argument('--compare-only', default=None, metavar='RESULT_JSON',
                    help='no search: compare a result.json of an earlier run with tools/expected_find.json')
    return ap.parse_args()


ARGS = parse_args()
for _k, _v in {k: str(ARGS.threads) for k in ('OMP_NUM_THREADS', 'VECLIB_MAXIMUM_THREADS', 'OPENBLAS_NUM_THREADS',
                                               'MKL_NUM_THREADS')}.items():
    os.environ[_k] = _v           # before numpy and torch load

sys.path.insert(0, str(HERE))     # so that "python3 -I tools/find_match.py" also finds common.py
import json                       # noqa: E402
import numpy as np                # noqa: E402
import cv2                        # noqa: E402
import common as C                # noqa: E402


# ----------------------------------------------------------------------------------------------------

def find_default_photo():
    """The included photo, photo/TCom_Aerials0022_XL.jpg."""
    return C.PHOTO


def identify_photo(path, im3000):
    """Which photo this is: a known copy of Aerials0022 (by SHA-256), the same picture with other bytes (by its
    fingerprint), or another photo."""
    ident = C.photo_identity(path)
    ident['is_aerials0022'] = ident['known']
    ident['fingerprint_r'] = None
    fp_file = C.DATA / 'aerials0022_fingerprint.json'
    if not ident['known'] and fp_file.exists():
        ref = np.array(json.load(open(fp_file))['L_tenths'], np.float64) / 10.0
        fp = C.fingerprint(im3000).astype(np.float64)
        if fp.shape == ref.shape:
            r = float(np.corrcoef(fp.ravel(), ref.ravel())[0, 1])
            ident['fingerprint_r'] = round(r, 5)
            ident['fingerprint_mean_abs'] = round(float(np.abs(fp - ref).mean()), 3)
            ident['is_aerials0022'] = r > 0.995 and ident['fingerprint_mean_abs'] < 3.0
    return ident


def photo_tiles_cached(matcher, band, key, use_cache):
    f = C.SCRATCH / ('photo_tiles_%s.npz' % key)
    if use_cache and f.exists():
        z = np.load(f, allow_pickle=True)
        return list(z['tiles']), True
    tiles = C.photo_tiles(matcher, band)
    if use_cache:
        C.SCRATCH.mkdir(parents=True, exist_ok=True)
        np.savez_compressed(f, tiles=np.array(tiles, dtype=object))
    return tiles, False


def row_of(frame, c, row0=0):
    """One line of the per-frame table from the best candidate of a frame (None: no model).

    The search works in band coordinates (as the first run did). The table gives places in the photo: x as it is,
    y plus the first row of the band (row0; 0 for the top band). The model A maps band coordinates to the frame
    reduced by d."""
    if c is None:
        return dict(frame=frame, score=0.0, n=0)
    P = np.array(c['P'], np.float64)
    s = float(np.sqrt(c['s1'] * c['s2']))
    return dict(frame=frame, score=c['score'], n=c['n'], ncc=c['ncc'], shift_max=c['shift_max'], d=c['d'],
                variant=c['variant'], photo_x=round(float(P[:, 0].mean()), 1),
                photo_y=round(float(P[:, 1].mean()) + row0, 1),
                box=[int(np.floor(P[:, 0].min())), int(np.floor(P[:, 1].min())) + row0, int(np.ceil(P[:, 0].max())),
                     int(np.ceil(P[:, 1].max())) + row0],
                video_px_per_photo_px=round(c['d'] * s, 3), rot=c['rot'], tile_x0=c['x0'], lg_matches=c['lg_matches'],
                seg_px=c['seg_px'], A_band_to_reduced_frame=c['A'], reduced_frame_size=c['size'])


def fmt_row(r):
    if r.get('n', 0) == 0 and 'variant' not in r:
        return '%5d  %6.2f  %s' % (r['frame'], 0.0, 'no model')
    return ('%5d  %6.2f  %4d  %6.3f  %6.3f  %4.2f  %s  %6.0f %5.0f  %4d-%-4d %3d-%-3d  %5.2f  %6.1f'
            % (r['frame'], r['score'], r['n'], r['ncc'], r['shift_max'], r['d'], r['variant'], r['photo_x'],
               r['photo_y'], r['box'][0], r['box'][2], r['box'][1], r['box'][3], r['video_px_per_photo_px'], r['rot']))


TABLE_HEAD = (' frame   score  inl.    NCC   moved     d  form  photo x     y  box x      box y    video px  turn\n'
              '                               NCC max                                              /photo px  deg')


# ----------------------------------------------------------------------------------------------------
# Figure
# ----------------------------------------------------------------------------------------------------

def make_figure(path, frame_bgr, c, band, band_row0, title):
    """Top: the matched part of the best frame beside the photo, warped into the frame by the fitted model and
    drawn in the drone video's colors (both enlarged, same pixels). Bottom: the whole frame with that part
    marked, and a small thumbnail of the photo band in the video's colors with the box of the inliers.
    The photo appears only as recolored pixels: near the matched segment, and in the small thumbnail."""
    os.environ.setdefault('MPLCONFIGDIR', str(C.SCRATCH / 'mpl'))
    import matplotlib
    matplotlib.use('Agg')
    import matplotlib.pyplot as plt

    act = frame_bgr[:, C.X0:C.X1]
    h, w = act.shape[:2]
    rgb = cv2.cvtColor(act.copy(), cv2.COLOR_BGR2RGB)
    sw, sh = c['size']
    S = np.array([[w / sw, 0, 0.5 * w / sw - 0.5], [0, h / sh, 0.5 * h / sh - 0.5], [0, 0, 1]])   # reduced -> native
    A = (S @ np.vstack([np.array(c['A'], np.float64), [0, 0, 1]]))[:2]
    Dn = (S @ np.hstack([np.array(c['D'], np.float64), np.ones((len(c['D']), 1))]).T).T[:, :2]
    hull = cv2.convexHull(Dn.astype(np.float32)).astype(np.int32)
    seg = np.zeros((h, w), np.uint8)
    cv2.fillConvexPoly(seg, hull, 1)
    near = cv2.dilate(seg.copy(), np.ones((61, 61), np.uint8)) > 0   # the segment + 30 px: the only place shown
    valid = C.drone_valid_from_bgr(act)
    pv = C.photo_value(band, c['variant'][0])
    if c['variant'][1] == 'i':
        pv = 255 - pv
    warped = cv2.warpAffine(pv.copy(), A, (w, h), flags=cv2.INTER_LINEAR, borderMode=cv2.BORDER_CONSTANT,
                            borderValue=-1)
    inside = cv2.warpAffine(np.ones_like(pv), A, (w, h), flags=cv2.INTER_NEAREST, borderValue=0) > 0
    fit = (seg > 0) & inside & (valid > 0)
    blue = act[..., 0].astype(np.float64)
    if fit.sum() > 50 and warped[fit].std() > 0:
        # display only: the photo value takes the mean and the spread of the video's blue level over the segment
        gain = blue[fit].std() / warped[fit].std()
        offs = blue[fit].mean() - gain * warped[fit].mean()
    else:
        gain, offs = 1.0, 0.0
    pred = C.palette_rgb_from_blue(gain * warped + offs)
    show = near & inside
    panel = np.full_like(rgb, 40)
    panel[show] = pred[show]

    ys, xs = np.nonzero(near)                                   # the part of the frame that the top row shows
    cx0, cx1 = max(0, xs.min() - 10), min(w, xs.max() + 11)
    cy0, cy1 = max(0, ys.min() - 10), min(h, ys.max() + 11)
    if cx1 - cx0 < 240:
        m = (240 - (cx1 - cx0)) // 2
        cx0, cx1 = max(0, cx0 - m), min(w, cx1 + m)
    if cy1 - cy0 < 160:
        m = (160 - (cy1 - cy0)) // 2
        cy0, cy1 = max(0, cy0 - m), min(h, cy1 + m)

    tv = pv.astype(np.float64)                                  # thumbnail of the band, recolored, 600 px wide
    lo, hi = np.percentile(tv, [1, 99])
    thumb_w = 600
    thumb_h = round(band.shape[0] * thumb_w / band.shape[1])
    thumb = C.palette_rgb_from_unit(cv2.resize(((tv - lo) / max(hi - lo, 1e-3)).astype(np.float32), (thumb_w, thumb_h),
                                               interpolation=cv2.INTER_AREA))
    P = np.array(c['P'], np.float64)
    k = thumb_w / band.shape[1]

    top_h = float(np.clip(6.25 * (cy1 - cy0) / (cx1 - cx0), 2.2, 5.5))      # inches: the crop's own shape
    bot_h = 2.45
    fig_h = top_h + bot_h + 1.5
    fig = plt.figure(figsize=(13.0, fig_h), dpi=100)
    gs = fig.add_gridspec(2, 1, height_ratios=[top_h, bot_h], hspace=0.55 / ((top_h + bot_h) / 2), left=0.02,
                          right=0.98, top=1 - 0.75 / fig_h, bottom=0.35 / fig_h)
    top = gs[0].subgridspec(1, 2, wspace=0.04)
    bot = gs[1].subgridspec(1, 2, wspace=0.06, width_ratios=[960 / 720, 3000 / 760])
    ax1 = fig.add_subplot(top[0])
    ax2 = fig.add_subplot(top[1])
    ax3 = fig.add_subplot(bot[0])
    ax4 = fig.add_subplot(bot[1])
    hp = np.vstack([hull[:, 0, :], hull[:1, 0, :]]).astype(np.float64)
    for ax, img in ((ax1, rgb), (ax2, panel)):
        ax.imshow(img[cy0:cy1, cx0:cx1], extent=(cx0 - 0.5, cx1 - 0.5, cy1 - 0.5, cy0 - 0.5), interpolation='nearest')
        ax.plot(hp[:, 0], hp[:, 1], color='#ffd84d', lw=1.0)
        ax.set_xlim(cx0 - 0.5, cx1 - 0.5)
        ax.set_ylim(cy1 - 0.5, cy0 - 0.5)
        ax.set_xticks([])
        ax.set_yticks([])
    ax1.plot(Dn[:, 0], Dn[:, 1], 'o', ms=3.5, mfc='none', mec='#7dffb0', mew=0.8)
    ax1.set_title('Frame %d: the matched segment (yellow) and its %d inliers (green)' % (c['frame'], c['n']),
                  fontsize=9.5)
    ax2.set_title('The photo, warped by the model, in the video\'s colors\n(only near the segment; display: mean and '
                  'spread matched to the video)', fontsize=9.5)
    ax3.imshow(rgb)
    ax3.add_patch(plt.Rectangle((cx0, cy0), cx1 - cx0, cy1 - cy0, fill=False, ec='#ffd84d', lw=1.2))
    ax3.set_xticks([])
    ax3.set_yticks([])
    ax3.set_title('The whole frame (picture columns %d-%d)' % (C.X0, C.X1 - 1), fontsize=9)
    ax4.imshow(thumb)
    bx0, by0, bx1, by1 = P[:, 0].min(), P[:, 1].min(), P[:, 0].max(), P[:, 1].max()     # band coordinates
    ax4.add_patch(plt.Rectangle((bx0 * k, by0 * k), (bx1 - bx0) * k, (by1 - by0) * k, fill=False,
                                ec='#ffd84d', lw=1.5))
    ax4.set_xticks([0, 150, 300, 450, 600])
    ax4.set_xticklabels(['0', '750', '1500', '2250', '3000'], fontsize=8)
    ax4.set_yticks([0, thumb_h])
    ax4.set_yticklabels([str(band_row0), str(band_row0 + band.shape[0])], fontsize=8)
    ax4.set_title('The photo band of the search (thumbnail, video colors; photo pixels at width 3000); inliers: '
                  'x %d-%d, y %d-%d' % (bx0, bx1, by0 + band_row0, by1 + band_row0), fontsize=9)
    fig.suptitle(title, fontsize=10.5)
    path.parent.mkdir(parents=True, exist_ok=True)
    fig.savefig(path)
    plt.close(fig)


# ----------------------------------------------------------------------------------------------------
# Comparison with tools/expected_find.json
# ----------------------------------------------------------------------------------------------------

def on_group(x, y, g):
    return g['x'][0] <= x <= g['x'][1] and g['y'][0] <= y <= g['y'][1]


def compare(result, expected):
    """Checks of one run against the expected values. Returns (status, lines)."""
    vid = result['video']
    ph = result['photo']
    frames = result['frames']
    entry = None
    note = None
    for e in expected['runs']:
        if (e['frames'] == [frames['first'], frames['last']] and e['step'] == frames['step']
                and e['band'] == result['settings']['band']):
            if e['video_sha256'] == vid['sha256']:
                entry, note = e, None
                break
            if entry is None and e.get('applies_to_rebuilt_video') \
                    and vid['props'].get('frames_header') == C.VIDEO_PROPS['frames'] \
                    and vid['props'].get('width') == C.VIDEO_PROPS['width'] \
                    and vid['props'].get('height') == C.VIDEO_PROPS['height']:
                entry = e
                note = ('the video has other bytes than the video of these values (for example a rebuild on another '
                        'computer); the values are compared with their tolerances')
    if not ph.get('is_aerials0022'):
        return 'NOT COMPARED', ['the photo is not a known copy of %s, so tools/expected_find.json does not apply'
                                % C.PHOTO_NAME]
    if entry is None:
        return 'NOT COMPARED', ['tools/expected_find.json has no values for this video, these frames (%d-%d, step %d) '
                                'and this band' % (frames['first'], frames['last'], frames['step'])]
    g = expected['group']
    chk = entry['checks']
    s = result['summary']
    rows = [r for r in result['frames_table'] if 'variant' in r]
    lines = ['values: %s (%s, frames %d-%d every %d)' % (entry['id'], entry['video'], entry['frames'][0],
                                                          entry['frames'][1], entry['step'])]
    if note:
        lines.append('NOTE: ' + note)
    ok_all = True

    def check(name, ok, got, want):
        nonlocal ok_all
        ok_all &= bool(ok)
        lines.append('%-4s  %-58s got %-22s expected %s' % ('PASS' if ok else 'FAIL', name, got, want))

    b = s['best']
    check('best score', chk['best_score_min'] <= b['score'] <= chk['best_score_max'], '%.2f' % b['score'],
          '%.1f to %.1f' % (chk['best_score_min'], chk['best_score_max']))
    check('best place on the cumulus group', on_group(b['photo_x'], b['photo_y'], g),
          'x %.0f, y %.0f' % (b['photo_x'], b['photo_y']), 'x %d-%d, y %d-%d' % (g['x'][0], g['x'][1], g['y'][0], g['y'][1]))
    check('form of the best model', b['variant'] in chk['best_forms'], b['variant'], ' or '.join(chk['best_forms']))
    n_scored = sum(1 for r in rows if r['score'] >= C.CONSENSUS_MIN_SCORE)
    n_group = sum(1 for r in rows if r['score'] >= C.CONSENSUS_MIN_SCORE and on_group(r['photo_x'], r['photo_y'], g))
    check('frames with a score of 2 or more, on the group', n_group >= chk['frames_on_group_min'],
          '%d of %d' % (n_group, result['frames']['searched']), 'at least %d' % chk['frames_on_group_min'])
    cn = s['consensus']
    check('consensus (frames within 150 px of one place)', cn['count'] >= chk['consensus_min'], str(cn['count']),
          'at least %d' % chk['consensus_min'])
    check('consensus place on the cumulus group', cn['place'] is not None and on_group(cn['place'][0], cn['place'][1], g),
          'x %s, y %s' % tuple(cn['place'] or ('-', '-')), 'on the group')
    off = [r['score'] for r in rows if not on_group(r['photo_x'], r['photo_y'], g)]
    off_max = max(off) if off else 0.0
    check('largest score of a frame whose best place is off the group', off_max <= chk['off_group_score_max'],
          '%.2f' % off_max, 'at most %.1f' % chk['off_group_score_max'])
    smin = chk['group_forms_min_score']
    forms = [r['variant'] for r in rows if r['score'] >= smin and on_group(r['photo_x'], r['photo_y'], g)]
    bad = sorted(set(f for f in forms if f not in chk['group_forms']))
    check('forms of the frames on the group with a score of %.0f or more' % smin, not bad,
          ','.join(sorted(set(forms))) or '-', 'only ' + ' or '.join(chk['group_forms']))
    lines.append('(%d of %d frames had a score of 2 or more)' % (n_scored, result['frames']['searched']))
    return ('PASS' if ok_all else 'FAIL'), lines


# ----------------------------------------------------------------------------------------------------

def compare_only(path):
    """Compare a saved result.json with tools/expected_find.json (no search)."""
    result = json.load(open(path))
    C.say('find_match --compare-only %s (photo %s, video %s, frames %d-%d every %d)' % (
        C.rel(path), result['photo']['file'], result['video']['file'], result['frames']['first'],
        result['frames']['last'], result['frames']['step']))
    if not EXPECTED.exists():
        C.say('tools/expected_find.json is missing')
        C.say('NOT COMPARED')
        return 0
    status, lines = compare(result, json.load(open(EXPECTED)))
    for ln in lines:
        C.say('  ' + ln)
    C.say(status)
    return 1 if status == 'FAIL' else 0


def main():
    t_start = time.time()
    a = ARGS
    if a.compare_only:
        return compare_only(Path(a.compare_only))
    C.set_threads(a.threads)
    photo = Path(a.photo) if a.photo else find_default_photo()
    if photo is None or not photo.exists():
        if a.photo:
            C.say('No file at %s. Give the path of a photo with --photo.' % a.photo)
        else:
            C.say('The included photo %s is missing. Get the repository again (photo/README.md), or give the path '
                  'of a copy of %s (size L or XL) with --photo.' % (C.rel(photo), C.PHOTO_NAME))
        C.say('FAIL: no photo')
        return 1
    video = Path(a.video) if a.video else C.VIDEO
    if not video.exists():
        C.say('No video at %s.' % C.rel(video))
        C.say('FAIL: no video')
        return 1
    model_dir = Path(a.model_dir) if a.model_dir else C.MODEL_DIR
    mf = C.check_model_files(model_dir)
    if not all(ok for *_, ok in mf):
        for name, nb, sha, ok in mf:
            C.say('  weights %-26s %s' % (name, 'OK' if ok else ('missing' if sha is None else 'SHA-256 differs')))
        C.say('The weights are missing or differ from the pinned revision. Run: python3 tools/fetch_model.py')
        C.say('FAIL: weights')
        return 1

    C.say('find_match: photo %s, video %s, %d threads' % (C.rel(photo), C.rel(video), a.threads))
    im = C.load_photo(photo)
    ident = identify_photo(photo, im)
    C.say('photo: %s, %d x %d, SHA-256 %s... (%s)' % (
        photo.name, ident['width'], ident['height'], ident['sha256'][:16],
        ('known copy of %s, size %s' % (C.PHOTO_NAME, ident['size'])) if ident['known'] else
        ('the same picture as %s by its fingerprint (r %.4f), other bytes' % (C.PHOTO_NAME, ident['fingerprint_r']))
        if ident['is_aerials0022'] else 'not a known copy of %s' % C.PHOTO_NAME))
    if ident['width'] != C.PHOTO_W or ident['height'] > ident['width']:
        C.say('photo: %s to width %d (%d x %d), as in the first run; places are in pixels of that size (for '
              'Aerials0022: the L size)' % ('turned to landscape and resized' if ident['height'] > ident['width'] else
                                            'reduced' if ident['width'] > C.PHOTO_W else 'enlarged',
                                            C.PHOTO_W, im.shape[1], im.shape[0]))
    vsha = C.sha256_file(video)
    vprops = C.video_props(video)
    C.say('video: %s, %d x %d, %.3f frames a second, %d frames in the header, SHA-256 %s... (%s)' % (
        video.name, vprops['width'], vprops['height'], vprops['fps'], vprops['frames_header'], vsha[:16],
        'the included video' if vsha == C.VIDEO_SHA256 else 'not the included video'))
    if a.all_frames:
        first, last = 0, vprops['frames_header'] - 1
    else:
        first, last = C.parse_range(a.frames)
    wanted = list(range(first, last + 1, a.step))
    C.say('frames: %d-%d, every %d%s: %d frames to search' % (first, last, a.step, ' (all frames)' if a.all_frames
                                                                else '', len(wanted)))
    tag = a.tag or '%s_%s_%d-%d_s%d%s' % (ident['size'] if ident['known'] else photo.stem.replace(' ', '_'),
                                          video.stem, first, last, a.step, '' if a.band == 'top' else '_' + a.band)
    out = Path(a.out) if a.out else C.OUT / 'find_match' / tag
    out.mkdir(parents=True, exist_ok=True)

    t0 = time.time()
    matcher = C.Matcher(model_dir, threads=a.threads)
    C.say('weights loaded (%.1f s)' % (time.time() - t0))
    band, row0 = C.photo_band(im, a.band)
    vers = C.versions()
    key = '%s_%s_r%d_t%d_torch%s_tf%s_cv%s' % (ident['sha256'][:16], a.band, row0, a.threads, vers['torch'],
                                               vers['transformers'], vers['opencv'])
    t0 = time.time()
    tiles, cached = photo_tiles_cached(matcher, band, key, not a.no_cache)
    t_photo = time.time() - t0
    C.say('photo: band rows %d-%d at width %d; %d tile forms; keypoints %s (%.1f s)' % (
        row0, row0 + C.REGION_H - 1, C.PHOTO_W, len(tiles), 'from the cache in out/scratch' if cached else
        'computed', t_photo))
    pvals = C.photo_values(band)

    rows, best_by, all_cands, keep_frame = [], {}, [], {}
    n_lg_total = 0
    t0 = time.time()
    n_read = 0
    for f, fr in C.iter_frames(video, wanted):
        n_read += 1
        val, valid = C.frame_to_drone(fr)
        cands, n_lg = C.search_image(matcher, tiles, pvals, val, valid, item=f)
        n_lg_total += n_lg
        best = None
        for c in cands:
            if best is None or c['score'] > best['score']:
                best = c
        if best is not None:
            best = dict(best, frame=f)
        best_by[f] = best
        r = row_of(f, best, row0)
        rows.append(r)
        for c in cands:
            if c['score'] > 0:
                P = np.array(c['P'], np.float64)
                all_cands.append(dict(frame=f, score=c['score'], n=c['n'], ncc=c['ncc'], shift_max=c['shift_max'],
                                      d=c['d'], variant=c['variant'], photo_x=round(float(P[:, 0].mean()), 1),
                                      photo_y=round(float(P[:, 1].mean()) + row0, 1)))
        if best is not None:
            prev = max((x['score'] for x in keep_frame.values()), default=-1.0)
            if best['score'] > prev:
                keep_frame = {f: dict(score=best['score'], bgr=fr.copy())}
        C.say('  frame %4d: %s   (%d of %d, %.0f s)' % (
            f, ('score %6.2f, %2d inliers, %s, d %.2f, photo x %4.0f, y %4.0f' % (
                r['score'], r['n'], r['variant'], r['d'], r['photo_x'], r['photo_y'])) if 'variant' in r else
            'no model', n_read, len(wanted), time.time() - t0))
    t_search = time.time() - t0
    if n_read < len(wanted):
        C.say('NOTE: the video ended after frame %d; %d of %d frames searched' % (rows[-1]['frame'] if rows else -1,
                                                                               n_read, len(wanted)))

    # ---- summary ----
    scored = [r for r in rows if 'variant' in r]
    best_row = max(scored, key=lambda r: r['score']) if scored else None
    cn, cplace, members = C.consensus(best_by)                 # in band coordinates: add the band's first row
    if cplace is not None:
        cplace = [cplace[0], cplace[1] + row0]
    n2 = sum(1 for r in scored if r['score'] >= C.CONSENSUS_MIN_SCORE)
    forms = {}
    for r in scored:
        if r['score'] >= C.CONSENSUS_MIN_SCORE:
            forms[r['variant']] = forms.get(r['variant'], 0) + 1
    all_cands.sort(key=lambda c: -c['score'])
    summary = dict(best=best_row, consensus=dict(count=cn, place=cplace, frames=sorted(members),
                                                 min_score=C.CONSENSUS_MIN_SCORE, radius_px=C.CONSENSUS_RADIUS),
                   frames_score_2_or_more=n2, forms_score_2_or_more=forms,
                   lightglue_pairs=n_lg_total, candidates_with_score=len(all_cands))
    C.say('')
    C.say('Per frame: the best model (place = center of its inliers, in pixels of the L size of the photo)')
    C.say(TABLE_HEAD)
    for r in rows:
        C.say(fmt_row(r))
    C.say('')
    if best_row:
        C.say('best: frame %d, score %.2f (%d inliers, NCC %.3f, largest moved NCC %.3f)' % (
            best_row['frame'], best_row['score'], best_row['n'], best_row['ncc'], best_row['shift_max']))
        C.say('      place in the photo x %.0f, y %.0f (box of the inliers x %d-%d, y %d-%d), form %s (%s),'
              % (best_row['photo_x'], best_row['photo_y'], best_row['box'][0], best_row['box'][2], best_row['box'][1],
                 best_row['box'][3], best_row['variant'], C.describe_variant(best_row['variant'])))
        C.say('      d %.2f, %.2f video px per photo px, turn %.1f degrees' % (
            best_row['d'], best_row['video_px_per_photo_px'], best_row['rot']))
    else:
        C.say('best: no model in any frame')
    C.say('consensus: %d frames (score %.0f or more) within %.0f px of photo x %s, y %s' % (
        cn, C.CONSENSUS_MIN_SCORE, C.CONSENSUS_RADIUS, *(cplace or ('-', '-'))))
    C.say('frames with a score of 2 or more: %d of %d; their forms: %s' % (
        n2, n_read, ', '.join('%s %d' % kv for kv in sorted(forms.items(), key=lambda kv: -kv[1])) or '-'))

    t_total = time.time() - t_start
    result = dict(
        tool='find_match.py', created_utc=time.strftime('%Y-%m-%dT%H:%M:%SZ', time.gmtime()),
        photo=dict(file=photo.name, sha256=ident['sha256'], bytes=ident['bytes'], width=ident['width'],
                   height=ident['height'], size=ident['size'], known_copy=ident['known'],
                   is_aerials0022=bool(ident['is_aerials0022']), fingerprint_r=ident['fingerprint_r'],
                   used_width=int(im.shape[1]), used_height=int(im.shape[0]), band_rows=[row0, row0 + C.REGION_H - 1]),
        video=dict(file=video.name, sha256=vsha, included_video=vsha == C.VIDEO_SHA256, props=dict(vprops)),
        frames=dict(first=first, last=last, step=a.step, all_frames=a.all_frames, requested=len(wanted),
                    searched=n_read),
        model=dict(repo=C.MODEL_REPO, revision=C.MODEL_REVISION,
                   files={n: dict(bytes=nb, sha256=sha) for n, nb, sha, ok in mf}),
        settings=dict(band=a.band, threads=a.threads, photo_width=C.PHOTO_W, band_height=C.REGION_H,
                      scales=list(C.SCALES), forms=[C.vname(v) for v in C.VARIANTS], tile_w=C.TILE_W,
                      tile_step=C.TILE_STEP, photo_tile_keypoints=C.PHOTO_TILE_KP, drone_keypoints=C.DRONE_KP,
                      keypoint_threshold=C.KP_THRESHOLD, photo_blur=C.PHOTO_PRE_SIGMA, drone_blur=C.DRONE_PRE_SIGMA,
                      clahe_tile_px=C.TILE_PX, clahe_clip=C.CLAHE_CLIP, screen_ratio=C.SCREEN_RATIO,
                      pairs_to_lightglue=C.TOP_M, lightglue_min_score=C.LG_MIN_SCORE,
                      limits=dict(max_rotation_deg=C.MAX_ROT_DEG, singular_values=[C.MIN_SV, C.MAX_SV],
                                  max_anisotropy=C.MAX_ANISO), bandpass_sigmas=list(C.BP_SIGMAS),
                      active_columns=[C.X0, C.X1 - 1]),
        versions=vers,
        seconds=dict(photo_keypoints=round(t_photo, 1), photo_keypoints_from_cache=cached, frames_and_search=round(t_search, 1),
                     total=round(t_total, 1)),
        summary=summary, frames_table=rows, candidates=all_cands[:500])
    if a.all_frames:
        result['video']['props']['frames_read_to'] = (rows[-1]['frame'] if rows else None)

    status, lines = ('NOT COMPARED', ['--no-compare'])
    if not a.no_compare and EXPECTED.exists():
        status, lines = compare(result, json.load(open(EXPECTED)))
    elif not a.no_compare:
        lines = ['tools/expected_find.json is missing']
    result['comparison'] = dict(status=status, lines=lines)

    C.write_json(out / 'result.json', result)
    with open(out / 'frames.csv', 'w', newline='') as fh:
        wr = csv.writer(fh)
        wr.writerow(['frame', 'score', 'inliers', 'ncc', 'moved_ncc_max', 'd', 'form', 'photo_x', 'photo_y',
                     'box_x0', 'box_y0', 'box_x1', 'box_y1', 'video_px_per_photo_px', 'turn_deg'])
        for r in rows:
            if 'variant' in r:
                wr.writerow([r['frame'], r['score'], r['n'], r['ncc'], r['shift_max'], r['d'], r['variant'],
                             r['photo_x'], r['photo_y'], *r['box'], r['video_px_per_photo_px'], r['rot']])
            else:
                wr.writerow([r['frame'], 0.0, 0, '', '', '', '', '', '', '', '', '', '', '', ''])
    if not a.no_figure and best_row is not None and keep_frame:
        f = best_row['frame']
        title = ('find_match: %s against %s, frames %d-%d every %d. Best: frame %d, score %.2f, photo x %.0f, y %.0f, '
                 'form %s' % (photo.name if not ident['known'] else '%s (%s)' % (C.PHOTO_NAME, ident['size']),
                              video.name, first, last, a.step, f, best_row['score'], best_row['photo_x'],
                              best_row['photo_y'], best_row['variant']))
        make_figure(out / 'figure.png', keep_frame[f]['bgr'], best_by[f], band, row0, title)
    C.say('')
    C.say('wrote %s: result.json, frames.csv%s' % (C.rel(out), '' if a.no_figure or best_row is None else ', figure.png'))
    C.say('time: %.0f s in all (photo keypoints %.0f s%s, frames and search %.0f s); %s %s, torch %s, '
          'transformers %s, OpenCV %s, NumPy %s' % (t_total, t_photo, ' from the cache' if cached else '', t_search,
                                                    vers['platform'], vers['machine'], vers['torch'],
                                                    vers['transformers'], vers['opencv'], vers['numpy']))
    C.say('')
    C.say('Comparison with tools/expected_find.json:')
    for ln in lines:
        C.say('  ' + ln)
    C.say(status)
    return 1 if status == 'FAIL' else 0


if __name__ == '__main__':
    sys.exit(main())
