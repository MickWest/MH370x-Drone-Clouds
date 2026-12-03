#!/usr/bin/env python3
"""Check the dated records of docs/PROVENANCE.md: fetch each one from the web archive, and test it.

  python3 tools/check_provenance.py                 # every record (about 2 minutes; it waits between requests)
  python3 tools/check_provenance.py --only A1 E4    # some records
  python3 tools/check_provenance.py --list          # the records, their addresses and expected values; no network
  python3 tools/check_provenance.py --out DIR       # write the fetched files and the report to DIR (default out/provenance)

For each record the tool fetches the bytes that the archive received (the "id_" form of a Wayback Machine address, or a
byte range of a Common Crawl file), saves them with the response headers, and tests:
  status    HTTP 200 (206 for a byte range), and not the Wayback Machine's "Temporarily Offline" page
  time      the Memento-Datetime header is the capture time of docs/PROVENANCE.md
  digest    the SHA-1 of the bytes, in base 32, is the archive's digest (the digest of the archive's own index)
  sha256    the SHA-256 of the bytes, as docs/PROVENANCE.md gives it
  text      the words that the record must hold (a date, a file name, a title)
  pixels    for an image of the photo, a comparison with the included photo, photo/TCom_Aerials0022_XL.jpg:
            - A1 and A3 (the stock site's thumbnail): the method of "The pixel check" in docs/PROVENANCE.md (the photo
              reduced to the thumbnail's size, fine detail only, NCC) at the same frame, against the photo mirrored
            - E3 and E4 (the Flaris picture, which uses the photo mirrored): RootSIFT points (SIFT, contrast threshold
              0.01, on a CLAHE image), ratio 0.8, a similarity fit by RANSAC (4 pixels of the archived image), the photo
              at 1, 1/2, 1/4 and 1/8 of its size; the count of point pairs that agree with one placement of the photo
              mirrored, against the photo as it is; and where the cloud group of the drone video (XL x 2663-3975,
              y 375-705) falls in the archived image (E4 shows it; E3 shows only the sea of the photo)

            - F4 (the author's screenshot of the music video, figures/cypress_hill_vimeo_screenshot.jpg; no network):
              the same method; the photo as it is must win, and the cloud group must be in the picture

The tool follows no redirect. When the archive cannot serve a capture, it sends a redirect to another capture (for
example a 503 page): that counts as NOT REACHED, not as a pass. F1 has a second capture, F1b (11 May 2012), with the
same text; each is tested on its own.

One line for each record: PASS, FAIL, or NOT REACHED (the host did not answer, answered "Temporarily Offline" or
redirected, twice; that is not a failure of the record). The last line counts them. Exit status 1 if a record fails;
2 if none failed but some were not reached (0 with --not-reached-ok, which the GitHub workflow uses); 0 if all passed.
The report (report.json) holds every measured value.

Automated fetches can fail where a person with a browser succeeds: the Wayback Machine sometimes answers automated
requests with "Temporarily Offline", HTTP 429 or 503, or a redirect to another capture, and the web-fetch tools of AI
agents and sandboxes often cannot reach these hosts at all. Manual steps for every record, with a browser and no
program: docs/VERIFY.md, "When an automated fetch fails".

Network: web.archive.org and data.commoncrawl.org, one request every 5 seconds, a second try after 60 seconds on HTTP
429 or 5xx, a redirect, or "Temporarily Offline". The tool sends a plain User-Agent and nothing else about you.
Needs numpy and opencv-python-headless (requirements.txt); no weights.
"""
import argparse
import base64
import email.utils
import gzip
import hashlib
import sys
import time
import urllib.error
import urllib.request
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
import numpy as np   # noqa: E402
import cv2           # noqa: E402
import common as C   # noqa: E402

UA = 'MH370x-Drone-Clouds check_provenance.py (https://github.com/MickWest/MH370x-Drone-Clouds)'
WB = 'https://web.archive.org/web/%sid_/%s'
GROUP_BOX_XL = (2663, 375, 3975, 705)   # the cloud group of the drone video, in pixels of the XL photo (not mirrored)

