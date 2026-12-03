# Glossary

The words that these pages use, in plain language. Back to the [README](../README.md).

## The videos

| Word | Meaning here |
|---|---|
| The drone video | One of two 2014 YouTube videos that claimed to show the airliner MH370 being taken by three orbs. It looks like the view of a thermal camera on a military drone. "RegicideAnon" posted it on 12 June 2014 |
| The satellite video | The other 2014 video, which looks like a view from a satellite. This repository does not search it |
| Frame | One image of a video file (24 a second), counted from 0 in the order in which the file decodes. Frame n of the included video is frame n of the original video |
| Picture area | The 960 x 720 middle of the 1280 x 720 frame, between the black side bars. In the included video each frame is moved to hold the scene still, so black edges appear and move |
| Opening zoom | Frames 0-448, the first 18.7 seconds, in which the view narrows and the background grows |
| Near cumulus, distant cloud layer | The large, bright cumulus clouds in the lower part of the opening frames, near the camera; and the band of cloud tops above and behind them. The matched cloud group is in the distant layer |
| False color | A picture that shows each brightness as a color from a fixed scale. The drone video shows its cloud background from dark purple to blue |
| Color channel | One of the three numbers of a color pixel: red, green or blue. The search reads the blue channel of the video |
| Grain | Fine random noise laid over a picture, to make it look like film or a camera sensor. Here it is the output of the Add Grain effect |
| Shake | The small, fast jitter of the picture. Here it is the output of After Effects' `wiggle()` |
| The original video | `videos/drone.mp4` of the two other repositories: the drone video as the Wayback Machine captured it (3,282 frames) |
| The grain-removed video | Frames 0-1488 of the original video, with the grain taken out by the grain repository. It is not in this repository |
| The included video | `videos/stabilized_cleaned.mp4`: the grain-removed video, with the shake taken out too |
| Contrail | The trail of an aircraft in the sky: a thin, bright line |

## The photo and its history

| Word | Meaning here |
|---|---|
| Stock photo | A photo that a website sells for use in other work, such as films, games and advertising |
| The photo | The stock photo Textures.com Aerials0022 (item number 53163). The site sells it in several sizes, among them L (`TCom_Aerials0022_L.jpg`, 3000 x 1962 pixels) and XL (`TCom_Aerials0022_XL.jpg`, 4500 x 2943 pixels). This repository includes the XL file, `photo/TCom_Aerials0022_XL.jpg`, with permission from Textures.com; it is not under the MIT License (`photo/README.md`) |
| Photo pixels | A place in the photo, given in pixels of the L size, x to the right and y down. For the XL size, multiply by 1.5 |
| The cloud group | The group of small cumulus clouds at the right of the photo's cloud band, above the horizon. The matched points of the 19 best drone images lie in photo x 1775-2650, y 286-451; most matches fall in x 2000-2650 |
| Cumulus | A heaped cloud with a flat base and a bright, rounded top |
| Cirrus | A thin, wispy cloud high in the sky. Its smooth streaks have few corners, so the search can miss it |
| CGTextures, Textures.com | The stock site that sells the photo. It was called CGTextures (cgtextures.com) in the records of 2010 to 2014; it is now Textures.com |
| Skies0348 | The photo's name on the stock site in 2010. By May 2013 the same item, with the same number, was named Aerials0022 |
| Thumbnail, preview | A small copy of a picture that a website shows on its pages. The stock site's preview of the photo is 300 x 196 pixels |
| The small copy of the photo | A reduced copy of the whole photo (at most 800 pixels wide), drawn in Figure 2 |
| The crop | A small crop of the cloud group of the photo (photo x 1775-2650, y 250-470: the matched area with a margin), recolored like the drone video. This repository holds it for the crop check, which needs only the crop, not the whole photo |
| Metadata | Information that a file holds about itself, such as a camera date. Anyone can edit it, so these pages call its values self-reported |
| Self-reported | A value that a file or a website states about itself, and that nobody else measured |
| Wayback Machine, Common Crawl | Public web archives that keep dated copies of web pages and files. The Wayback Machine belongs to the Internet Archive |
| Capture | A copy of a web page or a file that a web archive stored, with the time at which it got it |
| Flickr | A website where people post photos and images |
| TinEye | A reverse image search service: it finds copies of an image on the web, and it records when it first saw each one |

## The search

