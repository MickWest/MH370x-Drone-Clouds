# Expected results

Our numbers for each step of `bash tools/run.sh`, from runs on 2 December 2026. Steps 1 to 6 are the tools of this
repository. [The first search](#the-first-search) gives the numbers of the search that found the match; its code is not
in this repository, and these tools do not repeat those numbers. [The full path](#the-full-path) gives the numbers of
the two other repositories' tools, which make the included video again from the original video.

Our computer: macOS on arm64 (Apple, 14 cores); Python 3.11.13; NumPy 2.4.6; opencv-python-headless 5.1.0.95; torch
2.7.0 (on the processor); transformers 4.53.2; huggingface_hub 0.33.4; Pillow 11.3.0. The tools print their versions in
each result file.

If you want to work blind, read this only after your own run. Small differences in the last digit can come from other
library versions or another number of threads. A different place in the photo, or a control that comes near the photo,
is a real difference.

Terms used in the tables ([`METHOD.md`](METHOD.md#step-4-the-dense-check-and-the-score)): **score**: inliers x (NCC
at the placement minus the largest NCC with the placement moved), and 0 when that difference is negative;
**inliers**: the point pairs that agree with the placement; **NCC**: the correlation of the band-passed pixels in the
segment (1 = the same pattern, 0 = unrelated); **largest moved NCC**: the same, with the placement moved by half the
segment's size in each of 8 directions; **place in the photo**: the center of the inliers, in pixels of the photo at
3000 x 1962 (the L size; x to the right, y down); **turn**: the turn of the placement, in degrees; **form**: the
photo's brightness (L) or its blue channel (B), normal (p) or inverted, as it is (n) or mirrored. So `Lpn` is the
brightness, normal, as it is.

## The inputs

| File | SHA-256 | Notes |
|---|---|---|
| [`videos/stabilized_cleaned.mp4`](../videos/stabilized_cleaned.mp4), the included video | `d1cee423a270b67d9265696af7efb3d080b85050f176c8ec36afbb0fd022b16e` | 20,267,824 bytes; H.264; 1280 x 720; 24 frames a second; 1,489 frames (frames 0-1488 of the original video); 62.04 s; no sound |
| [`photo/TCom_Aerials0022_XL.jpg`](../photo/TCom_Aerials0022_XL.jpg), the photo, size XL (in this repository) | `3448b4eced725cbe8c4db279b2c071a68c43f06711cd10b59fd3e172075a890d` | 4500 x 2943; 3,909,179 bytes. Included with permission from Textures.com; not under the MIT License ([`photo/README.md`](../photo/README.md)). The tools use it by default |
| `TCom_Aerials0022_L.jpg`, the photo, size L (not in this repository) | `1ca23ee5198801f20267cc5ac64590361b757627f9c8c6915a201e30dcfa7b8b` | 3000 x 1962; 2,226,928 bytes. The tools accept it with `--photo` ([`REPRODUCE.md`](REPRODUCE.md#the-photo)) |
| `videos/drone.mp4` of the two other repositories, the original video | `f11499cc30c23b6ab3cc3284bf601597c16f243e828b55d93a039fbecc07d251` | 1280 x 720; 24 frames a second; 3,282 frames |
| `out/clean/cleaned.mp4` of the grain repository, the grain-removed video (not in this repository) | `60ca699e02c089258429f03c26ea2ab9d80b514043b96223d6f0c26e634fa7e1` | 28,672,590 bytes; made by the full path on our computer |
| The weights | see [Step 2](#step-2-the-weights) | |

## Step 1: check the inputs

```bash
python3 tools/check_inputs.py
```

It prints (the weights are PASS after step 2; before it they are NOT RUN):

```text
video stabilized_cleaned.mp4
  PASS: SHA-256 d1cee423a270b67d9265696af7efb3d080b85050f176c8ec36afbb0fd022b16e: the included video (1280 x 720, 24.000 frames a second, 1489 frames)
photo TCom_Aerials0022_XL.jpg
  PASS: SHA-256 3448b4eced725cbe8c4db279b2c071a68c43f06711cd10b59fd3e172075a890d: Textures.com Aerials0022, size XL (4500 x 2943); the tools reduce it to 3000 x 1962 and give places in L pixels
weights lightglue (ETH-CVG/lightglue_superpoint, revision 5f5f626efee9)
  PASS: the three files have the pinned SHA-256 values
versions: Python 3.11.13, NumPy 2.4.6, OpenCV 5.1.0, macOS-27.2.1 arm64
PASS (video PASS, photo PASS, weights PASS)
```

- With `--photo TCom_Aerials0022_L.jpg` (the L file): `PASS: SHA-256 1ca23ee5...: Textures.com Aerials0022, size L
  (3000 x 1962)`.
- If the included photo is missing, or its SHA-256 is not the one above: FAIL, with the advice to get the repository
  again.
- A copy given with `--photo` whose SHA-256 is neither value: NOTE if a 30 x 20 thumbnail of it agrees with the photo's
  (correlation above 0.995; the search can run, and its numbers can differ a little from ours), and FAIL if not.

## Step 2: the weights

```bash
python3 tools/fetch_model.py
```

It prints the license notice of the weights, downloads three files from Hugging Face (`ETH-CVG/lightglue_superpoint`,
revision `5f5f626efee99f37dbc9eafea879d24d297aeab8`), and checks the SHA-256 of each file: `config.json` (898 bytes),
`model.safetensors` (55,016,112 bytes) and `preprocessor_config.json` (234 bytes). Each line ends with OK, and the last
line is PASS. With the files already in `models/lightglue_superpoint/` it says "no download".

The SHA-256 values that the tool checks are those of our copy (in `tools/common.py`). On 3 December 2026 we compared
them with what Hugging Face publishes for this revision (its file list,
https://huggingface.co/api/models/ETH-CVG/lightglue_superpoint/tree/5f5f626efee99f37dbc9eafea879d24d297aeab8). Hugging
Face stores `model.safetensors` with Git LFS and lists its SHA-256. For the two small files it lists the git blob SHA-1,
so we also downloaded those two files at the revision and computed their SHA-256.

| File | SHA-256 in `tools/common.py` | What Hugging Face publishes | Result |
|---|---|---|---|
| `config.json` | `adea6db482a567b4f01c342b5771f18a0cdcdef047a44974f22e3bf490714471` | git blob SHA-1 `a1a5ab231fb60f0c3182f0eb61a19b14a43dbd74`; the file at the revision has our SHA-256 | equal |
| `model.safetensors` | `320864fabf972cd00ce314e889cf89039e44c238e08d74d2b42d9cf2e80fc867` | LFS SHA-256 `320864fabf972cd00ce314e889cf89039e44c238e08d74d2b42d9cf2e80fc867`, 55,016,112 bytes | equal |
| `preprocessor_config.json` | `481e9a7a4b07cf0230870bf7f5cec1eda3303248e13e2a56bee94825448ff8e0` | git blob SHA-1 `b147408a854ccf9ac21b7da7f5c78f2a385e54ca`; the file at the revision has our SHA-256 | equal |

The git blob SHA-1 of our copies of the two small files (`git hash-object`) is also the value that Hugging Face lists.

## Step 3: the crop check

```bash
python3 tools/check_crop.py
```

It needs the crop in `data/`, not the whole photo. It searches for the crop in single frames of the included video,
with controls, and prints PASS or FAIL by the rule of [`METHOD.md`](METHOD.md#the-check-with-no-photo). Frames:
280-416, every 4th (35 match frames); controls 480-1488, every 8th; frames 0-272 and 424-472, every 8th, are reported
only.

| Quantity | The included video | The rebuild with 3 encoder threads ([below](#another-encoder-run)) | Limit of the check |
|---|---|---|---|
| Match frames that match (score 5 or more, on the path of the records) | 32 of 35 (not 364, 404 and 416) | 31 of 35 | at least 27 of 35 (75 %) |
| Best score in the match frames | 35.14 (frame 304) | 33.30 (frame 292) | |
| Median score of the match frames | 16.39 | 12.53 | |
| Lowest score of a matching frame | 5.96 | 6.01 | |
| Place in the photo (median center of the inliers) | x 2267, y 365 | x 2284, y 368 | |
| Picture center against the path of the records: largest x / y | 23.3 / 11.3 px | 24.4 / 10.3 px | at most 60 / 40 px |
| The same, rms x / y | 10.9 / 5.5 px | 11.1 / 5.3 px | |
| Enlargement (video pixels for each photo pixel) | 1.33-5.19 | 1.34-5.34 | |
| Turn | -1.6 to 5.9 degrees | -1.5 to 5.7 degrees | |
| NCC at the placement, median | 0.63 | 0.58 | |
| Largest moved NCC in a matching frame | 0.243 | 0.205 | below 0.40 |
| Matching frames with a score of 10 or more | 24 of 35 | 22 of 35 | |
| Control: largest score in frames 480-1488 | 2.02 (frame 784) | 1.82 (frame 1264) | below 10 |
| Control: largest score of the crop mirrored | 3.03 (frame 372) | 2.00 (frame 304) | below 10 |
| Control: largest score of the crop inverted | 1.21 (frame 380) | 2.42 (frame 380) | below 10 |
| Reported only: largest score in frames 0-272 and 424-472 | 18.79 (frame 112) | 22.13 (frame 88) | |
| Reported only: frames with a score of 10 or more | 5 of 42 | 7 of 42 | |
| Result | PASS | PASS | |

- The crop's pixels have the SHA-256 `36b59f770a2495e351e2078ac1d54f9c879b28e5a0f3bd1faeedeb8f4b077974`.
- Time: 176 s in all on 4 threads (171-182 s in our runs). `THREADS=2 bash tools/run.sh` uses 2.
- A decoy, a crop of the same size from another cloud band of the photo, fails the check, as it must: 0 of 35 match
  frames match, and its best chance score is 6.72. That is why the control limit is 10, not 5
  ([`METHOD.md`](METHOD.md#the-check-with-no-photo)).
- An outside run on the included video ([issue 1](https://github.com/MickWest/MH370x-Drone-Clouds/issues/1), Linux,
  Python 3.11, OpenCV 5.1.0, 4 threads): 31 of 35 match frames, best score 32.51 (frame 296), controls 2.14, 2.16 and
  2.10. PASS.

## Step 4: the crop against the photo

```bash
python3 tools/make_crop.py
```

It cuts the crop again from the included photo (photo x 1775-2649, y 250-469, 875 x 220 L pixels), recolors it by the
rule in `data/aerials0022_crop.json`, and compares it with `data/aerials0022_crop.png`.

| Photo | Result | Time |
|---|---|---|
| The included XL file | identical pixels; PASS | 1.8-1.9 s |
| The L file, with `--photo` | blue: mean difference 0.55 levels, largest 7, NCC 0.99912; PASS | 1.4 s |

The limits: a mean difference of at most 2.0 levels and an NCC of at least 0.995. The last line is `PASS: the crop in
data/ is this part of the photo, recolored`. The files that it writes to `out/make_crop/` show pixels of the photo:
exception 3 of the [`LICENSE`](../LICENSE) covers them.

## Step 5: the search of the photo

```bash
python3 tools/find_match.py                  # frames 280-416, every 8th (18 frames)
python3 tools/find_match.py --all-frames     # frames 0-1488, every 8th (187 frames)
```

The search of [`METHOD.md`](METHOD.md#settings-of-the-search), blind to the place: the whole upper band of the photo
(rows 0-759 at 3000 x 1962), all 8 forms, every tested frame alone. It prints the best placement, the place where most
frames land (the consensus: frames with a score of 2 or more whose best place lies within 150 photo pixels of one
point), and its own comparison with `tools/expected_find.json`.

| Video, photo, frames | Best score, frame | Consensus | Frames on the cloud group (score 2 or more) | Largest score off the group | Time |
|---|---|---|---|---|---|
| Included, XL, 280-416 (the default) | 21.84, frame 296 | 15, at x 2288, y 372 | 16 of 18 | 1.81 | 48.8 s first run (23.1 s for the photo's points); 24.5 s later |
| Included, L, 280-416 | 19.55, frame 288 | 18, at x 2282, y 383 | 18 of 18 | 0 | 51.7 s first run; 25 s later |
| Included, XL, all 187 frames | 21.84, frame 296 | 18 | 20 | 1.81 | 209 s (points from the cache) |
| Included, L, all 187 frames | 19.55, frame 288 | 21, at x 2264, y 372 | 22 | 1.30 | 213 s (points from the cache) |
| Rebuild with 3 threads, XL, 280-416 | 20.66, frame 336 | 16 | 17 | 0 | 26.7 s (points from the cache) |
| Rebuild with 3 threads, L, 280-416 | 18.68, frame 296 | 15 | 15 | 0 | 26.2 s (points from the cache) |
| Grain-removed video, XL, all 187 frames | 19.87, frame 336 (form `Bpn`) | 20 | 21 | 1.30 | 238 s, 3 threads |
| Grain-removed video, L, all 187 frames | 26.30, frame 336 | 22 | 22 | 3.98 (frame 880) | 308 s, 1 thread |

An outside run ([issue 1](https://github.com/MickWest/MH370x-Drone-Clouds/issues/1)) made the included video again
from the original video by the full path ([`REPRODUCE.md`](REPRODUCE.md)) and searched all 187 frames: best score
24.27 (frame 328), 20 frames on the cloud group, largest score off the group 1.29. All 8 checks of the search passed.

The best placement of the default run: frame 296, score 21.84, 38 inliers, NCC 0.620 against 0.045 moved, form `Lpn`,
place x 2381, y 367, 1.57 video pixels for each photo pixel, turn 1.75 degrees. In that run 16 of 18 frames scored 2
or more, 8 with form `Lpn` and 8 with `Bpn`: all normal and not mirrored.

The tool's own comparison for the included video, frames 280-416 (it also applies to a rebuild of the video):

| Check | Accepted |
|---|---|
| Best score | 13.8 to 27.6 |
| Best place | on the cloud group (x 1775-2650, y 250-470) |
| Form of the best placement | `Lpn` or `Bpn` |
| Frames with a score of 2 or more, on the group | at least 12 |
| Consensus | at least 12, on the group |
| Largest score of a frame whose best place is off the group | at most 5.0 |
| Forms of the frames on the group with a score of 4 or more | only `Lpn` or `Bpn` |

The bounds are the mean of our L and XL runs, plus or minus 3 standard deviations of the pairs of runs that differ by
one small change (the copy of the photo, or the encoder run of the video); `tools/expected_find.json` gives the rule
and the bounds of the other runs.

**Memory.** The first run with a photo computes its points and needs about 10 GB of free memory (9.0 GB at the peak on
our computer). Later runs read the points from `out/scratch/` and need about 2.3 GB.

## Step 6: the comparison

```bash
python3 tools/compare_expected.py out
```

It puts each result beside ours (`data/expected.json`), with PASS, FAIL or NOT RUN for each check, and a count line.

| Run | Count line |
|---|---|
| `bash tools/run.sh` (every step) | `21 PASS, 0 FAIL, 0 NOT RUN (21 checks)`, then `PASS` |
| `bash tools/run.sh --crop-only` (the GitHub check) | `19 PASS, 0 FAIL, 2 NOT RUN (21 checks)`, then `PASS`: the two NOT RUN checks are steps 4 and 5 |

`bash tools/run.sh` ends with `PASS: every step`. The count lines above come from the outputs of steps 3, 4 and 5 run
one by one, with the same settings as `run.sh`. On our computer those steps took about 4 minutes in all (176 s, 2 s
and 49 s, with the weights already downloaded). One whole run of `THREADS=3 bash tools/run.sh` on a fresh copy of this
repository (the weights already in `models/`, no `out/` folder, so the search first computed the photo's points) took
356 s (5.9 minutes) on 3 December 2026, on the same computer while it was busy with other work: step 3 277 s, step 4
2.1 s, step 5 73 s (35 s of it for the photo's points). It printed `21 PASS, 0 FAIL, 0 NOT RUN (21 checks)`, then
`PASS` and `PASS: every step`, with every number of the table equal to the values above.

**GitHub.** The workflow `check` runs `bash tools/run.sh --crop-only` on GitHub's machines (Ubuntu, Python 3.11, torch
2.7.0 for the processor). GitHub shows the time and the table of each run on the run's summary page (Actions >
check). A second job of the same workflow checks the dated records (below).

## The dated records

```bash
python3 tools/check_provenance.py              # every record; about 2 minutes, more when the archive must be asked again
python3 tools/check_provenance.py --only F1b   # one record
```

The records and their sources are in [`PROVENANCE.md`](PROVENANCE.md); each digest, SHA-256 and capture time must be
equal. Our run of 3 December 2026 (macOS, OpenCV 5.1.0):

| Record | Result | Pixels (against `photo/TCom_Aerials0022_XL.jpg`) |
|---|---|---|
| A1, A3 | PASS | 300 x 196; NCC 0.869 at the same frame, 0.075 with the photo mirrored (pass: at least 0.80, and at most 0.30 mirrored) |
| B1, B2, B3, B4, C1 | PASS | (pages: their text) |
| E3 | PASS | 1134 x 304; 350 point pairs with the photo mirrored, 2 as it is; the cloud group not in the image |
| E4 | PASS | 300 x 200; 176 point pairs with the photo mirrored, 4 as it is; the cloud group in the image |
| F1 | Usually NOT REACHED: on 3 December 2026 the archive served it in 2 of 10 tries (ours and those of an outside check), and in the others redirected it to a capture of 20 April 2012 that holds an error page. When served: PASS | |
| F1b, F2 | PASS (F1b in each of 5 tries) | (pages: their text) |
| F4 (no network) | PASS | 1911 x 951; 187 point pairs as it is, 3 mirrored; the cloud group in the picture |

A point-pair count passes at 15 or more and at least 3 times the other orientation. The counts depend on the matcher:
[`PROVENANCE.md`](PROVENANCE.md) gives 180 (E4) and 43 (E3) from earlier checks with other settings; the orientation
and the place do not change. NOT REACHED is not a failure: the archive did not serve the record to the program at that
time ([`VERIFY.md`](VERIFY.md#when-an-automated-fetch-fails)).

## The first search

The search that found the match ([`METHOD.md`](METHOD.md#how-the-match-was-first-found)). Its code is not in this
repository, and most of its numbers come from other inputs than the included video: windows of mosaics of the
grain-removed video. Of the included video, it used 12 single frames of the middle (frames 574-1170) in its main run,
and every 8th frame of 228-452, with one form of the photo, in its frame-level check. So steps 1 to 6 do not repeat
these numbers. They show the same kind of result: the same place in the photo, the same frames, and how far above the
control photos.

### The included video, frame by frame

The frame-level check of the first search: every 8th frame from 228 to 452 of the included video, each searched alone,
with all 5 tiles and 3 sizes, but with one form only (brightness, normal, as it is). Frames 284-412 (17 frames): every
frame on the cloud group, scores 2.4-20.2. The other frames: 0-3.4.

| Frame | Score | Inliers | NCC | Largest moved NCC | Place in the photo (x, y) | Turn (degrees) |
|---:|---:|---:|---:|---:|---|---:|
| 228 | 0.50 | 6 | 0.270 | 0.186 | 2356, 504 | -4.8 |
| 236 | 0.00 | - | - | - | no placement | - |
| 244 | 0.00 | 6 | -0.011 | 0.145 | 2288, 523 | 7.9 |
| 252 | 0.00 | - | - | - | no placement | - |
| 260 | 0.26 | 6 | 0.114 | 0.070 | 2366, 382 | -13.8 |
| 268 | 0.74 | 6 | 0.258 | 0.134 | 261, 407 | -12.2 |
| 276 | 0.00 | 6 | 0.084 | 0.099 | 1343, 459 | 1.1 |
| 284 | 20.20 | 34 | 0.694 | 0.100 | 2396, 356 | 0.9 |
| 292 | 18.81 | 29 | 0.713 | 0.064 | 2367, 375 | -2.0 |
| 300 | 8.82 | 20 | 0.463 | 0.022 | 2397, 351 | 5.3 |
| 308 | 11.29 | 21 | 0.690 | 0.152 | 2310, 361 | 11.7 |
| 316 | 14.04 | 28 | 0.585 | 0.084 | 2444, 372 | 3.6 |
| 324 | 10.95 | 27 | 0.544 | 0.139 | 2449, 374 | 3.3 |
| 332 | 19.41 | 35 | 0.585 | 0.030 | 2361, 361 | 2.2 |
| 340 | 16.20 | 28 | 0.742 | 0.163 | 2307, 369 | 2.7 |
| 348 | 7.45 | 18 | 0.520 | 0.106 | 2293, 388 | 4.6 |
| 356 | 11.46 | 18 | 0.691 | 0.054 | 2261, 374 | 3.1 |
| 364 | 4.81 | 11 | 0.578 | 0.141 | 2223, 354 | 8.4 |
| 372 | 4.56 | 12 | 0.434 | 0.054 | 2193, 357 | 2.4 |
| 380 | 6.10 | 12 | 0.683 | 0.175 | 2150, 352 | 3.7 |
| 388 | 7.83 | 16 | 0.606 | 0.117 | 2164, 355 | 1.3 |
| 396 | 4.16 | 7 | 0.683 | 0.089 | 2136, 345 | 3.6 |
| 404 | 2.41 | 6 | 0.543 | 0.140 | 2169, 346 | -1.3 |
| 412 | 3.60 | 11 | 0.506 | 0.179 | 2143, 350 | -1.8 |
| 420 | 0.00 | 6 | -0.040 | 0.023 | 1925, 544 | -26.5 |
| 428 | 0.00 | - | - | - | no placement | - |
| 436 | 0.00 | 6 | 0.078 | 0.104 | 2562, 336 | 1.9 |
| 444 | 2.84 | 6 | 0.606 | 0.132 | 2039, 389 | -0.1 |
| 452 | 3.44 | 7 | 0.611 | 0.119 | 1934, 387 | -3.9 |

Frames 444 and 452 are weak, but their placements lie near the cloud group: the reason why the crop check reports
frames 424-472 only, and does not use them as controls.

### The grain-removed video, frame by frame

The same check on every 8th frame from 224 to 456 of the grain-removed video: every frame from 280 to 416 (18 frames)
on the cloud group, scores 3.5-26.3 (16 of 18 above 4; the best 26.3 at frame 336); frames 224-272 and 424-456:
0-2.7.

### The whole-video scan

Every 8th frame of the grain-removed video (187 frames, 0-1488), each searched with all 8 forms, in 111 s. The rows
with a score of 2 or more; every other frame scored below 2. The largest score of 8 control photos in the same scan
was 2.05 ([The control photos](#the-control-photos)).

| Frame | Score | Inliers | NCC | Largest moved NCC | Form of the photo | Place in the photo (x, y) |
|---:|---:|---:|---:|---:|---|---|
| 24 | 3.09 | 8 | 0.602 | 0.216 | blue, normal, as is | 2352, 372 |
| 88 | 2.54 | 7 | 0.498 | 0.134 | blue, normal, as is | 2360, 361 |
| 128 | 6.78 | 15 | 0.561 | 0.108 | blue, normal, as is | 2284, 360 |
| 144 | 3.09 | 6 | 0.692 | 0.176 | blue, normal, as is | 2291, 362 |
| 280 | 15.15 | 35 | 0.607 | 0.174 | brightness, normal, as is | 2368, 359 |
| 288 | 17.47 | 28 | 0.661 | 0.037 | blue, normal, as is | 2360, 368 |
| 296 | 11.87 | 26 | 0.489 | 0.032 | blue, normal, as is | 2330, 362 |
| 304 | 15.01 | 22 | 0.763 | 0.080 | brightness, normal, as is | 2316, 361 |
| 312 | 18.10 | 30 | 0.657 | 0.054 | blue, normal, as is | 2365, 373 |
| 320 | 12.99 | 24 | 0.622 | 0.080 | brightness, normal, as is | 2357, 365 |
| 328 | 17.74 | 34 | 0.579 | 0.058 | blue, normal, as is | 2309, 358 |
| 336 | 26.30 | 41 | 0.690 | 0.048 | brightness, normal, as is | 2308, 374 |
| 344 | 10.08 | 14 | 0.765 | 0.044 | brightness, normal, as is | 2276, 372 |
| 352 | 10.43 | 17 | 0.706 | 0.092 | brightness, normal, as is | 2268, 378 |
| 360 | 6.66 | 14 | 0.607 | 0.131 | blue, normal, as is | 2233, 368 |
| 368 | 8.48 | 13 | 0.685 | 0.033 | blue, normal, as is | 2196, 353 |
| 376 | 6.33 | 10 | 0.695 | 0.062 | blue, normal, as is | 2139, 349 |
| 384 | 7.57 | 15 | 0.566 | 0.061 | brightness, normal, as is | 2139, 351 |
| 392 | 4.74 | 11 | 0.474 | 0.043 | blue, normal, as is | 2208, 365 |
| 408 | 2.09 | 10 | 0.468 | 0.259 | blue, normal, as is | 2140, 331 |
| 416 | 4.63 | 10 | 0.590 | 0.127 | brightness, normal, as is | 2158, 360 |
| 840 | 2.00 | 12 | 0.257 | 0.090 | blue, inverted, mirrored | 2151, 337 |
| 880 | 3.98 | 15 | 0.297 | 0.032 | brightness, normal, mirrored | 553, 467 |

Frame 400 scored below 2. Frame 880 has its inliers on a bright contrail and on featureless sky: an artifact, not a
cloud match ([`METHOD.md`](METHOD.md#step-7-frame-by-frame)).

### The best views of the first search

The 19 drone images whose best score is above every control photo's best (3.73). Each is a window of 960 x 720 pixels
of a detail mosaic of the grain-removed video; "at (x, y)" is the corner of the window in the mosaic's pixels. The last
column is the best score of any control photo on the same drone image.

| Drone image | Photo's best score | Inliers | Form of the photo | Best control photo on the same image |
|---|---:|---:|---|---:|
| detail mosaic of frames 227-326, window at (801, 0) | 26.80 | 40 | brightness, normal, as is | 1.11 |
| detail mosaic of frames 227-326, window at (801, 478) | 23.18 | 44 | brightness, normal, as is | 3.73 |
| detail mosaic of frames 227-326, window at (720, 0) | 21.44 | 29 | brightness, normal, as is | 1.32 |
| detail mosaic of frames 227-326, window at (720, 478) | 15.82 | 31 | brightness, normal, as is | 0.65 |
| detail mosaic of frames 310-374, window at (0, 0) | 14.12 | 22 | brightness, normal, as is | 0.73 |
| detail mosaic of frames 310-374, window at (720, 0) | 12.89 | 21 | brightness, normal, as is | 0.09 |
| detail mosaic of frames 227-326, window at (0, 0) | 11.29 | 21 | brightness, normal, as is | 0.83 |
| detail mosaic of frames 355-448, window at (1370, 0) | 11.01 | 20 | brightness, normal, as is | 2.48 |
| detail mosaic of frames 310-374, window at (1521, 540) | 10.03 | 16 | brightness, normal, as is | 1.26 |
| detail mosaic of frames 310-374, window at (720, 540) | 10.00 | 19 | brightness, normal, as is | 1.14 |
| detail mosaic of frames 310-374, window at (1440, 540) | 9.70 | 17 | brightness, normal, as is | 0.97 |
| detail mosaic of frames 310-374, window at (1521, 0) | 9.38 | 22 | brightness, normal, as is | 0.44 |
| detail mosaic of frames 355-448, window at (720, 0) | 8.46 | 13 | brightness, normal, as is | 2.55 |
| detail mosaic of frames 310-374, window at (1440, 0) | 8.18 | 21 | brightness, normal, as is | 0.57 |
| detail mosaic of frames 0-235, whole | 8.12 | 17 | brightness, normal, as is | 0.40 |
| detail mosaic of frames 355-448, window at (1370, 350) | 8.06 | 14 | brightness, normal, as is | 1.03 |
| detail mosaic of frames 355-448, window at (0, 0) | 5.43 | 10 | brightness, normal, as is | 0.25 |
| detail mosaic of frames 227-326, window at (0, 478) | 4.74 | 12 | brightness, normal, as is | 1.81 |
| detail mosaic of frames 310-374, window at (0, 540) | 4.15 | 7 | blue, normal, as is | 0.55 |

The best view: 40 inliers, NCC 0.736 against 0.066 moved, photo box x 2056-2409, y 286-414.

### Where it lands

| Check | Value |
|---|---|
| The place of the 19 best views (all their inliers) | photo x 1775-2650, y 286-451 |
| The place in single frames | photo x 2014-2639, y 290-450 |
| Drone images whose best placement is within 150 photo pixels of one point | 13, at photo x 2268, y 363 |
| The same for any control photo | at most 1 (0 for 17 of the 20, 1 for 3) |

### The control photos

The 20 control photos are not in this repository; their scores are. The first search gave each of them the same 93
drone images, 8 forms, 5 tiles and 3 sizes as the photo. Consensus: the largest number of different drone images whose
best placement (score 2 or more) lands within 150 photo pixels of one place. `tools/find_match.py --photo <file>`
searches a control photo of your own in the same way as the photo (see [`REPRODUCE.md`](REPRODUCE.md)).

| Control photo | Best score | Inliers | NCC | Largest moved NCC | Form of the photo | Drone image | Consensus |
|---|---:|---:|---:|---:|---|---|---:|
| IMG_1844 | 3.73 | 8 | 0.545 | 0.079 | blue, normal, mirrored | detail mosaic of frames 227-326 | 1 |
| IMG_1837 | 2.55 | 8 | 0.509 | 0.191 | brightness, inverted, mirrored | detail mosaic of frames 355-448 | 1 |
| IMG_1832 | 2.05 | 6 | 0.403 | 0.061 | blue, normal, mirrored | frame 896, grain-removed video | 1 |
| IMG_1843 | 1.81 | 10 | 0.278 | 0.097 | brightness, normal, mirrored | detail mosaic of frames 227-326 | 0 |
| IMG_1840 | 1.73 | 6 | 0.353 | 0.064 | brightness, normal, mirrored | long mosaic of frames 1337-1488 | 0 |
| IMG_1855 | 1.72 | 7 | 0.289 | 0.043 | brightness, normal, as is | long mosaic of frames 1337-1488 | 0 |
| IMG_1839 | 1.70 | 7 | 0.383 | 0.141 | blue, normal, as is | detail mosaic of frames 310-374 | 0 |
| IMG_1830 | 1.70 | 6 | 0.412 | 0.129 | brightness, inverted, mirrored | frame 632, grain-removed video | 0 |
| IMG_1845 | 1.48 | 9 | 0.192 | 0.028 | blue, normal, as is | detail mosaic of frames 1337-1372 | 0 |
| IMG_1853 | 1.32 | 6 | 0.248 | 0.029 | brightness, inverted, mirrored | detail mosaic of frames 227-326 | 0 |
| IMG_1842 | 1.23 | 7 | 0.193 | 0.017 | blue, inverted, as is | detail mosaic of frames 1337-1372 | 0 |
| IMG_1834 | 1.14 | 8 | 0.188 | 0.046 | brightness, normal, as is | detail mosaic of frames 310-374 | 0 |
| IMG_1828 | 1.14 | 8 | 0.188 | 0.046 | brightness, normal, as is | detail mosaic of frames 310-374 | 0 |
| IMG_1854 | 1.11 | 8 | 0.330 | 0.191 | brightness, normal, mirrored | detail mosaic of frames 227-326 | 0 |
| IMG_1827 | 0.97 | 9 | 0.280 | 0.172 | brightness, normal, as is | detail mosaic of frames 310-374 | 0 |
| IMG_1829 | 0.88 | 8 | 0.161 | 0.051 | blue, normal, as is | detail mosaic of frames 355-448 | 0 |
| IMG_1841 | 0.85 | 10 | 0.180 | 0.094 | blue, normal, mirrored | detail mosaic of frames 430-474 | 0 |
| IMG_1833 | 0.78 | 8 | 0.127 | 0.030 | blue, normal, as is | detail mosaic of frames 310-374 | 0 |
| IMG_1845a | 0.73 | 6 | 0.124 | 0.002 | brightness, normal, as is | detail mosaic of frames 430-474 | 0 |
| IMG_1831 | 0.58 | 6 | 0.222 | 0.125 | brightness, inverted, as is | detail mosaic of frames 310-374 | 0 |

Largest 3.73, median 1.27, mean 1.46, standard deviation 0.71. The photo: 26.8, first of 21. IMG_1845a is an edited
copy of IMG_1845.

In the whole-video scan above, 8 of the control photos were searched in the same way as the photo:

| Control photo | Best score in the scan |
|---|---:|
| IMG_1832 | 2.05 |
| IMG_1830 | 1.70 |
| IMG_1839 | 1.57 |
| IMG_1840 | 1.34 |
| IMG_1833 | 1.14 |
| IMG_1844 | 1.02 |
| IMG_1827 | 0.65 |
| IMG_1841 | 0.43 |

The control photos are not included, so the tools of this repository cannot search them for you. On 3 December 2026
`tools/find_match.py` searched all 20 of them with the command of
[`REPRODUCE.md`](REPRODUCE.md) (`--band textured --all-frames`: the 760 rows with the most texture, 187 frames). The
copies were 2808 x 1872 px; the tool turns a portrait photo to landscape. Each search took 270-322 s. Best score of
each photo:

| Control photo | Best score | Control photo | Best score | Control photo | Best score | Control photo | Best score |
|---|---:|---|---:|---|---:|---|---:|
| IMG_1827 | 0.69 | IMG_1828 | 1.26 | IMG_1829 | 0.82 | IMG_1830 | 0.76 |
| IMG_1831 | 0.90 | IMG_1832 | 0.33 | IMG_1833 | 0.75 | IMG_1834 | 1.44 |
| IMG_1837 | 1.53 | IMG_1839 | 0.89 | IMG_1840 | 2.03 | IMG_1841 | 1.42 |
| IMG_1842 | 1.35 | IMG_1843 | 0.98 | IMG_1844 | 1.50 | IMG_1845 | 1.15 |
| IMG_1845a | 1.63 | IMG_1853 | 1.36 | IMG_1854 | 1.27 | IMG_1855 | 1.05 |

The largest is 2.03 (IMG_1840, frame 912). It is the only frame of the 20 searches with a score of 2 or more, so its
consensus is 1; the other 19 photos have a consensus of 0. The photo, searched over the same 187 frames with its own
band: 21.84, consensus 18 (table above). These scores come from this repository's tool, not from the first search in
the table above it. For the same control photo the two differ by up to 2.2 (IMG_1844: 3.73 in the first search, 1.50
here); we did not look for the cause.

### The planted views

The 8 planted views of the first search ([`METHOD.md`](METHOD.md#step-6-the-power-check)). This repository has no
tool that makes planted views, so these numbers are not repeated. Found: the top placement of the view has a median
inlier error below 12 photo pixels.

| View | Made from | Enlargement | Other changes | Blur (pixels) | Top score | Inliers | NCC / largest moved | Error (photo pixels) | Found |
|---|---|---|---|---:|---:|---:|---|---:|---|
| P1 | brightness | 2.0 | JPEG | 2.5 | 19.6 | 37 | 0.55 / 0.02 | 3.3 | yes |
| P2 | brightness, inverted | 3.0 x 3.9 | H.264 | 4 | 15.7 | 29 | 0.59 / 0.05 | 3.0 | yes |
| P3 | red channel, cirrus sky | 1.6 | JPEG, turned -4 degrees | 3 | - | - | - | - | no (no placement) |
| P4 | blue channel | 4.5 | H.264 | 5 | 6.6 | 18 | 0.57 / 0.20 | 1.8 | yes |
| P5 | brightness, mirrored | 6.0 | JPEG | 6 | - | - | - | - | no (no placement) |
| P6 | brightness, gamma 0.6 | 2.5 | turned 8 degrees, hot wing, H.264 | 3 | 5.5 | 15 | 0.62 / 0.25 | 6.7 | yes |
| P7 | green channel, inverted | 3.5 | JPEG | 4 | 26.9 | 35 | 0.81 / 0.05 | 2.0 | yes |
| P8 | brightness | 2.0 x 3.6 | H.264 | 3 | 31.7 | 47 | 0.77 / 0.10 | 3.5 | yes |

6 of 8 found, each as the top result of its view. The best wrong placement in any view scored 2.8.

### Summary of the first search

| Check | First search |
|---|---|
| The photo's best score | 26.8 (a window of the detail mosaic of frames 227-326; 40 inliers) |
| Control photos: largest, median | 3.73, 1.27 (20 photos) |
| Rank of the photo | first of 21 |
| Drone images above every control photo's best | 19 (86 placements), all on the cloud group |
| The most drone images at one place: photo, control photos | 13, at most 1 |
| Planted views found | 6 of 8 |
| Best wrong placement in a planted view | 2.8 |
| Time of the search of the photo | 71 s (30 s for the points, 41 s for the search; CPU, 3 threads) |

## The full path

The included video made again from the original video, with the published tools of the two other repositories
([`REPRODUCE.md`](REPRODUCE.md#full-path-from-the-original-video)), at the commits that we tested: `fea95acf` of the
grain repository and `7e7a84c1` of the shake repository ([`SOURCES.md`](SOURCES.md#the-two-other-repositories)). Run
on 2 December 2026, on copies of the two repositories, on a 14-core Apple computer that was busy with other work (load
average 46 to 58), so the times are slower than on an idle computer.

| Step | In the folder of | Command | Time | Output |
|---|---|---|---:|---|
| 1 | MH370-Noise-Generator | `python3 tools/clean_drone.py fit` | 88.6 s | `out/clean/grain_fit.json` |
| 2 | MH370-Noise-Generator | `python3 tools/clean_drone.py clean` | 234.9 s | `out/clean/cleaned.mp4`, and three more videos |
| 3 | MH370x-Camera-Shake | `python3 tools/stabilize.py track` | 9.6 s | `out/stabilize/airliner_track.csv` |
| 4 | MH370x-Camera-Shake | `python3 tools/stabilize.py zoom` | 0.2 s | `out/stabilize/zoom_curve.csv`, `offsets.csv`, `zoom.json` |
| 5 | MH370x-Camera-Shake | `python3 tools/stabilize.py render --video ../MH370-Noise-Generator/out/clean/cleaned.mp4 --tag _cleaned` | 67.3 s | `out/stabilize/stabilized_cleaned.mp4`, `comparison_cleaned.mp4` |

In all: 400.6 s (6.7 minutes); about 310 MB of disk; the largest memory use 3,877 MB (step 1). On a fresh copy,
step 5 alone stops with `FileNotFoundError` for `out/stabilize/offsets.csv`: it needs steps 3 and 4 first.

Every number that steps 1, 3 and 4 print equals the expected results of their own repository: for example, the
airliner in 582 of 1,489 frames, and zoom steps at frames 587 and 719 with sizes 2.426 and -1.630 px. Those pages:
https://github.com/MickWest/MH370-Noise-Generator/blob/main/docs/EXPECTED.md and
https://github.com/MickWest/MH370x-Camera-Shake/blob/main/docs/EXPECTED.md.

| Output | SHA-256 on our computer | Note |
|---|---|---|
| `out/stabilize/stabilized_cleaned.mp4` | `d1cee423a270b67d9265696af7efb3d080b85050f176c8ec36afbb0fd022b16e` | the same bytes as the included video |
| `out/clean/cleaned.mp4` | `60ca699e02c089258429f03c26ea2ab9d80b514043b96223d6f0c26e634fa7e1` | the grain-removed video |
| `out/stabilize/zoom_curve.csv` | `ed9eec9286f05e092653e63077660dfac4b81d8ca3a31df9b69fee53068472b1` | the same bytes as `data/zoom_curve.csv` of the shake repository |
| `out/clean/grain_fit.json` | `0da3dca0481ef8dff93284a64d95d301732ea01aa1e751605afd67b7e2671aae` | the same with 21 and with 3 encoder threads |
| `out/stabilize/airliner_track.csv` | `a11f0bedf3d2c8d94e04dba3f98fa70fa0e3d8aa28f0603dc00e928554da806e` | the same with 21 and with 3 encoder threads |
| `out/stabilize/offsets.csv` | `339e98b3b2807fffe841008a945cbe6a0b168e6d395d22a66046a3f281c3eb6c` | the same with 21 and with 3 encoder threads |
| `out/stabilize/zoom.json` | `6090a94fea7d95e119d0c3b5ebbfd510d1895a93bf3e560a59a71cd07d5ba85f` | the same with 21 and with 3 encoder threads |

The two videos have the same bytes only with the same x264 build (core 164 r3108) and the same number of encoder
threads. x264 sets that number from the number of processor cores: on our computer, 21 at 1280 x 720 and 1920 x 1080,
and 11 at 640 x 360. On most other computers the videos differ ([Another encoder run](#another-encoder-run)).

**What the full path must reproduce.** The same search result within the limits of steps 3 and 5, not the same bytes.
Run steps 1 to 6 with `VIDEO=<your stabilized_cleaned.mp4> bash tools/run.sh`.

Tool versions: Python 3.11.13; NumPy 2.4.6; opencv-python-headless 5.1.0.95; matplotlib 3.10.7; FFmpeg 7.1.1 with
libx264 core 164 r3108; macOS arm64, 14 logical processors.

## Another encoder run

The same five steps, with x264 limited to 3 threads in both repositories and everything else the same: a stand-in
for a computer with another number of cores. The outputs that x264 does not write (`grain_fit.json`,
`airliner_track.csv`, `offsets.csv`, `zoom_curve.csv`, `zoom.json`) are byte for byte the same. Every video differs. No
frame of the 3-thread `stabilized_cleaned.mp4` (SHA-256
`11c50693bd557fdbfeef3bf64f4dca338602225151e942602cbec822cd92a060`) is the same as in the included video: the
differences are the rounding of another encoder run. The frames hardly move: on every 8th frame (187 frames), the
shift between the two files is 0.050 pixel on average (its size), at most 0.134 pixel (at most 0.11 pixel across and
0.12 pixel down). Levels are 8-bit levels (0-255); "mean difference" is the mean absolute difference of a frame, given as
its mean over the frames and, in parentheses, its largest value.

| Comparison | Frames | Luma (brightness), mean difference | RGB, mean difference | Largest pixel difference (luma) | Shift between the frames, largest across / down |
|---|---|---:|---:|---:|---|
| `stabilized_cleaned.mp4`, 3 threads, against the included video | all 1,489 | 0.198 (0.336) | 0.632 (0.917) | 28 | 0.11 / 0.12 px |
| the same | 280-416 | 0.204 (0.258) | 0.696 (0.808) | 14 | |
| `cleaned.mp4`, 3 threads, against our file | all 1,489 | 0.072 (0.181) | 0.391 (0.640) | 20 | 0.11 / 0.08 px |
| the same | 280-416 | 0.059 (0.078) | 0.444 (0.541) | 14 | |

Luma PSNR of the 3-thread `stabilized_cleaned.mp4`: 54.3 dB on average, lowest 50.6 dB (frame 1165); in frames
280-416 lowest 53.5 dB (frame 297).

These numbers come from the first version of `tools/compare_videos.py`, which measured the same quantities. The
included version, run on 3 December 2026 on the same two pairs of files (`--frames 280-416`, the shift every 8th
frame), gives every number in the table and the PSNR line again to the digits shown: 0 identical frames in each pair;
luma 0.1976 (0.3357) and 0.2043 (0.2576), RGB 0.632 (0.9168) and 0.6958 (0.8077), largest 28 and 14; for
`cleaned.mp4` luma 0.072 (0.1809) and 0.0594 (0.0783), RGB 0.3912 (0.6395) and 0.444 (0.5405), largest 20 and 14;
largest shift across / down 0.1143 / 0.12 and 0.1132 / 0.0802 px. From its table `out/compare_videos.csv`: the shift is
0.050 pixel on average in size and at most 0.134 pixel, and the luma PSNR is lowest at frame 1165 (50.61 dB) and, in
frames 280-416, at frame 297 (53.46 dB). Each run took about 15 s.

**The search on the 3-thread file**, the number that a reader on another computer needs: the crop check passes with 31
of 35 match frames (step 3), and the search of the photo gives a best score of 20.66 with the XL file and 18.68 with
the L file, both on the cloud group (step 5). Both are inside the limits of the included video.