# The records of docs/PROVENANCE.md. 'time' is the capture time (UTC), 'digest' the archive's SHA-1 in base 32.
RECORDS = [
    dict(id='A1', what="the stock site's thumbnail of the photo, then named Skies0348 (20 October 2010)",
         url=WB % ('20101020160835', 'http://cgtextures.com/thumbnails/textures/skies/Skies0348_thumblarge.jpg'),
         time='2010-10-20 16:08:35', digest='OBWQUKYOM4LN2QJERBPHNJ3ZPTO7BQRK', bytes=4256,
         sha256='cd117186690e5b9c0ad36b0b45e6527ca78fb0b50974e08c88c85d274a56cafb', pixels='thumbnail'),
    dict(id='A3', what='the same thumbnail under its present name Aerials0022 (14 February 2014)',
         url=WB % ('20140214004135', 'http://cgtextures.com/thumbnails/textures/Landscapes/Aerials/Aerials0022_thumblarge.jpg'),
         time='2014-02-14 00:41:35', digest='OBWQUKYOM4LN2QJERBPHNJ3ZPTO7BQRK', bytes=4256,
         sha256='cd117186690e5b9c0ad36b0b45e6527ca78fb0b50974e08c88c85d274a56cafb', pixels='thumbnail'),
    dict(id='B1', what="the site's start page with the news item of 19 August 2010",
         url=WB % ('20100821043251', 'http://www.cgtextures.com:80/textures.php?'),
         time='2010-08-21 04:32:51', digest='K37SFDY4JFYIM4QSPQSFVOVZ7NBVLBRE', text=['Cloud photos by Jonas']),
    dict(id='B2', what='a list page of 2010 with item 53163 and the thumbnail address of A1',
         url=WB % ('20101020154603', 'http://cgtextures.com/textures.php?t=browse&q=1345'),
         time='2010-10-20 15:46:03', digest='KMDXZLCR5MWYL3RN4IOWYNJT2NRLS24S', text=['Skies0348_thumblarge.jpg', '53163']),
    dict(id='B3', what='the item page of 25 May 2013 in Common Crawl (one record of a WARC file, by byte range)',
         url='https://data.commoncrawl.org/crawl-data/CC-MAIN-2013-20/segments/1368705618968/warc/'
             'CC-MAIN-20130516120018-00095-ip-10-60-113-184.ec2.internal.warc.gz',
         range='393558828-393561436', bytes=2609,
         sha256='c0618373d9d5f33c465f06573fac4b4d0fe89cf73fb6be21fd8ddf7b1c37f51d', gzip=True,
         text=['WARC-Date: 2013-05-25T07:21:31Z', 'Aerials0022 (Texture: #53163)', 'Jonas De Ro', '4500x2943']),
    dict(id='B4', what='a list page of 2013 with item 53163 and the thumbnail address of A3',
         url=WB % ('20130906180343', 'http://cgtextures.com/textures.php?t=browse&q=78279'),
         time='2013-09-06 18:03:43', digest='DHMZNIS34XMC5JGWG6TEDFJGXXFATH3R', text=['Aerials0022_thumblarge.jpg', '53163']),
    dict(id='C1', what="the designer's Flickr photostream of 1 September 2011, which names the DAME image file",
         url=WB % ('20110901162709', 'http://www.flickr.com:80/photos/graphics_designed/'),
         time='2011-09-01 16:27:09', digest='P4HKKO27RXLNE43XT6BLNQCJMPZUNJMO', text=['5980635381_35a1e54d34_s.jpg']),
    dict(id='E3', what='a crop of the Flaris illustration (12 December 2013): the photo mirrored, its sea only',
         url=WB % ('20131212224215', 'http://www.flaris.pl/wp-content/uploads/2013/08/IMG_6888__.jpg'),
         time='2013-12-12 22:42:15', digest='2NNVPYEC6OKKTEMC5LTYSZUKQN7XJEYB', bytes=108199,
         sha256='a2cf68740de5a91661f8ada86c1e3c32d55f624a514dbef01d98821d5ddb8d50', pixels='mirrored', group=False),
    dict(id='E4', what='a Newsweek Polska thumbnail of the Flaris illustration (22 June 2013): the whole photo, mirrored',
         url=WB % ('20130622043921', 'http://www.newsweek.pl/bins/Media/Pictures/b2/b22b/b22b499d488b44f09db0feeb72efd51a_thb11.jpg'),
         time='2013-06-22 04:39:21', digest='NZK55Q3VBOWAG6YHWDJNCW2I4RATFG3N', bytes=8195,
         sha256='2d3ade6e5f54547adfc6a33f64ba6e61fdb6a872654dc4bcec00d041416b38c5', pixels='mirrored', group=True,
         headers={'x-archive-orig-last-modified': 'Fri, 21 Jun 2013 15:09:48 GMT'}),
    dict(id='F1', what='the Vimeo page of the music video "Roll It, Light It" (captured 5 April 2012)',
         url=WB % ('20120405074335', 'http://vimeo.com:80/32132847'),
         time='2012-04-05 07:43:35', digest='NQXKJFJJJD7EEO2WJYDVDAMZFPPI4O4T',
         sha256='82c6439e57ce6500ee027be0dbed4888b662ddce28b1a75c4c6ef7a0a1a2f6ce',
         text=['Uploaded Tue November 15, 2011', '<strong>1920x1080</strong>', '<strong>1562.75MB</strong>',
               'Cypress Hill and Rusko - Roll it, light it']),
    dict(id='F1b', what='the same Vimeo page, a second capture (11 May 2012), for when the archive cannot serve F1',
         url=WB % ('20120511032351', 'http://vimeo.com/32132847'),
         time='2012-05-11 03:23:51', digest='BWER62HSHFKPRF4DXX54XIVCND5WXDLV',
         sha256='04aea4db443fb4951845e4e15c96369ea4fd2a41ec2b04ef9137725532ed0a69',
         text=['Uploaded Tue November 15, 2011', '<strong>1920x1080</strong>', '<strong>1562.75MB</strong>',
               'Cypress Hill and Rusko - Roll it, light it']),
    dict(id='F2', what='the YouTube page of the music video (captured 22 February 2012)',
         url=WB % ('20120222174302', 'http://www.youtube.com/watch?v=iX9MG86lg44&gl=US&hl=en'),
         time='2012-02-22 17:43:02', digest='W2QM7UP2TJXD3BVC5VPFYBDZBMI4LCXW',
         sha256='684cc8fb9ccbf8f82da3bc1fb6fca9e34e9649cf03db4c7d70b4248223281d76',
         text=['CypressHillVideo</a> on <span id="eow-date" class="watch-video-date" >Feb 21, 2012', 'Directed by: Jodeb']),
    dict(id='F4', what="the author's screenshot of the music video's shot on Vimeo (3 December 2026; in this repository)",
         file='figures/cypress_hill_vimeo_screenshot.jpg', bytes=209398,
         sha256='d8c806d904a78c6cdcaee711ec2460cc1847792036d515239757dcaf88c3daf0', pixels='as_is', group=True),
]

