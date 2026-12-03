# What found the match, and the searches that missed

**In short.** A blind search found where the stock photo Aerials0022 is in the drone video. A second method, with
its own code, then checked that place. Before the blind search, other searches had missed the match. A later study
found why each one missed, and which parts of the search are really needed. This page tells that story. The match
itself, in detail: [`RESULTS.md`](RESULTS.md). Each step of the search: [`METHOD.md`](METHOD.md). Words used here:
[`GLOSSARY.md`](GLOSSARY.md).

The numbers on this page come from the records of the work of 1 and 2 December 2026. The code that made them is not
in this repository. The tools of this repository repeat the search that found the match
([`METHOD.md`](METHOD.md#settings-of-the-search)), not the searches that missed.

## How it started

A similarity was noticed between the distant clouds in the opening of the drone video and the Textures.com photo
Aerials0022. Mick West directed Claude to look into this with a blind search: a computer search that had the photo and
the video, but no hint of where to look in either, and that searched 20 other cloud photos in exactly the same way as
controls. He then directed Claude to check the result with a second, independent method, and to trace the photo's
history before 2014.

Claude is the AI of the company Anthropic. On this page, an "agent" is one Claude session with its own task.

## The blind search

### What "blind" means here

- **The photo.** The search got the whole upper band of the photo: rows 0-759 of its 1,962 rows, at full width. That
  band holds the sky, the thin cirrus, the band of clouds and the horizon.
- **The video.** The search got images of the video's background from the whole span of frames 0-1488.
- **No hint.** Nothing told the search where to look in the photo or in the video.
- **Not blind to the photo.** The photo was chosen because a similarity was noticed by eye. So the search tests where
  the match is, and whether chance can give it. It does not correct for other photos that someone looked at first.

### Controls and a test of the test

- **20 control photos.** The same code searched 20 other aerial cloud photos in exactly the same way: the same video
  images, the same forms of the photo, the same sizes and the same limits. Their best scores show what chance gives.
  This best score is the chance level.
- **8 planted views.** The agent made 8 test views from parts of the photo: warped, enlarged, recolored, blurred, with
  noise, compression and fake overlays. Their true place is known. A search that cannot find them cannot be trusted
  to find the real thing.
- **All 8 forms of the photo.** Whoever put the photo into the video could have mirrored it, or made its bright parts
  dark. So the search tried every combination: the photo's brightness or its blue channel; normal or inverted; as it
  is or mirrored. Every form got the same freedom. So "normal, not mirrored" is a result of the search, not an input.

### How it compares two pictures

1. **Points.** A trained network, SuperPoint, marks small distinctive points in a video image and in the photo, such
   as a corner of a cloud edge. A second trained network, LightGlue, pairs points that look alike. A placement (a
   shift, a size, a turn and a slant) is fitted to the pairs. The pairs that agree with it are its inliers.
2. **Pixels.** The fine detail of the pixels is compared at that placement, and again with the placement moved by
   half the size of the matched area, in 8 directions. A true match lines up at its own place only.
3. **Score** = inliers x (how much better the fine detail lines up at the placement than at the best moved
   placement). A score needs both: many points that agree, and pixels that agree.

Each step, with its settings: [`METHOD.md`](METHOD.md).

### The video images

- **The main search** used 93 images of the background. 69 were windows of 24 mosaics. A mosaic is one image made by
  aligning many frames of the background. The other 24 were single frames from the middle of the video (frames
  475-1336).
- **The whole-video scan** then searched single frames only: every 8th frame of frames 0-1488 (187 frames), with all
  8 forms of the photo. 8 of the 20 control photos went through the same scan.
- **The frame-level check** searched every 8th frame between frames 224 and 456, with one form of the photo only.
  That form was chosen after the main search had found it, and this check ran no control photos.

The later study (below) showed that single frames alone find the match. So the public tool searches single frames
of the included video only. It keeps all 8 forms of the photo, so that "normal, not mirrored" stays a result.

### The result

| | The photo | The 20 control photos |
|---|---|---|
| Best score of the main search | 26.8 | 0.58 to 3.73 (median 1.27) |
| Video images that score above the best control photo | 19, all on one group of clouds | - |
| Video images whose best placement lands within 150 photo pixels of one point | 13 | at most 1 |
| Planted views found at their true place | 6 of 8 | - |

- **The place.** All 19 of those video images put the match on one group of cumulus clouds at the right of the
  photo's cloud band: photo x 1775-2650, y 286-451, in pixels of the photo's L file (3000 x 1962). See
  [figure 2](../figures/fig2_where_in_photo.png). The scores: [figure 4](../figures/fig4_scores.png).
- **Single frames.** In the whole-video scan the best of the 8 control photos scored 2.05 in any frame. 21 frames of
  the video scored above that, and all 21 put the match on the same group, with forms that are normal and not
  mirrored: the wide frames 24, 88, 128 and 144 (scores 2.5-6.8), and 17 of the 18 sampled frames from 280 to 416 (best
  26.3, frame 336).
- **One frame rejected.** Frame 880 also scored above 2.05 (4.0). It used a mirrored form, it pointed to another part
  of the photo, it did not repeat in the sampled frames next to it, and its points lie on a contrail and on empty sky.
  The dense cross-check (below) also rejected it.
- **What "first of 21" means.** If the photo were just one more cloud photo, chosen like the controls, it would come
  first 1 time in 21 (about 5 %). That is the only probability that 20 controls can give, and the photo was not chosen
  like them. The size of the gap (26.8 against 3.73) and the many video images at one place are the stronger evidence.
  No other probability is given.

## The second, independent method

A separate Claude agent wrote its own code, with a different method: dense correlation with votes. It uses no trained
network. It compares the band-passed pixels of many small pieces of a video image with the photo, at every shift, and
each piece votes for a place. ("Band-passed" means that the broad shading is taken out and the fine detail is kept.)

1. **Its own blind search missed at first.** It searched only the two long mosaics (frames 0-474 and 1337-1488). Its
   best score, 32.1, came 8th of 21 against the same 20 control photos (control photos: median 23.0, largest 40.8).
   These are vote scores, another kind of number: do not compare them with the scores above. Why it missed is told
   [below](#4-the-second-search-a-narrow-range-of-sizes).
2. **Its check of the place: the dense cross-check.** This agent was then given the first search's places, and it
   tested each one with its own code. Its deciding test takes the same band-passed piece of the video image, with the
   placement of the candidate, and searches for it at every shift in the photo and in each of the 20 control photos, in
   40 forms (2 channels, mirrored or not, 5 small changes of size or turn, and 2 signs).
   - At the four main places (three detail mosaics of the opening, and frame 336), the photo reached a correlation of
     0.83-0.95. The best of the 20 other photos reached 0.58-0.66 (1 = identical).
   - In each of the 17 frames of 280-416 that it tested, the photo came first of 21: 16 passed its rule, and frame 392
     was weak (a contrail lies in its piece). Frame 400 was not tested: its score in the scan was below 2.
   - The best places that the searches found in the control photos (26 candidates) all failed this test.
   - The match is local. Away from the matched piece, the correlation falls to between -0.21 and 0.14.
   - The test is strict: of its own 6 planted views it passed 2. So a pass means more than a fail.
   - See [figure 5](../figures/fig5_dense_check.png).
3. **Its search with a wider range of sizes.** When the cause of its miss was known, its smallest enlargement was
   lowered from 1.2 to 0.6. Then its search of the whole opening mosaic put its best peak (29.8) and its second peak
   (24.4) on the same cloud group. 19 control photos on the same mosaic reached 15.7-25.7 (median 19.8). So the photo
   came first of 20, by a small margin in this score alone. This is a second method that finds the same place. It is
   not a second blind discovery: its range was widened after the place was known.

**The first search's own cross-check.** The agent of the first search also tested 13 candidate places with three
statistics and with LightGlue again, against 41 control candidates (the best places that both searches found in the
control photos) and 9 planted true matches. The three detail-mosaic places and frame 336 came first of 42 on all three
statistics. LightGlue confirmed them with 60-75 inliers, 1.7-3.0 photo pixels from the place. It confirmed none of the
41 control candidates. The six best places of the second search's first, blind run failed.

**Both cross-checks are checks, not blind tests.** Each agent had seen the other search's results. Each wrote or
changed its pass rule after it had seen some of its own numbers. Neither change alters the main result.

## The searches that missed, and why

Four searches missed the match before the blind search found it. Each was judged against its own controls, so a miss
does not change the chance level of the search that found it. A reader should still know the order of the work.

### 1. A search of online images (1 December 2026)

The day before, an automated search compared 18 cloud regions of the grain-removed video with 4,600 online image
files. Among them were 1,804 public previews of Textures.com photos, 400 pixels wide, and one of them was the preview
of Aerials0022. The search verified no source.

- **Why it missed this photo was not measured.** Its notes name its limits: strong blur, small isolated pieces, large
  turns, local warps, and the small size of public previews. In a preview 400 pixels wide, one pixel covers 7.5 pixels
  of the L file, and the matched cloud group is about 87 pixels wide (calculated).
- **It could find a known source.** As a control it searched a frame of the satellite video, whose clouds come from
  another stock photo. It ranked that photo (Aerials0028, photo 4) first of the 1,804 previews.

### 2. A rigid search of pixels (2 December, morning)

This was the first of two parts of a first check. It compared the band-passed pixels of 18 query regions of the video's
mosaics with the photo, at many sizes, turns and stretches, and with the same 20 control photos. The query regions
were chosen one by one, not by a scan of the whole video.

- Only 1 of the 18 queries lay in the distant cloud layer. The others lay on the large near clouds, below the layer,
  or in the ending.
- For that one query, the top placement was right, to 0.6 photo pixel, and at the first stage the photo came first of
  21 (0.934 against 0.851 for the best control photo; median 0.809).
- Three later tests rejected that placement. A true match in a composite picture like this one fails all three:
  - **The ring test** compared the area around the match (0.347) with views made only of the photo (0.87-0.98), not
    with the control photos (at most 0.172). The cloud layer fills only 35 % of that ring, and the placement was 7-13 %
    too small. With the true placements, the part of the ring in the layer gives 0.885.
  - **The broad fit** used an optimizer that returned a worse fit than its start (0.545 to 0.237). Its hold-out test
    assumed one flat map across a whole mosaic, but the size of the layer changes by 12 % across one mosaic.
  - **The sideways test** cannot reject long horizontal clouds: the photo against itself keeps 0.3-0.6 of its
    correlation when it is moved sideways by 4-8 samples.

### 3. A SIFT test at the default threshold (2 December, morning)

This was the second part of the first check. SIFT is a classic point detector, with rules written by hand, not
trained.

- Its top placement for the detail mosaic of frames 355-448 was on the right place. But it had 5 inliers, and a control
  photo had 4 (median 3). That is too close to call.
- At its default contrast threshold (0.04), SIFT kept only 212-335 points in a whole mosaic, and 55-74 in the cloud
  layer. Soft cloud texture needs more points.
- It used the photo at half size. That put the layer at about 10 video pixels for each photo pixel.
- The two detail mosaics with the strongest matches (frames 227-326 and 310-374) were not in its set.
- With the threshold 0.01, and no other change, the same test gives 14 inliers against 7 for the best control photo
  (first of 21), and 10 of the 14 lie on the true place.

### 4. The second search: a narrow range of sizes

This is the first, blind run of the second method (above).

- To save time it searched only the two long mosaics. The ending holds no match.
- In the long opening mosaic, the cloud group appears at 0.77-0.93 mosaic pixels for each photo pixel (the later
  study's estimate; the two cross-checks gave 0.78-1.06 and about 0.85-1.0). Its smallest enlargement was 1.2. So at
  the true place it got 0 votes.
- Even at 0.89, which was outside its range, its score at the true place is 27.9: inside its chance range. The cloud
  layer is small, and the vote counts every piece of the mosaic.
- On the detail mosaic of frames 310-374, which it never searched, the same search with no change puts the true place
  first of all 490 settings that it tries: 97.2, against 15.9-27.6 for 11 control photos.

### What the misses have in common

None of them missed because its method cannot see these clouds. Two had the right answer on top, and then rejected
it or could not separate it from chance. The third never looked where the cloud group is, at a size inside its range.
The search that found the match had the detail mosaics and single frames of the opening, at three sizes that fit the
match, with enough points; it fitted a local placement to each matched piece; and it judged every score against
control photos with the same freedom.

## Which parts found the match: the ablation

An ablation runs a search again with one part changed or left out at a time, and judges each version by the same
rule and the same control photos. Four studies did this for the search that found the match. One of them was the
study of why the earlier searches missed (above). A separate agent then compared the four studies, and computed
their key numbers again from each study's own result files. Every number that it checked agreed. No person has checked
the studies.

**Needed:**

1. **The right video images, at the right size.** The cloud group is only in the opening zoom (frames 0-474). In
   frames 280-416 it is enlarged from about 1.2-1.5 to about 5.4 video pixels for each photo pixel. The detail mosaics of the opening hold the whole result (26.8
   against 3.73). Single frames, every 8th frame, give 26.30 against 2.87 (20 control photos), with 12 frames at one
   place against at most 1. The two long mosaics alone give 3.15, not on the group; the 24 frames of the middle give
   0.64.
2. **Enough points on the cloud layer.** That needs a low detector threshold and a local contrast boost (CLAHE).
   Without the contrast boost the best score falls from 26.8 to 12.2 (still on the group).
3. **Local placements.** One placement for each matched piece, within limits. The layer is not one flat picture
   across a whole mosaic.
4. **The pixel check, times the number of inliers.** The inliers alone separate the photo from the control photos by
   2.0 times (44 against 22). The pixel check alone separates them by 1.6 times (0.863 against 0.545). Their product
   separates them by 7.2 times. Each chance placement in the control photos had many inliers or good pixels, not both.
5. **Control photos with the same freedom, and a count over many video images.** The count of video images at one
   place (the consensus) was the steadiest number: 10-15 for the photo against 0-1 for the best control photo, in every
   version that covers the zoom.

**Not needed, for this photo:**

1. **SuperPoint** (the learned points). Classic detectors find the same place: OpenCV SIFT, AKAZE and ORB.
2. **LightGlue** (the learned matcher). SuperPoint points paired in a plain way (mutual nearest neighbors) give 12.51-17.17
   against 0.54-2.83 for the control photos.
3. **Other parts:** the first screen of pairs; more than one placement for each pair of images; a perspective map; a
   strict ratio test; the mosaics; three sizes (for one kind of point); and the blue channel and the inverted and
   mirrored forms of the photo. A blind tool should still keep all forms and three sizes: another photo can be
   inverted or mirrored, and the best size changes with the kind of point.

Selected versions. Each row is judged against its own control photos. Scores of different rows are different numbers:
compare the photo with the control photos of the same row only.

| Version | Needs PyTorch and weights | Photo: best score | Control photos: best (median) | Consensus: photo / best control | Planted views found |
|---|---|---:|---|---|---|
| SuperPoint + LightGlue: the search that found the match | yes | 26.80 | 3.73 (1.27) | 13 / 1 | 6 of 8 |
| The same, single frames of the grain-removed video only (every 8th frame), one form, one size | yes | 26.30 | 2.87 (1.08) | 12 / 1 | not run |
| SuperPoint, plain matching on every pair, one placement per pair | for SuperPoint | 17.17 | 2.83 (1.07) | 15 / 1 | 7 of 8 |
| OpenCV SIFT (RootSIFT descriptors), contrast threshold 0.01 | no | 7.10 | 0.17 (0.00) | 10 / 0 | 7 of 8 |
| AKAZE | no | 20.77 | 0.00 | 6 / 0 | 6 of 8 |
| ORB | no | 13.86 | 0.00 | 6 / 0 | 5 of 8 |

**Limits of every version.** No version found the planted view that was enlarged 6 times, blurred by 6 pixels and
mirrored. Smooth cirrus and enlargements above about 5 stay outside the search. Every version matches only the distant
cloud layer: the large near clouds of the opening do not match this photo.

## The matcher question

- **The public tool keeps SuperPoint + LightGlue.** It is the method that found the match, and the author decided to
  keep what works. `tools/find_match.py` repeats the first search with no change of method, on single frames.
- **The ablation shows other ways.** OpenCV SIFT with a low threshold (0.01) also finds the match. It needs no PyTorch
  and no weights, and it gives fewer chance placements: 7.10 against a best control photo of 0.17, 10 video images at
  one place against 0, and 7 of 8 planted views. SuperPoint with plain matching also works.
- **The classic way was not tested as a complete tool.** With SIFT the margin in inliers is thin (14 against 8), so the
  pixel check is necessary. SIFT was not tested on single frames, or with one placement for each pair. A tool built on
  it would need its own check first: the photo, the 20 control photos and the planted views.
- **With LightGlue the pixel check is necessary.** LightGlue gives every pair of images some matches. In unrelated
  photos it gave placements with up to 22 inliers, and 895 chance placements in the 20 control photos (best score 3.73).
  On every pair of images, and counted by inliers alone, the snow streaks of one control photo drew 17 video images to
  one place, more than the 12 of the photo. The pixel check rejects these placements (correlation 0.07 at that place).
- **The weights are not in this repository.** The tool downloads them from Hugging Face at a fixed revision, and
  checks them. They have their own license, which you accept when you download them
  ([`SOURCES.md`](SOURCES.md#the-model-weights-not-in-this-repository), [`REPRODUCE.md`](REPRODUCE.md)).
- **A better matcher is welcome.** Propose it as an improvement ([`CONTRIBUTING.md`](../CONTRIBUTING.md)). It must pass
  the same control photos and planted views.

## Lessons

1. **Look in the right images, at the right size.** A search that finds nothing is only as good as the images that it
   reads and its range of sizes. Before you call a search negative, check that the target can be in those images at a
   size inside the range, and plant a test match at those sizes.
2. **Count the points where the match should be.** A default detector threshold can leave too few points in soft
   cloud texture.
3. **Judge a lead against controls with the same freedom.** Do not judge it against views made only of the source.
   Test each test that rejects a lead on a known true match first.
4. **Combine evidence that fails in different ways.** Here inliers and pixel agreement failed on different chance
   placements; their product separated the photo far better than either alone.
5. **A learned matcher gives every pair some matches.** Check the pixels.
6. **Test each part before you build a public tool on a find.** Each study gives credit to the parts that it did not
   change. Two studies here kept the video images fixed, and could not see that the video images decided.

## Who did this

Claude (Anthropic's AI), directed by the author, Mick West, made each search on this page, the cross-checks, the
ablation and the study of the misses, and drafted this page. The independent cross-checks were made by separate Claude
agents that wrote their own code, not by a different AI. This repository had no Codex audit. No person outside the
work has checked these numbers.
