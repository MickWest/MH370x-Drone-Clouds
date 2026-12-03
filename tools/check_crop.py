#!/usr/bin/env python3
"""Look for the recolored crop of the photo (data/aerials0022_crop.png) in the included video. Needs no photo.

The crop is the part of Textures.com Aerials0022 that the search found (photo x 1775-2649, y 250-469, pixels of the
L size), drawn in the palette of the drone video. This check is not a discovery: the crop comes from the place that
the search found. It shows that the match is in your copy of the video, and that it is specific to it.

For each tested frame: SuperPoint keypoints of the frame (reduced by d = 1.5, 2.25 and 3.4) and of the crop, LightGlue
matches, up to 3 local affine models (not mirrored, scale 0.33-3 relative to d, turn at most 40 degrees), and the
dense check: score = inliers x max(0, NCC at the placement - the largest NCC with the placement moved by half the
segment in 8 directions). The settings are those of the search of the first run (tools/find_match.py).

The frames and the forms of the crop:
  match     frames 280-416, every 4th: the crop as it is. The placement must put the photo where the records of the
            first search put it: the photo point at the center of the picture must lie near the path that the models
            of the first search give for the same frame.
  controls  with the same code, each must stay below a limit:
            - frames 480-1488, every 8th (after the opening zoom; the cloud group is not in view there);
            - the crop mirrored (left-right), in the match frames;
            - the crop inverted (dark and bright exchanged), in the match frames;
            - the placement moved by half the segment, in the match frames (the NCC at the 8 moved placements).
  reported  frames 0-272 and 424-472, every 8th: reported only, not controls. The first search found the cloud group
            weakly in frames 24, 88, 128 and 144 of the wide opening view, and near it in frames 444 and 452 at the end
            of the zoom.

PASS when at least 75 % of the match frames score 5 or more with the placement on the path of the records, every
control score stays below 10, and in every matching frame the largest NCC with the placement moved stays below 0.40.
The limits and the margins that they come from are in the section "The rule" below.

  python3 tools/check_crop.py                    # the included video (about 3 minutes on 4 CPU threads)
  python3 tools/check_crop.py --video PATH       # another copy, for example your rebuild of the video
  python3 tools/check_crop.py --no-reported      # leave out the frames that are reported only

Outputs in out/crop/: summary.json (every number, the rule, the versions), frames.csv (one line per frame and form)
and figure.png. The last line is PASS or FAIL.
"""
import argparse
import os
import sys
import time
from pathlib import Path


def parse_args():
    ap = argparse.ArgumentParser(
        description='Look for the recolored crop of the photo in the included video, with control conditions that '
                    'must not match. Needs no photo.', formatter_class=argparse.ArgumentDefaultsHelpFormatter)
    ap.add_argument('--video', default=None, help='the video (default: videos/stabilized_cleaned.mp4)')
    ap.add_argument('--model-dir', default=None, help='folder of the weights (default: models/lightglue_superpoint)')
    ap.add_argument('--out', default=None, help='output folder (default: out/crop)')
    ap.add_argument('--threads', type=int, default=4, help='CPU threads (torch and OpenCV)')
    ap.add_argument('--match-frames', default='280-416', help='frames of the match (first-last)')
    ap.add_argument('--match-step', type=int, default=4, help='every n-th frame of the match frames')
    ap.add_argument('--control-frames', default='480-1488', help='control frames (first-last; several: a-b,c-d)')
    ap.add_argument('--control-step', type=int, default=8, help='every n-th control frame')
    ap.add_argument('--reported-frames', default='0-272,424-472', help='frames reported only (first-last; several: '
                                                                       'a-b,c-d)')
    ap.add_argument('--reported-step', type=int, default=8, help='every n-th frame of the frames reported only')
    ap.add_argument('--no-reported', action='store_true', help='do not test the frames that are reported only')
    ap.add_argument('--no-figure', action='store_true', help='do not draw figure.png')
    return ap.parse_args()