# Pass rules of the pixel checks (our values are in docs/EXPECTED.md, "The dated records").
THUMB_MIN_NCC, THUMB_MAX_MIRRORED = 0.80, 0.30
MATCH_MIN_PAIRS, MATCH_MIN_RATIO = 15, 3.0
REF_SCALES = (1.0, 0.5, 0.25, 0.125)


class NoRedirect(urllib.request.HTTPRedirectHandler):
    def redirect_request(self, req, fp, code, msg, headers, newurl):
        return None   # urllib then raises HTTPError with the 3xx code


OPENER = urllib.request.build_opener(NoRedirect)


def fetch(rec, wait_retry):
    """(status, headers dict with lower-case keys, body bytes, note). status None = not reached."""
    note = ''
    for attempt in (1, 2):
        req = urllib.request.Request(rec['url'], headers={'User-Agent': UA})
        if rec.get('range'):
            req.add_header('Range', 'bytes=' + rec['range'])
        try:
            with OPENER.open(req, timeout=120) as r:
                status, headers, body = r.status, {k.lower(): v for k, v in r.headers.items()}, r.read()
        except urllib.error.HTTPError as e:
            status, headers, body = e.code, {k.lower(): v for k, v in (e.headers or {}).items()}, e.read() or b''
        except Exception as e:  # no answer
            status, headers, body = None, {}, b''
            note = '%s: %s' % (type(e).__name__, str(e)[:120])
        offline = b'Temporarily Offline' in body[:4000] and b'Internet Archive' in body[:4000]
        if status in (200, 206) and not offline:
            return status, headers, body, ''
        if offline:
            note = 'the archive answered "Temporarily Offline"'
        elif status is not None and 300 <= status < 400:
            note = 'HTTP %d: the archive redirected to %s (%s)' % (
                status, headers.get('location', '?'), headers.get('x-archive-redirect-reason', 'no reason given'))
        elif status is not None:
            note = 'HTTP %d' % status
        transient = status is None or offline or status == 429 or status >= 500 or 300 <= status < 400
        if attempt == 1 and transient:
            C.say('   %s: %s; trying again in %d s' % (rec['id'], note, wait_retry))
            time.sleep(wait_retry)
            continue
        return (None if transient else status), headers, body, note
    return None, {}, b'', note


