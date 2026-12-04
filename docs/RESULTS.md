# Results: the match in detail

This page gives the numbers behind the [README](../README.md): what the figures show, how strong the match is, what
it shows and what it does not show, the questions that readers ask, and what is still open. The words are explained in
the [Glossary](GLOSSARY.md).

**Where the numbers come from.** The numbers on this page come from the two searches of 2 December 2026: the first
search (SuperPoint + LightGlue), which found the match, and the second search (dense correlation with votes), a
different method with its own code, which checked it. Tools that are not in this repository made them. The tools of
this repository repeat the search on single frames of the included video; their own numbers are in
[EXPECTED.md](EXPECTED.md).

## The search in brief

The drone video looks like the view of a thermal camera on a military drone. It shows its picture in false color: each
brightness gets a color from a fixed scale, which runs from dark purple to blue in the cloud background. Behind the
airliner it shows large, bright cumulus clouds near the camera, and a band of distant cloud tops above and behind them.
Video editors often build a scene from layers: a background picture, objects on top of it, and effects. Stock-photo
sites sell pictures for such work.

The first search compares an image of the video's background with the photo in two stages:

1. **Points and a placement.** Two trained neural networks, SuperPoint and LightGlue, mark distinctive points (such as
   corners of cloud edges) in the video image and in the photo, and pair the points that look alike. A placement (a
   shift, a size, a turn and a slant) is fitted to the pairs.
2. **The dense check.** The fine detail of the pixels is compared at that placement, and with the placement moved by
   half the size of the matched area, in 8 directions. A true match lines up at its own place only.

The **score** is the number of point pairs that agree with the placement, times how much better the fine detail lines
up at the placement than at the best moved one. The **chance level** of a search is the best score that the control
photos reach in the same search. Each search below has its own chance level.

## See the match

![Three frames of the drone video, each beside the same region of the photo](../figures/fig1_frames_and_photo.png)

*Figure 1. Three single frames of the drone video, from frames 280-416, each beside the same region of the photo. The
photo region is warped by the local placement that the search fitted, and recolored with the drone video's palette.
The rule that chose the frames: frames 280-416 are cut into three equal parts, and in each part the figure shows the
sampled frame where test T7 of the second search gives the photo its largest lead.*

![A small copy of the whole photo, with the matched region boxed](../figures/fig2_where_in_photo.png)

*Figure 2. A small copy of the whole photo (at most 800 pixels wide), with the matched region boxed.*

![The matched region outlined on a panorama of the opening of the video](../figures/fig3_context.png)

*Figure 3. The matched region, outlined on a panorama of the opening of the video, made from frames with the grain
taken out.*

![The photo against each of the 20 control photos](../figures/fig4_scores.png)

*Figure 4. Aerials0022 against each of the 20 control photos in the first search: the best score of each photo, and the
number of drone images that agree on one place in it.*

![Test T7 of the second search](../figures/fig5_dense_check.png)

*Figure 5. Test T7 of the second search, the dense method: the correlation of the fine detail at the matched place in
Aerials0022, against the best place in each of the 20 control photos.*

The figures treat the photo and the control photos in the same way. Figures that show pixels of the photo are listed in
[LICENSE](../LICENSE).

## How strong is this?

**Strong for the place in the photo: no control photo comes close, and the match holds frame by frame. A second method
agrees on the place, but it tested the place after the first search had found it. The weak points are the controls (20
photos of one kind, from one flight) and the choice of the photo, which was made after a similarity had been noticed.**

- **The photo against 20 control photos.** The photo's best score was 26.8. The 20 control photos, searched with the
  same drone images, forms of the photo, sizes and limits, reached 0.58 to 3.73 (median 1.27). So the chance level of
  this search is 3.73, and 26.8 is 7.2 times that. The photo came first of 21.
- **Many drone images, one place.** 19 drone images scored above 3.73, and all 19 put the match on the same group of
  clouds in the photo. 13 different drone images put their best match within 150 photo pixels of one point; no control
  photo got more than 1.
