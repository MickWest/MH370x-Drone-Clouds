#!/usr/bin/env python3
"""Make the recolored crop of the photo, or check the crop in data/ against the photo.

The crop is the part of Textures.com Aerials0022 that the search found in the drone video: photo x 1775-2649,
y 250-469 (pixels of the L size, 3000 x 1962), 875 x 220 pixels. Its luminance is stretched (0.5 to 99.5 %) and
drawn in the palette of the drone video (purple to violet-blue). So the file is a recolored part of the photo, not
the photo. tools/check_crop.py looks for it in the included video.

  python3 tools/make_crop.py                          # the included photo, photo/TCom_Aerials0022_XL.jpg: make the
                                                      # crop in out/make_crop/ and compare it with data/aerials0022_crop.png
  python3 tools/make_crop.py --photo PATH             # the same with another copy of the photo (size L or XL) at PATH
  python3 tools/make_crop.py --write-data             # (maintainer) write data/aerials0022_crop.png and .json

The comparison uses the stretch levels of data/aerials0022_crop.json, so only the photo can make a difference. A copy
of the other size (L against XL) gives small differences of resampling. The last line is PASS or FAIL.
"""
import argparse
import sys
import time
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))     # so that "python3 -I tools/make_crop.py" also finds crop_common.py
import hashlib                    # noqa: E402
import json                       # noqa: E402
import numpy as np                # noqa: E402
import cv2                        # noqa: E402
import crop_common as K           # noqa: E402

# Limits of the comparison with data/ (blue level, 0-255). Measured on 2 December 2026: the crop in data/ (made from
# the XL copy) against the crop made from the L copy: 0.55 levels on average, 7 at most, NCC of blue 0.99912. The XL
# copy gives identical pixels.
MAX_MEAN_DIFF = 2.0
MIN_NCC = 0.995


def default_photo():
    """The included photo, photo/TCom_Aerials0022_XL.jpg."""
    return K.PHOTO


def pixels_sha256(bgr):
    """SHA-256 of the pixel values (BGR, row after row, uint8): the same for the same picture, whatever the PNG
    encoder writes."""
    return hashlib.sha256(np.ascontiguousarray(bgr, np.uint8).tobytes()).hexdigest()


def make(im_L, levels=None):
    """The recolored crop (BGR uint8), and the stretch levels (lo, hi) of the luminance."""
    x0, y0, x1, y1 = K.CROP_BOX
    lum = K.luminance(im_L[y0:y1, x0:x1].copy())
    if levels is None:
        lo, hi = (float(v) for v in np.percentile(lum, K.STRETCH_PERCENTILES))
    else:
        lo, hi = levels
    return K.recolor(lum, lo, hi), (lo, hi), lum


def record(bgr, png_path, info, levels, lum):
    x0, y0, x1, y1 = K.CROP_BOX
    return dict(
        file=png_path.name, width=int(bgr.shape[1]), height=int(bgr.shape[0]),
        sha256=K.sha256_file(png_path), pixels_sha256=pixels_sha256(bgr),
        box_L_px=dict(x0=x0, y0=y0, x1=x1, y1=y1,
                      note='pixels of the L size (3000 x 1962) of the photo; x1 and y1 are not included; crop pixel '
                           '(i, j) is photo pixel (x0 + i, y0 + j)'),
        source=dict(photo=K.PHOTO_NAME, url=K.PHOTO_URL, file=info['file'], size=info['size'], sha256=info['sha256'],
                    width=info['width'], height=info['height'],
                    reduction=info.get('reduction', 'none (the L size)')),
        recolor=dict(
            value='luminance of the photo, as OpenCV computes it for a uint8 image (0.299 R + 0.587 G + 0.114 B, '
                  'rounded)',
            stretch_percentiles=list(K.STRETCH_PERCENTILES), stretch_levels=[round(levels[0], 4), round(levels[1], 4)],
            rule='t = (luminance - lo) / (hi - lo), clipped to 0..1; blue = 82.77 + t x (239.14 - 82.77); red and '
                 'green by linear interpolation in the palette table; green below 0 set to 0; each channel rounded',
            palette=dict(blue=K.PALETTE_BRG[:, 0].tolist(), red=K.PALETTE_BRG[:, 1].tolist(),
                         green=K.PALETTE_BRG[:, 2].tolist(),
                         note='the cloud background of the drone video (frames 0-1488 of the grain-removed video): '
                              'a curve from purple to violet-blue, measured in the H.264 color planes'),
            luminance_range=[float(lum.min()), float(lum.max())]),
        made=dict(tool='tools/make_crop.py', utc=time.strftime('%Y-%m-%dT%H:%M:%SZ', time.gmtime()),
                  versions=K.versions()))


def compare(made, ref):
    """Pixel differences of two crops (BGR uint8)."""
    a = made.astype(np.float64)
    b = ref.astype(np.float64)
    d = np.abs(a - b)
    ab, bb = a[..., 0].ravel() - a[..., 0].mean(), b[..., 0].ravel() - b[..., 0].mean()
    r = float((ab * bb).sum() / np.sqrt((ab * ab).sum() * (bb * bb).sum()))
    return dict(identical=bool((d == 0).all()), mean_abs_diff_blue=round(float(d[..., 0].mean()), 4),
                max_abs_diff=int(d.max()), ncc_blue=round(r, 6))