def b32sha1(b):
    return base64.b32encode(hashlib.sha1(b).digest()).decode()


def memento_utc(headers):
    m = headers.get('memento-datetime')
    if not m:
        return None
    return time.strftime('%Y-%m-%d %H:%M:%S', email.utils.parsedate(m))


# ----------------------------------------------------------------------------------------------------
# Pixel checks
# ----------------------------------------------------------------------------------------------------

def fine_detail(gray, sigma=3.0):
    g = gray.astype(np.float32)
    return g - cv2.GaussianBlur(g, (0, 0), sigma)


def ncc(a, b):
    a = a - a.mean()
    b = b - b.mean()
    return float((a * b).sum() / (np.sqrt((a * a).sum() * (b * b).sum()) + 1e-9))


def thumbnail_check(img, photo, rec):
    """The method of docs/PROVENANCE.md, 'The pixel check': the photo reduced to the thumbnail's size by averaging,
    gray, each image minus a Gaussian blur of 3 pixels, NCC at the same frame and with the photo mirrored."""
    h, w = img.shape
    small = cv2.resize(photo, (w, h), interpolation=cv2.INTER_AREA)
    t = fine_detail(img)
    same = ncc(t, fine_detail(small))
    mirrored = ncc(t, fine_detail(cv2.flip(small, 1)))
    ok = same >= THUMB_MIN_NCC and mirrored <= THUMB_MAX_MIRRORED
    return ok, 'NCC %.3f at the same frame, %.3f with the photo mirrored' % (same, mirrored), \
        dict(ncc_same_frame=round(same, 4), ncc_mirrored=round(mirrored, 4))


CLAHE = cv2.createCLAHE(clipLimit=2.0, tileGridSize=(8, 8))


def rootsift(gray):
    kp, d = cv2.SIFT_create(contrastThreshold=0.01).detectAndCompute(CLAHE.apply(gray), None)
    if d is None or len(kp) < 4:
        return np.zeros((0, 2), np.float32), np.zeros((0, 128), np.float32)
    d = d.astype(np.float32)
    d = np.sqrt(d / (d.sum(1, keepdims=True) + 1e-7))
    return np.float32([k.pt for k in kp]), d