- **Planted views.** The search found 6 of 8 views planted from the photo (warped, enlarged, recolored, blurred, with
  noise and fake overlays) at their true place, each as the top result of its view. The best wrong placement in any of
  them scored 2.8. The two misses show the limits of the search: smooth cirrus with few corners, and an enlargement of
  6 with heavy blur.
- **Frame by frame.** Two checks searched single frames, with no mosaic.
  - The whole-video scan searched every 8th frame of the grain-removed video (187 frames) with the full freedom of the
    search, all 8 forms of the photo included. 8 of the control photos went through the same scan. Its chance level is
    2.05: the best score of those 8 control photos in any frame. 22 frames scored above it. 21 of them put the match on
    the same group: the wide frames 24, 88, 128 and 144 (scores 2.5-6.8), and 17 of the 18 sampled frames from 280 to
    416 (best 26.3, frame 336). The 22nd is frame 880, which is set aside (below). This scan is the blind test of single
    frames.
  - The frame-level check searched every 8th frame between frames 224 and 456 of both videos, with one form of the
    photo only (brightness, normal, not mirrored). That form was chosen after the main search had found it, and this
    check ran no control photos. Every sampled frame from 280 to 416 of the grain-removed video (scores 3.5-26.3), and
    from 284 to 412 of the included video (2.4-20.2), put its best match on the same group. The other sampled frames
    scored 0-2.7 (grain-removed video) and 0-3.4 (included video). The place moves smoothly across the photo while the
    enlargement grows from about 1.3 to about 5.2.
- **How to read one score of 2 to 4.** One such score can come from chance: a control photo reached 3.73 in the main
  search. What chance did not give is many drone images or frames at one place in the photo. In the main search no
  control photo put more than 1 drone image near one place (the photo: 13). In the whole-video scan no control photo
  scored above 2.05 in any frame (the photo: 21 frames at one place, all with forms that are normal and not mirrored;
  in frames 280-416 the place moves along a smooth path).
- **One frame set aside.** Frame 880 scored 4.0 in the whole-video scan. It is set aside for five reasons. It used a
  mirrored form. It pointed to another part of the photo (x 553, y 467). It did not repeat in the sampled frames next to
  it. Its matched points lie on a contrail (the trail of an aircraft) and on empty sky. And 4.0 is close to the best
  chance score of the main search (3.73). The second search's cross-check also rejected it (rank 16 of 21 in test T7).
  No other cloud match was found in the sampled frames.
- **Orientation.** In the 19 best drone images and in the 21 frames at the group, the match is not mirrored and has
  normal brightness (brighter in the photo is bluer in the video). The main search and the whole-video scan tried all
  8 forms of the photo, mirrored and inverted ones among them, so this is a result of the search, not an input. The
  tools of this repository also try all 8 forms by default, so that this stays a result. The match is turned by less
  than 6 degrees in the 19 best drone images (in single frames of the included video, -2 to 12 degrees).
- **The second search's check, test T7.** The second search took the video segment of each place that the first search
  had found, and searched it at every position in the photo and in each of the 20 control photos (brightness and blue,
  mirrored or not, 5 sizes and turns, both signs). For four of the first search's places (in three different detail
  mosaics, and in frame 336), the correlation at the matched place was 0.83 to 0.95. The best place in any of the 20
  control photos reached only 0.58 to 0.66. In all 17 sampled frames from 280 to 416 that it tested, the photo came
  first of 21 (0.75-0.93 at the place, against 0.48-0.78 for the best control photo). Two tested images were weak: frame
  392, whose segment holds a bright streak that the photo does not have, and the wide frame 144, whose segment is
  small. All 26 places in control photos that T7 tested, from either search, failed it.
- **T7 is strict.** On views planted from the photo, T7 confirmed only 2 of 6. It fails when one placement does not fit
  the whole segment, on smooth sky, and on small segments. So a place that fails T7 can still be a true match; a place
  that passes it, as the photo's places do, passes a hard test.