ARGS = parse_args()
for _k in ('OMP_NUM_THREADS', 'VECLIB_MAXIMUM_THREADS', 'OPENBLAS_NUM_THREADS', 'MKL_NUM_THREADS'):
    os.environ[_k] = str(ARGS.threads)      # before numpy and torch load

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))               # so that "python3 -I tools/check_crop.py" also finds crop_common.py
import csv                                  # noqa: E402
import numpy as np                          # noqa: E402
import cv2                                  # noqa: E402
import crop_common as K                     # noqa: E402

# ----------------------------------------------------------------------------------------------------
# The rule. The limits come from the margins of two runs on 2 December 2026: the included video, and a rebuild of it
# with 3 x264 encoder threads (frames that differ by rounding only; a stand-in for another computer).
#                                              included video     rebuild
#   match frames with a score of 5 or more     32 of 35           31 of 35
#     ... and with a score of 10 or more       24 of 35           22 of 35
#   median score of the match frames           16.39              12.53
#   largest score, frames 480-1488             2.02               1.82
#   largest score, the crop mirrored           3.03               2.00
#   largest score, the crop inverted           1.21               2.42
#   largest moved NCC, matching frames         0.243              0.205
#   picture center against the path: largest  25 px (x), 11 (y)  24 px (x), 10 (y)
# The score of a single frame changed by 3.9 on average (11 at most) between the two runs, so a limit needs room.
# A third run used a decoy: a crop of the same size from another cloud band of the photo (x 300-1174, y 330-549). It
# matched 0 of the 35 match frames (best 2.98). Every one of its 137 trials (as it is, mirrored and inverted in the
# match frames; as it is in every 32nd frame of 480-1488) is a chance trial. One of them, the decoy inverted in frame
# 344, scored 6.72 (18 inliers, NCC 0.41): the largest chance score in 531 chance trials of the three runs (197 controls
# of each real-crop run, 137 of the decoy).
#
# A match frame must meet two conditions: a score of 5 and a placement on the path of the records. A control has no
# expected place, so its score alone must stay below a limit above the chance scores: 10, which is 1.5 times the largest
# chance score seen and below the median score of the match frames.
# ----------------------------------------------------------------------------------------------------

RULE = dict(
    # A match frame "matches" when the best model of the crop as it is has at least this score and puts the photo
    # on the expected path (below).
    match_score_min=5.0,
    # At least this part of the match frames must match.
    match_fraction_min=0.75,
    # Every control score must stay below this limit (the frames after the opening zoom, the crop mirrored, the crop
    # inverted).
    control_score_max=10.0,
    # In every matching frame, the largest NCC with the placement moved by half the segment must stay below this.
    moved_ncc_max=0.40,
)

# Where the records put the photo in each frame: the photo point (L pixels) that the model of the first search puts at
# the center of the picture. A cubic in t = frame - 348, fitted to the 16 frames of 280-416 (every 8th; whole-video
# frame scan of the grain-removed video) whose best model scored 4 or more: rms 9.1 px in x and 6.2 px in y, largest
# deviation 18 px and 12 px. (The included video is that video with the shake taken out: in frames 280-416 a shift of
# at most 8 video pixels left-right and 11 up-down, so at most about 8 photo pixels at these scales.) A placement is
# "on the path" within the tolerances.
PATH = dict(frame0=348, x_cubic=[0.000570231, -0.0148548, -3.26959, 2256.51],
            y_cubic=[0.000279488, -0.00729968, -1.49387, 426.105], tol_x=60.0, tol_y=40.0,
            point='the photo point at the center of the picture (active columns 160-1119, rows 0-719)')


def expected_place(frame):
    t = frame - PATH['frame0']
    return float(np.polyval(PATH['x_cubic'], t)), float(np.polyval(PATH['y_cubic'], t))


def on_path(c, frame):
    ex, ey = expected_place(frame)
    return abs(c['center_x'] - ex) <= PATH['tol_x'] and abs(c['center_y'] - ey) <= PATH['tol_y']


