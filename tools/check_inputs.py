#!/usr/bin/env python3
"""Check the inputs of the search: the video, the photo, and the weights.

  python3 tools/check_inputs.py                                         # the included video and the included
                                                                        # photo (and the weights, if they are there)
  python3 tools/check_inputs.py --photo TCom_Aerials0022_L.jpg          # another copy of the photo (size L or XL)
  python3 tools/check_inputs.py --video ../MH370x-Camera-Shake/out/stabilize/stabilized_cleaned.mp4

Video. PASS when its SHA-256 is that of the included video. A video that you made with the full path on another
computer usually has other bytes (docs/REPRODUCE.md, "Is it the same file?"): then the tool reads every frame and
prints NOTE when the size and the frame count are those of the included video. The included file itself must have
the right SHA-256.

Photo. The included photo is photo/TCom_Aerials0022_XL.jpg (size XL, 4500 x 2943; included with permission from
Textures.com, not under the MIT License: photo/README.md). It must have its SHA-256. A copy that you give with
--photo passes when its SHA-256 is that of one of the two known copies of Textures.com Aerials0022: size XL, or
size L (3000 x 1962, the same framing; the tools reduce XL to 3000 x 1962). A new download from Textures.com can
have other bytes: then the tool compares a 30 x 20 thumbnail of its brightness with
data/aerials0022_fingerprint.json and prints NOTE when it is the same picture.

Weights. PASS when the three files in models/lightglue_superpoint/ have the pinned SHA-256 values
(tools/fetch_model.py gets them). NOT RUN when they are not there.

The last line is PASS (no check failed; NOTE and NOT RUN do not fail) or FAIL.
"""
import argparse
import json
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
import numpy as np   # noqa: E402
import common as C   # noqa: E402


def check_video(path, default):
    if not path.exists():
        return 'FAIL', 'no file at %s' % C.rel(path)
    sha = C.sha256_file(path)
    if sha == C.VIDEO_SHA256:
        p = C.video_props(path)
        return 'PASS', 'SHA-256 %s: the included video (%d x %d, %.3f frames a second, %d frames)' % (
            sha, p['width'], p['height'], p['fps'], p['frames_header'])
    C.say('  video: SHA-256 %s is not that of the included video; reading every frame ...' % sha)
    p = C.video_props(path, count=True)
    same = (p['width'] == C.VIDEO_PROPS['width'] and p['height'] == C.VIDEO_PROPS['height']
            and abs(p['fps'] - C.VIDEO_PROPS['fps']) < 0.01 and p['frames'] == C.VIDEO_PROPS['frames'])
    desc = '%d x %d, %.3f frames a second, %d frames' % (p['width'], p['height'], p['fps'], p['frames'])
    if default:
        return 'FAIL', ('SHA-256 %s differs from %s: the included file is damaged or changed (%s). Get it again.'
                        % (sha, C.VIDEO_SHA256, desc))
    if same:
        return 'NOTE', ('other bytes than the included video (SHA-256 %s), with its size and frame count (%s). '
                        'A rebuild on another computer gives other bytes; the search can run on it.' % (sha, desc))
    return 'FAIL', 'SHA-256 %s; %s: not the size or frame count of the included video (%d x %d, %d frames)' % (
        sha, desc, C.VIDEO_PROPS['width'], C.VIDEO_PROPS['height'], C.VIDEO_PROPS['frames'])