- **The second search on its own.** Its first blind run missed the place, for a reason that was found later
  ([WHAT_FOUND_IT.md](WHAT_FOUND_IT.md)). After that cause was known, its range of sizes was widened. Then its search of
  the whole opening mosaic put its best peak (29.8) and its second peak (24.4) on the cloud group. The 19 control photos that it ran on that mosaic reached 15.7 to 25.7, so the photo came first of 20, but by a
  small margin in this score alone. (These are vote scores of another kind; they cannot be compared with the scores of
  the first search.) This is a second method that finds the same place, not a second blind discovery.
- **Cross-checks both ways.** Each search tested the other's best places again, with its own method and with extra
  tests, against the best places of the same searches in the control photos. The places of the first search held. The
  best places of the second search's first run did not hold, and no best place in a control photo held. Both
  cross-checks wrote their pass rules after they had seen some of their numbers, so they are checks, not blind tests.
- **The original video, with its grain.** A later check decoded frame 336 of the original video, before the grain and
  the shake were taken out. At the placement that the search had found in the grain-removed frame, the fine detail of
  the frame and of the photo correlates at 0.568, and at most 0.068 with the placement moved in 8 directions (in the
  grain-removed frame: 0.688 and 0.049). This check was not blind: the placement and the region were already known.

## Limits of these numbers

- **The drone images are not independent.** The 19 best drone images are windows of four detail mosaics (each mosaic
  is one image made from a stretch of frames), and they share frames. The included video is made from the
  grain-removed video. The independent parts are the four mosaics, the single frames, and the place in the photo that
  each one finds by itself.
- **What "first of 21" means.** If the photo were just one more cloud photo, chosen like the controls, it would come
  first 1 time in 21 (about 5 %). That is the only probability that 20 controls can give. And the photo was not chosen
  like them: it was chosen because a similarity had been noticed. The size of the gap is the stronger evidence. But 20
  control scores cannot tell how rarely chance reaches 26.8, so we give no probability for it.
- **How each photo's band was chosen.** The first search read a band of 760 rows of each photo, at full width. For the
  photo, the band was its upper 760 rows of 1,962 (its sky, its cirrus, its cloud band and its horizon). Each control
  photo was turned to landscape and resized to a width of 3000 pixels, and its band was the 760 rows with the most fine
  detail. The search itself was the same for every photo. The rank "first of 21" holds for this procedure.
- **The controls are of one kind.** They are 20 aerial cloud photos taken on one flight on 25 January 2012, with
  another camera body than the photo (19 exposures, and one edited copy of one of them). Three of them are themselves
  stock photos of the same site. They may be by the same photographer as the photo, from another flight, with another
  camera. That makes them hard controls: the same eye and the same kind of subject. The chance level that they give
  holds for cloud photos of this kind under this search, not for every possible photo. They are not in this repository;
  their scores are.
- **Blind to the place, not to the photo.** Nothing told the search where to look in the photo or in the video. But the
  photo was chosen because a similarity had been noticed. So the search tests the place. It does not correct for all
  the photos that were looked at before this one was chosen. Earlier searches had missed the photo
  ([WHAT_FOUND_IT.md](WHAT_FOUND_IT.md)).
- **Which video.** The best numbers, 26.8 (a mosaic window) and 26.3 (frame 336), come from the grain-removed video.
  That video is not in this repository; the steps of the two other repositories make it
  ([REPRODUCE.md](REPRODUCE.md)). The included video was tested only frame by frame, with one form of the photo
  (scores 2.4-20.2). The tools of this repository search single frames of the included video, and they give their own
  numbers ([EXPECTED.md](EXPECTED.md)).

The method, each control and the weak points: [METHOD.md](METHOD.md).

## What the match shows

**In short:** part of the distant cloud layer in the opening zoom of the drone video is one group of clouds of the
stock photo Textures.com Aerials0022, and the photo was on the stock site by October 2010. Where the rest of the
background comes from, and who made the video, stay open.

It shows:

- **Where the photo is in the video.** The cloud group at the right of the photo's cloud band (the matched points of the
  19 best drone images lie in photo x 1775-2650, y 286-451, of 3000 x 1962; most matches fall in x 2000-2650) is part
  of the distant cloud layer behind the large near cumulus in frames 0-448. The match is strong in frames 280-416, and
  weak in the wide frames 24, 88, 128 and 144. In the whole-video scan nothing else in frames 0-1488 passed the scan's
  chance level, except frame 880, which is set aside for five reasons ([How strong is this?](#how-strong-is-this)).
- **How the photo was placed.** Not mirrored, with normal brightness, and enlarged from about 1.3 to about 5.2 video
  pixels for each pixel of the photo's L size over frames 280-416 (the crop check gives 1.33-5.19, `docs/EXPECTED.md`
  step 3; the recorded placements of the first search 1.35-5.13, `data/figure_inputs.json`, `headline.span`). Turned by less than 6 degrees in the 19 best drone images (in single
  frames, -2 to 12 degrees). The place moves smoothly across the photo, as a zoom and a pan of one picture would.
- **That chance does not explain it.** 20 control photos, searched with the same freedom, stay far below the photo.
- **That the search can find a real match.** It found 6 of 8 views planted from the photo.
- **That the photo is older than the video.** The stock site's preview of the photo, captured by the Wayback Machine on
  20 October 2010 and again, byte for byte, on 14 February 2014, is this photo, with the same frame
  ([PROVENANCE.md](PROVENANCE.md)).

It does not show:

- **Who made the video.**
- **Which program put the photo into the video.**
- **Where the large near cumulus come from.** They do not match this photo with the placements that the search allows
  (one direction stretched at most 3.5 times the other, turned at most 40 degrees, never flipped upside down). In a
  follow-up test that was not blind, a copy of the photo stretched 2 or 3 times in height found no new place either.
  Their source is open.
- **That the whole background is this photo.** In the middle and at the end of frames 0-1488 nothing passed the chance
  level. But the search can miss smooth cirrus and enlargements above about 5, so "nothing found" there does not mean
  "nothing there".
- **Anything about frames 1489-3281.** The grain-removed and stabilized video, and so every search here, covers frames
  0-1488: the first 62 seconds of the drone video's 3,282 frames.
- **That taking out the grain or the shake put these clouds there** ([Questions](#questions)).
- **Anything about the fate of MH370.**

The claims one by one, each with its check: [METHOD.md](METHOD.md).

## Questions

**Could any cloud photo match somewhere in 62 seconds of video?** That is the question that the control photos answer.
Each one went through the same search as the photo. Their best scores were 0.58-3.73; the photo's was 26.8, and 19
drone images of the photo beat every control photo. In a scan of every 8th frame of the whole grain-removed video, the 8
control photos that were run reached 0.43-2.05, and the photo 26.3. Clouds look alike, so a control photo can reach a
few points by chance. The photo reaches far more, and at one place.

**Did someone tell the search where to look?** No. The first search got the whole upper band of the photo and images
from the whole span of frames 0-1488, and nothing told it where the match was. But it was told which photo to search:
the photo was chosen because a similarity had been noticed. So the search shows where in the photo and in the video the
match is, and that the control photos do not match as well. It does not correct for all the photos that were looked at
before. The second search found the place only after its range was widened, when the cause of its miss was known.

**Is the whole background this photo?** No, as far as this work shows. The large near cumulus of the opening do not
match it with the placements that the search allows. In the middle and at the end of frames 0-1488 nothing passed the
chance level. The search can miss smooth cirrus and enlargements above about 5, so this does not show that no other
part of the photo is there.

**Did taking out the grain or the shake put the clouds there?** No. The grain tool subtracts a grain pattern that a
random-number generator computes. The shake tool moves each frame by an offset that comes from After Effects'
`wiggle()` and the measured zoom. Neither tool reads the photo. The first search found the match in the grain-removed
video before it was stabilized, and in the stabilized video too. A later check found it in frame 336 of the original
video too, with its grain (0.568 at the placement, at most 0.068 with the placement moved; the placement was already
known, so that check was not blind).

**Could the clouds just look alike?** Clouds often look alike, so a likeness by eye is not enough. That is why each
score counts only how much better the fine detail lines up at the placement than with the placement moved, and why the
same search ran on 20 control photos. The match also moves smoothly across the photo from frame to frame, as a zoom and
a pan of one picture would. In the second search's test T7, the photo came first of 21 in all 17 sampled frames of
280-416.

**Can I check it without buying the photo?** Yes. Textures.com gave permission to include the photo, so this repository
holds its XL file, `photo/TCom_Aerials0022_XL.jpg`, and the full search runs on it with no download from the site. The
photo is not under the MIT License: the Textures.com Terms of Use cover it ([`photo/README.md`](../photo/README.md)).
The crop check needs only a small recolored crop of the matched region, and GitHub runs it on every change. What the
site's license says: [SOURCES.md](SOURCES.md#rights-the-photos-license-and-the-permission). How to run each check:
[REPRODUCE.md](REPRODUCE.md).

**When did the photo exist?** By 20 October 2010 at the latest, when the Wayback Machine captured the stock site's
preview of it. The photo's own metadata records a camera clock of 16 April 2010 and Photoshop saves on 13 and 19 August
2010; anyone can edit such values. The site's database gives the L file that it sells today the date 23 October 2014,
after the video. In the same database, the files of 20 other items that the site added from 2010 to 2013 also carry
dates from 20 to 27 October 2014. So that date marks a change of the site's files, not the age of the picture. Every
record, and how to check it: [PROVENANCE.md](PROVENANCE.md).

**What about the satellite video?** This repository searches the drone video only. The clouds of the other video, the
"satellite" video, are three stock photos of the same site: Textures.com Aerials0028 _2, _3 and _4, mirrored. The first
public report of that source that we know of is a Reddit post of 7 December 2023 by u/DI370DPX3709DDYB2I6L, "First
satellite video fully debunked - Source for clouds found", which Lead Stories (17 July 2024) and the Skeptical Inquirer
(February 2024) name; we did not read the Reddit post itself. On Metabunk, Max Phalange posted the find on 8 December
2023 (https://www.metabunk.org/threads/alleged-flight-mh370-ufo-teleportation-videos-hoax.13104/post-307124). The
timeline of https://github.com/MickWest/MH370-Noise-Generator lists other finds of 2023.

**Does this say anything about the fate of MH370?** No. It is about where part of one video's background came from.

Questions about running the tools, the files that a new computer makes, and the license of the weights:
[REPRODUCE.md](REPRODUCE.md) and [SOURCES.md](SOURCES.md).

## Timeline of the match

| When | What |
|---|---|
| 20 Oct 2010 to 14 Feb 2014 | The dated records of the photo ([PROVENANCE.md](PROVENANCE.md)) |
| 8 Mar 2014 | MH370 is lost, with 239 people aboard |
| 12 Jun 2014 | "RegicideAnon" posts the drone video on YouTube |
| 7 Jan 2019 | The Wayback Machine captures the copy of the drone video that the other two repositories use (YouTube's re-encode of 2016) |
| Aug-Dec 2023 | Others find that the explosion in the videos is a stock effect, and that the satellite video's clouds are stock photos (see the grain repository) |
| 28-30 Nov 2026 | The grain repository is published (28 November), and the shake result (29 November); their tools make the grain-removed and stabilized video (30 November) |
| 2 Dec 2026 | A similarity is noticed, and earlier checks miss ([WHAT_FOUND_IT.md](WHAT_FOUND_IT.md)); the first and second searches and the cross-checks; the steps of the other two repositories are run again and make the included video byte for byte; the study of which parts of the search are needed; the first draft of this repository |

**What is new here:** where the photo is in the drone video, found by a blind search and tested against control photos
and planted views; the dating of the photo's archived copies; and tools that let anyone repeat it. We know of no
earlier public report that names this photo as a source of the drone video, but we have not searched for one in a
systematic way.

## A second photo for the near clouds (a candidate)

Added on 3 December 2026. Status: a candidate. No person has checked it, and the tools of this repository do not repeat
it yet.

**The search.** 60 photos at full size: 39 aerial photos from 10 Textures.com sets (Aerials0003, 0004, 0005, 0018,
0019, 0020, 0028, 0093, 0098, 0123; widths 4,368-16,408 pixels), the 20 control photos, and Aerials0022 (XL, 4500 x
2943) as a known match. 344 images of the video's background: every 8th frame from 0 to 1488 (187), windows of the
background mosaics and the earlier search's images (93), and windows of 10 background panoramas (64). The method is the
one that found Aerials0022 without learned features (RootSIFT points, one local affine placement for each pair of
patches, the fine-detail check), run on the whole of each photo at 5 sizes, in 4 forms (as it is, mirrored, inverted,
both). The score is defined as in the first search, but the photo sizes and the settings differ, so the scores are not
on the same scale as 26.8.

**The power check.** 10 test views from 5 other photos, hidden in the near-cloud rows of real frames, enlarged 0.3, 1,
3, 6 or 9 times, blurred and stretched. Found: 7 of 10. Missed: both views enlarged 9 times, and one smooth view
enlarged 3 times. The best wrong placement of any test view scored 0.39 or less.

**Scores.**

| Photo | Best score | Images at score 2 or more | Largest group on one place |
|---|---:|---:|---:|
| Aerials0022 (the known match) | 20.94 | 81 | 57 |
| **Aerials0005_5** | **14.19** | **33** | 11 |
| **Aerials0018_6** (a panorama of the same scene) | **10.22** | **34** | 20 |
| The other 57 photos (20 control photos among them) | 0.48-2.32 | 0-1 | 0-1 |

Aerials0005_5 fits into the panorama Aerials0018_6 with one map, to within 2 pixels, so the two count as one source. The
two were searched apart, and their matches fall at one place in the scene: on the 19 images that both match, the two
places are a median of 18 panorama pixels apart.

**Where in the video.** Every match is in the opening, frames 48-450, in the lower part of the picture: the large near
clouds. In the zoom, Aerials0005_5 explains the rows 400-640 of the frames, and Aerials0022 the rows 80-320 of the same
frames. No photo matched frames 475-1488.

**Three pieces.** The matches form three groups at nearby places in the photo. Each was tested again in four ways:
(a) a new local fit, against fits that start elsewhere; (b) a search for the same patch of the video at every place, in
5 shapes, in all 60 photos and in the rest of Aerials0005_5; (c) a second matcher, SuperPoint + LightGlue; (d) the
placement carried into the frames before and after.

| Piece | Frames | Best score | Images | (a) | (b) | (c) | (d) | Verdict |
|---|---|---:|---:|---|---|---|---|---|
| Wide view | 48-304 | 6.14 | 22 | pass | first of 61 photos for 10 of 12 patches | 4 of 8 images | pass | **match** |
| Early zoom | 288-344 | 10.22 | 13 | pass (12 of 13) | 11 of 13 patches; widened patches 1 of 8 | 6 of 13 (rule: 7) | pass (94 of 96) | open |
| Late zoom | 352-450 | 14.19 | 12 | pass (12 of 12) | 4 of 8 patches clear, 2 weak, the 2 smallest fail | 9 of 12 | pass (40 of 40) | open |

**A skeptic.** A separate agent, asked to refute the result, could not. Its limits:

- One patch alone is weak. For a single patch, a library of about 4,300 (wide view) to 70,000 (late zoom) similar photos
  would give an even chance that some photo looks more alike. This is an estimate from the scores of 57 photos. The
  strength is the agreement of 12 to 22 images on one place in one photo, where no other photo reached 2 images.
- The three pieces do not fit one flat placement of the photo. With the map of one piece, the others land far from
  their measured places: in the video the pieces sit at about 0.3-0.6 of the photo's spacing, mostly closer up and down,
  in the same order. They also have different enlargements (in frame 336: 1.60, 1.34 and 1.40 video pixels per photo
  pixel). In the frames that hold all three, the best single flat placement (one perspective map, fitted by
  least squares) misses their measured places by 22-94 video pixels (median 44; 79 in frame 336). When one such
  placement was registered on all pieces together in 56 frames, it passed the check for every piece in none; some of
  those fits stopped early, so this does not exclude every single placement. One photo placed whole cannot give this;
  pieces cut from it and placed as separate layers can. These placements were measured frame by frame, and each passed
  the per-frame check. But the frames that show all three pieces (197-340) lie before the frames where the search found
  the late-zoom piece (352-450), and the found frames of the early-zoom and late-zoom pieces do not overlap.
- The pieces also grow against the distant layer. In frames 0-176 the distant layer keeps its size (0.626 to 0.625
  video pixels per photo pixel) while the wide-view piece grows by 17.5 %. Inside the frames where the search found
  the wide-view piece, frames 48-176, the distant layer changes by 1 % and the wide-view piece grows by 11 % (medians of
  the first and last 8 frames). Over frames 266-438 the late-zoom piece
  grows 5.80 times and the distant layer 5.44 times. A camera zoom enlarges every layer alike, so this is not a zoom. A
  camera that moves toward the near clouds, or an animation of the near layer, can give it; the data do not tell them
  apart.
- The search misses enlargements of about 9 times and a 50/50 blend of two photos, so "no match" in the middle and the
  end of the frames is weak.

**Figures.** The README shows them: the 60 scores
([`fig9_near_scores.png`](../figures/fig9_near_scores.png)), where the pieces are in the photo and in frame 336
([`fig8_near_where.png`](../figures/fig8_near_where.png)), three frames beside the placed photo
([`fig7_near_frames.png`](../figures/fig7_near_frames.png)), and the enlargement of each region frame by frame
([`fig10_near_motion.png`](../figures/fig10_near_motion.png)). Every placement in them is a measured map that passed
the check of the published tool (band-passed NCC at least 0.20, and at least 0.10 above the placement moved in 8
directions), measured on each frame of the grain-removed video. Outside the frames where the search found a piece, its
placements passed this per-frame check only, not the four further tests; figures 8 and 10 mark which are which. The
frames of figures 7 and 8 are chosen by a rule that the figures state. The figures were made with the tools of the
private case; no tool of this repository makes them yet.

**Date.** CGTextures announced the set Aerials0005 as "landscape and aerials by Jonas de Ro" on 17 September 2012
(https://web.archive.org/web/20121002162137/http://cgtextures.com/news.php, captured 2 October 2012). We have not yet
looked for an archived copy of photo 5 itself.

**The photo** is in this repository with permission from Textures.com, not under the MIT License:
[`photo/TCom_Aerials0005_5_XL.jpg`](../photo/TCom_Aerials0005_5_XL.jpg) ([`photo/README.md`](../photo/README.md)).

## What is still open

- **The near clouds below the matched group.** The large, bright cumulus near the camera in the opening zoom do not
  match Aerials0022. Pieces of them match a second photo, Aerials0005_5: one piece passed every check, two are open
  ([above](#a-second-photo-for-the-near-clouds-a-candidate)). Still to do: a tool here that repeats that search, a
  dated copy of photo 5 from before March 2014, many more control photos of cumulus seen from above, and a source for
  the rest of the near clouds.
- **The rest of the background.** In the middle and at the end of frames 0-1488, nothing passed the chance level, and
  no source for those clouds is known. The search can miss smooth cirrus and enlargements above about 5.
- **Frames 1489-3281.** No search here covers them.
- **A probability.** 20 control photos give a rank, not a probability. Many more control photos, searched in the same
  way, would be needed to say how rarely chance reaches a score like 26.8.
- **How the maker got the photo:** which size, when and from where. The records date the photo on the stock site; they
  do not show how the video's maker got it ([PROVENANCE.md](PROVENANCE.md)).
- **Who made the video, and with which program.**
- **A new computer's video.** The steps of the two other repositories can make a video that differs a little from the
  included one on another computer. It must give the same search result within the limits that
  [EXPECTED.md](EXPECTED.md) states.
- **A person's check.** One outside replication ran this repository's tools again, on the included video and from the
  original video, and got the result within the published limits ([issue 1](https://github.com/MickWest/MH370x-Drone-Clouds/issues/1);
  the README, "Who did the work"). No person has yet repeated the search with their own code. How to report a check
  or a challenge: [CONTRIBUTING.md](../CONTRIBUTING.md).