| Word | Meaning here |
|---|---|
| Neural network | A program whose rules were learned from many example images, not written by hand. "Trained" means that its values were set by that learning |
| SuperPoint + LightGlue | Two trained neural networks. SuperPoint finds distinctive points in an image and describes each one; LightGlue pairs the points of two images and gives each pair a confidence |
| SIFT | A classic point detector, with rules written by hand, not trained |
| The weights | The trained values of SuperPoint + LightGlue: one 55 MB file, downloaded from Hugging Face, not in this repository |
| Hugging Face | A website that hosts the files of trained neural networks |
| Drone image | One image of the drone video's background that a search used: a window of a mosaic, or a single frame. These pages use "view" only for the planted views |
| Mosaic, detail mosaic | One image made by aligning many frames of the background; a detail mosaic shows a short stretch of frames at a larger pixel scale |
| Window | A rectangle of 960 x 720 pixels cut from a mosaic, the size of one frame's picture area. A search reads a large mosaic window by window |
| Placement | The fitted map that puts part of the photo onto a drone image: a shift, a scale, a turn and a slant |
| Place, candidate | Where a search puts a match: a part of the photo, and a placement on one drone image. In the cross-checks, each tested place is called a candidate |
| Matched points, inliers | Point pairs that LightGlue proposes; inliers are the pairs that agree with one placement to within 5 pixels |
| Segment | The part of a drone image that one placement covers: the outline of its inliers, widened by 10 pixels |
| Band-pass | A filter that keeps details within a band of sizes and removes broad shading; here the difference of two blurs (1.2 and 6 pixels) |
| NCC, correlation | Normalized cross-correlation, a measure of how alike two patterns are: 1 = the same pattern, 0 = unrelated |
| Dense check | The comparison of the band-passed pixels in the segment, at the placement and with the placement moved by half the segment size in 8 directions |
| Score | The number of inliers, times (the NCC at the placement minus the largest NCC with the placement moved); 0 when that difference is negative. It is not the same number as LightGlue's confidence or the second search's vote score |
| Form (variant) | One of 8 forms of the photo: its brightness or its blue channel; normal or inverted; as it is or mirrored |
| Mirrored | Flipped left to right |
| Inverted | With bright and dark swapped |
| Normal brightness (normal polarity) | Brighter in the photo is bluer in the video |
| Enlargement (scale) | Video pixels for each photo pixel: how much the photo is enlarged in the frame |
| Blind | Blind to the place: the search got the whole upper band of the photo and images from the whole span of the video, and nothing told it where to look. It was not blind to the choice of the photo |
| The first search | The blind search with SuperPoint + LightGlue that found the match on 2 December 2026 |
| Main search, frame-level check, whole-video scan | The three runs of the first search: the main search of 93 drone images; a check of every 8th frame between frames 224 and 456, with one form; and a scan of every 8th frame of frames 0-1488, with all 8 forms |
| The second search | A different method with its own code: it compares the fine detail of small pieces of the video with the photo, and lets each piece vote for a place (dense correlation with votes). Its first run missed the place; it then checked the first search's places |
| Test T7 | The test of the second search that decided its cross-check: the band-passed segment of the video is searched at every position in the photo and in each of the 20 control photos, and the correlation at the matched place is compared with the best place in every other photo |
| The first check | A check on the morning of 2 December 2026, before the two searches: a direct comparison of pixels and a SIFT point test. It did not confirm the similarity |
| Cross-checks | Each of the two searches tested the other's best places again, with its own method and with extra tests. Both wrote their pass rules after they had seen some of their numbers |
| Ablation | A test of which parts of a search are needed: the search runs again with one part changed or left out at a time |

## Checks and controls

| Word | Meaning here |
|---|---|
| Control photo | A cloud photo that is not the photo, searched in the same way. The control photos show what chance gives |
| Chance level | The best score that the control photos reach in the same search. The main search: 3.73 (20 control photos, all 93 drone images, all 8 forms). The whole-video scan: 2.05 (8 control photos, 187 frames). The frame-level check ran no control photos, so it has no chance level of its own |
| Rank | "First of 21": the photo's place among itself and the 20 control photos. If the photo were one more cloud photo, chosen like the controls, it would come first 1 time in 21 |
| Planted view | A test view made from the photo (warped, enlarged, recolored, blurred, with noise, compression and fake overlays) with a known true place; the search must find it |
| Power check | A test of the test: a known match is planted, and the search must find it |
| Crop check | The check that needs no photo: frames of the included video are searched for the crop, with controls: the crop mirrored or inverted, the placement moved, and frames outside 280-416 |

## Files and tools

| Word | Meaning here |
|---|---|
| Repository | A folder of files and its history, kept on GitHub. This repository is one; the grain repository (MH370-Noise-Generator) and the shake repository (MH370x-Camera-Shake) are two others |
| Full path, quick path | Full path: from the original video, through the two other repositories, then this repository's search. Quick path: this repository's search on the included video |
| SHA-256 | A fingerprint of a file. The same SHA-256 means the same bytes |
| x264 | The H.264 video encoder that FFmpeg uses to write the videos |
| Fair use | A rule of United States copyright law. It allows limited use of other people's work without their permission, for example for criticism, commentary and research |