def frame_list(ranges, step):
    out = []
    for a, b in K.parse_frames(ranges):
        out.extend(range(a, b + 1, step))
    return out


def fmt_best(c):
    if c is None:
        return '  0.00 (no model)'
    return '%6.2f (%2d inl., NCC %.2f / moved %.2f; inliers at x %4.0f y %3.0f, picture center at x %4.0f y %3.0f)' % (
        c['score'], c['n'], c['ncc'], c['moved_max'], c['photo_x'], c['photo_y'], c['center_x'], c['center_y'])


# ----------------------------------------------------------------------------------------------------
# Figure
# ----------------------------------------------------------------------------------------------------

def make_figure(path, frame_bgr, best, crop_bgr, rows, rule):
    """Top: the best match frame with the inliers, and the crop warped into that frame by its model (only near the
    matched segment). Bottom: the best score of each tested frame, for each form of the crop."""
    os.environ.setdefault('MPLCONFIGDIR', str(K.OUT / 'scratch' / 'mpl'))
    import matplotlib
    matplotlib.use('Agg')
    import matplotlib.pyplot as plt

    act = frame_bgr[:, K.X0:K.X1]
    h, w = act.shape[:2]
    rgb = cv2.cvtColor(act.copy(), cv2.COLOR_BGR2RGB)
    kx, ky = best['kx'], best['ky']
    S = np.array([[kx, 0, 0.5 * kx - 0.5], [0, ky, 0.5 * ky - 0.5], [0, 0, 1]])     # reduced -> active pixels
    A = (S @ np.vstack([np.array(best['A'], np.float64), [0, 0, 1]]))[:2]
    Dn = np.array(best['D'], np.float64)
    Dn = np.c_[(Dn[:, 0] + 0.5) * kx - 0.5, (Dn[:, 1] + 0.5) * ky - 0.5]
    hull = cv2.convexHull(Dn.astype(np.float32).copy()).astype(np.int32)
    seg = np.zeros((h, w), np.uint8)
    cv2.fillConvexPoly(seg, hull, 1)
    near = cv2.dilate(seg.copy(), np.ones((61, 61), np.uint8)) > 0
    warped = cv2.warpAffine(cv2.cvtColor(crop_bgr.copy(), cv2.COLOR_BGR2RGB), A, (w, h), flags=cv2.INTER_LINEAR,
                            borderMode=cv2.BORDER_CONSTANT, borderValue=(0, 0, 0))
    inside = cv2.warpAffine(np.ones(crop_bgr.shape[:2], np.uint8), A, (w, h), flags=cv2.INTER_NEAREST,
                            borderValue=0) > 0
    panel = np.full_like(rgb, 40)
    show = near & inside
    panel[show] = warped[show]

    fig = plt.figure(figsize=(13.0, 9.6), dpi=100)
    gs = fig.add_gridspec(2, 2, height_ratios=[720, 520], hspace=0.22, wspace=0.04, left=0.05, right=0.98,
                          top=0.93, bottom=0.06)
    ax1, ax2, ax3 = fig.add_subplot(gs[0, 0]), fig.add_subplot(gs[0, 1]), fig.add_subplot(gs[1, :])
    ax1.imshow(rgb)
    ax2.imshow(panel)
    hp = np.vstack([hull[:, 0, :], hull[:1, 0, :]])
    for ax in (ax1, ax2):
        ax.plot(hp[:, 0], hp[:, 1], color='#ffd84d', lw=1.0)
        ax.set_xticks([])
        ax.set_yticks([])
    ax1.plot(Dn[:, 0], Dn[:, 1], 'o', ms=3, mfc='none', mec='#7dffb0', mew=0.8)
    ax1.set_title('Frame %d of the video (picture columns %d-%d). Yellow: the matched segment; green: the %d '
                  'inliers' % (best['frame'], K.X0, K.X1 - 1, best['n']), fontsize=9.5)
    ax2.set_title('The crop (data/aerials0022_crop.png), placed in the frame by the model\n(only near the segment; '
                  'score %.1f, NCC %.2f, largest moved NCC %.2f)' % (best['score'], best['ncc'], best['moved_max']),
                  fontsize=9.5)
    style = {('match', 'as_is'): ('#1f5fbf', 'o', 'the crop as it is, match frames'),
             ('match', 'mirrored'): ('#d95f02', 's', 'mirrored, match frames'),
             ('match', 'inverted'): ('#7570b3', '^', 'inverted, match frames'),
             ('control', 'as_is'): ('#555555', 'x', 'the crop as it is, control frames'),
             ('reported', 'as_is'): ('#1b9e77', 'D', 'the crop as it is, frames reported only')}
    for key, (col, mk, lab) in style.items():
        pts = [(r['frame'], r['score']) for r in rows if (r['group'], r['form']) == key]
        if pts:
            f, s = zip(*pts)
            ax3.plot(f, s, mk, color=col, ms=4.5 if mk != 'x' else 5, mfc='none' if mk in 'sD^' else col,
                     label=lab, lw=0)
    ax3.axhline(rule['control_score_max'], color='#c0392b', lw=1, ls='--')
    ax3.text(1488, rule['control_score_max'], 'limit of a control score: %.0f' % rule['control_score_max'],
             color='#c0392b', va='bottom', ha='right', fontsize=8.5)
    ax3.axhline(rule['match_score_min'], color='#1f5fbf', lw=1, ls=':')
    ax3.text(1488, rule['match_score_min'], 'a match frame: score %.0f or more, and placed on the path of the records'
             % rule['match_score_min'], color='#1f5fbf', va='bottom', ha='right', fontsize=8.5)
    ax3.set_xlim(-10, 1500)
    ax3.set_xlabel('frame of the video')
    ax3.set_ylabel('best score of the frame')
    ax3.legend(fontsize=8.5, loc='upper right', frameon=False)
    ax3.grid(alpha=0.25)
    fig.suptitle('check_crop: the recolored crop of Aerials0022 (photo x 1775-2649, y 250-469) in the video',
                 fontsize=11)
    path.parent.mkdir(parents=True, exist_ok=True)
    fig.savefig(path)
    plt.close(fig)


