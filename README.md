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
pages use are explained in the [Glossary](docs/GLOSSARY.md).

**Author:** Mick West, Metabunk (https://www.metabunk.org). **Status:** draft. No person outside the work has checked
it. **Who did the work:** Claude (Anthropic's AI), directed by the author
([details](#who-did-the-work-and-the-status)).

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

## The results in brief

- **Found by a blind search: first of 21 photos.** The search had no hint of where to look. Aerials0022 got a best
  score of **26.8**. The same search on 20 other cloud photos (the *control photos*) got at most **3.73**. A score
  counts the point pairs that agree with one placement of the photo, times how much better the fine detail lines up at
  that placement than with the placement moved.
- **Many images, one place.** **13** different images of the video's background put their best match within 150 photo
  pixels of one point in the photo. No control photo got more than **1**. Single frames agree: in every sampled frame
  from 280 to 416 (about 12 to 17 seconds into the video), the match lands on the same group of clouds, and it moves
  smoothly across the photo as the camera zooms.
- **A second method agrees.** A second search, with its own code, compared the fine detail of the video with every
  place in the photo and in each control photo. For the main images that it tested, the correlation at the matched
  place was **0.83 to 0.95** (1 means the same pattern). The best place in any of the 20 control photos reached only
  **0.58 to 0.66**. This method tested the place that the first search found, so it is a check, not a second blind
  discovery.
- **The photo as it is: not mirrored.** The search tried 8 forms of the photo, mirrored and inverted ones among them.
  Every strong match uses the photo as it is: not mirrored, and with the brighter parts of the photo shown bluer in the
  video. So the orientation is a result of the search, not an input. Over frames 280-416 the photo is enlarged from
  about 1.6 to about 5-6 times.
- **Online in 2010.** The Wayback Machine, a public web archive, captured the stock site's own small preview of the
  photo on **20 October 2010**, under an older name, Skies0348. It captured the same file again, byte for byte, under
  the name Aerials0022 on 14 February 2014. The first capture is about 3 years and 4 months before MH370 took off.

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
- Where the large near clouds below the matched group come from. They do not match this photo, and no source for them
  is known yet.
- That the whole background is this photo. No other match was found in the searched frames, but the search can miss
  thin, smooth cloud and very large enlargements, so "nothing found" is not "nothing there".
- Anything after frame 1488. The search covers frames 0-1488: the first 62 seconds of the video's 137 seconds.
- Anything about the fate of MH370.

![Frame 288 of the drone video drawn as four separate sheets: grain, airliner and aiming marks, large near clouds, and the distant cloud layer, with a plot of the camera shake](figures/diagram2_layers.png)

*Frame 288 of the drone video pulled apart into its parts: the grain matches the Add Grain effect and the camera shake
is the `wiggle()` command of After Effects (shown in the two other repositories), part of the distant cloud layer is
the stock photo Aerials0022 (this repository), the source of the large near clouds is open, and the airliner and the
other objects are not covered here.*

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

## The photo's history before MH370

The stock site was then called CGTextures; it is now Textures.com. In all the records below, the photo has one item
number, 53163.

- **20 October 2010.** The Wayback Machine captures the site's small preview of the photo, then named Skies0348. Its
  pixels are this photo, with the same frame. It captures the same file 10 more times up to May 2012.
- **27 July 2011.** The designer Jack Crossing posts "DAME", an image of his new typeface set over this photo, on
  [his Flickr page](https://www.flickr.com/photos/graphics_designed/5980635381/) (Flickr's upload date). The Wayback
  Machine keeps his photostream on 1 September 2011. Its source names that image file as the cover of an album; the
  image file itself was not archived, so the page shows no picture.
- **2013.** The site's page, captured on 25 May 2013, names the photo Aerials0022 and credits the photographer, Jonas
  De Ro. An illustration of two Flaris LAR 1 jets uses the photo, mirrored, as its background (a Newsweek Polska
  gallery dated 21 June 2013). On 22 June 2013 the Wayback Machine captures a
  [Newsweek Polska thumbnail of that illustration](https://web.archive.org/web/20130622043921id_/http://www.newsweek.pl/bins/Media/Pictures/b2/b22b/b22b499d488b44f09db0feeb72efd51a_thb11.jpg)
  (300 x 200 pixels). It shows the whole photo, mirrored, with the cloud group that the video uses: the first dated
  copy of those clouds from outside the stock site, 258 days before MH370 took off. On 12 December 2013 the Wayback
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

- **The quick check.** The included video and a crop of the matched region let anyone run the *crop check*. It finds
  the crop in frames 280-416, and it runs controls: the placement moved, frames outside 280-416, and the crop mirrored
  or inverted. The free check on GitHub runs this crop check only.
- **The full blind search** runs on the included photo (SHA-256
  `3448b4eced725cbe8c4db279b2c071a68c43f06711cd10b59fd3e172075a890d`). It also accepts the L size from Textures.com
  (3000 x 1962, SHA-256 `1ca23ee5198801f20267cc5ac64590361b757627f9c8c6915a201e30dcfa7b8b`).
- **From the original video.** The steps of the two other repositories make the included video again. On another
  computer the file can differ a little; it must give the same search result within the limits in
  [docs/EXPECTED.md](docs/EXPECTED.md).
- **The figures and diagrams.** `python3 tools/make_figures.py` draws figures 1-6, and `python3 tools/make_diagrams.py`
  draws the two diagrams, from the included photo and video and the files in `data/`. On our computer both gave the
  same files, byte for byte. `python3 tools/make_match_video.py` measures the placement of the photo in every frame
  from 232 to 447 and makes the match video.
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
| [photo/README.md](photo/README.md) | The included stock photo and its license (Textures.com, not MIT) |
| [docs/REPRODUCE.md](docs/REPRODUCE.md) | How to repeat the work: from the included video, or from the original video through the two other repositories |
| [docs/EXPECTED.md](docs/EXPECTED.md) | Our numbers for each step, to compare with yours |
| [docs/GLOSSARY.md](docs/GLOSSARY.md) | The words that these pages use, in plain language |
| [CHANGES.md](CHANGES.md) | What changed after reviews and challenges |
| [CONTRIBUTING.md](CONTRIBUTING.md) | How to report a challenge, a replication or an improvement |

## Who did the work, and the status

**Author:** Mick West, Metabunk (https://www.metabunk.org). **Status:** draft. No person outside the work has checked
it.

AI agents did the work, directed by the author. Claude (Anthropic's AI) wrote and ran the searches, their controls and
the cross-checks, traced the photo's dates in web archives, ran the steps of the two other repositories again, and wrote
the texts. The independent cross-checks were made by separate Claude agents that wrote their own code, not by a
different AI, and this repository had no Codex audit. The author chose the photo to test and the questions, and made the
decisions that [CHANGES.md](CHANGES.md) records.

No person has yet repeated the search with their own code. Reports are welcome, as issues here or in the Metabunk
thread ([CONTRIBUTING.md](CONTRIBUTING.md)).

## License

MIT for the code, documents, figures and data made for this repository, with the exceptions in [LICENSE](LICENSE). The
included video belongs to its maker and to the owners of the material in it; it is included as fair use for
scholarship and research, so that anyone can repeat the analysis on the exact file. **The photo
[`photo/TCom_Aerials0022_XL.jpg`](photo/TCom_Aerials0022_XL.jpg), and every crop, figure panel and video frame that
shows pixels of it, are not under the MIT License.** The photo is the property of Textures.com, is licensed under the
Textures.com Terms of Use (https://www.textures.com/about/terms-of-use), and is included with permission from
Textures.com ([photo/README.md](photo/README.md)). The control photos and the weights are not in this repository.