def main():
    ap = argparse.ArgumentParser(description='Make the recolored crop of Aerials0022 from the photo, '
                                             'and compare it with data/aerials0022_crop.png.',
                                 formatter_class=argparse.ArgumentDefaultsHelpFormatter)
    ap.add_argument('--photo', default=None, help='a copy of the photo, size L or XL (default: the included photo, '
                                                  'photo/TCom_Aerials0022_XL.jpg)')
    ap.add_argument('--out', default=None, help='output folder (default: out/make_crop)')
    ap.add_argument('--write-data', action='store_true',
                    help='(maintainer) write data/aerials0022_crop.png and .json, with new stretch levels')
    a = ap.parse_args()
    t0 = time.time()
    photo = Path(a.photo) if a.photo else default_photo()
    if photo is None or not photo.exists():
        if a.photo:
            K.say('No file at %s. Give the path of a copy of %s (size L or XL) with --photo.' % (a.photo, K.PHOTO_NAME))
        else:
            K.say('The included photo %s is missing. Get the repository again (photo/README.md), or give the path of '
                  'a copy of %s (size L or XL) with --photo.' % (K.rel(photo), K.PHOTO_NAME))
        K.say('FAIL: no photo')
        return 1
    K.say('make_crop: photo %s' % K.rel(photo))
    try:
        im_L, info = K.photo_at_L(photo)
    except ValueError as e:
        K.say(str(e))
        K.say('FAIL: photo size')
        return 1
    K.say('photo: %d x %d, SHA-256 %s (%s)%s' % (
        info['width'], info['height'], info['sha256'],
        ('a known copy of %s, size %s' % (K.PHOTO_NAME, info['size'])) if info['known_copy']
        else 'NOT a known copy: the crop can differ', '; reduced to 3000 x 1962 (INTER_AREA)' if 'reduction' in info
        else ''))
    x0, y0, x1, y1 = K.CROP_BOX
    K.say('crop: photo x %d-%d, y %d-%d (L pixels): %d x %d' % (x0, x1 - 1, y0, y1 - 1, x1 - x0, y1 - y0))

    if a.write_data:
        if not info['known_copy']:
            K.say('--write-data needs a known copy of the photo (SHA-256 of the L or XL file).')
            K.say('FAIL: photo')
            return 1
        bgr, levels, lum = make(im_L)
        K.DATA.mkdir(parents=True, exist_ok=True)
        old = K.CROP_PNG.exists()
        cv2.imwrite(str(K.CROP_PNG), bgr, [cv2.IMWRITE_PNG_COMPRESSION, 9])
        rec = record(bgr, K.CROP_PNG, info, levels, lum)
        K.write_json(K.CROP_JSON, rec)
        K.say('stretch levels of the luminance: %.2f to %.2f (percentiles %.1f and %.1f)' % (
            levels[0], levels[1], *K.STRETCH_PERCENTILES))
        K.say('%s %s (%d bytes, SHA-256 %s) and %s' % ('replaced' if old else 'wrote', K.rel(K.CROP_PNG),
                                                        K.CROP_PNG.stat().st_size, rec['sha256'], K.rel(K.CROP_JSON)))
        K.say('versions: %s' % K.versions_line(rec['made']['versions']))
        K.say('time: %.1f s' % (time.time() - t0))
        K.say('PASS')
        return 0

    if not K.CROP_JSON.exists() or not K.CROP_PNG.exists():
        K.say('data/aerials0022_crop.png or its record is missing: nothing to compare with.')
        K.say('FAIL: no crop in data/')
        return 1
    try:
        ref, rec = K.load_crop()
    except (ValueError, OSError) as e:
        K.say(str(e))
        K.say('FAIL: the crop in data/ does not agree with its record')
        return 1
    bgr, levels, lum = make(im_L, tuple(rec['recolor']['stretch_levels']))
    out = Path(a.out) if a.out else K.OUT / 'make_crop'
    out.mkdir(parents=True, exist_ok=True)
    png = out / K.CROP_PNG.name
    cv2.imwrite(str(png), bgr, [cv2.IMWRITE_PNG_COMPRESSION, 9])
    res = record(bgr, png, info, levels, lum)
    cmp = compare(bgr, ref)
    res['comparison_with_data'] = dict(cmp, data_made_from=rec['source']['size'],
                                       limits=dict(max_mean_abs_diff_blue=MAX_MEAN_DIFF, min_ncc_blue=MIN_NCC))
    ok = cmp['identical'] or (cmp['mean_abs_diff_blue'] <= MAX_MEAN_DIFF and cmp['ncc_blue'] >= MIN_NCC)
    res['comparison_with_data']['result'] = 'PASS' if ok else 'FAIL'
    K.write_json(out / 'aerials0022_crop.json', res)
    K.say('the crop in data/ was made from the %s copy; this copy is %s' % (rec['source']['size'], info['size']))
    K.say('this crop against data/aerials0022_crop.png: %s; blue: mean difference %.2f levels, largest difference '
          '%d, NCC %.5f (limits: mean at most %.1f, NCC at least %.3f)' % (
              'identical pixels' if cmp['identical'] else 'not identical', cmp['mean_abs_diff_blue'],
              cmp['max_abs_diff'], cmp['ncc_blue'], MAX_MEAN_DIFF, MIN_NCC))
    K.say('wrote %s and %s (run outputs; they show pixels of the photo, so LICENSE exception 3 covers them)' % (
        K.rel(png), K.rel(out / 'aerials0022_crop.json')))
    K.say('versions: %s' % K.versions_line(res['made']['versions']))
    K.say('time: %.1f s' % (time.time() - t0))
    K.say('PASS: the crop in data/ is this part of the photo, recolored' if ok else
          'FAIL: the crop in data/ is not this part of the photo')
    return 0 if ok else 1


if __name__ == '__main__':
    sys.exit(main())