# ----------------------------------------------------------------------------------------------------

def main():
    t_start = time.time()
    a = ARGS
    cv2.setNumThreads(int(a.threads))
    video = Path(a.video) if a.video else K.VIDEO
    if not video.exists():
        K.say('No video at %s.' % K.rel(video))
        K.say('FAIL: no video')
        return 1
    model_dir = Path(a.model_dir) if a.model_dir else K.MODEL_DIR
    mf = K.check_model_files(model_dir)
    if not all(ok for *_, ok in mf):
        for name, nb, sha, ok in mf:
            K.say('  weights %-26s %s' % (name, 'OK' if ok else ('missing' if sha is None else 'SHA-256 differs')))
        K.say('The weights of SuperPoint + LightGlue are missing in %s, or differ from the pinned revision %s. '
              'Run: python3 tools/fetch_model.py' % (K.rel(model_dir), K.MODEL_REVISION))
        K.say('FAIL: weights')
        return 1
    try:
        crop_bgr, rec = K.load_crop()
    except (ValueError, OSError) as e:
        K.say(str(e))
        K.say('FAIL: the crop in data/ does not agree with its record')
        return 1
    box = rec['box_L_px']
    if (box['x0'], box['y0'], box['x1'], box['y1']) != K.CROP_BOX:
        K.say('the box of %s is not the box of the tools (%s)' % (K.rel(K.CROP_JSON), K.CROP_BOX))
        K.say('FAIL: crop record')
        return 1

    vsha = K.sha256_file(video)
    vprops = K.video_props(video)
    K.say('check_crop: video %s, %d x %d, %.3f frames a second, %d frames in the header' % (
        K.rel(video), vprops['width'], vprops['height'], vprops['fps'], vprops['frames_header']))
    K.say('video SHA-256 %s: %s' % (vsha, 'the included video' if vsha == K.VIDEO_SHA256 else
                                    'NOTE: not the included video (a rebuild on another computer has other bytes); '
                                    'the limits were set on the included video'))
    K.say('crop %s: %d x %d, photo x %d-%d, y %d-%d (L pixels), made from the %s copy; SHA-256 agrees with its record'
          % (K.rel(K.CROP_PNG), crop_bgr.shape[1], crop_bgr.shape[0], box['x0'], box['x1'] - 1, box['y0'],
             box['y1'] - 1, rec['source']['size']))

    groups = [('match', frame_list(a.match_frames, a.match_step), list(K.FORMS)),
              ('control', frame_list(a.control_frames, a.control_step), ['as_is'])]
    if not a.no_reported:
        groups.append(('reported', frame_list(a.reported_frames, a.reported_step), ['as_is']))
    plan = {}
    for g, frames, forms in groups:
        for f in frames:
            if f >= vprops['frames_header']:
                continue
            if f in plan:     # a frame in two groups is tested in the first one only
                continue
            plan[f] = (g, forms)
    for g, frames, forms in groups:
        K.say('frames %-8s %s, every %s: %d frames; forms: %s' % (
            g, {'match': a.match_frames, 'control': a.control_frames, 'reported': a.reported_frames}[g],
            {'match': a.match_step, 'control': a.control_step, 'reported': a.reported_step}[g],
            sum(1 for f in plan if plan[f][0] == g), ', '.join(forms)))

    t0 = time.time()
    matcher = K.Matcher(model_dir, threads=a.threads)
    K.say('weights loaded from %s (%s, revision %s; %.1f s)' % (K.rel(model_dir), K.MODEL_REPO, K.MODEL_REVISION[:12],
                                                                 time.time() - t0))
    cvals = {form: K.crop_value(crop_bgr, form) for form in K.FORMS}
    cfeats = {form: K.crop_features(matcher, cvals[form]) for form in K.FORMS}
    K.say('crop keypoints: %s' % ', '.join('%s %d' % (f, cfeats[f]['n_kp']) for f in K.FORMS))

    rows = []
    best_match = None
    t0 = time.time()
    n_done = 0
    for f, fr in K.iter_frames(video, sorted(plan)):
        g, forms = plan[f]
        val, valid = K.frame_value(fr)
        fs = K.frame_features(matcher, val, valid)
        line = []
        for form in forms:
            cands = K.match_form(matcher, fs, cfeats[form], cvals[form], form)
            c = cands[0] if cands else None
            row = dict(frame=f, group=g, form=form, n_models=len(cands))
            if c is not None:
                row.update({k: v for k, v in c.items() if k not in ('A', 'form')})
                row['A'] = c['A']
                if g == 'match' and form == 'as_is':
                    ex, ey = expected_place(f)
                    row.update(expected_x=round(ex, 1), expected_y=round(ey, 1), on_path=on_path(c, f))
                    if best_match is None or c['score'] > best_match['score']:
                        best_match = dict(row, _frame_bgr=fr.copy())
            else:
                row.update(score=0.0, n=0)
                if g == 'match' and form == 'as_is':
                    ex, ey = expected_place(f)
                    row.update(expected_x=round(ex, 1), expected_y=round(ey, 1), on_path=False)
            rows.append(row)
            line.append('%s %s' % (form, fmt_best(c)))
        n_done += 1
        K.say('  frame %4d %-7s %s   [%d of %d, %.0f s]' % (f, g, ' | '.join(line), n_done, len(plan),
                                                          time.time() - t0))
    t_frames = time.time() - t0
    if n_done < len(plan):
        K.say('NOTE: the video ended early; %d of %d frames tested' % (n_done, len(plan)))

    # ---- the rule ----
    def sel(g, form):
        return [r for r in rows if r['group'] == g and r['form'] == form]

    m_as = sel('match', 'as_is')
    matching = [r for r in m_as if r['score'] >= RULE['match_score_min'] and r.get('on_path')]
    m_mir, m_inv, ctrl, reported = sel('match', 'mirrored'), sel('match', 'inverted'), sel('control', 'as_is'), \
        sel('reported', 'as_is')
    need = int(np.ceil(RULE['match_fraction_min'] * len(m_as) - 1e-9))

    def top(rs):
        return max(rs, key=lambda r: r['score']) if rs else None

    def stat(rs):
        b = top(rs)
        return dict(n=len(rs), max_score=round(b['score'], 3) if b else 0.0, max_frame=b['frame'] if b else None,
                    max_place=[b.get('photo_x'), b.get('photo_y')] if b else None,
                    n_at_or_above_limit=sum(1 for r in rs if r['score'] >= RULE['control_score_max']))

    moved_vals = [r['moved_max'] for r in matching]
    checks = []

    def check(name, value, limit, ok):
        checks.append(dict(name=name, value=value, limit=limit, result='PASS' if ok else 'FAIL'))

    check('match frames that match (score >= %.1f, on the expected path)' % RULE['match_score_min'],
          '%d of %d' % (len(matching), len(m_as)), 'at least %d (%.0f %%)' % (need, 100 * RULE['match_fraction_min']),
          len(m_as) > 0 and len(matching) >= need)
    for label, rs in (('control frames %s, the crop as it is' % a.control_frames, ctrl),
                      ('match frames, the crop mirrored', m_mir), ('match frames, the crop inverted', m_inv)):
        s = stat(rs)
        check('largest score: %s' % label, '%.2f (frame %s)' % (s['max_score'], s['max_frame']),
              'below %.1f' % RULE['control_score_max'], s['max_score'] < RULE['control_score_max'] and s['n'] > 0)
    mv = max(moved_vals) if moved_vals else None
    check('largest NCC with the placement moved by half the segment (matching frames)',
          '%.3f' % mv if mv is not None else '-', 'below %.2f' % RULE['moved_ncc_max'],
          mv is not None and mv < RULE['moved_ncc_max'])
    verdict = 'PASS' if all(c['result'] == 'PASS' for c in checks) else 'FAIL'

    places = np.array([[r['photo_x'], r['photo_y']] for r in matching], np.float64)
    dev = np.array([[r['center_x'] - r['expected_x'], r['center_y'] - r['expected_y']] for r in m_as
                    if r['score'] >= RULE['match_score_min'] and 'center_x' in r], np.float64).reshape(-1, 2)
    scales = [r['video_px_per_photo_px'] for r in matching]
    turns = [r['turn_deg'] for r in matching]
    match_summary = dict(
        frames=K.parse_frames(a.match_frames)[0], step=a.match_step, n=len(m_as), n_match=len(matching),
        n_score_at_least_min=sum(1 for r in m_as if r['score'] >= RULE['match_score_min']),
        n_on_path=sum(1 for r in m_as if r.get('on_path')),
        frames_not_matching=[r['frame'] for r in m_as if r not in matching],
        best_score=round(top(m_as)['score'], 3) if m_as else 0.0, best_frame=top(m_as)['frame'] if m_as else None,
        median_score=round(float(np.median([r['score'] for r in m_as])), 3) if m_as else 0.0,
        min_score_matching=round(min(r['score'] for r in matching), 3) if matching else None,
        place_x_range=[round(float(places[:, 0].min()), 1), round(float(places[:, 0].max()), 1)] if len(places) else None,
        place_y_range=[round(float(places[:, 1].min()), 1), round(float(places[:, 1].max()), 1)] if len(places) else None,
        place_median=[round(float(np.median(places[:, 0])), 1), round(float(np.median(places[:, 1])), 1)]
        if len(places) else None,
        video_px_per_photo_px_range=[min(scales), max(scales)] if scales else None,
        turn_deg_range=[min(turns), max(turns)] if turns else None,
        median_ncc_matching=round(float(np.median([r['ncc'] for r in matching])), 3) if matching else None,
        center_deviation=dict(
            note='picture center in the photo minus the path of the records, frames with a score of at least %.1f'
                 % RULE['match_score_min'],
            n=int(len(dev)), max_abs_x=round(float(np.abs(dev[:, 0]).max()), 1) if len(dev) else None,
            max_abs_y=round(float(np.abs(dev[:, 1]).max()), 1) if len(dev) else None,
            rms_x=round(float(np.sqrt((dev[:, 0] ** 2).mean())), 1) if len(dev) else None,
            rms_y=round(float(np.sqrt((dev[:, 1] ** 2).mean())), 1) if len(dev) else None),
        moved_ncc_max=round(float(max(moved_vals)), 3) if moved_vals else None,
        moved_ncc_median=round(float(np.median(moved_vals)), 3) if moved_vals else None,
        moved_placements_computed_min=min(r['n_moved'] for r in matching) if matching else None)
    summary = dict(
        tool='check_crop.py', verdict=verdict, created_utc=time.strftime('%Y-%m-%dT%H:%M:%SZ', time.gmtime()),
        video=dict(file=video.name, sha256=vsha, included_video=vsha == K.VIDEO_SHA256, props=vprops),
        crop=dict(file=K.CROP_PNG.name, sha256=rec['sha256'], pixels_sha256=rec['pixels_sha256'],
                  box_L_px=[box['x0'], box['y0'], box['x1'], box['y1']], made_from=rec['source']['size'],
                  keypoints={f: cfeats[f]['n_kp'] for f in K.FORMS}),
        model=dict(repo=K.MODEL_REPO, revision=K.MODEL_REVISION,
                   files={n: dict(bytes=nb, sha256=sha) for n, nb, sha, ok in mf}),
        settings=dict(threads=a.threads, scales=list(K.SCALES), keypoint_threshold=K.KP_THRESHOLD,
                      crop_keypoints=K.CROP_KP, frame_keypoints=K.DRONE_KP, crop_blur=K.PHOTO_PRE_SIGMA,
                      frame_blur=K.DRONE_PRE_SIGMA, clahe_tile_px=K.TILE_PX, clahe_clip=K.CLAHE_CLIP,
                      lightglue_min_score=K.LG_MIN_SCORE, ransac_px=K.RANSAC_PX, min_inliers=K.MIN_INLIERS,
                      models_per_pair=K.MAX_MODELS, limits=dict(max_turn_deg=K.MAX_ROT_DEG,
                                                                singular_values=[K.MIN_SV, K.MAX_SV],
                                                                max_anisotropy=K.MAX_ANISO, mirrored_models=False),
                      bandpass_sigmas=list(K.BP_SIGMAS), active_columns=[K.X0, K.X1 - 1]),
        rule=dict(RULE, expected_path=PATH),
        checks=checks,
        groups=dict(
            match=dict(match_summary, as_is=stat(m_as), mirrored=stat(m_mir), inverted=stat(m_inv)),
            control=dict(frames=K.parse_frames(a.control_frames), step=a.control_step, as_is=stat(ctrl)),
            reported=dict(frames=K.parse_frames(a.reported_frames), step=a.reported_step, as_is=stat(reported),
                          rows=[dict(frame=r['frame'], score=r['score'], n=r['n'], photo_x=r.get('photo_x'),
                                     photo_y=r.get('photo_y')) for r in reported if r['score'] > 0],
                          note='reported only; not part of the rule') if reported else None),
        versions=K.versions(),
        seconds=dict(frames=round(t_frames, 1), total=round(time.time() - t_start, 1)))

    out = Path(a.out) if a.out else K.OUT / 'crop'
    out.mkdir(parents=True, exist_ok=True)
    K.write_json(out / 'summary.json', summary)
    cols = ['frame', 'group', 'form', 'score', 'n', 'ncc', 'moved_max', 'n_moved', 'd', 'photo_x', 'photo_y',
            'box', 'center_x', 'center_y', 'expected_x', 'expected_y', 'on_path', 'video_px_per_photo_px',
            'turn_deg', 'frame_x', 'frame_y', 'lg_matches', 'seg_px', 'n_models']
    with open(out / 'frames.csv', 'w', newline='') as fh:
        fh.write('# check_crop.py; %s\n' % K.versions_line(summary['versions']))
        wr = csv.writer(fh)
        wr.writerow(cols)
        for r in rows:
            wr.writerow([' '.join(str(x) for x in r[c]) if c == 'box' and c in r else r.get(c, '') for c in cols])
    if not a.no_figure and best_match is not None:
        try:
            make_figure(out / 'figure.png', best_match['_frame_bgr'], best_match, crop_bgr, rows, RULE)
        except ImportError:
            K.say('NOTE: matplotlib is not installed: no figure')

    # ---- report ----
    K.say('')
    K.say('Match frames %s (every %d), the crop as it is: %d of %d frames match (score >= %.1f on the expected '
          'path); best %.2f at frame %s; median %.2f' % (
              a.match_frames, a.match_step, len(matching), len(m_as), RULE['match_score_min'],
              match_summary['best_score'], match_summary['best_frame'], match_summary['median_score']))
    if len(places):
        K.say('  place in the photo (center of the inliers, L pixels): x %.0f-%.0f, y %.0f-%.0f; %.2f-%.2f video px '
              'per photo px; turn %.1f to %.1f degrees' % (
                  *match_summary['place_x_range'], *match_summary['place_y_range'],
                  *match_summary['video_px_per_photo_px_range'], *match_summary['turn_deg_range']))
        K.say('  NCC at the placement: median %.2f; largest NCC with the placement moved: median %.2f, largest %.2f'
              % (match_summary['median_ncc_matching'], match_summary['moved_ncc_median'],
                 match_summary['moved_ncc_max']))
        cd = match_summary['center_deviation']
        K.say('  picture center in the photo against the path of the records (%d frames with a score of %.1f or '
              'more): rms %.1f px in x, %.1f px in y; largest %.1f and %.1f (tolerance %.0f and %.0f)' % (
                  cd['n'], RULE['match_score_min'], cd['rms_x'], cd['rms_y'], cd['max_abs_x'], cd['max_abs_y'],
                  PATH['tol_x'], PATH['tol_y']))
    if match_summary['frames_not_matching']:
        K.say('  frames that do not match: %s' % ', '.join(str(x) for x in match_summary['frames_not_matching']))
    if reported:
        og = summary['groups']['reported']
        K.say('Frames %s (every %d), reported only: largest score %.2f (frame %s); frames with a score above 1: %s' % (
            a.reported_frames, a.reported_step, og['as_is']['max_score'], og['as_is']['max_frame'],
            ', '.join('%d (%.2f at x %.0f, y %.0f)' % (x['frame'], x['score'], x['photo_x'], x['photo_y'])
                      for x in og['rows'] if x['score'] > 1) or '-'))
    K.say('')
    K.say('%-78s %-24s %-14s %s' % ('check', 'value', 'limit', 'result'))
    for c in checks:
        K.say('%-78s %-24s %-14s %s' % (c['name'], c['value'], c['limit'], c['result']))
    K.say('')
    K.say('wrote %s: summary.json, frames.csv%s' % (K.rel(out), '' if a.no_figure else ', figure.png'))
    K.say('time: %.0f s in all (%.0f s for %d frames); %s' % (time.time() - t_start, t_frames, n_done,
                                                            K.versions_line(summary['versions'])))
    K.say('%s: the crop %s' % (verdict, 'is in the match frames at the place of the records, and no control '
                                        'reaches the limit' if verdict == 'PASS' else 'check failed (see the table)'))
    return 0 if verdict == 'PASS' else 1


if __name__ == '__main__':
    sys.exit(main())
