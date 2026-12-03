# Verify it: each claim, the check, and what it needs

This page is for anyone who wants to check this repository without help from its authors: a person, or an AI agent.
For each claim of the [README](../README.md) it gives the command or the manual step that checks it, the value to
expect, and the kind of check. Some numbers cannot be checked from this repository; the table says which, and why.

## Start here

Three commands check most of the claims. Run them from the repository folder, after the install of
[`REPRODUCE.md`](REPRODUCE.md#install).

```bash
bash tools/run.sh                  # the inputs, the weights, the crop check, the crop, the search of the photo,
                                   # and the comparison with our values (about 4-6 minutes; "PASS: every step")
python3 tools/check_provenance.py  # the dated records: fetched from the web archives and tested (about 2 minutes)
python3 tools/find_match.py --all-frames   # the search over the whole video, every 8th frame (about 3.5 minutes)
```

Then, to check that the figures are drawn from the recorded numbers:

```bash
MPLCONFIGDIR=out/scratch/mpl python3 tools/make_figures.py --out out/figs
MPLCONFIGDIR=out/scratch/mpl python3 tools/make_diagrams.py --out out/diagrams
for f in fig1_frames_and_photo fig2_where_in_photo fig3_context fig4_scores fig5_dense_check fig6_timeline; do
  cmp -s figures/$f.png out/figs/$f.png && echo "same: $f" || echo "DIFFERENT: $f"; done
for f in diagram1_blind_search diagram2_layers; do
  cmp -s figures/$f.png out/diagrams/$f.png && echo "same: $f" || echo "DIFFERENT: $f"; done
```

With the versions of `requirements.txt` the figures came out byte for byte the same in our run and in an outside check
(a fresh clone, on the same computer). Another version of matplotlib can give other bytes; the numbers in
`figures/figures_manifest.json` then tell.

**What the checks need.**

- Python 3.11 with the packages of `requirements.txt`; about 10 GB of free memory for the first search of the photo
  (later runs about 2.3 GB).
- Network: `pypi.org` and `download.pytorch.org` (the install), `huggingface.co` and the download hosts that it
  names (the weights, once), `web.archive.org` and `data.commoncrawl.org` (the dated records).
- Every file that the tools write stays inside the repository folder: `out/` and `models/`. `tools/fetch_model.py` also
  keeps the files of huggingface_hub in `models/.hf_home/` (unless `HF_HOME` is set), so the tools also run where only
  the repository folder is writable, as in the sandbox of an AI agent.

## The kinds of check

| Kind | Meaning |
|---|---|
| **Tool** | A tool of this repository computes the value again from the included files, and compares it with our value. |
| **Archive** | `tools/check_provenance.py` fetches the record from a public archive and tests its time, digest, SHA-256, text and pixels. A person can check it by hand ([below](#when-an-automated-fetch-fails)). |
| **Record** | The value comes from a record of the first search in `data/figure_inputs.json`. A tool reads it and draws it, but no tool of this repository computes it again: the code of the first search and the control photos are not here. |
| **Not here** | This repository cannot check it: the material is not included. The row says what is missing. |

## The claims

| Claim (README) | Check | Expected | Kind |
|---|---|---|---|
| The included video and photo are the files of this work | `bash tools/run.sh`, step 1 | SHA-256 of both as in [`EXPECTED.md`](EXPECTED.md#step-1-check-the-inputs) | Tool |
| Frames 280-416 match the recolored crop of the photo; the crop mirrored, inverted, moved, and the later frames do not | step 3 (`tools/check_crop.py`); also the GitHub workflow | 32 of 35 frames; best 35.14; controls 2.02, 3.03, 1.21 (limit 10); moved NCC at most 0.243 | Tool |
| The crop is this part of the photo | step 4 (`tools/make_crop.py`) | identical pixels | Tool |
| A blind search finds the cloud group | step 5 (`tools/find_match.py`) | best 21.84 (frame 296); 15 frames at one place, x 2288, y 372; 16 of 18 frames on the group; largest score off the group 1.81 | Tool |
| The README's 26.8 and 13 images at one place | the records of the first search: `data/figure_inputs.json`, key `scores.photo` | 26.804 and 13 | Record. The tool above is a port of that search on the included video; it gives 21.84 and 15 |
| Nothing else in the video matches (METHOD claim C2) | `tools/find_match.py --all-frames` | 21.84; 18 frames at one place; 20 of 187 frames on the group; nothing else above 1.81 | Tool |
| 20 control photos score far lower (README: at most 3.73) | the scores of each control photo: [`EXPECTED.md`](EXPECTED.md#the-control-photos) (first search) and the 20 runs of `tools/find_match.py` (largest 2.03) | | Not here: the control photos are not included ([`SOURCES.md`](SOURCES.md#the-control-photos-not-in-this-repository)). Run the tool on control photos of your own: `tools/find_match.py --photo <file> --band textured` |
| A second method agrees: 0.83-0.95 at the place, 0.58-0.66 for the best control photo | `data/figure_inputs.json`, key `t7` | in single frames (17 sampled, 280-416) 0.75-0.93 at the place against 0.48-0.78 for the best control photo; the photo first of 21 in each frame | Record |
| Not mirrored, normal polarity | step 5 (the form of each frame: `Lpn` or `Bpn`); step 3 (the mirrored and inverted crop fail) | | Tool |
| Enlarged from about 1.3 to about 5.2 | step 3 | 1.33-5.19 video pixels for each pixel of the photo's L size | Tool |
| The match video: a measured placement in every frame of 232-447 except 233 and 236 | `python3 tools/make_match_video.py` | 216 frames, 214 pass the check; the run prints how far its maps are from `data/match_video_maps.json` (our run wrote that file: SHA-256 `e71b204a2e6d502878cd2d0f5dc5ed3fdb75670770eea20e438c98f0beeeeb85`) | Tool. Our `match_video.mp4` (8,365,546 bytes, SHA-256 `575d414cab99d28e04c19418fd2ecaa7116178b1fc1e32e02e942f576e3ce82d`) is the file of the README's video link; an H.264 encode on another computer can differ in its bytes |
| The stock site's thumbnail was archived on 20 October 2010, and the same bytes as Aerials0022 on 14 February 2014; its pixels are this photo | `tools/check_provenance.py --only A1 A3` | digest `OBWQUKYOM4LN2QJERBPHNJ3ZPTO7BQRK`; NCC 0.869 at the same frame, 0.075 mirrored | Archive |
| The site's pages of 2010 and 2013 name the item (B1-B4) | `tools/check_provenance.py --only B1 B2 B3 B4` | the digests and text of [`PROVENANCE.md`](PROVENANCE.md#archived-pages-they-name-the-item-and-hold-no-image-of-it) | Archive |
| The designer's Flickr page of 1 September 2011 names the file of "DAME" (C1) | `tools/check_provenance.py --only C1` | the file name `5980635381_35a1e54d34_s.jpg` | Archive. Flickr's copy of today is not archived before 2014 |
| A Flaris crop of December 2013 uses the photo mirrored, its sea only (E3) | `tools/check_provenance.py --only E3` | 350 point pairs mirrored, 2 as it is; the cloud group outside the image | Archive |
| A *Newsweek Polska* thumbnail of 22 June 2013 shows the whole photo mirrored, with the cloud group (E4) | `tools/check_provenance.py --only E4` | 176 point pairs mirrored, 4 as it is; the cloud group inside the image | Archive |
| The dates of the gallery (E1) and of the brochure (E2) | the live pages of [`PROVENANCE.md`](PROVENANCE.md#a-second-use-outside-the-site-flaris-and-newsweek-polska-2013) | the publisher's date fields; the PDF's creation date | By hand: these are not archived records |
| The music video's upload dates: Vimeo 15 November 2011, YouTube 21 February 2012 | `tools/check_provenance.py --only F1 F1b F2` | "Uploaded Tue November 15, 2011", "1920x1080", "1562.75MB"; "Uploaded by CypressHillVideo on Feb 21, 2012" | Archive. Dates that the platforms state, not archived pixels |
| The shot of the music video shows the photo, not mirrored, with the cloud group | `tools/check_provenance.py --only F4` (the screenshot in `figures/`; no network) | 187 point pairs as it is, 3 mirrored; the cloud group inside the picture | Tool, on the screenshot |
| The same in the frames of the videos (88-96 point pairs a frame on YouTube, 106-222 on Vimeo) | | | Not here: the music video is not included, and the frame check is code of the case. YouTube's file has the SHA-256 of [`PROVENANCE.md`](PROVENANCE.md) row F3 |
| A second photo, Aerials0005_5, for parts of the near clouds (a candidate) | | | Not here: the search of 60 photos and the placements of its three pieces are code and records of the case, and the other 59 photos are not included. `tools/find_match.py` was made for Aerials0022 and its settings; a run of it on Aerials0005_5 is not a test of this claim (an outside check found no frame at a score of 2 or more) |
| The search finds 6 of 8 planted views (METHOD claim C6) | | | Not here: this release has no tool that makes planted views |
| The figures show the recorded numbers | `tools/make_figures.py`, `tools/make_diagrams.py` ([above](#start-here)) | figures 1-6 and both diagrams byte for byte | Tool. Figures 7-10 (the second photo) were made with code of the case; no tool here makes them |

The claims with IDs (C1-C9) and their checks are also in [`METHOD.md`](METHOD.md#the-claims). The full list of our
values is [`EXPECTED.md`](EXPECTED.md).

## When an automated fetch fails

**Automated fetches of the dated records often fail, and a failure says nothing against a record.** The Wayback Machine
answers many automated requests with "Temporarily Offline", with HTTP 429 (too many requests) or 503, or with a
redirect to another capture of the same address (we saw F1 redirected to a capture that holds an error page). The
web-fetch tools of AI agents often cannot reach `web.archive.org` at all, follow such a redirect without saying so, or
return a summary of the page in place of its bytes; a summary cannot give a digest or a SHA-256. Sandboxes can block
the hosts. `tools/check_provenance.py` reports each such record as NOT REACHED, not as PASS or FAIL. Run it again some
minutes later with `--only` and the IDs, or check the record by hand as below.

**By hand, in a browser.** No program is needed for steps 1 and 2.

1. **The index row.** Open the index address of the record (the table below) in a browser. The archive answers with
   plain text: one row for each capture, with its time (year, month, day, hour, minute, second, in UTC), its address,
   its status and its digest. Find the row with the time of the record, and compare its digest with the table. The
   digest is the base-32 SHA-1 of the bytes that the archive received at that time.
2. **The archived page.** Open the page address. The archive shows the page with its own banner at the top; the banner
   gives the capture time. Read the text that the table names. For an image, compare it by eye with the photo,
   `photo/TCom_Aerials0022_XL.jpg` (mirror the photo left to right for E3 and E4). The cloud group of the video is in
   the upper right of the photo (XL pixels x 2663-3975, y 375-705).
3. **The bytes (optional).** To compute the SHA-256 yourself, save the bytes as the archive received them: put `id_`
   after the time in the page address (as in the addresses of `tools/check_provenance.py --list`). A browser's "Save
   page" can change a web page, so use a terminal for pages:
   `curl -s -o file -w "%{http_code}\n" "<address with id_>"`. It must print 200; 302 means that the archive sent
   another capture (curl does not follow it). Then `shasum -a 256 file` (macOS), `sha256sum file` (Linux) or
   `Get-FileHash file -Algorithm SHA256` (Windows PowerShell), and compare with [`PROVENANCE.md`](PROVENANCE.md).
   An image saved from an `id_` address with the browser's "Save image as" normally keeps its bytes; the SHA-256
   tells.

If the archive still refuses, wait an hour; for F1 use the second capture F1b. The index row (step 1) usually answers
when a capture does not.

| Record | Page (open in a browser) | What to read | Index (open in a browser) | Digest |
|---|---|---|---|---|
| A1 | https://web.archive.org/web/20101020160835/http://cgtextures.com/thumbnails/textures/skies/Skies0348_thumblarge.jpg | the photo, small (300 x 196) | https://web.archive.org/cdx/search/cdx?url=cgtextures.com/thumbnails/textures/skies/Skies0348_thumblarge.jpg | `OBWQUKYOM4LN2QJERBPHNJ3ZPTO7BQRK` |
| A3 | https://web.archive.org/web/20140214004135/http://cgtextures.com/thumbnails/textures/Landscapes/Aerials/Aerials0022_thumblarge.jpg | the same image | https://web.archive.org/cdx/search/cdx?url=cgtextures.com/thumbnails/textures/Landscapes/Aerials/Aerials0022_thumblarge.jpg | `OBWQUKYOM4LN2QJERBPHNJ3ZPTO7BQRK` |
| B1 | https://web.archive.org/web/20100821043251/http://www.cgtextures.com:80/textures.php? | the news item "Cloud photos by Jonas" | https://web.archive.org/cdx/search/cdx?url=cgtextures.com/textures.php%3F&from=20100821&to=20100821 | `K37SFDY4JFYIM4QSPQSFVOVZ7NBVLBRE` |
| B2 | https://web.archive.org/web/20101020154603/http://cgtextures.com/textures.php?t=browse&q=1345 | item 53163 at position 16 | https://web.archive.org/cdx/search/cdx?url=cgtextures.com/textures.php%3Ft%3Dbrowse%26q%3D1345&from=2010&to=2010 | `KMDXZLCR5MWYL3RN4IOWYNJT2NRLS24S` |
| B3 | none in a browser: a record of a Common Crawl file. Use the `curl` command of [`PROVENANCE.md`](PROVENANCE.md#repeat-the-checks) | "Aerials0022 (Texture: #53163)", "Author: Jonas De Ro" | the crawl's index server, https://index.commoncrawl.org/CC-MAIN-2013-20-index?url=www.cgtextures.com/texview.php%3Fid%3D53163&output=json (it did not answer us on 2 and 3 December 2026) | SHA-256 `c0618373d9d5f33c465f06573fac4b4d0fe89cf73fb6be21fd8ddf7b1c37f51d` (the record's 2,609 bytes) |
| B4 | https://web.archive.org/web/20130906180343/http://cgtextures.com/textures.php?t=browse&q=78279 | item 53163 at position 12 | https://web.archive.org/cdx/search/cdx?url=cgtextures.com/textures.php%3Ft%3Dbrowse%26q%3D78279&from=2013&to=2013 | `DHMZNIS34XMC5JGWG6TEDFJGXXFATH3R` |
| C1 | https://web.archive.org/web/20110901162709/http://www.flickr.com:80/photos/graphics_designed/ | in the page source (View Source), the file name `5980635381_35a1e54d34_s.jpg`; the picture itself is not archived | https://web.archive.org/cdx/search/cdx?url=flickr.com/photos/graphics_designed/&from=2011&to=2011 | `P4HKKO27RXLNE43XT6BLNQCJMPZUNJMO` |
| E3 | https://web.archive.org/web/20131212224215/http://www.flaris.pl/wp-content/uploads/2013/08/IMG_6888__.jpg | two jets over the sea of the photo, mirrored | https://web.archive.org/cdx/search/cdx?url=www.flaris.pl/wp-content/uploads/2013/08/IMG_6888__.jpg | `2NNVPYEC6OKKTEMC5LTYSZUKQN7XJEYB` |
| E4 | https://web.archive.org/web/20130622043921/http://www.newsweek.pl/bins/Media/Pictures/b2/b22b/b22b499d488b44f09db0feeb72efd51a_thb11.jpg | the whole photo, mirrored, with the jets (300 x 200) | https://web.archive.org/cdx/search/cdx?url=newsweek.pl/bins/Media/Pictures/b2/b22b/b22b499d488b44f09db0feeb72efd51a_thb11.jpg | `NZK55Q3VBOWAG6YHWDJNCW2I4RATFG3N` |
| F1 | https://web.archive.org/web/20120405074335/http://vimeo.com:80/32132847 | under the video: "Uploaded Tue November 15, 2011", and "1920x1080, 1562.75MB" | https://web.archive.org/cdx/search/cdx?url=vimeo.com/32132847&from=2011&to=2013 | `NQXKJFJJJD7EEO2WJYDVDAMZFPPI4O4T` |
| F1b | https://web.archive.org/web/20120511032351/http://vimeo.com/32132847 | the same text | the same index (the row of 20120511032351) | `BWER62HSHFKPRF4DXX54XIVCND5WXDLV` |
| F2 | https://web.archive.org/web/20120222174302/http://www.youtube.com/watch?v=iX9MG86lg44&gl=US&hl=en | under the video: "Uploaded by CypressHillVideo on Feb 21, 2012" | https://web.archive.org/cdx/search/cdx?url=youtube.com/watch%3Fv%3DiX9MG86lg44&from=2012&to=2012 | `W2QM7UP2TJXD3BVC5VPFYBDZBMI4LCXW` |

**For an AI agent.** If your web tool cannot fetch these addresses, run `tools/check_provenance.py` in a shell with
network access to `web.archive.org` and `data.commoncrawl.org`. If you have no such shell, report the records as
"not reached" and give the table above to a person; do not report a record as checked from a summary of the page.

## Other traps that an outside check met

- **Memory.** The first search of a photo needs about 10 GB of free memory; with less, run `bash tools/run.sh
  --crop-only` (no search; about 3-6 minutes) and say so.
- **Packages.** `opencv-python` and `opencv-python-headless` clash in one environment
  ([`REPRODUCE.md`](REPRODUCE.md#install)). If your packages are installed for your user only, run `python3` without
  `-I`.
- **matplotlib** needs a writable folder for its cache: `tools/run.sh` sets `MPLCONFIGDIR`; for the figure tools,
  set it yourself (as above).
- **The GitHub workflow** runs the crop check and the dated records on every push ([`REPRODUCE.md`](REPRODUCE.md#run-it-on-github)).
  By the author's decision it does not run the search of the photo.