def check_photo(path, default):
    if not path.exists():
        if default:
            return 'FAIL', ('the included photo %s is missing. Get the repository again (photo/README.md), or give '
                            'a copy of the photo with --photo' % C.rel(path))
        return 'FAIL', 'no file at %s' % C.rel(path)
    ident = C.photo_identity(path)
    known = C.PHOTO_SHA256.get(ident['sha256'])
    if default and (not known or known['size'] != 'XL'):
        return 'FAIL', ('SHA-256 %s differs from 3448b4eced725cbe8c4db279b2c071a68c43f06711cd10b59fd3e172075a890d: '
                        'the included photo is damaged or changed (%d x %d, %d bytes). Get it again.'
                        % (ident['sha256'], ident['width'], ident['height'], ident['bytes']))
    if known:
        extra = '' if known['size'] == 'L' else '; the tools reduce it to 3000 x 1962 and give places in L pixels'
        return 'PASS', 'SHA-256 %s: %s, size %s (%d x %d)%s' % (ident['sha256'], C.PHOTO_NAME, known['size'],
                                                              ident['width'], ident['height'], extra)
    fp_file = C.DATA / 'aerials0022_fingerprint.json'
    im = C.load_photo(path)
    msg = 'SHA-256 %s is not that of a known copy (%d x %d, %d bytes)' % (ident['sha256'], ident['width'],
                                                                         ident['height'], ident['bytes'])
    if not fp_file.exists():
        return 'FAIL', msg + '; data/aerials0022_fingerprint.json is missing, so the picture cannot be compared'
    ref = np.array(json.load(open(fp_file))['L_tenths'], np.float64) / 10.0
    fp = C.fingerprint(im).astype(np.float64)
    if fp.shape != ref.shape:
        return 'FAIL', msg + '; its shape (%d x %d at width 3000) is not that of the photo' % (im.shape[1], im.shape[0])
    r = float(np.corrcoef(fp.ravel(), ref.ravel())[0, 1])
    mad = float(np.abs(fp - ref).mean())
    if r > 0.995 and mad < 3.0:
        return 'NOTE', (msg + '; the same picture by its 30 x 20 thumbnail (r %.4f, mean difference %.2f gray levels). '
                        'The search can run; its numbers can differ a little from ours.' % (r, mad))
    return 'FAIL', msg + '; not the same picture by its 30 x 20 thumbnail (r %.4f, mean difference %.2f gray levels)' % (
        r, mad)


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument('--video', default=None, help='the video (default: videos/stabilized_cleaned.mp4)')
    ap.add_argument('--photo', default=None, help='a copy of the photo, size L or XL (default: the included photo, '
                                                  'photo/TCom_Aerials0022_XL.jpg)')
    ap.add_argument('--model-dir', default=None, help='folder of the weights (default: models/lightglue_superpoint)')
    a = ap.parse_args()
    results = {}

    video = Path(a.video) if a.video else C.VIDEO
    C.say('video %s' % C.rel(video))
    results['video'] = check_video(video, default=video.resolve() == C.VIDEO.resolve())
    C.say('  %s: %s' % results['video'])

    photo = Path(a.photo) if a.photo else C.PHOTO
    C.say('photo %s' % C.rel(photo))
    results['photo'] = check_photo(photo, default=photo.resolve() == C.PHOTO.resolve())
    C.say('  %s: %s' % results['photo'])

    md = Path(a.model_dir) if a.model_dir else C.MODEL_DIR
    C.say('weights %s (%s, revision %s)' % (C.rel(md), C.MODEL_REPO, C.MODEL_REVISION[:12]))
    rows = C.check_model_files(md)
    if all(sha is None for _, _, sha, _ in rows):
        results['weights'] = ('NOT RUN', 'not there. Run: python3 tools/fetch_model.py')
    elif all(ok for *_, ok in rows):
        results['weights'] = ('PASS', 'the three files have the pinned SHA-256 values')
    else:
        bad = [n for n, _, _, ok in rows if not ok]
        results['weights'] = ('FAIL', 'missing or other SHA-256: %s. Run: python3 tools/fetch_model.py' % ', '.join(bad))
    C.say('  %s: %s' % results['weights'])

    v = C.versions(full=False)
    C.say('versions: Python %s, NumPy %s, OpenCV %s, %s %s' % (v['python'], v['numpy'], v['opencv'], v['platform'],
                                                             v['machine']))
    note = C.opencv_clash_note(v)
    if note:
        C.say(note)
    fail = any(s == 'FAIL' for s, _ in results.values())
    C.say('%s (video %s, photo %s, weights %s)' % ('FAIL' if fail else 'PASS', results['video'][0],
                                                   results['photo'][0], results['weights'][0]))
    return 1 if fail else 0


if __name__ == '__main__':
    sys.exit(main())
