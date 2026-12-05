# Part of the distant clouds in the 2014 MH370 "drone" video is a stock photo that was online in 2010

A stock photo is a photo that a website sells for use in other work, such as films, games and advertising. In 2014 an
anonymous YouTube user posted two videos that claimed to show the airliner MH370 being taken by three orbs. This
repository shows that part of the cloud background of one of them, the "drone" video, is the stock photo
**Textures.com Aerials0022**, and that the stock site showed this photo more than three years before MH370 was lost.

This is the third public repository about this video. The first two showed that its grain and its camera shake are
software effects, and they take them out:
[MH370-Noise-Generator](https://github.com/MickWest/MH370-Noise-Generator) (the grain) and
[MH370x-Camera-Shake](https://github.com/MickWest/MH370x-Camera-Shake) (the shake is the After Effects expression
`wiggle()`). This repository holds the video after both removals and searches its background. The words that these
pages use are explained in the [Glossary](docs/GLOSSARY.md). To check the claims yourself, by hand or with an AI agent,
start with [docs/VERIFY.md](docs/VERIFY.md).

**Author:** Mick West, Metabunk (https://www.metabunk.org). **Status:** draft. One outside replication so far: Alex
Boge ran the published checks on Linux, also from the original video, and got the same result within the published
limits ([issue 1](https://github.com/MickWest/MH370x-Drone-Clouds/issues/1)). **Who did the work:** Claude
(Anthropic's AI), directed by the author ([details](#who-did-the-work-and-the-status)).

> **In memory of the 239 people aboard Malaysia Airlines Flight 370**, 227 passengers and 12 crew, lost on 8 March 2014
> on their way from Kuala Lumpur to Beijing. Their families have waited more than twelve years for a full answer, and
> the main wreckage has never been found.
>
> Videos that claim to show how they died, made to look like secret footage of their last moments, exploit that loss.
> They turn a real tragedy into entertainment, and sometimes into attention and money for those who make and spread
> them, and they put false stories in front of families who are still waiting for the truth. We condemn that
> exploitation, by whoever made these videos and by anyone who presents them as genuine footage of the flight. This
> repository exists to show, with evidence that anyone can check, where part of one of these videos came from.

![Three frames of the drone video, each beside the same region of the stock photo](figures/fig1_frames_and_photo.png)

*Three single frames of the drone video, from frames 280-416, each beside the same region of the stock photo. The
photo region is warped by the placement that the search fitted, and recolored with the video's false-color palette.
A fixed rule chose the three frames ([docs/RESULTS.md](docs/RESULTS.md#see-the-match)).*

https://github.com/user-attachments/assets/7c6987a5-bb63-40cf-839b-febb17d3c155

*The match, frame by frame: frames 232-447 of the drone video (9.7 to 18.6 seconds), with the grain and the shake
removed, beside the stock photo Aerials0022. The tool measured the placement of the photo in each frame from the
pixels; no placement is drawn by hand. The photo is recolored with the video's palette and shown only inside its
matched cloud group. Frames 233 and 236 have no placement that passes the check, so they show the video only. From
about frame 360 a near cloud, which is not in the photo, rises into the lower part of the cloud group. Small orbs near
the airliner are not masked, so the photo covers them. The tool: `tools/make_match_video.py`.*

## The results in brief

- **Found by a blind search: first of 21 photos.** The search had no hint of where to look. Aerials0022 got a best
  score of **26.8**. The same search on 20 other cloud photos (the *control photos*) got at most **3.73**. A score
  counts the point pairs that agree with one placement of the photo, times how much better the fine detail lines up at
  that placement than with the placement moved. These numbers are from the first search, whose code is not in this
  repository. The search tool of this repository, a port of it, gives **21.84** on the included video
  ([docs/VERIFY.md](docs/VERIFY.md#the-claims)).
- **Many images, one place.** **13** different images of the video's background put their best match within 150 photo
  pixels of one point in the photo. No control photo got more than **1**. Single frames agree: in every sampled frame
  from 280 to 416 (about 12 to 17 seconds into the video), the match lands on the same group of clouds, and it moves
  smoothly across the photo as the camera zooms.
- **A second method agrees.** A second search, with its own code, compared the fine detail of the video with every
  place in the photo and in each control photo. For the main images that it tested, the correlation at the matched
  place was **0.83 to 0.95** (1 means the same pattern). The best place in any of the 20 control photos reached only
  **0.58 to 0.66**. In single frames the margin is smaller: in each of the 17 sampled frames from 280 to 416 the photo
  came first of 21, with 0.75-0.93 at the place against up to 0.78 for the best control photo. This method tested the
  place that the first search found, so it is a check, not a second blind discovery.
- **The photo as it is: not mirrored.** The search tried 8 forms of the photo, mirrored and inverted ones among them.
  Every strong match uses the photo as it is: not mirrored, and with the brighter parts of the photo shown bluer in the
  video. So the orientation is a result of the search, not an input. Over frames 280-416 the photo is enlarged from
  about 1.3 to about 5.2 times (video pixels for each pixel of the photo's L size, 3000 x 1962).
- **Online in 2010.** The Wayback Machine, a public web archive, captured the stock site's own small preview of the
  photo on **20 October 2010**, under an older name, Skies0348. It captured the same file again, byte for byte, under
  the name Aerials0022 on 14 February 2014. The first capture is about 3 years and 4 months before MH370 took off.
- **In a music video of 2011-2012.** The photo, with the cloud group that the drone video uses, is the background of a
  skydiving shot in the music video "Roll It, Light It" by Cypress Hill and Rusko. Vimeo dates its upload to
  **15 November 2011**, and YouTube to **21 February 2012** ([below](#the-photos-history-before-mh370)).
- **A second photo for the near clouds: a candidate.** A larger search, of 60 full-size photos on 3 December 2026,
  found pieces of the large near clouds of the opening in a second stock photo, **Textures.com Aerials0005_5**. This
  match is weaker than the first, and only one of its three pieces passed every check
  ([below](#a-second-photo-the-near-clouds-a-candidate)).

The numbers on this page come from the search that found the match, on 2 December 2026. The tools of this repository
repeat the search on single frames of the included video; their own numbers are in
[docs/EXPECTED.md](docs/EXPECTED.md). Every number, with its controls and its limits:
[docs/RESULTS.md](docs/RESULTS.md).

## What this shows, and what it does not show

**It shows** that part of the distant cloud layer in the opening of the drone video is one group of clouds from a stock
photo. The layer is above and behind the large, bright clouds near the camera, in frames 0-448 (the first 19 seconds),
and the match is clearest in frames 280-416. The photo was on a stock site years before MH370 was lost. So this part of
the picture is not a recording of the sky on the day of the flight.

**It does not show:**

- Who made the video, or which program put the photo into it.
- Where all of the large near clouds below the matched group come from. They do not match this photo. Pieces of them
  match a second stock photo, Aerials0005_5, but that match is a candidate
  ([below](#a-second-photo-the-near-clouds-a-candidate)), and the rest of them has no known source.
- That the whole background is this photo. No other match was found in the searched frames, but the search can miss
  thin, smooth cloud and very large enlargements, so "nothing found" is not "nothing there".
- Anything after frame 1488. The search covers frames 0-1488: the first 62 seconds of the video's 137 seconds.
- Anything about the fate of MH370.

![Frame 288 of the drone video drawn as four separate sheets: grain, airliner and aiming marks, large near clouds, and the distant cloud layer, with a plot of the camera shake](figures/diagram2_layers.png)

*Frame 288 of the drone video pulled apart into its parts: the grain matches the Add Grain effect and the camera shake
is the `wiggle()` command of After Effects (shown in the two other repositories), part of the distant cloud layer is
the stock photo Aerials0022 (this repository), the source of the large near clouds was open when the figure was made
(pieces of them now match a second photo, a candidate: [below](#a-second-photo-the-near-clouds-a-candidate)), and the
airliner and the other objects are not covered here.*

## How it was found

A similarity was noticed between the distant clouds in the opening of the drone video and the Textures.com photo
Aerials0022. Mick West directed Claude to look into this with a blind search: a computer search that had the photo and
the video, but no hint of where to look in either, and that searched 20 other cloud photos as controls, with the same
code and the same freedom. He then directed Claude to check the result with a second, independent method, and to trace the photo's
history before 2014.

The blind search worked like a test with a jigsaw piece: it tried pieces of the video's background at every place in
the photo, and then tried the same pieces in the 20 control photos. The pieces fitted one place in Aerials0022, a group
of small cumulus clouds at the right of its cloud band, and no place in any control photo came close. The second
search, written separately with its own code, then tested that place and the best places in the control photos again,
and only the place in Aerials0022 held.

![The blind search in five steps: background images of the video, 21 photos in 8 forms each, matching points with one placement, the fine-detail check, and the scores of all 21 photos](figures/diagram1_blind_search.png)

*How the blind search works: background images of the video are compared with the searched band of each of 21
photos, a placement is fitted to matching points, the fine detail is checked, and only Aerials0022 scores far above the
20 control photos (26.8 against at most 3.73).*

Earlier searches had missed this photo. [docs/WHAT_FOUND_IT.md](docs/WHAT_FOUND_IT.md) tells what each one did, why it
missed, and which parts of the successful search matter.

## Where the match is

![A small copy of the whole photo, with the matched region boxed](figures/fig2_where_in_photo.png)

**In the photo:** the group of small cumulus clouds at the right of the cloud band, above the horizon (in pixels of the
3000 x 1962 file: x 1775-2650, y 286-451).

![The matched region outlined on a panorama of the video's opening](figures/fig3_context.png)

**In the video:** part of the distant cloud layer, above and behind the large near clouds of the opening zoom. The
figure outlines the matched region on a panorama of the opening, made from frames with the grain taken out.

## A second photo: the near clouds (a candidate)

Added on 3 December 2026. **Status: a candidate.** One of its three pieces passed every check; the other two are open.
No person has checked it. The tools of this repository do not repeat this search yet. The photo is in this repository,
with permission from Textures.com ([`photo/README.md`](photo/README.md)).

**The search.** A second blind search used full-size photos: 39 aerial photos from 10 Textures.com sets, the 20
control photos, and Aerials0022 as a known match. It compared 344 images of the video's background (every 8th frame
from 0 to 1488, and windows of the background panoramas) with every place in each photo, at 5 sizes, with each photo
as it is, mirrored and inverted. Each photo was searched alone, with the same code and the same freedom. Ten test views,
made from 5 other photos and hidden in real frames, showed what the search can find: it found 7 of the 10, and it missed
the two views that were enlarged 9 times and one smooth view. The scores of this search are not on the same scale as
the 26.8 of the first search: the photo sizes and the settings differ.

**What it found.**

- Aerials0022 came out again: best score 20.94, with 81 images of the video at a score of 2 or more, all on the distant
  layer.
- **Aerials0005_5** (from the set Aerials0005) got a best score of **14.19**, with **33** images at a score of 2 or
  more. A panorama of the same stock site, **Aerials0018_6**, shows the same scene (Aerials0005_5 fits into it with one
  map to within 2 pixels). It got 10.22, with 34 images, at the same place in the scene.
- The other 57 photos, the 20 control photos among them, got at most **2.32**, and at most **1** image at a score of 2.
- Every match of Aerials0005_5 is in the opening (frames 48-450), in the lower part of the picture: the large near
  clouds, below the distant layer that Aerials0022 matches. In the zoom, the two photos explain different bands of the
  same frames. No photo matched the middle or the end of the searched frames.

![The 60 photos of the second search: best score against the number of drone images at a score of 2 or more](figures/fig9_near_scores.png)

*Each photo of the second search is one point. Blue: Aerials0022, the known match. Orange: Aerials0005_5 and the
panorama Aerials0018_6, one scene in two files. Gray: the other 37 aerial photos and the 20 control photos, all at a best
score of 2.32 or less and at most 1 image.*

**Three pieces, three verdicts.** The matches form three groups at nearby places in the photo: the wide view (frames
48-304), the early zoom (frames 288-344) and the late zoom (frames 352-450). Each group was tested again in four ways: a
new local fit against controls; a search for the same patch of the video at every place in all 60 photos; a second
matcher (SuperPoint + LightGlue); and the frames before and after.

- The **wide-view piece** passed all four tests.
- The two **zoom pieces** passed the local fit and the next frames, but not all of the other tests. In the search of all
  60 photos, some of their smallest patches matched other photos as well or better. The second matcher found the
  early-zoom piece in 6 of 13 images, one short of the rule that was set before the test.
- A separate agent, asked to refute the result, could not. It also measured how much one small patch is worth alone:
  little. Among a few thousand to tens of thousands of similar cloud photos, one patch would probably find a better
  look-alike somewhere (an estimate from 57 photos). The strength of the result is that 12 to 22 images of the video
  agree on one place in one photo, where no other photo had more than 1.

![The three pieces in the photo Aerials0005_5, and the same pieces outlined in frame 336 of the video](figures/fig8_near_where.png)

*Top: where the three pieces are in Aerials0005_5. Bottom: frame 336 of the video, with each piece outlined where its
own measured placement puts it, and the distant layer (Aerials0022) in blue. Dashed: the best single flat placement
of the whole photo for all three pieces; it misses their measured places. Each outline passed the per-frame check, but
only the early-zoom piece is inside the frames where the search found it; no frame is inside those of all three.*

![Three frames of the video beside Aerials0005_5 placed by the measured map of each piece](figures/fig7_near_frames.png)

*Left: frames of the video with the grain removed. Right: the photo, placed by the measured map of one piece and drawn in
the colors of the video. The map is checked inside the outline only. Read the verdict of each piece beside it: only the
wide-view piece passed every check.*

**Not one placement.** The three pieces do not fit one flat placement of the photo. In the video they sit closer
together than in the photo (about 0.3-0.6 of its spacing, mostly up and down, in the same order), and at different
enlargements (in frame 336: 1.60, 1.34 and 1.40 video pixels per photo
pixel). The best single flat placement misses their measured places by 79 video pixels in that frame. One photo placed
whole cannot do this; pieces cut from it and placed as separate layers can. This rests on placements measured frame by
frame, each of which passed the per-frame check. The search itself found the early-zoom and late-zoom pieces in frames
that do not overlap, so no frame is inside the found frames of all three, and in frame 336 two of the three placements
passed the per-frame check only. The pieces also grow against the distant layer: in frames 48-176, inside the frames
where the search found the wide-view piece, the distant layer changes its size by 1 % and the wide-view piece grows by
11 % (from frame 0: 17.5 %). A camera zoom enlarges every layer alike, so this is not a zoom; a camera that moves toward
the near clouds, or an animation of the near layer, can give it. The data do not tell those two apart.

![The enlargement of each cloud region, frame by frame, and of each piece divided by that of the distant layer](figures/fig10_near_motion.png)

*Top: the measured enlargement of the distant layer (Aerials0022) and of the three pieces of Aerials0005_5, frame by
frame. Bottom: each piece divided by the distant layer. A camera zoom would keep the bottom panel flat. Thick lines: the
frames where the search found each piece; thin, light lines: placements outside them, which passed the per-frame check
only. The level of a bottom line depends on the pixel sizes of the two photos; only its change over time has meaning.*

**Date.** The stock site, then CGTextures, announced the set Aerials0005 as "landscape and aerials by Jonas de Ro" on
17 September 2012 (the news page, as the Wayback Machine captured it on 2 October 2012:
https://web.archive.org/web/20121002162137/http://cgtextures.com/news.php). That is the photographer credited for
Aerials0022. We have not yet looked for an archived copy of photo 5 itself from before March 2014.

**The photo.** Textures.com, set Aerials0005 (https://www.textures.com/download/aerials-0005/78237), photo 5, XL size,
5432 x 3424 pixels: [`photo/TCom_Aerials0005_5_XL.jpg`](photo/TCom_Aerials0005_5_XL.jpg), included with permission
from Textures.com and not under the MIT License ([`photo/README.md`](photo/README.md),
[docs/SOURCES.md](docs/SOURCES.md#the-second-photo-aerials0005_5)).

**Not done yet:** a tool here that repeats this search and makes these figures (they were made with the tools of the
private case and are not yet repeatable from this repository), a dated copy of photo 5, a larger set of control photos,
and a person's check. More numbers: [docs/RESULTS.md](docs/RESULTS.md#a-second-photo-for-the-near-clouds-a-candidate).

## The photo's history before MH370

The stock site was then called CGTextures; it is now Textures.com. In all the records below, the photo has one item
number, 53163.

- **20 October 2010.** The Wayback Machine captures the site's small preview of the photo, then named Skies0348. Its
  pixels are this photo, with the same frame. It captures the same file 10 more times up to May 2012.
- **27 July 2011.** The designer Jack Crossing posts "DAME", an image of his new typeface set over this photo, on
  [his Flickr page](https://www.flickr.com/photos/graphics_designed/5980635381/) (Flickr's upload date). The Wayback
  Machine keeps his photostream on 1 September 2011. Its source names that image file as the cover of an album; the
  image file itself was not archived, so the page shows no picture.
- **15 November 2011 and 21 February 2012.** The music video "Roll It, Light It" by Cypress Hill and Rusko, directed
  by Jodeb, uses the photo as the background of a skydiving shot, at 0:14. The shot shows almost the whole photo, not
  mirrored, and the cloud group that the drone video uses is at its upper right. The X user 1030 found it and posted
  it in a reply to the author on 3 December 2026: "The same asset appears to have been used in a 2012 music video
  (timecode 0:15)" (https://x.com/1030/status/2128325561802203559).
  - **Vimeo:** the director's copy, https://vimeo.com/32132847. Vimeo gives the upload date as 15 November 2011. The
    Wayback Machine's [capture of that page on 5 April 2012](https://web.archive.org/web/20120405074335/http://vimeo.com:80/32132847)
    shows the same date, and a 1920 x 1080 file of 1,562.75 MB.
  - **YouTube:** the official video, https://youtu.be/iX9MG86lg44?t=14. The Wayback Machine's
    [capture of that page on 22 February 2012](https://web.archive.org/web/20120222174302/http://www.youtube.com/watch?v=iX9MG86lg44&gl=US&hl=en)
    says "Uploaded by CypressHillVideo on Feb 21, 2012", with the title "Cypress x Rusko - "Roll It, Light It"".
    Today's YouTube record gives the upload time as 22 February 2012, 02:04:27 UTC: 744 days before MH370 took off
    (7 March 2014, 16:42 UTC).
  - **The match.** In the YouTube copy the shot is frames 330-374. Eleven of its frames each match the photo with 88
    to 96 point pairs, against 4 or 5 for the photo mirrored. Inside the box of the cloud group, the band-passed
    correlation between the frame and the placed photo is 0.84 to 0.85, against at most 0.13 with the placement moved
    by 60 pixels. The Vimeo file (1920 x 1080, 23.976 frames a second, not included) gives more: its shot is frames
    344-390 (14.4 to 16.3 seconds), each frame matches with 106 to 222 point pairs against 4 to 6 mirrored, and the
    correlation in the box is 0.84 to 0.90. A scan of every second frame of the YouTube copy against 60 other cloud
    photos found no other photo: outside the title graphics, none reached more than 22 point pairs with a 3-to-1
    preference for one orientation.
  - **What the dates rest on.** These are the platforms' own dates, kept on archived pages. No archived copy of the
    shot's pixels from before 2014 was found: the Wayback Machine kept the 2012 Vimeo thumbnail, but it shows a
    different shot. YouTube gives an uploader no way to replace the video file of an upload, so the pixels of the
    YouTube copy are those of February 2012 (our understanding of YouTube's service; not tested here). On Vimeo, an
    owner can replace the file.

![The skydiving shot of the music video on Vimeo, with the photo as its background](figures/cypress_hill_vimeo_screenshot.jpg)

*The skydiving shot of "Roll It, Light It" on Vimeo (https://vimeo.com/32132847, at 0:14). The author added the
caption line at the bottom. The clouds at the upper right are the cloud group that the drone video uses. This
screenshot matches the photo with 129 point pairs (5 for the photo mirrored), and the band-passed correlation in the
cloud group's box is 0.87 (at most 0.11 with the placement moved). The video belongs to its makers, and its background
is the stock photo; neither is under the MIT License ([LICENSE](LICENSE)).*

- **2013.** The site's page, captured on 25 May 2013, names the photo Aerials0022 and credits the photographer, Jonas
  De Ro. An illustration of two Flaris LAR 1 jets uses the photo, mirrored, as its background (a Newsweek Polska
  gallery dated 21 June 2013). On 22 June 2013 the Wayback Machine captures a
  [Newsweek Polska thumbnail of that illustration](https://web.archive.org/web/20130622043921id_/http://www.newsweek.pl/bins/Media/Pictures/b2/b22b/b22b499d488b44f09db0feeb72efd51a_thb11.jpg)
  (300 x 200 pixels). It shows the whole photo, mirrored, with the cloud group that the video uses: the first archived
  pixels of those clouds from outside the stock site, 258 days before MH370 took off. On 12 December 2013 the Wayback
  Machine keeps a larger crop of the illustration, which shows only the photo's sea.
- **14 February 2014.** The Wayback Machine captures the preview again under the name Aerials0022: the same file, byte
  for byte. MH370 is lost on 8 March 2014, and the drone video is posted on 12 June 2014.

![The dated records of the photo from 2010 to June 2014](figures/fig6_timeline.png)

*The dated records of the photo from 2010 to June 2014, with the date of MH370 (8 March 2014) and the date of the
drone video (12 June 2014).*

Every dated record, its kind (archived pixels, an archived page, or a date that a file or a website reports about
itself), the links to the archived copies, and how to check them yourself: [docs/PROVENANCE.md](docs/PROVENANCE.md).

## Sources

- **The drone video**, as the Wayback Machine captured it from YouTube (the copy that the two other repositories use).
  This repository includes frames 0-1488 of it, with the grain and the shake taken out:
  [`videos/stabilized_cleaned.mp4`](videos/stabilized_cleaned.mp4) (20.3 MB). The video with the grain taken out but
  not the shake is not included; the steps of the two other repositories make it.
- **The photo**, Textures.com Aerials0022 (https://www.textures.com/download/aerials-0022/53163), size XL, 4500 x
  2943: [`photo/TCom_Aerials0022_XL.jpg`](photo/TCom_Aerials0022_XL.jpg). It is included with permission from
  Textures.com. It is **not** under this repository's MIT License: the Textures.com Terms of Use cover it
  ([photo/README.md](photo/README.md)).
- **The second photo**, Textures.com Aerials0005_5 (https://www.textures.com/download/aerials-0005/78237, photo 5),
  size XL, 5432 x 3424: [`photo/TCom_Aerials0005_5_XL.jpg`](photo/TCom_Aerials0005_5_XL.jpg), the candidate source of
  the near clouds. It is included with permission from Textures.com, on the same terms as Aerials0022.
- **The music video** "Roll It, Light It" by Cypress Hill and Rusko: https://vimeo.com/32132847 and
  https://youtu.be/iX9MG86lg44. It is not included; one screenshot of it is
  ([`figures/cypress_hill_vimeo_screenshot.jpg`](figures/cypress_hill_vimeo_screenshot.jpg)). The X user 1030 found it:
  https://x.com/1030/status/2128325561802203559 (3 December 2026).
- **The 20 control photos**: aerial cloud photos from one flight on 25 January 2012. They are not included; their
  scores are.
- **The weights of SuperPoint + LightGlue**, the two trained neural networks of the search, from Hugging Face at a
  fixed revision, under their own license. They are not included.
- **The two other repositories**, tested at commits `fea95acf` (grain) and `7e7a84c1` (shake).
- **Web archives**: the Internet Archive's Wayback Machine (https://web.archive.org) and Common Crawl
  (https://commoncrawl.org).

The main forum thread on the videos is
https://www.metabunk.org/threads/alleged-flight-mh370-ufo-teleportation-videos-hoax.13104/. Every input, with its
SHA-256 (a fingerprint of a file) and where to get it: [docs/SOURCES.md](docs/SOURCES.md).

## Check it yourself

You do not need to run anything to follow the result. To check it:

- **Start with [docs/VERIFY.md](docs/VERIFY.md).** It lists each claim of this page with the command or the manual step
  that checks it, the value to expect, and what this repository cannot check (and why). It was written for people and
  for AI agents that check the work without help from us.
- **The dated records.** `python3 tools/check_provenance.py` fetches each archived record of
  [docs/PROVENANCE.md](docs/PROVENANCE.md) and tests its time, digest, SHA-256, text and pixels. Automated fetches of
  the Wayback Machine often fail (it refuses or redirects many automated requests, and the web tools of AI agents often
  cannot reach it); the tool then reports NOT REACHED, which says nothing against the record. For each record,
  [docs/VERIFY.md](docs/VERIFY.md#when-an-automated-fetch-fails) gives the steps by hand, in a browser.
- **The quick check.** The included video and a crop of the matched region let anyone run the *crop check*. It finds
  the crop in frames 280-416, and it runs controls: the placement moved, frames outside 280-416, and the crop mirrored
  or inverted. The free check on GitHub runs this crop check and the check of the dated records.
- **The full blind search** runs on the included photo (SHA-256
  `3448b4eced725cbe8c4db279b2c071a68c43f06711cd10b59fd3e172075a890d`). It also accepts the L size from Textures.com
  (3000 x 1962, SHA-256 `1ca23ee5198801f20267cc5ac64590361b757627f9c8c6915a201e30dcfa7b8b`).
- **From the original video.** The steps of the two other repositories make the included video again. On another
  computer the file can differ a little; it must give the same search result within the limits in
  [docs/EXPECTED.md](docs/EXPECTED.md).
- **The figures and diagrams.** `python3 tools/make_figures.py` draws figures 1-6, and `python3 tools/make_diagrams.py`
  draws the two diagrams, from the included photo and video and the files in `data/`. On our computer both gave the
  same files, byte for byte. `python3 tools/make_match_video.py` measures the placement of the photo in every frame
  from 232 to 447 and makes the match video. Figures 7-10 (the second photo) are not yet made by a tool of this
  repository.
- What you need, the steps, the times and the files of this repository: [docs/REPRODUCE.md](docs/REPRODUCE.md). Our
  numbers to compare with yours: [docs/EXPECTED.md](docs/EXPECTED.md).

If you think the videos are genuine, the strongest test of this work is your own: run the steps, try the controls, and
report what fails ([CONTRIBUTING.md](CONTRIBUTING.md)).

## More detail

| Document | What it holds |
|---|---|
| [docs/RESULTS.md](docs/RESULTS.md) | The match in detail: every number, the controls, the figures, questions and answers, and what is still open |
| [docs/WHAT_FOUND_IT.md](docs/WHAT_FOUND_IT.md) | How the match was found, the earlier searches that missed and why, and which parts of the search matter |
| [docs/PROVENANCE.md](docs/PROVENANCE.md) | Every dated record of the photo before MH370, with links to the archived copies and how to check them |
| [docs/METHOD.md](docs/METHOD.md) | The search step by step, the claims one by one, and the weak points |
| [docs/SOURCES.md](docs/SOURCES.md) | Every input, where to get it, its SHA-256, and what is not included and why |
| [photo/README.md](photo/README.md) | The two included stock photos and their license (Textures.com, not MIT) |
| [docs/REPRODUCE.md](docs/REPRODUCE.md) | How to repeat the work: from the included video, or from the original video through the two other repositories |
| [docs/EXPECTED.md](docs/EXPECTED.md) | Our numbers for each step, to compare with yours |
| [docs/GLOSSARY.md](docs/GLOSSARY.md) | The words that these pages use, in plain language |
| [CHANGES.md](CHANGES.md) | What changed after reviews and challenges |
| [CONTRIBUTING.md](CONTRIBUTING.md) | How to report a challenge, a replication or an improvement |

## Independent visualizations

Pictures and videos of these results that other people made with their own tools. Each one is its maker's work, and
the link goes to the maker's own post. For each one we say what it shows and what we checked. A listing here is not a
check of the maker's method, and it does not endorse anything else that the maker says. To add one, post the link in
an issue or in the Metabunk thread ([CONTRIBUTING.md](CONTRIBUTING.md)).

- **The video's clouds, with the photo laid on top** (Tony Adams, adams_at_mh370 on X, 4 December 2026,
  https://x.com/adams_at_mh370/status/2128903847187775622). An animation of 18 seconds: every third frame of frames
  0-456 of the drone video, at about real speed. About once a second it switches between two versions, which its
  labels call "IR video, grain removed" and "+ Textures.com Aerials0022 on top", so that the clouds of the photo and of
  the video can be compared in place. Its pictures are gray; the video is false color. The post does not say how the
  grain was taken out or how the photo was placed, and we have not checked either. Our tools measured a placement of
  the photo in frames 232-447 only (the match video near the top of this page); the animation's labels show the photo
  from frame 0.
- **The photo pieces on cards in After Effects** (Tony Adams, adams_at_mh370 on X, 4 December 2026,
  https://x.com/adams_at_mh370/status/2128973691564282087). A video of 19 seconds: frames 0-456 of the drone video, at
  real speed. Once a second it switches between two versions, which its labels call "IR video, grain removed" and
  "+ Textures.com Aerials0005_5 + Textures.com Aerials0022 on top". The post says that the pieces of the two photos
  that match three cloud areas of the video were cut out and put on cards in a 3D scene in After Effects, "with one
  shift, rotation, and scale per frame". We checked two things. The frame labels count the frames as we do (in the zoom,
  where the picture changes fast from frame to frame; the earlier frames cannot show it). At each switch, only the
  cloud areas change: the distant band and the large near clouds. The cards are opaque, so where a card lies it also
  hides what the video shows there, for example the bright contrails near the airliner in frame 216. Its pictures are
  gray; the video is false color. The post does not say whether one camera moves all the cards or each card has its own
  placement in each frame. Only the first would bear on the question that "Not one placement" above leaves open: a
  camera that moves toward the near clouds, or an animation of the near layer. The post also says that a search of
  231 Textures.com photos with this repository found no match other than these two. It gives no list of the photos and
  no scores, and we have not repeated it; the tools here repeat the first search (Aerials0022), not yet the second.

## Who did the work, and the status

**Author:** Mick West, Metabunk (https://www.metabunk.org). **Status:** draft. One outside replication (below); no
person outside the work has checked the claims by hand.

AI agents did the work, directed by the author. Claude (Anthropic's AI) wrote and ran the searches, their controls and
the cross-checks, traced the photo's dates in web archives, ran the steps of the two other repositories again, and wrote
the texts. The independent cross-checks were made by separate Claude agents that wrote their own code, not by a
different AI, and this repository had no Codex audit. The author chose the photo to test and the questions, and made the
decisions that [CHANGES.md](CHANGES.md) records.

**An outside replication** ([issue 1](https://github.com/MickWest/MH370x-Drone-Clouds/issues/1), 3 December 2026, by
Alex Boge, with help from ChatGPT, OpenAI's AI). On Linux, with the versions that the issue lists, he ran the tools of
this repository at commit `1cc123b`. The video, the photo, the crop and the model weights matched the published SHA-256
values. The crop check passed: 31 of 35 match frames matched (the limit is 27), the best score was 32.51 (frame 296),
and the controls reached 2.14, 2.16 and 2.10 (the limit is 10). The dated records passed, 13 of 13, with none NOT
REACHED. He then took the full path ([`docs/REPRODUCE.md`](docs/REPRODUCE.md)): from the original video he made the
grain-removed, stabilized video again, and searched the whole photo with no crop given. The best score was 24.27
(frame 328), 20 of 187 frames scored 2 or more on the cloud group, the largest score off the group was 1.29, and all 8
checks of the search passed ([`docs/EXPECTED.md`](docs/EXPECTED.md#step-5-the-search-of-the-photo)). He used our tools,
not code of his own, so this repeats the result on another computer and from the original video; it does not test the
method with other code. We compared his numbers with the published limits; his evidence file needs a login to GitHub,
and we did not read it.

No person has yet repeated the search with their own code. Reports are welcome, as issues here or in the Metabunk
thread ([CONTRIBUTING.md](CONTRIBUTING.md)).

## License

MIT for the code, documents, figures and data made for this repository, with the exceptions in [LICENSE](LICENSE). The
included video belongs to its maker and to the owners of the material in it; it is included as fair use for
scholarship and research, so that anyone can repeat the analysis on the exact file. **The photos
[`photo/TCom_Aerials0022_XL.jpg`](photo/TCom_Aerials0022_XL.jpg) and
[`photo/TCom_Aerials0005_5_XL.jpg`](photo/TCom_Aerials0005_5_XL.jpg), and every crop, figure panel and video frame that
shows pixels of them, are not under the MIT License.** The photos are the property of Textures.com, are licensed under
the Textures.com Terms of Use (https://www.textures.com/about/terms-of-use), and are included with permission from
Textures.com ([photo/README.md](photo/README.md)). The screenshot of the music video,
[`figures/cypress_hill_vimeo_screenshot.jpg`](figures/cypress_hill_vimeo_screenshot.jpg), belongs to the video's makers
and is not under the MIT License either. The control photos and the weights are not in this repository.