def fit_similarity(ref, cand):
    """Ratio-test matches (archived image -> photo; one per photo point; exact nearest neighbours), then a similarity
    photo -> archived image by RANSAC, 4 pixels of the archived image. (inliers, 2x3 matrix or None)."""
    (rp, rd), (cp, cd) = ref, cand
    if len(rd) < 2 or len(cd) < 2:
        return 0, None
    best = {}
    for pair in cv2.BFMatcher(cv2.NORM_L2).knnMatch(cd, rd, k=2):
        if len(pair) == 2 and pair[0].distance < 0.8 * pair[1].distance:
            j = pair[0].trainIdx
            if j not in best or pair[0].distance < best[j][1]:
                best[j] = (pair[0].queryIdx, pair[0].distance)
    if len(best) < 4:
        return 0, None
    ridx = np.array(list(best))
    cidx = np.array([best[j][0] for j in ridx])
    cv2.setRNGSeed(0)
    M, mask = cv2.estimateAffinePartial2D(rp[ridx], cp[cidx], method=cv2.RANSAC, ransacReprojThreshold=4.0,
                                          maxIters=20000, confidence=0.999, refineIters=10)
    if M is None or mask is None:
        return 0, None
    return int(mask.sum()), M


def photo_features(photo, mirrored, scale):
    """RootSIFT of the photo (mirrored or not) at a scale; coordinates in full-size pixels of that orientation."""
    img = cv2.flip(photo, 1) if mirrored else photo
    h, w = img.shape
    if scale != 1.0:
        img = cv2.resize(img, (round(w * scale), round(h * scale)), interpolation=cv2.INTER_AREA)
    xy, d = rootsift(img)
    xy = (xy + 0.5) * np.float32([w / img.shape[1], h / img.shape[0]]) - 0.5
    return xy, d


def group_coverage(M, mirrored, photo_w, shape):
    """The share of the cloud-group box (projected into the archived image) that lies inside the image."""
    x0, y0, x1, y1 = GROUP_BOX_XL
    if mirrored:
        x0, x1 = photo_w - 1 - x1, photo_w - 1 - x0
    corners = np.float32([[x0, y0], [x1, y0], [x1, y1], [x0, y1]])
    proj = corners @ M[:, :2].T + M[:, 2]
    h, w = shape
    xs = np.linspace(proj[:, 0].min(), proj[:, 0].max(), 41)
    ys = np.linspace(proj[:, 1].min(), proj[:, 1].max(), 41)
    gx, gy = np.meshgrid(xs, ys)
    inside = ((gx >= 0) & (gx < w) & (gy >= 0) & (gy < h)).mean()
    return float(inside), proj


def photo_match(img, photo, rec):
    """The method of the case's archived-image check: both orientations of the photo at 1, 1/2, 1/4 and 1/8 of its
    size, the archived image doubled when its long side is below 700 pixels; the best scale of each orientation.
    rec['pixels'] names the orientation that must win: 'mirrored' or 'as_is'."""
    h, w = img.shape
    up = 2.0 if max(h, w) < 700 else 1.0
    cimg = cv2.resize(img, (round(w * up), round(h * up)), interpolation=cv2.INTER_CUBIC) if up != 1.0 else img
    cxy, cd = rootsift(cimg)
    cxy = (cxy + 0.5) / up - 0.5
    res = {}
    for mirrored in (True, False):
        best = (0, None, None)
        for s in REF_SCALES:
            n, M = fit_similarity(photo_features(photo, mirrored, s), (cxy, cd))
            if n > best[0]:
                best = (n, M, s)
        res[mirrored] = best
    want = rec['pixels'] == 'mirrored'
    mir, asis = res[True][0], res[False][0]
    good, other = (mir, asis) if want else (asis, mir)
    values = dict(pairs_mirrored=mir, pairs_as_is=asis, photo_scale_used=res[want][2])
    ok = good >= MATCH_MIN_PAIRS and good >= MATCH_MIN_RATIO * max(1, other)
    text = '%d point pairs with the photo mirrored, %d with the photo as it is' % (mir, asis)
    if res[want][1] is not None and 'group' in rec:
        M = res[want][1]
        frac, proj = group_coverage(M, want, photo.shape[1], img.shape)
        scale = float(np.hypot(M[0, 0], M[1, 0]))
        values.update(archived_px_per_photo_px=round(scale, 5), group_box_inside=round(frac, 3),
                      group_box_in_archived_px=proj.round(1).tolist())
        shows = frac >= 0.95
        text += '; the cloud group is %d %% inside the image (%s)' % (
            round(100 * frac), 'shown' if shows else 'not shown')
        ok = ok and (shows == rec['group'])
    return ok, text, values


