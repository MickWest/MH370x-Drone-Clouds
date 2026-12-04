# Reproduce the result

**In short.** You can repeat this work in two ways. The **quick path** starts from the video in this repository,
[`videos/stabilized_cleaned.mp4`](../videos/stabilized_cleaned.mp4), and runs only this repository's tools. The **full
path** starts from the original video. Two other repositories take out the grain and the shake, and then the quick path
runs on the file that they make. In our run, the full path took about 7 minutes of computing and about 310 MB of disk,
before the search. Both paths end with the same search. The photo is in this repository
([`photo/TCom_Aerials0022_XL.jpg`](../photo/TCom_Aerials0022_XL.jpg), included with permission from Textures.com), so
you need to buy or download nothing from the stock site.

One command runs the quick path: `bash tools/run.sh` ([Quick path](#quick-path-from-the-included-video)). The commands
of the two other repositories and their times on this page come from a run on 2 December 2026; our numbers for every
step are in [`EXPECTED.md`](EXPECTED.md). Words such as grain, shake, placement, score and planted view are explained in
[`GLOSSARY.md`](GLOSSARY.md). If you want to check the result without our numbers in view, read [Work blind](#work-blind)
first.

## What you need

- **Python 3.11** (tested: 3.11.13; we have not tested other versions). The two other repositories need Python 3.10 or
  later.
- **FFmpeg.** The full path needs FFmpeg 5.1 or later: both of its tools use FFmpeg's option `-fps_mode`. FFmpeg must
  have the x264 encoder (libx264). The Homebrew build that we used has it. To check yours:
  `ffmpeg -hide_banner -encoders | grep libx264`. The tools of this repository read the video with OpenCV;
  `tools/compare_videos.py` also needs FFmpeg and ffprobe.
- **Memory.** The search of the photo needs about 10 GB of free memory the first time that it reads a photo (9.0 GB at
  the peak on our computer), and about 2.3 GB after that, when it reads the photo's points from `out/scratch/`. The
  crop check needs less. The full path used up to 3,877 MB (in the fit of the grain), so have about 4 GB free for it.
- **Disk.** The included video is 20 MB, the photo 3.9 MB and the weights 55 MB. The search keeps the photo's points in
  `out/scratch/` (about 20 MB for each copy of the photo); each run writes less than 1 MB of results. The full path wrote
  about 220 MB of videos and tables.
- **No graphics card.** The tools run on the processor (CPU).
- **The weights** of SuperPoint + LightGlue: one download of 55 MB from Hugging Face ([Get the weights](#get-the-weights)).
- **For the chance level only:** control photos of your own ([Control photos](#control-photos)).

Setup for each system:

- **Mac:** FFmpeg from https://ffmpeg.org or `brew install ffmpeg`.
- **Linux:** `sudo apt install ffmpeg python3-venv`.
- **Windows:** use WSL (Windows Subsystem for Linux) and follow the Linux line, or a GitHub Codespace (a Linux computer
  in the browser).

## Install

From this folder:

```bash
python3 -m venv .venv && . .venv/bin/activate && python3 -m pip install -r requirements.txt
```

This command makes a separate Python environment in the folder `.venv`, switches to it, and installs the packages of
[`requirements.txt`](../requirements.txt). Use a fresh environment: the headless OpenCV package of that file clashes
with a normal `opencv-python` in the same environment. In a new terminal window, `. .venv/bin/activate` switches to the
environment again. Run the commands of the quick path from this folder. The full path says where to run each of its
commands.

**On Linux,** pip takes PyTorch from PyPI by default. That build also downloads NVIDIA's libraries for graphics cards
(the metadata of torch 2.7.0 lists them for Linux on x86_64 processors). The tools do not use a graphics card. To get
the smaller build for the processor only, install PyTorch from PyTorch's own index first. The GitHub workflow does
this:

```bash
python3 -m pip install "torch==2.7.0" --index-url https://download.pytorch.org/whl/cpu
python3 -m pip install -r requirements.txt
```

The same environment can run the tools of the two other repositories. Their `requirements.txt` files ask for NumPy,
OpenCV (headless) and matplotlib, and this repository's file includes all three. Our run of the full path used one
environment for both of those repositories.

## Get the weights

SuperPoint + LightGlue are two trained neural networks. SuperPoint finds distinctive points in an image and describes
each one. LightGlue pairs the points of two images. Their trained values, the weights, are one file of 55 MB on Hugging
Face. They are not in this repository. You download them once:

```bash
python3 tools/fetch_model.py                  # download into models/lightglue_superpoint/, then check
python3 tools/fetch_model.py --check          # check an existing download; no network
python3 tools/fetch_model.py --from-dir DIR   # take the three files from a folder that holds them, then check
```

`fetch_model.py` prints the license notice below, downloads three files at a fixed revision, and compares the SHA-256
of each file with the value in `tools/common.py`. A SHA-256 is a fingerprint of a file: if one byte changes, the
fingerprint changes. Each line ends with OK, and the last line is PASS. Apart from `fetch_model.py`, no tool of this
repository uses the network.

| What | Value |
|---|---|
| Repository on Hugging Face | `ETH-CVG/lightglue_superpoint` (https://huggingface.co/ETH-CVG/lightglue_superpoint) |
| Revision | `5f5f626efee99f37dbc9eafea879d24d297aeab8` |
| Files | `model.safetensors` (55,016,112 bytes), `config.json` (898 bytes), `preprocessor_config.json` (234 bytes) |

A revision names one saved state of the files. A later change on Hugging Face does not change what this revision
gives. The SHA-256 values in the tool come from the copy that the first search used. On 3 December 2026 they were equal
to what Hugging Face publishes for this revision:

| File | SHA-256 |
|---|---|
| `config.json` | `adea6db482a567b4f01c342b5771f18a0cdcdef047a44974f22e3bf490714471` |
| `model.safetensors` | `320864fabf972cd00ce314e889cf89039e44c238e08d74d2b42d9cf2e80fc867` |
| `preprocessor_config.json` | `481e9a7a4b07cf0230870bf7f5cec1eda3303248e13e2a56bee94825448ff8e0` |

Hugging Face lists the SHA-256 of `model.safetensors` (a Git LFS file) and the git blob SHA-1 of the two small files;
[`EXPECTED.md`](EXPECTED.md#step-2-the-weights) shows both kinds and how they were compared.

To check a copy by hand: `shasum -a 256 models/lightglue_superpoint/*.json models/lightglue_superpoint/*.safetensors`
(on Linux: `sha256sum`), and compare with `MODEL_FILES` in `tools/common.py`.

**The license of the weights.** The weights are not part of this repository, and its MIT license does not cover them.
LightGlue's code and weights are under the Apache-2.0 license. SuperPoint's weights are under Magic Leap's license
"ACADEMIC OR NON-PROFIT ORGANIZATION NONCOMMERCIAL RESEARCH USE ONLY". The Hugging Face model card says that the
combined model carries that license. Read the license on the Hugging Face model card before you download. If you
download the weights, you accept it.

**Versions.** The first search ran with transformers 4.53.2 and torch 2.7, on the CPU. The weights' own `config.json`
names transformers 4.53. The tools call one internal function of transformers' LightGlue code, so keep transformers
at 4.53.2. The Hugging Face model card installs with `pip install -U transformers accelerate`. This repository does not
list `accelerate`: the Python environment in which the first search ran does not have it.

## The photo

The photo is the stock photo Textures.com Aerials0022. A stock photo is a photo that a site sells for use in other
work. This repository includes its XL file, [`photo/TCom_Aerials0022_XL.jpg`](../photo/TCom_Aerials0022_XL.jpg)
(4500 x 2943 pixels), with permission from Textures.com. It is **not** under the MIT License: the Textures.com Terms of
Use cover it ([`photo/README.md`](../photo/README.md); [`SOURCES.md`](SOURCES.md#rights-the-photos-license-and-the-permission)).
The tools use it by default, so you give no argument. To check it:

```bash
shasum -a 256 photo/TCom_Aerials0022_XL.jpg     # on Linux: sha256sum photo/TCom_Aerials0022_XL.jpg
python3 tools/check_inputs.py
```

The first command prints `3448b4eced725cbe8c4db279b2c071a68c43f06711cd10b59fd3e172075a890d`. The file has 3,909,179
bytes. The tools reduce it to 3000 x 1962 pixels (the size of the L file) and give every place in the photo in those
pixels.

**The L file.** The first search used the L file, `TCom_Aerials0022_L.jpg` (3000 x 1962, 2,226,928 bytes, SHA-256
`1ca23ee5198801f20267cc5ac64590361b757627f9c8c6915a201e30dcfa7b8b`). It is not in this repository. If you have it, the
tools accept it: give its path with `--photo` (for example `python3 tools/find_match.py --photo TCom_Aerials0022_L.jpg`,
or `bash tools/run.sh --photo TCom_Aerials0022_L.jpg`). Its numbers are in [`EXPECTED.md`](EXPECTED.md).

**If a SHA-256 differs.** If the included photo is missing or has another SHA-256, the tools stop with FAIL: get the
repository again. A copy given with `--photo` whose SHA-256 is neither value above gets a NOTE when a 30 x 20 thumbnail
of it agrees with the photo's (the search runs, and its numbers can differ a little from ours), and FAIL when it does
not. We have not tested whether a new download from the site today gives the same bytes as our copies.

**Keep it in this repository.** The permission covers this repository. Do not reuse or share the photo, a part of it, or
files made from it (such as the planted views or the outputs in `out/make_crop/`) elsewhere under the MIT License or
any other license of this repository. For any other use, get the photo and its license from Textures.com. The file
[`.gitignore`](../.gitignore) keeps other copies and sizes of the photo, the folders `controls/`, `models/` and `out/`,
and every other file whose name starts with `TCom_`, out of git.

## Control photos

**What they are.** The chance level of this work comes from 20 control photos: aerial photos of clouds that are not
the photo. They come from another flight (25 January 2012), taken with another camera body: 19 exposures, and one
edited copy of one of them (IMG_1845a, which stays in the set). Three of them are themselves stock photos of the same
site. The first search treated each control photo exactly as it treated the photo: the same code, frames, forms of the
photo, scales and limits. The best score of each control photo shows what chance gives. Details:
[`SOURCES.md`](SOURCES.md#the-control-photos-not-in-this-repository) and
[`METHOD.md`](METHOD.md#step-5-the-chance-level).

**They are not in this repository.** We may not share them. Their scores are in [`EXPECTED.md`](EXPECTED.md#the-control-photos).

**Bring your own controls.** `tools/find_match.py` searches any photo with the same freedom as the photo:

```bash
python3 tools/find_match.py --photo controls/IMG_1827.jpg --band textured --all-frames
```

Put the photos in `controls/` (git-ignored), and run the command once for each photo. `--band textured` uses the 760
rows of the photo with the most texture, the rule of the first search for its control photos. The best scores of your
set give the chance level for that set, not for ours. Aerial photos of cumulus clouds, like the photo, make the hardest
test.

## Quick path: from the included video

**What this path does:** it checks the inputs, gets the weights, runs the crop check, cuts the crop again from the
photo, searches the photo, and compares every result with ours. Each step writes only into `out/`.

The included video is the output of step 2 of the [full path](#full-path-from-the-original-video): frames 0-1488 of the
original video (62 seconds), with the grain and then the shake taken out. It has 1280 x 720 pixels, 24 frames a second,
1,489 frames and no sound. The tools can also read the grain-removed video of step 1 of the full path, which still has
its shake: give it with `--video` (or `VIDEO=...` for `run.sh`). That video is not in this repository; the full path
makes it.

**All steps at once.**

```bash
bash tools/run.sh                  # every step, with the included photo
bash tools/run.sh --crop-only      # the crop check only: the steps that GitHub runs
bash tools/run.sh --photo PATH     # every step, with another copy of the photo (size L or XL)
```

Settings by environment: `PYTHON` (default `python3`); `VIDEO` (another copy of the video, for example your file from
the full path); `MODEL_DIR` (a folder that holds the three files of the weights); `THREADS` (processor threads of the
crop check and the search; default 4). Each step writes its screen output to `out/<step>.txt`. The script ends with
`PASS: every step`, or with `FAIL:` and the names of the steps that failed.

**Step 1. Check the inputs** (seconds).

```bash
shasum -a 256 videos/stabilized_cleaned.mp4      # on Linux: sha256sum videos/stabilized_cleaned.mp4
python3 tools/check_inputs.py
```

The first command prints `d1cee423a270b67d9265696af7efb3d080b85050f176c8ec36afbb0fd022b16e  videos/stabilized_cleaned.mp4`.
The second prints PASS for the video and the photo, and for the weights after step 2 (before it, NOT RUN).

**Step 2. Get the weights** ([Get the weights](#get-the-weights)).

```bash
python3 tools/fetch_model.py
```

**Step 3. The crop check** (about 3 minutes on 4 threads).

```bash
python3 tools/check_crop.py
```

The repository holds one small crop of the photo, `data/aerials0022_crop.png`: the cloud group that the search found,
in the colors of the drone video. This step searches frames of the included video for the crop: frames 280-416, every
4th. It also runs control conditions, which must not match: the crop mirrored, the crop inverted, the placement moved,
and frames 480-1488 (every 8th), after the opening zoom. Frames 0-272 and 424-472 (every 8th) are reported only,
because the wide frames of the opening show the same cloud group weakly. The control frames and the limits come from
the margins of two measured runs. It writes `out/crop/summary.json`, `out/crop/frames.csv` and `out/crop/figure.png`,
and prints a line for each frame, a table of the checks, and PASS or FAIL by the rule of
[`METHOD.md`](METHOD.md#the-check-with-no-photo). This check is not a discovery: the crop comes from the place that the
search found. It shows that the match is in your copy of the video.

**Step 4. The crop against the photo** (seconds).

```bash
python3 tools/make_crop.py
```

It cuts the crop again from the included photo, recolors it by the rule in `data/aerials0022_crop.json`, and compares
it with `data/aerials0022_crop.png`. From the XL file the pixels are identical; from the L file they differ by about
half a level. It writes `out/make_crop/`.

**Step 5. Search the photo** (about 1 minute the first time, and half a minute after that).

```bash
python3 tools/find_match.py                  # frames 280-416, every 8th
python3 tools/find_match.py --all-frames     # frames 0-1488, every 8th (about 3.5 minutes)
```

The search gets the whole upper band of the photo (rows 0-759 at 3000 x 1962) and every tested frame. Nothing tells it
where to look. It uses single frames only, as decided for this repository; the first search also used mosaics of many
frames. It tries all 8 forms of the photo (brightness or blue channel; normal or inverted; as it is or mirrored), so
"not mirrored, normal polarity" stays a result of the search and not an input. Every setting is in
[`METHOD.md`](METHOD.md#settings-of-the-search) and in `tools/common.py`. It writes `out/find_match/<tag>/result.json`,
`frames.csv` and `figure.png`, and prints the best placement, the place in the photo where most frames land, and its
own comparison with `tools/expected_find.json`.

**Step 6. Compare.**

```bash
python3 tools/compare_expected.py out
```

It prints a table with one row for each check (our number, the accepted range, your number, and PASS, FAIL or NOT RUN)
and a last line that counts them. NOT RUN means that the output of that check is not in `out/`; it is not a failure.
After `bash tools/run.sh --crop-only`, the two checks of steps 4 and 5 are NOT RUN. The tool ends with an error if a
check fails or if no check ran. Our numbers are in [`EXPECTED.md`](EXPECTED.md). To work blind, read it only after your
own run.

**Not in this release.** The first search also searched 20 control photos and 8 planted views (test views made from
the photo, with a known true place). Their numbers are in [`EXPECTED.md`](EXPECTED.md#the-first-search). This
repository has no tool that makes planted views, and the control photos are not included.

## Full path: from the original video

**What this path does:** it makes the included video again from the original video, with the published tools of two
other repositories, and then runs the quick path on your own file.

- The grain repository, https://github.com/MickWest/MH370-Noise-Generator, takes out the grain: the fine random noise
  that the Add Grain generator laid over the picture. Its page on this step:
  https://github.com/MickWest/MH370-Noise-Generator/blob/main/docs/CLEAN.md
- The shake repository, https://github.com/MickWest/MH370x-Camera-Shake, takes out the shake: the small, fast jitter
  that two After Effects `wiggle()` expressions gave the picture. Its page on this step:
  https://github.com/MickWest/MH370x-Camera-Shake/blob/main/docs/STABILIZE.md

Both hold the original video, `videos/drone.mp4` (SHA-256
`f11499cc30c23b6ab3cc3284bf601597c16f243e828b55d93a039fbecc07d251`). The commands below that read it (`fit`, `clean`,
`track` and `zoom`) print whether it has this SHA-256.

**Get the three repositories.** Put them side by side in one folder, under their own names, so that
`../MH370-Noise-Generator` works from the shake repository:

```bash
mkdir mh370-videos && cd mh370-videos
git clone https://github.com/MickWest/MH370-Noise-Generator
git clone https://github.com/MickWest/MH370x-Camera-Shake
git clone https://github.com/MickWest/MH370x-Drone-Clouds
python3 -m venv .venv && . .venv/bin/activate
python3 -m pip install -r MH370x-Drone-Clouds/requirements.txt
```

The two repositories' files take about 90 MB (more with their git history). We ran the commands below on the commits
`fea95acf99f7779ed2e7947c6ec8042eed589304` of the grain repository and `7e7a84c13b35f161fbfe6f0741e11f275c4afd71` of the
shake repository ([`SOURCES.md`](SOURCES.md#the-two-other-repositories)). The `main` branch of each can move on. To use
the tested commits:

```bash
git -C MH370-Noise-Generator checkout fea95acf99f7779ed2e7947c6ec8042eed589304
git -C MH370x-Camera-Shake checkout 7e7a84c13b35f161fbfe6f0741e11f275c4afd71
```

**Step 1. Take out the grain** (about 5.5 minutes in our run).

```bash
cd MH370-Noise-Generator
python3 tools/clean_drone.py fit      # about 1.5 minutes: how strongly the grain shows in each color channel
python3 tools/clean_drone.py clean    # about 4 minutes: out/clean/cleaned.mp4, and three more videos
cd ..
```

`fit` writes `out/clean/grain_fit.json`, which `clean` needs. `clean` always writes four videos (176 MB in all). The
next step uses only `out/clean/cleaned.mp4` (28.7 MB): the grain-removed video. The page CLEAN.md lists `all` (four
steps: palette, fit, check, compression) before `clean`. `fit` alone is enough here, and it is shorter.

What you will see (from our run): each command starts with
`input drone.mp4: SHA-256 matches the drone video (YouTube copy, 1280x720, 3,282 frames)`. Among other lines, `fit`
prints `fit: 213 frames; correlation of the fine detail with the grain, per frame: median -0.84 (-0.94 to -0.40)` and
`fit: scale of the grain by frame: frames 0-329 median 0.79, 330-449 1.01, 450-1488 1.03`. `clean` ends with
`clean: wrote cleaned.mp4, cleaned_gray.mp4, grain.mp4 and comparison_noise.mp4 in` and the name of the folder. Every
number that `fit` printed in our run is in the section "The grain taken out of the drone video" of the grain
repository's https://github.com/MickWest/MH370-Noise-Generator/blob/main/docs/EXPECTED.md.

**Step 2. Take out the shake** (about 1.3 minutes in our run).

`render` needs `track` and `zoom` first: they make the file `out/stabilize/offsets.csv`, which holds the offset of each
frame. On a fresh copy, `render` alone stops with `FileNotFoundError` ([If something fails](#if-something-fails)).

```bash
cd MH370x-Camera-Shake
python3 tools/stabilize.py track      # about 10 seconds: the airliner in every frame
python3 tools/stabilize.py zoom       # under a second: the zoom and the offset of every frame
python3 tools/stabilize.py render --video ../MH370-Noise-Generator/out/clean/cleaned.mp4 --tag _cleaned
                                      # about 1 minute: out/stabilize/stabilized_cleaned.mp4
cd ..
```

What you will see (from our run): `track` prints
`track: airliner found (40 px or more, not at an edge) in 582 of 1489 frames`. `zoom` prints the steps of the zoom at
frames 587 and 719 and the sizes 2.426 px and -1.630 px, and ends with
`zoom: against data/zoom_curve.csv: the same (largest difference 0.0000)`. `render` ends with
`render: 1489 frames -> stabilized_cleaned.mp4, comparison_cleaned.mp4`. These are the numbers of the section "The
stabilized video" of the shake repository's https://github.com/MickWest/MH370x-Camera-Shake/blob/main/docs/EXPECTED.md.
`render` also writes `out/stabilize/comparison_cleaned.mp4`: the grain-removed video beside the stabilized one, at
1920 x 1080.

**Step 3. Check your file, then run the quick path on it.**

```bash
cd MH370x-Drone-Clouds
shasum -a 256 ../MH370x-Camera-Shake/out/stabilize/stabilized_cleaned.mp4     # on Linux: sha256sum
VIDEO=../MH370x-Camera-Shake/out/stabilize/stabilized_cleaned.mp4 bash tools/run.sh
```

`run.sh` gives that video to every step (each tool also takes `--video`). What you will see: on the computer that made
the included video, your file has the SHA-256 of the included video. On most other computers it has another SHA-256.
The next section says why. Then `check_inputs.py` prints NOTE, not FAIL, when the file has the size and the frame count
of the included video, and the crop check and the search compare it with the values of the included video.

**What the full path must reproduce:** the same search result, within the limits of the checks in
[`EXPECTED.md`](EXPECTED.md), not the same bytes.

**Times.** Our times come from an Apple computer with 14 cores that was busy with other work at the time (load average
46 to 58). An idle computer can be faster.

| Command | Time in our run | Writes |
|---|---:|---|
| `clean_drone.py fit` | 88.6 s | `out/clean/grain_fit.json` |
| `clean_drone.py clean` | 234.9 s | `out/clean/cleaned.mp4`, `cleaned_gray.mp4`, `grain.mp4`, `comparison_noise.mp4` |
| `stabilize.py track` | 9.6 s | `out/stabilize/airliner_track.csv` |
| `stabilize.py zoom` | 0.2 s | `out/stabilize/offsets.csv`, `zoom_curve.csv`, `zoom.json` |
| `stabilize.py render --video ... --tag _cleaned` | 67.3 s | `out/stabilize/stabilized_cleaned.mp4`, `comparison_cleaned.mp4` |
| All five | 400.6 s (6.7 minutes) | `out/clean/` 176 MB, `out/stabilize/` 44 MB |

## Is it the same file?

**On the computer that made it, yes, byte for byte.** On 2 December 2026 the full path made
`out/stabilize/stabilized_cleaned.mp4` with the SHA-256 of the included video,
`d1cee423a270b67d9265696af7efb3d080b85050f176c8ec36afbb0fd022b16e`. The grain-removed video of step 1,
`out/clean/cleaned.mp4`, had the SHA-256 of the file from which the included video was made,
`60ca699e02c089258429f03c26ea2ab9d80b514043b96223d6f0c26e634fa7e1`. The file `out/stabilize/zoom_curve.csv` was the
same as the shake repository's `data/zoom_curve.csv`. This is claim C1 of [`METHOD.md`](METHOD.md#the-claims).

**On most other computers the bytes differ, and the frames differ only by rounding.** The video encoder x264 splits its
work among threads. Each thread may look for motion only in the parts of earlier frames that are done, so the output
depends on the number of threads. By default x264 uses 1.5 threads for each logical processor, with a limit that the
picture height sets. On our 14-core computer that gave 21 threads for 1280 x 720 and 1920 x 1080, and 11 for
640 x 360. Another build of x264 also changes the bytes. So byte identity needs x264 core 164 r3108 with 21 threads. We
have tested it only on the computer that made the file. Another version of FFmpeg may also convert colors in another
way: not tested.

**How much the frames differ.** We ran the same five commands with x264 limited to 3 threads, with everything else the
same:

- No frame of the 3-thread file is identical to the included video (0 of 1,489).
- The frames hardly move. On every 8th frame (187 frames), the shift between the two files is 0.050 pixel on average
  (its size, whatever its direction), and at most 0.134 pixel (at most 0.11 pixel left-right and 0.12 pixel up-down).
- The brightness (luma) of a frame differs by 0.198 levels on average, of 256 levels (0.336 in the frame with the
  largest difference). The largest difference of one pixel is 28 levels. In color (RGB): 0.632 levels on average
  (0.917 at most).
- The peak signal-to-noise ratio (PSNR) of the brightness, a standard measure of how close two pictures are (higher is
  closer), is 54.3 dB on average, and 50.6 dB at the lowest (frame 1165).
- In frames 280-416, where the photo matches strongly: 0.204 levels on average (0.258 at most); the largest difference
  of one pixel is 14 levels; the lowest PSNR is 53.5 dB (frame 297).
- The grain-removed video alone, 3 threads against the exact file: 0.072 levels on average (0.181 at most); in frames
  280-416, 0.059 (0.078).
- The files that x264 does not write are byte for byte the same with 21 and with 3 threads: `grain_fit.json`,
  `airliner_track.csv`, `offsets.csv`, `zoom_curve.csv` and `zoom.json`.

These differences are the rounding of another encoder run, not a different stabilization. They change the scores of
single frames, but not the result: on the 3-thread file the crop check passes (31 of 35 match frames against 32), and
the search finds the same place in the photo (best score 20.66 against 21.84 with the XL file). Both runs:
[`EXPECTED.md`](EXPECTED.md#another-encoder-run).

To compare your file with the included video frame by frame:

```bash
python3 tools/compare_videos.py videos/stabilized_cleaned.mp4 ../MH370x-Camera-Shake/out/stabilize/stabilized_cleaned.mp4 --frames 280-416
```

It decodes both files with FFmpeg, writes one row for each frame to `out/compare_videos.csv` (the mean and largest
differences, the PSNR, and every 8th frame the shift), and a summary to `out/compare_videos_summary.json`. Two encoders
seldom give the same bytes; the search result is what must agree.

## Run it on GitHub

The workflow `check` ([`.github/workflows/check.yml`](../.github/workflows/check.yml)) runs on GitHub's machines at
every push and pull request. In a fork, open the **Actions** tab and allow workflows there (GitHub turns them off in a
new fork). Then choose **check > Run workflow**. The workflow has two jobs. The job "the crop check":

1. installs Python 3.11, PyTorch 2.7.0 for the processor only, and the packages of `requirements.txt` on a Linux
   machine;
2. downloads the weights at the pinned revision and checks their SHA-256 (GitHub keeps them in its cache, by revision,
   for later runs);
3. runs `bash tools/run.sh --crop-only`: the check of the inputs (the SHA-256 of the included video, of the included
   photo and of the weights), the crop check, and the comparison;
4. shows the table of PASS, FAIL and NOT RUN on the run's summary page, and attaches `out/` to the run.

The job "the dated records" installs numpy and OpenCV only, runs `python tools/check_provenance.py --not-reached-ok`,
shows its table on the summary page, and attaches `out/provenance/` (the fetched records and `report.json`). A record
that the archive does not serve to GitHub's machine at that time is NOT REACHED and does not fail the job; a record
with other bytes or other content fails it ([`VERIFY.md`](VERIFY.md#when-an-automated-fetch-fails)).

GitHub shows the time and the table of each run on the run's summary page (Actions > check); the crop check stops
after 45 minutes, the dated records after 20. By the author's decision the workflow does not run the search of the
photo (step 5) or the full path. The search runs on your computer, with `bash tools/run.sh`.

## Work blind

The strongest check is one that our numbers cannot steer. To work blind:

1. Run the search (step 5 of the quick path) before you read [`EXPECTED.md`](EXPECTED.md), the results in the
   [README](../README.md) or [`METHOD.md`](METHOD.md). Steps 3 and 4 use the crop, which shows where the match is: run
   `python3 tools/find_match.py --all-frames` first, alone. On this page, step 3 of the quick path and the section "Is
   it the same file?" name the frames of the match: skip them.
2. Write down where in the photo the best placements land, in which frames, at which scale, and whether the photo is
   mirrored or inverted there. If you have control photos of your own, write down the best score of each one.
3. Then compare with [`EXPECTED.md`](EXPECTED.md) and the README.

If you write your own search, give it the whole photo, or its whole upper band, and every frame. Give each control
photo exactly the same freedom. Report it as independent code ([`CONTRIBUTING.md`](../CONTRIBUTING.md)).

## If something fails

- **`FileNotFoundError` for `out/stabilize/offsets.csv`** (from `stabilize.py render`): run
  `python3 tools/stabilize.py track` and then `python3 tools/stabilize.py zoom` first, in the shake repository's folder.
  `python3 tools/stabilize.py all` also makes that file; it also makes that repository's other videos and figures. The
  page STABILIZE.md of the shake repository does not say this before the render of the grain-removed video; this page
  does.
- **`clean` stops at once:** it needs `out/clean/grain_fit.json`. Run `python3 tools/clean_drone.py fit` first.
- **`ModuleNotFoundError`** (for example `No module named 'numpy'` or `'transformers'`): switch to the environment
  (`. .venv/bin/activate`) and install the packages again.
- **`ffmpeg: command not found`, or an error about `-fps_mode`:** install FFmpeg 5.1 or later
  ([What you need](#what-you-need)).
- **The SHA-256 of your video differs:** after the full path on another computer, that is expected
  ([Is it the same file?](#is-it-the-same-file)). If the SHA-256 of `videos/stabilized_cleaned.mp4` differs, your copy
  is damaged or changed: get it again.
- **The photo is missing, or its SHA-256 differs:** see [The photo](#the-photo).
- **The SHA-256 of the weights differs:** do not use them. Delete `models/lightglue_superpoint/` and download them
  again with `python3 tools/fetch_model.py`. If the SHA-256 still differs, please report it
  ([`CONTRIBUTING.md`](../CONTRIBUTING.md)).
- **The computer runs out of memory:** the first search of a photo needs about 10 GB; later runs about 2.3 GB. The fit
  of the grain used up to 3,877 MB. Close other programs, or use a computer with more memory.
- **On Linux, the PyTorch download is very large:** install the build for the processor only ([Install](#install)).
- **Your own code finds few matches:** in the first search, LightGlue in transformers 4.53 lost matches when several
  pairs of images went into one call (7 against 99 correct matches on one planted view). Give it one pair of images
  per call. The tools here do so.

## Who did this

This page was drafted on 2 December 2026 by Claude (Anthropic's AI), directed by the author, Mick West, who asked for a
full path from the original video through the two other repositories, and for a quick path on the included video.
Another Claude agent ran the full path on fresh copies of the two other repositories: it timed each command, compared
the bytes of each output with the included files, and ran the test with 3 encoder threads. The facts on this page come
from that run, from runs of this repository's tools on the same day, from the pages of the two other repositories, and
from the pages of Textures.com as another agent read them on 2 December 2026. The independent cross-checks were made by
separate Claude agents that wrote their own code, not by a different AI. This repository had no Codex audit. No person
outside the work has checked this page by hand. An outside replication took the full path on 3 December 2026, on
Linux, and the search of the video that it made passed all 8 checks (best score 24.27, frame 328;
[issue 1](https://github.com/MickWest/MH370x-Drone-Clouds/issues/1)).
