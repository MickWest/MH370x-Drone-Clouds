# Method

**In short.** The search looks for parts of the photo in frames of the video, in two stages. First it pairs
distinctive points of a frame with points of the photo. Then it compares the fine detail of the pixels at the
placement that the points give. Every result is judged against the same search on 20 control photos, which shows what
chance gives, and on views planted from the photo, which shows what a true match gives.

This page describes the search that found the match, as it first ran on 2 December 2026 (the first search), with its
settings and its numbers. Those numbers come from code that is not in this repository, and most of them come from
other inputs than the included video. The public tool, `tools/find_match.py`, repeats that search with no change of
method, on single frames of the included video. Its own numbers are in [`EXPECTED.md`](EXPECTED.md). How the match was
found, the second method that checked the place, the earlier searches that missed, and a test of which parts of the
search are needed (the ablation): [`WHAT_FOUND_IT.md`](WHAT_FOUND_IT.md).

Terms. **Cloud group**: the group of cumulus clouds at the right of the photo's cloud band. The matched points of the
19 best drone images of the first search lie in photo x 1775-2650, y 286-451 (pixels of the photo's L file, 3000 x
1962; x to the right, y down); most matches fall in x 2000-2650. **Drone image**: one image of the video's background
that a search uses: a single frame, or (in the first search) a window of a mosaic. This page uses "view" only for the
planted views. **Placement**: the fitted map that puts part of the photo onto a drone image (a shift, a scale across
and down, a turn and a slant). **Inliers**: the point pairs that agree with one placement. **Form** (or variant): one
of 8 forms of the photo ([Inputs](#inputs)). **Enlargement**: video pixels for each photo pixel. **Chance level**: the
best score that the control photos reach in the same search; each search has its own. Other words are in
[`GLOSSARY.md`](GLOSSARY.md).

## The claims

Each claim has an ID, for challenges and replication reports ([`CONTRIBUTING.md`](../CONTRIBUTING.md)). "First
search" marks a number of the first search.

| ID | Claim | Checked by |
|---|---|---|
| C1 | The included video is frames 0-1488 of the original video, with the grain and the shake taken out by the published tools of the two other repositories. On the computer that made it, the full path gives the same bytes (x264 core 164 r3108, 21 encoder threads). With 3 encoder threads the frames differ by rounding only: no measured frame moved by more than about 0.13 pixel (0.050 pixel on average, in 187 sampled frames), and the brightness of a pixel differed by about 0.2 of a level on average (of 256). | the full path ([`REPRODUCE.md`](REPRODUCE.md)); `shasum -a 256`; `tools/compare_videos.py` |
| C2 | The cloud group of the photo is part of the distant cloud layer of the opening zoom: strong in frames 280-416, weak in the wide frames 24, 88, 128 and 144. In the frames tested, nothing else passes the chance level, except one frame (880), which is rejected ([Step 7](#step-7-frame-by-frame)). | `tools/find_match.py --all-frames` |
| C3 | The cloud group appears not mirrored, with normal polarity (brighter in the photo is bluer in the video). In the 19 best drone images of the first search it is turned by -3.1 to +5.8 degrees; in single frames by up to about 12 degrees. Over frames 280-416 its enlargement grows from about 1.3 to about 5.2 (video pixels for each pixel of the photo's L size), and its place moves smoothly across the photo. | `tools/find_match.py`, which tries all 8 forms; `tools/check_crop.py` (the enlargement) |
| C4 | The search is blind to the place: it gets the whole upper band of the photo and every tested frame, and nothing tells it where to look. It is not blind to the photo: the photo was chosen because a similarity was noticed by eye. | the inputs of the tool; [`WHAT_FOUND_IT.md`](WHAT_FOUND_IT.md#how-it-started) |
| C5 | 20 control photos, searched with the same freedom, score far below the photo (first search: at most 3.73 against 26.8). | the scores in [`EXPECTED.md`](EXPECTED.md); with your own control photos, `tools/find_match.py --photo <file> --band textured` |
| C6 | The search finds views planted from the photo at their true place (first search: 6 of 8). Its misses show its limits: smooth cirrus, and enlargements above about 5. | the records of the first search ([Step 6](#step-6-the-power-check)); this release has no tool that makes planted views |
| C7 | The large near cumulus of the opening frames do not match the photo with the allowed placements. A later search found a candidate source for parts of them, a second photo, Aerials0005_5 ([`RESULTS.md`](RESULTS.md#a-second-photo-for-the-near-clouds-a-candidate)); no tool of this release repeats that search. | `tools/find_match.py` (Aerials0022 only) |
| C8 | Frames 280-416 of the included video match the recolored crop of the photo. The mirrored crop, the inverted crop, the moved placement and the frames after the opening zoom do not. | `tools/check_crop.py` |
| C9 | The photo existed by 20 October 2010: the Wayback Machine captured the stock site's thumbnail of it then, and the same bytes until 14 February 2014. The thumbnail's pixels are this photo, with the same frame. | `tools/check_provenance.py` (records A1 and A3; by hand: [`PROVENANCE.md`](PROVENANCE.md), "Repeat the checks") |

## The idea in plain words

The question is simple: is part of this one photo in the video's clouds, and where? It is hard because almost nothing
about the placement is known. The photo can be anywhere in a frame, at any size, turned a little, slanted, recolored
into the video's false colors, and partly covered.

1. **Points.** A trained network, SuperPoint, marks small distinctive points in a frame and in the photo: a corner of
   a cloud edge, a dark notch, a bright knot. For each point it writes a description: a list of numbers that sums up
   the small patch around the point. A second trained network, LightGlue, pairs points of the frame with points of
   the photo whose descriptions agree. If part of the photo is really in the frame, many pairs agree on one
   placement. Pairs that form by chance point in many directions.
2. **Pixels.** Points can agree by chance, and clouds look alike. So each placement is then tested on the pixels.
   The photo is laid onto the frame with that placement, and the fine detail of the two is compared. A true placement
   lines up much better at its own place than with the same placement moved by half the size of the matched area, in
   any of 8 directions.

SuperPoint and LightGlue are learned: their authors set their internal values (the weights) by training on large sets
of other photos, so that the same point gets a similar description in two views of a scene. Their rules are not
written by hand. This work uses the published weights as they are
([`SOURCES.md`](SOURCES.md#the-model-weights-not-in-this-repository)). It does not train or change them. The ablation
showed that classic, untrained point detectors find the same place too
([`WHAT_FOUND_IT.md`](WHAT_FOUND_IT.md#the-matcher-question)).

Think of a jigsaw piece. The piece is a small part of the video's background. Try the piece in every place of one
picture, the photo, and then in 20 other pictures, the control photos. A piece that fits one place in one picture,
and no place in 20 other pictures, comes from that picture. A second test checks the tester: pieces cut from the photo
on purpose, and then changed, must be found at their true place (the planted views).

## Inputs

- **The included video**, [`videos/stabilized_cleaned.mp4`](../videos/stabilized_cleaned.mp4): frames 0-1488 of the
  original video (the first 62 seconds), with the grain and the shake taken out (claim C1). 1280 x 720 pixels, 24
  frames a second, 1,489 frames. The picture area is the 960 x 720 middle of the frame (columns 160-1119), between
  black side bars.
- **The tested frames.** The public tool reads the video in order and tests every 8th frame: by default frames
  280-416, and with `--all-frames` frames 0-1488.
- **The value of each pixel.** The video is in false color: it shows each brightness as a color from a fixed scale.
  In the cloud background its colors run from (R 31, G 0, B 100) to (R 18, G 0, B 165), on a scale of 0-255. Along
  that line the blue value alone gives the place on the color scale, so the search reads the blue channel.
- **The mask.** Pixels that are not background are left out: objects that the false colors show as hot, such as the
  aircraft; the gray aiming marks and text; the black bars and edges; and the bright orbs. The mask holds every pixel
  with green above 3, red above 60, or blue below 40 or above 235, and every pixel within 15 pixels of one. In the
  included video the stabilization moves the picture, so the black edges move too (up to about 60 pixels left-right
  and 95 pixels up-down in the zoomed-in frames). The mask finds them again in each frame.
- **The photo.** The stock photo Textures.com Aerials0022. This repository includes its XL file,
  [`photo/TCom_Aerials0022_XL.jpg`](../photo/TCom_Aerials0022_XL.jpg) (4500 x 2943 pixels), with permission from
  Textures.com; it is not under the MIT License ([`SOURCES.md`](SOURCES.md#the-photo)). The tools use it by default.
  They also accept the L file, `TCom_Aerials0022_L.jpg` (3000 x 1962 pixels; the XL file is exactly 1.5 times it, with
  the same frame), which the first search used and which is not in this repository.
  The search uses the photo at the width of the L file, and its upper band, rows 0-759: the sky, the cirrus, the band
  of cumulus and the horizon. Nothing else about the place is given. Photo coordinates on these pages are pixels of the
  L file; for the XL file, multiply them by 1.5.
- **8 forms of the photo.** Whoever recolored the photo for the video could have made its bright parts blue or dark,
  and could have mirrored it. So the search tries every combination: the photo's brightness (luminance) or its blue
  channel; normal or inverted; as it is or mirrored. Normal means that brighter in the photo is bluer in the video.
  Every form gets the same freedom, so "normal, not mirrored" (claim C3) is a result of the search, not an input.

## Why the grain and the shake are taken out first

**In short.** The search compares fine cloud detail. The grain adds fine detail of its own, so it is taken out first.
Then the shake is taken out, so that the background moves only with the camera's zoom and pan. Neither step reads the
photo.

- **The grain.** The drone video carries a layer of synthetic noise, the output of the Add Grain effect, number for
  number (https://github.com/MickWest/MH370-Noise-Generator). It changes in every frame, covers the whole picture, and
  is not in the photo. It adds detail that the photo does not have, both to the points that SuperPoint finds and to
  the pixels that the dense check compares. Its generator is known, so the grain of each frame can be computed and
  subtracted (https://github.com/MickWest/MH370-Noise-Generator/blob/main/docs/CLEAN.md).
- **The shake.** The camera shake is two After Effects `wiggle()` expressions
  (https://github.com/MickWest/MH370x-Camera-Shake). It moves the whole picture in every frame, by up to about 60
  pixels left-right and 95 pixels up-down in the zoomed-in frames. The expressions are known, so each frame can be moved
  back (https://github.com/MickWest/MH370x-Camera-Shake/blob/main/docs/STABILIZE.md).
- **The order.** The grain is fixed to the screen. So it is taken out first, while it is still where the generator
  put it. Then the frames are moved.
- **The shake does not hide a match.** The search matches each frame on its own. The first search found the place in
  frames of the grain-removed video, which still shakes, and in frames of the included video
  ([Step 7](#step-7-frame-by-frame)). The included video is the stabilized one for two reasons. It is the end product
  of the published tools of the two other repositories. And its background moves only with the zoom and the pan, so
  the place of the photo follows a smooth path from frame to frame.
- **What the two steps cannot do.** Neither tool reads the photo or any other cloud photo. One subtracts a computed
  noise; the other moves whole frames. They cannot put the photo's clouds into the video.
- **What they cost.** The stabilization leaves black edges, which the mask removes. Each step writes the video again
  with the x264 encoder. In a test that stands in for another computer, this changed a pixel by about 0.2 of a level
  on average (claim C1; [`EXPECTED.md`](EXPECTED.md)).
- **The original video.** One check, not a search: on frame 336 of the original video, with its grain and its shake,
  the placement that the search found in the grain-removed frame gives a band-passed correlation of 0.568, against
  0.068 at the best moved placement (in the grain-removed frame: 0.688 and 0.049). The placement was already known. A
  full search of the original video was not run.

## Settings of the search

Steps 1-4 below explain each row of this table. You can skip the table on a first reading.

The middle column gives the settings of the first search, which found the match. The public tool keeps them. It
changes only the drone images: single frames of the included video, as the ablation showed that single frames alone
find the match ([`WHAT_FOUND_IT.md`](WHAT_FOUND_IT.md#which-parts-found-the-match-the-ablation)).

| Setting | First search (2 December 2026) | Public tool (`tools/find_match.py`) |
|---|---|---|
| Drone images | 93: 69 windows (960 x 720) of 24 mosaics of the grain-removed video, and 24 single frames (the 12 most textured frames between 475 and 1336 of the grain-removed video and of the included video) | single frames of the included video, every 8th frame (by default frames 280-416; with `--all-frames`, frames 0-1488) |
| Matcher | SuperPoint + LightGlue | the same: the method that found the match ([`WHAT_FOUND_IT.md`](WHAT_FOUND_IT.md#the-matcher-question)) |
| Value of a pixel; mask | blue channel; the mask of [Inputs](#inputs) | the same |
| Size steps | each drone image reduced by 1.5, 2.25 and 3.4 | the same |
| Preparation of a drone image | masked pixels filled from their neighbors; blur 1 pixel; stretch (1 % and 99.5 %); local contrast boost (CLAHE: clip 3, tiles of about 96 pixels) | the same |
| Photo band and tiles | rows 0-759; 5 tiles of 1000 x 760 pixels, 500 pixels apart | the same (the photo at the width of the L file) |
| Forms of the photo | 8 | 8 |
| Preparation of the photo | blur 2 pixels; stretch; CLAHE | the same |
| Points (SuperPoint) | detection threshold 0.0015; at most 512 points in each image or tile; no point within 4 pixels of a masked pixel | the same |
| Screen | all 120 combinations of each drone image (3 sizes x 5 tiles x 8 forms): quick pairs (mutual nearest neighbors, ratio 0.95) and one placement (RANSAC, 6 pixels); the 6 best go on | the same |
| Pairs (LightGlue) | one pair of images in each call; pairs with a confidence of at least 0.1 | the same |
| Placements | up to 3 for each pair of images, each with at least 6 inliers within 5 pixels | the same |
| Limits of a placement | scale 0.33-3 times the size step; one direction at most 3.5 times the other; turn at most 40 degrees; a flip only for a mirrored form | the same |
| Dense check | band-pass of 1.2 and 6 pixels; segment = outline of the inliers, widened by 10 pixels; placement moved by half the segment size in 8 directions | the same |
| Score | inliers x max(0, NCC at the placement - largest NCC moved) | the same |
| Computer | CPU, 3 threads; weights at revision `5f5f626e`, offline | CPU, 4 threads by default; the same weights |

## Step 1: points in the frame and in the photo

**What it does.** SuperPoint marks distinctive points in each prepared image and describes each one.

- **Sizes.** In the opening zoom the photo's clouds are enlarged from about 1 (the wide frames) to about 5.4 video
  pixels for each photo pixel. Points compare best at about the same size. So each drone image is searched at three
  reduced sizes: reduced by 1.5, by 2.25 and by 3.4. Each size covers enlargements up to about 1.5 times larger or
  smaller than itself.
- **The drone image.** The blue channel, with its masked pixels filled from their neighbors, is blurred by 1 pixel and
  stretched: the darkest 1 % and the brightest 0.5 % of the pixels go to the ends of the range. Then a local contrast
  boost (CLAHE, contrast-limited adaptive histogram equalization) brings out faint cloud detail.
- **The photo.** Each of the 8 forms of the band is blurred by 2 pixels, stretched and boosted in the same way, and cut
  into 5 overlapping tiles.
- **Left out in the first search, to save time:** the photo's red and green channels (after the preparation they
  correlate with its brightness at 0.985 and 0.968; the blue channel, at 0.89, was kept); the sizes 1.0 and 5.1 (at
  5.1 a first test left too few points); and enlargements above about 5.

The public tool: the same.

## Step 2: pairs of points

**What it does.** For each drone image it finds the few combinations of size, tile and form that are worth a closer
look, and then pairs their points with LightGlue.

- **The screen.** Each drone image has 120 combinations (3 sizes x 5 tiles x 8 forms). For each one, points are first
  paired in a quick way: a point of the drone image and a point of the photo are paired when each is the other's
  closest description, and that description is closer than the next one (ratio 0.95). Then one placement is fitted to
  these pairs (step 3). The 6 combinations with the most agreeing pairs go on.
- **LightGlue** pairs the points of those 6 combinations and gives each pair a confidence (a number from 0 to 1; not
  the score of step 4). Pairs with a confidence of at least 0.1 are kept.
- **One pair of images in each call.** LightGlue lost pairs when several pairs of images went through it in one call
  (7 against 99 correct pairs on one planted view). So every call takes one pair of images.
- **The freedom.** For the photo: 93 drone images x 120 = 11,160 screened combinations, 558 LightGlue pairs, and up
  to 1,674 placements. The search of the photo took 71 s (30 s for its points, 41 s for the search). Every control
  photo gets exactly the same freedom.

The public tool: the same, with the screen. The ablation found that the screen is not needed
([`WHAT_FOUND_IT.md`](WHAT_FOUND_IT.md#which-parts-found-the-match-the-ablation)).

## Step 3: placements

**What it does.** It fits placements to the pairs, and keeps only placements that a layer of the video could have.

- **A placement** is an affine map: a shift, a scale across and a scale down, a turn and a slant. It maps the photo
  onto the drone image.
- **RANSAC** (random sample consensus) tries many small random sets of pairs, fits a placement to each set, and keeps
  the placement that the most other pairs agree with. The pairs that agree with it to within 5 pixels are its inliers.
- **Up to 3 placements for each pair of images.** A frame can hold more than one layer, and a layer seen in
  perspective does not follow one flat map across a whole frame. So after the first placement, a second and a third
  are fitted to the pairs that are left. Each needs at least 6 inliers.
- **Limits.** A placement may scale at most 3 times more or less than its size step, stretch one direction at most 3.5
  times more than the other, and turn at most 40 degrees. It may flip the photo only when the form is a mirrored one.
  The same limits hold for every photo.

The public tool: the same.

## Step 4: the dense check and the score

**What it does.** It tests each placement on the pixels, and gives it a score.

1. The photo, in the form of the placement, is laid onto the drone image with the placement.
2. Both images go through a band-pass filter: the difference of two blurs, of 1.2 and of 6 pixels. It keeps details
   between about 1 and 6 pixels in size, and removes broad shading and haze.
3. The NCC of the two images is taken over the segment: the outline of the inliers, widened by 10 pixels, without the
   masked pixels.
4. The same NCC is taken with the placement moved by half the segment's size, in each of 8 directions.
5. **Score = inliers x max(0, NCC at the placement - the largest NCC with the placement moved).**

**Why the moved placements.** Smooth or striped texture also lines up a little to one side, so it can get a high NCC
almost anywhere. A true match lines up at its own place only. The score counts only the part of the NCC that the
placement's own place adds. For example, the best score of the first search, 26.8, is 40 inliers x (0.736 - 0.066).

**Why the product.** A score needs both: many points that agree on the placement, and pixels that agree at it. The
ablation measured this: inliers alone separate the photo from the control photos by 2.0 times, the NCC alone by 1.6
times, and their product by 7.2 times ([`WHAT_FOUND_IT.md`](WHAT_FOUND_IT.md#which-parts-found-the-match-the-ablation)).

The public tool: the same.

## Step 5: the chance level

**What it does.** It runs exactly the same search on 20 cloud photos that are not the photo. Their best scores show
what chance gives with this freedom.

- **The control photos** are 20 aerial cloud photos from another flight (25 January 2012), taken with another camera
  body than the photo: 19 exposures, and one edited copy of one of them. They are JPEG copies of raw files that Jonas
  De Ro made public. The stock site's page of 2013 credits the photo, Aerials0022, to the same name
  ([`PROVENANCE.md`](PROVENANCE.md)). So the control photos may be the work of the same photographer as the photo:
  the same eye and the same kind of subject. That makes them hard controls.
- **Three of them are stock photos.** IMG_1842, IMG_1843 and IMG_1844 are Textures.com Aerials0028 _2, _3 and _4: the
  photos that others found in 2023 behind the clouds of the satellite video
  ([`SOURCES.md`](SOURCES.md#the-control-photos-not-in-this-repository)).
- **How they were searched.** In the first search they were JPEG copies of 2808 x 1872 pixels, turned to landscape,
  enlarged to a width of 3000 pixels, and searched in their band of 760 rows with the most fine detail. That choice
  gives each control photo the most texture that it has, so it can only raise the chance level. The public tool does
  the same with `--band textured`.
- **The same freedom.** The same code, the same 93 drone images, the same 8 forms, 5 tiles and 3 sizes, the same
  screen, LightGlue, limits and dense check.
- **The result (first search).** The best scores of the 20 control photos were 0.58 to 3.73 (median 1.27). So the
  chance level of the main search is 3.73. The photo's best was 26.8: 7.2 times the largest control. The photo is
  first of 21. The largest control score, 3.73, is that of IMG_1844 (Aerials0028 _4). See
  [figure 4](../figures/fig4_scores.png).
- **What "first of 21" means.** If the photo were just one more cloud photo, chosen like the controls, it would come
  first 1 time in 21 (about 5 %). That is the only probability that 20 controls can give. And the photo was not chosen
  like them: it was chosen by eye. The size of the gap is the stronger evidence. But 20 control scores cannot tell how
  rarely chance reaches 26.8: they are too few to show how chance scores spread, and they are skewed (median 1.27,
  largest 3.73). So no probability is given for the gap, and no "number of standard deviations".
- **Many drone images, one place.** 19 drone images (86 placements) scored above every control photo's best, and all
  19 are on the cloud group. 13 different drone images put their best placement within 150 photo pixels of one point
  of the photo (x 2268, y 363); no control photo had more than 1 (0 for 17 of them, 1 for 3). On the same drone image,
  the best control photo scored 0.09-3.73 where the photo scored 4.1-26.8.
- **What the best chance matches look like.** The strongest control placement (3.73) has 8 inliers on one bright
  near cumulus, with a mirrored form of the photo. The best placements of the control photos use many forms, mirrored
  and inverted ones among them. The 19 best drone images of the photo all use normal forms that are not mirrored: 18
  its brightness, 1 its blue channel.
- **In the whole-video scan** of step 7, 8 of the 20 control photos went through the same scan, and reached 0.43-2.05.
  Which 8, and why not all 20: [Step 7](#step-7-frame-by-frame).
- **The control photos are not in this repository.** Their scores are ([`EXPECTED.md`](EXPECTED.md)). Any folder of
  cloud photos can serve as controls: the tool searches each one with the same freedom, and their best scores give
  the chance level for that set.

## Step 6: the power check

**What it does.** It tests the search on views made from the photo, whose true place is known. A search that cannot
find these cannot be trusted to find the real thing.

- **The planted views (first search).** Eight test frames of 1280 x 720 pixels, with black side bars like the video.
  Each holds a 960 x 720 view made from part of the photo: crops of the cloud band or the sky; a perspective map plus
  a smooth random warp of 8-20 pixels; enlargements of 1.6 to 6 (two of them enlarged more in one direction: 3.0
  across and 3.9 down, and 2.0 across and 3.6 down); recolored to the video's colors from the photo's brightness, red,
  green or blue channel; one inverted, one from the inverted green channel, one with a changed brightness curve (gamma
  0.6), one mirrored; blurred by 2.5-6 pixels; with noise; saved as JPEG at quality 40 or passed through H.264; and
  with a fake airliner, orbs, a contrail, aiming marks, text and a large hot wing over part of the view.
- **Found** means: the best placement of the view has a median inlier error below 12 photo pixels.
- **The result (first search).** 6 of 8 views were found at their true place, each as the top result of its view.
  The best wrong placement in any view scored 2.8. The two misses show the limits: smooth cirrus with few corners, and
  an enlargement of 6 with 6 pixels of blur and heavy JPEG blocks (beyond the largest size step).
- **What it shows.** The search finds a planted part of the photo after strong changes, and wrong placements in those
  views stay below the chance level of step 5. It also shows what the search can miss: smooth cirrus, and enlargements
  above about 5. So "nothing found" in a part of the video does not mean "nothing there".
- The planted views are made from the photo, so they are never part of this repository. This release has no tool that
  makes them.

## Step 7: frame by frame

**What it does.** It tests single frames, one at a time, with no mosaic. (The main search of the first search also
used mosaics; see [`WHAT_FOUND_IT.md`](WHAT_FOUND_IT.md#the-video-images).) The first search ran two checks of single
frames. They differ in how much freedom they had and in their controls, so each has its own chance level.

- **The whole-video scan (first search): the blind test of single frames.** Every 8th frame of the grain-removed video
  (187 frames, 0-1488), each searched with the full freedom (8 forms, 5 tiles, 3 sizes, the screen, LightGlue,
  placements and the dense check), in 111 s.
  - **Its chance level is 2.05.** 8 of the 20 control photos went through the same scan: IMG_1827, IMG_1830, IMG_1832,
    IMG_1833, IMG_1839, IMG_1840, IMG_1841 and IMG_1844. Their best scores in any frame were 0.43-2.05. The notes of
    the first search do not say how these 8 were chosen, or why the other 12 were not run; its log also shows a ninth
    control run that did not finish. The 8 include IMG_1844, the strongest control photo of the main search.
  - **The photo.** 21 frames scored above 2.05, and all 21 put their best placement on the cloud group, with normal
    forms that are not mirrored. In frames 280-416, 17 of 18 sampled frames scored above 2.05, and 16 of 18 above 4
    (frame 400 scored 1.48, and frame 408 2.09). The best was 26.3 at frame 336 (41 inliers, NCC 0.69 against 0.05
    moved). The wide frames 24, 88, 128 and 144 put the cloud group at about 1 video pixel per photo pixel, with scores
    2.5-6.8: weaker, but at the same place.
  - **Elsewhere** only two frames reached 2. Frame 840 scored 2.0, below the scan's chance level, with a mirrored form.
    Frame 880 scored 4.0, above it. Frame 880 is rejected for five reasons: it used a mirrored form; it pointed to
    another part of the photo (x 553, y 467); it did not repeat in the sampled frames next to it; its matched points
    lie on a contrail (the trail of an aircraft, which the mask does not remove) and on featureless sky; and 4.0 is
    close to the largest chance score of the main search (3.73). The dense cross-check also rejected it
    ([`WHAT_FOUND_IT.md`](WHAT_FOUND_IT.md#the-second-independent-method)).
- **The frame-level check (first search).** Every 8th frame from 224 to 456 of the grain-removed video (frames 224,
  232, ...) and of the included video (frames 228, 236, ...), each searched alone, with all 5 tiles and the 3 sizes,
  but with one form: brightness, normal, as it is. That form was chosen after the main search had found it, and this
  check ran no control photos. So it has no chance level of its own, and it cannot show that the match is not mirrored.
  It shows where in the photo each single frame lands.
  - Grain-removed video: every sampled frame from 280 to 416 (18 frames) put its best placement on the cloud group,
    with scores 3.5-26.3 (16 of 18 above 4). Frames 224-272 and 424-456 scored 0-2.7.
  - Included video: every sampled frame from 284 to 412 (17 frames) put its best placement on the cloud group, with
    scores 2.4-20.2 (15 of 17 above 4). The other sampled frames scored 0-3.4.
- **How to read one score of 2 to 4.** One such score can come from chance: a control photo reached 3.73 in the main
  search. What chance did not give is many drone images or frames at one place in the photo. In the main search no
  control photo put more than 1 drone image near one place (the photo: 13). In the whole-video scan no control photo
  scored above 2.05 in any frame (the photo: 21 frames, all at one place).
- **A smooth path.** The center of the inliers moves from about photo x 2400 (frames 280-330) to about 2150 (frames
  380-416), while the enlargement grows from about 1.3 to about 5.2 (video pixels for each pixel of the photo's L
  size; the crop check gives 1.33-5.19). That is the opening zoom and pan, seen as
  one path across one part of the photo.
- **The turn of a single frame varies more.** In frames 284-412 of the included video, the best placement is turned
  by -2.0 to 11.7 degrees (the largest at frame 308). The 19 best drone images of step 5 were turned by -3.1 to +5.8
  degrees.
- **What is matched in a frame.** In frame 336 the matched segment is the upper band of the frame: the layer of cloud
  tops with a dark base. The large bright cumulus in the lower part of the same frame do not match (claim C7).

The public tool: every 8th frame of the included video, with all 8 forms and the settings of the first search. Its
numbers: [`EXPECTED.md`](EXPECTED.md).

## The check with no photo

**In short.** A small crop of the photo, recolored like the drone video, is searched for in frames of the included
video, with controls. It needs only the crop, not the whole photo, and it is the check that GitHub runs on every
change. It is not a discovery: the crop is cut around the place that the search found. It can only confirm that place
again, on your copy of the video. (The whole photo is in this repository too, for the search: [Inputs](#inputs).)

- **The crop**, `data/aerials0022_crop.png`, made by `tools/make_crop.py` from the included photo: photo x 1775-2649,
  y 250-469 (pixels of the L file), 875 x 220 pixels, about 3 % of the photo's area. [Figure 2](../figures/fig2_where_in_photo.png)
  shows where it lies in the photo.
- **Its colors** follow a fixed rule. The photo's brightness is stretched between its 0.5 % and 99.5 % levels in the
  crop, and then mapped onto the color scale of the drone video, measured from the video: brighter = bluer, from
  purple to violet-blue. The levels and the color scale are in `data/aerials0022_crop.json`. Nothing is fitted to the
  frames that the check tests.
- **The search** is that of the public tool, with the crop in place of the photo: SuperPoint, LightGlue, up to 3 local
  placements (not mirrored; scale 0.33-3 times the size step; turn at most 40 degrees), and the dense check.
- **The frames.** Match frames: 280-416, every 4th frame (35 frames). Control frames: 480-1488, every 8th frame, after
  the opening zoom. Frames 0-272 and 424-472 (every 8th) are reported only, not used as controls: the wide frames show
  the same cloud group weakly, and frames 444 and 452 put weak placements near it.
- **Control conditions:** the control frames with the crop as it is; the crop mirrored left-right, in the match
  frames; the crop with its brightness inverted, in the match frames; and the placement moved by half the segment, in
  the match frames.

**The pass rule.** `tools/check_crop.py` prints PASS when all of these hold:

1. At least 75 % of the match frames match. A match frame matches when its best placement of the crop scores 5 or
   more, and puts the photo point at the center of the picture within 60 photo pixels across and 40 down of the path
   that the placements of the first search give for that frame.
2. Every control score stays below 10: the control frames, the crop mirrored and the crop inverted.
3. In every matching frame, the largest NCC with the placement moved stays below 0.40.

**How the limits were set.** From the margins of two runs on 2 December 2026: one on the included video, and one on a
rebuild of it with 3 encoder threads (the frames differ by rounding only; a stand-in for another computer). The score
of a single frame changed by 3.9 on average (11 at most) between the two runs, so the limits leave room. The control
limit is 10, not 5, because a decoy crop of the same size from another cloud band of the photo reached a chance score
of 6.72 (it failed the check, as it should: 0 of 35 match frames matched). The largest control score of the real crop
was 3.03. The rule was written after those numbers were seen, so the check confirms the place on your copy of the
video; it is not a blind test. The rule is written in `tools/check_crop.py`. The numbers of the two runs:
[`EXPECTED.md`](EXPECTED.md#step-3-the-crop-check).

The crop shows pixels of the photo. Like the photo, it is the property of Textures.com, is included with permission
from Textures.com, and is not under the MIT License ([`LICENSE`](../LICENSE), exception 3).

## How the match was first found

The order of the work, the second method that checked the place, the earlier searches that missed and why, and the
test of which parts of the search are needed: [`WHAT_FOUND_IT.md`](WHAT_FOUND_IT.md).

## What was fitted, and where each value came from

The control photos get the same values and the same freedom as the photo. So a value that helps a chance match helps
the control photos as much. What decides is the gap between the photo and the control photos.

| Value | Where it came from |
|---|---|
| The weights of SuperPoint + LightGlue | Published by their authors; used unchanged (revision `5f5f626e`) |
| The photo's band, rows 0-759 | Chosen by the first search before it ran: the sky, the cirrus, the cloud band and the horizon |
| The size steps 1.5, 2.25 and 3.4 | Chosen; the step 5.1 gave too few points in a first test, so the largest enlargement found is about 5 |
| The thresholds and limits of steps 1-3 | Set by the first search during its development, with planted views |
| The dense check, and the 2-pixel blur of the photo | Added during development: a first version that ranked placements by inliers alone put 3 of 8 planted views first, and wrong placements got up to 16 inliers |
| The rule "found" for a planted view (median error below 12 photo pixels) | Set by the first search |
| The band of each control photo (its 760 rows with the most fine detail) | Chosen to give each control photo the most texture that it has; this can only raise the chance level |
| The one form of the frame-level check (brightness, normal, as it is) | Chosen after the main search found it; the whole-video scan used all 8 forms |
| The 8 control photos of the whole-video scan | Not recorded ([Step 7](#step-7-frame-by-frame)) |
| The pass rules of the two cross-checks | Written after some of their numbers had been seen ([`WHAT_FOUND_IT.md`](WHAT_FOUND_IT.md#the-second-independent-method)) |
| The crop's colors | Its own 0.5 % and 99.5 % brightness levels, and the color scale measured from the drone video; nothing fitted to the tested frames |
| The limits of the crop check | Set from the margins of two runs, after their numbers had been seen ([The check with no photo](#the-check-with-no-photo)) |
| The settings of the public tool | Those of the first search, unchanged, on single frames; the ablation showed that single frames alone find the match ([`WHAT_FOUND_IT.md`](WHAT_FOUND_IT.md#which-parts-found-the-match-the-ablation)) |

The first search's own notes report the changes of its development, with their effect on the planted views. They do
not record whether the photo's own result was seen before the last change. The file times of the work show the tests
on planted views before the first search of the photo; file times are a sign, not a record.

## How much of the video is tested

| Part | Frames | First search | Public tool |
|---|---|---|---|
| Opening (the zoom is frames 0-448) | 0-474 | the long mosaic of frames 0-474 and five detail mosaics; every 8th frame of 224-456 of both videos; every 8th frame of the grain-removed video | every 8th frame |
| Middle | 475-1336 | short stacks and 24 single frames (the most textured); every 8th frame of the grain-removed video | every 8th frame |
| Ending | 1337-1488 | the long mosaic of frames 1337-1488 and one detail mosaic; every 8th frame of the grain-removed video | every 8th frame |
| After the clean, stabilized part | 1489-3281 | not tested: the two other repositories clean and stabilize frames 0-1488 only | not tested |

The opening matches. In the middle and the ending, nothing passed the chance level, except frame 880, which is rejected
for five reasons ([Step 7](#step-7-frame-by-frame)). This does not show that no other part of the photo is there: the
search misses smooth cirrus and enlargements above about 5 (step 6). The large near cumulus of the opening do not
match the photo with the allowed placements. A copy of the photo stretched 2 or 3 times in height, searched only on the
opening, found no new place either: the best placement elsewhere in the photo scored 2.4, and 4 control photos given
the same freedom scored 3.10, 1.75, 0.18 and 1.85. That follow-up was not blind. A steeper perspective, a flip, a turn
above 40 degrees or another photo remain possible (claim C7).

## Weak points

1. **The control photos are few and of one kind.** They are 20 photos from one flight: 19 exposures and one edited
   copy of one of them. Three are themselves stock photos of the same site (Aerials0028 _2, _3 and _4, the clouds of
   the satellite video), and the strongest control of the first search (3.73, IMG_1844) is one of these three. The
   chance level is for cloud photos of this kind under this search, not for every possible photo. If a control photo
   were also part of the drone video, it would score high and raise the chance level. That would make the photo's lead
   smaller, not larger. So such photos cannot make the result look stronger than it is.
2. **The control photos were not prepared exactly like the photo.** They are JPEG copies of 2808 x 1872 pixels,
   enlarged to a width of 3000 pixels and searched in their most detailed band; the photo is searched in its rows
   0-759. The band choice gives each control photo its most detailed rows, but those rows can be land when the
   photo's clouds lie elsewhere. So the rank "first of 21" holds for that procedure. The effect of the small
   enlargement was not measured.
3. **Blind to the place, not to the photo.** The photo was chosen because a similarity was noticed by eye. The control
   photos give a chance level for one photo of this kind. They do not correct for other photos that someone looked at
   before this one was chosen.
4. **More than one search was run.** A first check and the second search missed, and the first search found the place
   ([`WHAT_FOUND_IT.md`](WHAT_FOUND_IT.md#the-searches-that-missed-and-why)). Each was judged against control photos
   with its own freedom, so a miss does not change the chance level of another search. A reader should still know the
   order.
5. **The cross-checks are not blind.** Each had seen the other search's results, and each wrote its pass rule after it
   had seen some of its own numbers ([`WHAT_FOUND_IT.md`](WHAT_FOUND_IT.md#the-second-independent-method)).
6. **Ranks, not probabilities.** If the photo were just one more cloud photo, chosen like the controls, it would come
   first of 21 one time in 21 (about 5 %); the photo was chosen by eye, so even that assumption does not hold exactly.
   The size of the gap (7.2 times the largest control) and the agreement of many drone images at one place are the
   stronger evidence. But 20 control scores are too few to show how rarely chance reaches 26.8, so no probability is
   computed from the gap ([Step 5](#step-5-the-chance-level)).
7. **The drone images are not independent.** The 19 drone images above every control photo are windows of four detail
   mosaics that share frames, and the included video is made from the grain-removed video. The independent parts are
   the four mosaics, the single frames, and the place that each finds by itself.
8. **The whole-video scan ran 8 of the 20 control photos.** Its notes do not say how the 8 were chosen
   ([Step 7](#step-7-frame-by-frame)).
9. **The first search's best numbers do not come from the included video.** 26.8 is a window of a mosaic, and 26.3 a
   frame of the grain-removed video. Of the included video, the first search used 12 single frames of the middle
   (frames 574-1170) in its main search, and every 8th frame of 228-452, with one form, in the frame-level check (scores
   2.4-20.2 in frames 284-412). The public tool measures the included video; its numbers are in
   [`EXPECTED.md`](EXPECTED.md).
10. **Misses.** The search misses smooth cirrus and enlargements above about 5. "Nothing found" in the middle and the
    ending is not evidence that nothing is there.
11. **The near cumulus are not explained** (claim C7).
12. **The second search's range was widened after its miss was traced**
    ([`WHAT_FOUND_IT.md`](WHAT_FOUND_IT.md#4-the-second-search-a-narrow-range-of-sizes)).
13. **The turn of a single frame varies.** The 19 best drone images were turned by -3.1 to +5.8 degrees; single frames
    of the included video reach 11.7 degrees ([Step 7](#step-7-frame-by-frame)).
14. **The encoder.** On another computer the full path gives a slightly different file (claim C1). In the crop check,
    the score of a single frame changed by 3.9 on average (11 at most) between the included video and a rebuild with 3
    encoder threads. The effect on the search of the whole photo was not measured.
15. **The photo's own dates are self-reported.** The archived thumbnail of 2010 is a separate record (claim C9;
    [`PROVENANCE.md`](PROVENANCE.md)).
16. **No person has checked the ablation.** A separate agent computed its key numbers again from each study's own
    result files ([`WHAT_FOUND_IT.md`](WHAT_FOUND_IT.md#which-parts-found-the-match-the-ablation)).
17. **No person outside the work has checked this method with code of their own.** One outside replication ran the
    tools of this repository again, also from the original video, and got the result within the published limits
    ([issue 1](https://github.com/MickWest/MH370x-Drone-Clouds/issues/1)); that repeats the result, not the method
    ([Who did this](#who-did-this)).

## Who did this

This page was drafted on 2 December 2026 by Claude (Anthropic's AI), directed by the author, Mick West, from the notes
and the result files of the work. The first check, the two searches, the cross-checks, the run of the full path and
the ablation were done the same day by Claude agents directed by the author. The independent cross-checks were made by
separate Claude agents that wrote their own code, not by a different AI. This repository had no Codex audit. The two
searches were blind to the place in the photo, not to the choice of the photo. The author made the decisions. By the
author's decision, no review round ran before this first release ([`CHANGES.md`](../CHANGES.md)). No person outside
the work has checked it by hand; one outside replication ran its tools again (item 17).