def check(rec, headers, body, photo):
    tests, values, bad = [], {}, []
    values['bytes'] = len(body)
    if rec.get('time'):
        got = memento_utc(headers)
        values['memento_utc'] = got
        (tests if got == rec['time'] else bad).append('time %s' % got)
    if rec.get('digest'):
        got = b32sha1(body)
        values['sha1_base32'] = got
        (tests if got == rec['digest'] else bad).append('digest %s' % got)
    if rec.get('sha256'):
        got = hashlib.sha256(body).hexdigest()
        values['sha256'] = got
        (tests if got == rec['sha256'] else bad).append('SHA-256 %s' % got)
    if rec.get('bytes'):
        (tests if len(body) == rec['bytes'] else bad).append('%d bytes' % len(body))
    for k, v in rec.get('headers', {}).items():
        got = headers.get(k)
        (tests if got == v else bad).append('%s: %s' % (k, got))
    if rec.get('text'):
        page = gzip.decompress(body) if rec.get('gzip') else body
        page = page.decode('utf-8', 'replace')
        found = [t for t in rec['text'] if t in page]
        values['text_found'] = found
        missing = [t for t in rec['text'] if t not in page]
        (bad if missing else tests).append('text %d of %d%s' % (len(found), len(rec['text']),
                                                                 ' (missing: %s)' % '; '.join(missing) if missing else ''))
    if rec.get('pixels'):
        img = cv2.imdecode(np.frombuffer(body, np.uint8), cv2.IMREAD_GRAYSCALE)
        if img is None:
            bad.append('the image does not decode')
        else:
            values['size'] = [int(img.shape[1]), int(img.shape[0])]
            fn = thumbnail_check if rec['pixels'] == 'thumbnail' else photo_match
            ok, text, v = fn(img, photo, rec)
            values.update(v)
            (tests if ok else bad).append('%d x %d pixels; %s' % (img.shape[1], img.shape[0], text))
    return ('FAIL' if bad else 'PASS'), tests, bad, values


