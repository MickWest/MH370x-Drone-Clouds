# Changes after challenges and reviews

Each entry: the date, what prompted the change, and what changed. Withdrawn or corrected claims stay listed here. See
[`CONTRIBUTING.md`](CONTRIBUTING.md) for how to raise a challenge.

## 2026-12-03: an outside replication (issue 1)

**What prompted it.** Alex Boge sent a replication report
([issue 1](https://github.com/MickWest/MH370x-Drone-Clouds/issues/1)), made with help from ChatGPT on Linux. On the
included video (commit `1cc123b`), the crop check passed (31 of 35 match frames, best 32.51 at frame 296, controls
2.14, 2.16 and 2.10) and the dated records passed (13 of 13, none NOT REACHED). From the original video, by the full
path, the search of the whole photo with no crop given passed all 8 of its checks (best 24.27 at frame 328, 20 of 187
frames on the cloud group, 1.29 off the group). The hashes of the video, the photo, the crop and the weights matched.

**Checked by us.** Each number against the limits of [`docs/EXPECTED.md`](docs/EXPECTED.md): all inside. We did not
read his evidence file: GitHub serves it only to a logged-in browser.

**Changed.** The status line at the top of the README and the section "Who did the work, and the status";
[`docs/EXPECTED.md`](docs/EXPECTED.md) (his values beside the crop table and the search table);
[`docs/RESULTS.md`](docs/RESULTS.md), [`docs/METHOD.md`](docs/METHOD.md) (item 17 and "Who did this"),
[`docs/PROVENANCE.md`](docs/PROVENANCE.md) and [`docs/REPRODUCE.md`](docs/REPRODUCE.md), which said that no person
outside the work had checked them.

**Not changed.** The results. The replication used our tools, so a search with code of one's own is still open.

## 2026-12-03: a check by an outside AI agent, and the changes that it asked for

**What prompted it.** The author asked that the repository be checkable by an AI agent with no help from us. A fresh
Claude agent, with only this repository and the public web, tried to check every claim of the README. It reproduced
every number of `bash tools/run.sh` (21 PASS) and of `tools/find_match.py --all-frames`, made figures 1-6 and both
diagrams again byte for byte, and confirmed the digests of nine archived records. It also found the faults below. It
could not check the numbers of the first search, the control photos, the frames of the music video, or the second
photo (Aerials0005_5), because the code or the files are not here; `docs/VERIFY.md` now says so for each.

**Added.**

- [`docs/VERIFY.md`](docs/VERIFY.md): each claim of the README, the command or manual step that checks it, the value
  to expect, and the kind of check (a tool, an archive, a record of the first search, or not checkable here, with the
  reason). The README now points to it at the top and in "Check it yourself".
- `tools/check_provenance.py`: fetches each dated record of `docs/PROVENANCE.md` (A1, A3, B1-B4, C1, E3, E4, F1, F2)
  and tests its capture time, digest, SHA-256, text and pixels; it follows no redirect, and reports a record that the
  archive does not serve as NOT REACHED. Also F1b, a second capture of the Vimeo page (11 May 2012), because the
  archive often redirects F1, and F4, the screenshot of the music video. Its values are in
  [`docs/EXPECTED.md`](docs/EXPECTED.md#the-dated-records).
- A second job of the GitHub workflow, "the dated records", runs that tool on every push.
- Manual steps for each record, in a browser, for when an automated fetch fails
  ([`docs/VERIFY.md`](docs/VERIFY.md#when-an-automated-fetch-fails)). The archive refuses or redirects many automated
  requests, and the web tools of AI agents often cannot reach it; the documents now say so.

**Corrected.**

- `tools/fetch_model.py` stopped in a sandbox with "Operation not permitted", and said "Check the network": the
  download library also wrote under `~/.cache/huggingface`. It now keeps those files in `models/.hf_home/` (unless
  `HF_HOME` is set), and its message names the cause.
- The commands of `docs/PROVENANCE.md` now print the HTTP status, so that a redirect does not pass as an empty file.
- The enlargement over frames 280-416 was given as "about 1.6 to about 5-6" (README, `docs/RESULTS.md`) and as "about
  1.2-1.5 to about 5-5.4" (`docs/METHOD.md`). The tools give 1.33-5.19 (the crop check) and the records 1.35-5.13; all
  now say "about 1.3 to about 5.2" video pixels for each pixel of the photo's L size.
- The README gave 744 days from the YouTube upload to MH370 next to the date "Feb 21, 2012"; counted from that date it
  is 745 or 746 (to 7 March in UTC, or to 8 March in Malaysian time).
  The 744 days count from the upload time (22 February 2012, 02:04:27 UTC) to the takeoff (7 March 2014, 16:42 UTC);
  the README now says so.
- The news page of 2012 reads "landscape and aerials by Jonas de Ro"; the README, `docs/RESULTS.md` and
  `docs/SOURCES.md` quoted it with a capital D.
- The README's numbers of the first search (26.8, 13, 0.83-0.95 against 0.58-0.66) did not say that no tool here makes
  them. It now says so, gives the tool's own value (21.84), and gives the smaller margin in single frames (the best
  control photo up to 0.78).
- `docs/METHOD.md` claim C7 still said that the source of the near clouds is open; it now names the candidate.

**Not yet done.** A tool for the search of the second photo (Aerials0005_5) and its records; a public set of control
photos that anyone can download.

## 2026-12-03: the photo in a music video of 2011-2012

**Added.** The X user 1030 found the photo (https://x.com/1030/status/2128325561802203559; the post was credited by
name later the same day), with the cloud group that the drone video uses, as the background of a
skydiving shot in the music video "Roll It, Light It" by Cypress Hill and Rusko: on Vimeo (upload date 15 November
2011) and on YouTube (upload date 21 February 2012). The author passed it on, and this work checked it. The Wayback Machine keeps both pages from 2012. The README, a
screenshot (`figures/cypress_hill_vimeo_screenshot.jpg`, not under the MIT License: `LICENSE`, exception 7), the
timeline (figure 6 and `data/figure_inputs.json`; figures 1-5 came out byte for byte the same) and
[`docs/PROVENANCE.md`](docs/PROVENANCE.md#a-third-use-outside-the-site-a-music-video-2011-2012) (rows F1-F3) describe
it. These dates are the platforms' records, not archived pixels of the shot.

**Added, later the same day.** The numbers of the Vimeo file of the music video, which gives a stronger match than the
YouTube copy (106-222 point pairs a frame, against 88-96), and the file's own creation time (14 November 2011). The
file is not included.

**Corrected.** The README and `docs/PROVENANCE.md` called the Newsweek Polska thumbnail of June 2013 "the first dated
copy" of the cloud group outside the stock site. It is the first copy in archived pixels; the music video is an earlier
dated use, dated by the platforms' records.

## 2026-12-03: a second photo for the near clouds (a candidate)

**Added.** A second blind search, of 60 full-size photos, found pieces of the large near clouds of the opening in a
second stock photo, Textures.com Aerials0005_5 (best score 14.19, 33 images; the other 57 photos at most 2.32 and 1
image). Of its three pieces, one passed four further tests and two are open. The README, [`docs/RESULTS.md`](docs/RESULTS.md#a-second-photo-for-the-near-clouds-a-candidate)
and [`docs/SOURCES.md`](docs/SOURCES.md#the-second-photo-aerials0005_5) describe it. Before, the README said that no
source for the near clouds was known. The layer figure (`figures/diagram2_layers.png`) was made before this search; its
caption now says so.

**Added.** The photo itself, `photo/TCom_Aerials0005_5_XL.jpg`, with permission from Textures.com, on the terms of
Aerials0022 (not under the MIT License; `LICENSE`, exception 3; `photo/README.md`). Four figures:
`figures/fig7_near_frames.png`, `fig8_near_where.png`, `fig9_near_scores.png` and `fig10_near_motion.png`. They were
made with the tools of the private case, from its measured placements; no tool of this repository makes them yet.

**Not yet done.** A tool here that repeats this search and makes figures 7-10; a dated copy of photo 5 from before
March 2014; a larger set of control photos; a person's check.

## 2026-12-03: all control photos searched; first runs of the workflow

**Added.** [`docs/EXPECTED.md`](docs/EXPECTED.md#the-control-photos) now gives the score of all 20 control photos
with `tools/find_match.py`. Before, it gave 4. The largest is 2.03, against 21.84 for the photo.

**Done.** GitHub's first two runs of the workflow `check` passed: the run for commit `6ecf86c` in 8 min 16 s, and the
run for commit `7e53184` in 5 min 6 s. The first run downloaded the weights at the fixed revision, and the second took
them from GitHub's cache. In both runs the tool checked the SHA-256 value of each file.

## 2026-12-03: correction after publication

**Corrected.** The README and the summary table of [`docs/PROVENANCE.md`](docs/PROVENANCE.md#in-short) said that the
archived Flickr photostream of 1 September 2011 "shows" the image "DAME". It does not show it: its source names the
image file (`http://farm7.static.flickr.com/6149/5980635381_35a1e54d34_s.jpg`, an album cover), and the archive has no
copy of that file, so the page shows no picture. The detailed record (C1) already said this. Found by the author.

## 2026-12-03: first publication

**Added.** Record E4 in [`docs/PROVENANCE.md`](docs/PROVENANCE.md#a-second-use-outside-the-site-flaris-and-newsweek-polska-2013):
a search of the Wayback Machine for copies of the Flaris illustration found a *Newsweek Polska* thumbnail of it,
captured on 22 June 2013. It shows the whole photo, mirrored, with the matched cloud group. The stock site's own
thumbnail (2010) already showed those clouds; this is the first dated copy from outside the site that shows them. The
Flaris copies that we knew before showed only the sea. The README, figure 6 and [`docs/SOURCES.md`](docs/SOURCES.md) now include it. Also added: the two
diagrams, `tools/make_figures.py`, `tools/make_diagrams.py` and `tools/make_match_video.py`, with their data.

## 2026-12-02: first draft, before publication

**What.** The first drafts of the documents, of [`LICENSE`](LICENSE), of [`requirements.txt`](requirements.txt) and of
[`.gitignore`](.gitignore). The included video, [`videos/stabilized_cleaned.mp4`](videos/stabilized_cleaned.mp4)
(SHA-256 `d1cee423a270b67d9265696af7efb3d080b85050f176c8ec36afbb0fd022b16e`): frames 0-1488 of the drone video, with the
grain and then the camera shake taken out by the published tools of the two other repositories. On 2 December 2026 the
documented commands of those repositories made the same bytes again from fresh copies
([`docs/REPRODUCE.md`](docs/REPRODUCE.md#is-it-the-same-file)).

**Added the same day.** The tools of this repository (`tools/`, with `tools/run.sh`), the recolored crop and its record
(`data/`), the figures, the GitHub workflow `check` (the crop check), the photo itself (below), and our numbers in
[`docs/EXPECTED.md`](docs/EXPECTED.md).

**Not yet done.** GitHub's first run of the workflow (its time and result), and the check of the weights' SHA-256
values against Hugging Face on that run; issue templates; and the workflow that hides comments with download links. By
the author's decision, no review round read the drafts before the first release.

**Decisions of the author** (2 December 2026):

- The weights of SuperPoint + LightGlue are not in the repository. The documents say how to install them, at a fixed
  revision with a SHA-256 check, and the GitHub workflow will download them when it runs.
- The search keeps SuperPoint + LightGlue, because it works. Matchers with a more permissive license were not tested.
- Two paths: the full path from the original video, through the two other repositories (first the grain is taken out,
  then the shake), and the quick path on the included video.
- First decision: the photo itself would not be in the repository, and each reader would get a copy from Textures.com.
  The repository would hold one recolored crop of the matched part of the photo and a small copy of the whole photo.
- Later the same day: Textures.com gave permission to include the photo. The repository now holds the XL file,
  [`photo/TCom_Aerials0022_XL.jpg`](photo/TCom_Aerials0022_XL.jpg) (SHA-256
  `3448b4eced725cbe8c4db279b2c071a68c43f06711cd10b59fd3e172075a890d`), and the tools use it by default. It is not under
  the MIT License: the Textures.com Terms of Use cover it ([`photo/README.md`](photo/README.md); [`LICENSE`](LICENSE),
  exception 3). The tools still accept the L file (3000 x 1962), which is not included. The crop and the figures stay.
- The 20 control photos are not in the repository; their scores are.
- The GitHub workflow checks the match on frames 280-416 of the included video against the crop, with controls that
  need no other photo: the placement moved, other frames, and the crop mirrored or inverted. It does not run the search
  of the whole photo; that runs on your computer, with `bash tools/run.sh`.

**Corrected before publication** (in our earlier notes, not in a published text):

- Our notes called the control photos the work of a different photographer, from the camera's serial number. A page of
  the stock site of 25 May 2013 credits Aerials0022 to the same author name that our records give for the control
  photos. The documents now say only what is known: another flight, another camera body
  ([`docs/SOURCES.md`](docs/SOURCES.md#the-control-photos-not-in-this-repository)).
- Our notes said that the photo file was saved with Photoshop CS5 in August 2010. Its metadata records those saves,
  but the file itself is a resized copy of a larger file, and Photoshop did not compress its pixels
  ([`docs/SOURCES.md`](docs/SOURCES.md#the-photo)).
- Our notes said that 107 background features of the archived Flaris crop of 12 December 2013 (record E3) agree with
  the mirrored photo. A check of the same capture with RootSIFT points found 43 (3 for the photo not mirrored), and
  found that the crop shows only the photo's sea, not the matched cloud group. The dates of the gallery (E1) and the
  brochure (E2) are now given as what they are: the publisher's own date fields on today's live page, and the PDF's own
  creation date
  ([`docs/PROVENANCE.md`](docs/PROVENANCE.md#a-second-use-outside-the-site-flaris-and-newsweek-polska-2013)).

**Who did the work.** Claude (Anthropic's AI), directed by the author, Mick West. The independent cross-checks were
made by separate Claude agents that wrote their own code, not by a different AI. This repository had no Codex audit.