def main():
    ap = argparse.ArgumentParser(description=__doc__.split('\n\n')[0], epilog=__doc__,
                                 formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument('--only', nargs='+', help='record IDs, for example A1 E4')
    ap.add_argument('--out', default=str(C.OUT / 'provenance'))
    ap.add_argument('--list', action='store_true', help='print the records and their expected values; no network')
    ap.add_argument('--wait', type=float, default=5.0, help='seconds between requests (default 5)')
    ap.add_argument('--retry-wait', type=float, default=60.0, help='seconds before the second try (default 60)')
    ap.add_argument('--not-reached-ok', action='store_true',
                    help='exit 0 when no record failed, also if some were not reached (for the GitHub workflow)')
    ap.add_argument('--markdown', default=None, help='also append a Markdown table to this file (the workflow '
                    'passes $GITHUB_STEP_SUMMARY)')
    a = ap.parse_args()
    recs = [r for r in RECORDS if not a.only or r['id'] in a.only]
    if a.only and len(recs) != len(set(a.only)):
        sys.exit('unknown record ID; the records are %s' % ' '.join(r['id'] for r in RECORDS))
    if a.list:
        for r in recs:
            C.say('%s  %s\n     %s%s' % (r['id'], r['what'], r.get('url') or r['file'],
                                         '  bytes ' + r['range'] if r.get('range') else ''))
            for k in ('time', 'digest', 'sha256', 'bytes', 'text', 'headers', 'pixels', 'group'):
                if k in r:
                    C.say('     %-7s %s' % (k, r[k]))
        return 0
    out = Path(a.out)
    out.mkdir(parents=True, exist_ok=True)
    photo = cv2.imread(str(C.PHOTO), cv2.IMREAD_GRAYSCALE)
    if photo is None:
        sys.exit('the included photo %s is missing' % C.rel(C.PHOTO))
    report = dict(tool='tools/check_provenance.py', utc=time.strftime('%Y-%m-%dT%H:%M:%SZ', time.gmtime()),
                  versions=C.versions(full=False), records=[])
    counts = {'PASS': 0, 'FAIL': 0, 'NOT REACHED': 0}
    fetched = 0
    for rec in recs:
        if rec.get('file'):   # a file of this repository: no network
            status, headers, body, note = 200, {}, (C.ROOT / rec['file']).read_bytes(), ''
        else:
            if fetched:
                time.sleep(a.wait)
            fetched += 1
            status, headers, body, note = fetch(rec, a.retry_wait)
        row = dict(id=rec['id'], what=rec['what'], url=rec.get('url'), file=rec.get('file'))
        if status is None:
            verdict, tests, bad, values = 'NOT REACHED', [], [note or 'no answer'], {}
        elif status not in (200, 206):
            verdict, tests, bad, values = 'FAIL', [], [note], {}
        else:
            if not rec.get('file'):
                ext = '.warc.gz' if rec.get('gzip') else ('.jpg' if rec.get('pixels') else '.html')
                (out / (rec['id'] + ext)).write_bytes(body)
                (out / (rec['id'] + '.headers.txt')).write_text(
                    ''.join('%s: %s\n' % kv for kv in sorted(headers.items())))
            verdict, tests, bad, values = check(rec, headers, body, photo)
        counts[verdict] += 1
        row.update(verdict=verdict, passed=tests, failed=bad, values=values)
        report['records'].append(row)
        C.say('%-11s %-3s  %s' % (verdict, rec['id'], rec['what']))
        for t in tests:
            C.say('                 ok  %s' % t)
        for t in bad:
            C.say('                 %s  %s' % ('NO' if verdict == 'FAIL' else '--', t))
    report['counts'] = counts
    C.write_json(out / 'report.json', report)
    if a.markdown:
        with open(a.markdown, 'a') as f:
            f.write('### The dated records (tools/check_provenance.py)\n\n| Record | Result | What | Notes |\n|---|---|---|---|\n')
            for row in report['records']:
                f.write('| %s | %s | %s | %s |\n' % (row['id'], row['verdict'], row['what'].replace('|', '/'),
                                                    '; '.join(row['failed'] or [row['passed'][-1] if row['passed'] else ''])
                                                    .replace('|', '/')))
            f.write('\n%d PASS, %d FAIL, %d NOT REACHED\n\n' % (counts['PASS'], counts['FAIL'], counts['NOT REACHED']))
    C.say('')
    C.say('records: %d PASS, %d FAIL, %d NOT REACHED (report: %s)' % (counts['PASS'], counts['FAIL'],
                                                                         counts['NOT REACHED'], C.rel(out / 'report.json')))
    if counts['FAIL']:
        C.say('FAIL')
        return 1
    if counts['NOT REACHED']:
        C.say('NOT REACHED: the archive did not serve these records to this program. That is common for automated '
              'requests (and for the web tools of AI agents), and it says nothing against the record. Run the tool '
              'again later with --only and the IDs above, or check them by hand in a browser: docs/VERIFY.md, '
              '"When an automated fetch fails".')
        return 0 if a.not_reached_ok else 2
    C.say('PASS')
    return 0


if __name__ == '__main__':
    sys.exit(main())
