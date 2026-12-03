# Sources

**What this page gives:** every input of this work, with its SHA-256 and where to get it; what is in this repository
and under which terms; and what is not in it, and why. A SHA-256 is a fingerprint of a file: if one byte of the file changes, the fingerprint changes. So
it lets you check that your copy is the same as ours.

## The videos

| File | What it is | Bytes | SHA-256 |
|---|---|---:|---|
| [`videos/stabilized_cleaned.mp4`](../videos/stabilized_cleaned.mp4) (in this repository) | The included video: frames 0-1488 of the original video (62.04 s), with the grain and then the camera shake taken out. H.264 (High profile, yuv420p), 1280 x 720, 24 frames a second, 1,489 frames, no sound. Encoded by x264 core 164 r3108 with `threads=21` and `crf=18.0`. | 20,267,824 | `d1cee423a270b67d9265696af7efb3d080b85050f176c8ec36afbb0fd022b16e` |
| `out/clean/cleaned.mp4`, made by the grain repository (not in this repository) | The grain-removed video: frames 0-1488 of the original video with the grain taken out, before the shake was taken out. Encoded with `threads=21` and `crf=16.0`. The included video was made from this file. | 28,672,590 | `60ca699e02c089258429f03c26ea2ab9d80b514043b96223d6f0c26e634fa7e1` |
| `videos/drone.mp4` of the two other repositories (not in this repository) | The original video, the "drone" video: YouTube's 2016 re-encode of the upload of 12 June 2014, as the Wayback Machine captured it on 7 January 2019. 1280 x 720, 24 frames a second, 3,282 frames, 17 MB | 17,297,887 | `f11499cc30c23b6ab3cc3284bf601597c16f243e828b55d93a039fbecc07d251` |

**How the included video was made.** The grain repository's `tools/clean_drone.py` (`fit`, then `clean`) took the
grain out of the original video. Then the shake repository's `tools/stabilize.py` (`track`, `zoom`, then
`render --video ../MH370-Noise-Generator/out/clean/cleaned.mp4 --tag _cleaned`) took out the shake. Both work on frames
0-1488 only. The included file is the same file, byte for byte, as our copy (written on 30 November 2026) of the video
"Grain removed and stabilized, full size" of the shake repository's page STABILIZE.md. On 2 December 2026 the same
commands made it again, byte for byte, from fresh copies of the two repositories ([`REPRODUCE.md`](REPRODUCE.md)). The
included file is the output of those tools; nothing else was done to it.

**The grain-removed video is not included.** The full path makes it ([`REPRODUCE.md`](REPRODUCE.md)).

**Where the original video comes from.** The grain repository says how its copy was found and checked against the
Wayback Machine's own digests: https://github.com/MickWest/MH370-Noise-Generator/blob/main/docs/PROVENANCE.md (and its
`tools/check_provenance.py`). The shake repository has the same file:
https://github.com/MickWest/MH370x-Camera-Shake/blob/main/docs/SOURCES.md.

## The two other repositories

| Repository | What it does here | Its page on this step | Commit that we tested |
|---|---|---|---|
| https://github.com/MickWest/MH370-Noise-Generator | It shows that the grain of the video is the output of the Add Grain noise generator, and it takes the grain out: `tools/clean_drone.py fit`, then `tools/clean_drone.py clean`. | https://github.com/MickWest/MH370-Noise-Generator/blob/main/docs/CLEAN.md | [`fea95acf99f7779ed2e7947c6ec8042eed589304`](https://github.com/MickWest/MH370-Noise-Generator/commit/fea95acf99f7779ed2e7947c6ec8042eed589304) |
| https://github.com/MickWest/MH370x-Camera-Shake | It shows that the camera shake of the video is After Effects' `wiggle()`, and it takes the shake out: `tools/stabilize.py track`, `zoom`, then `render --video ../MH370-Noise-Generator/out/clean/cleaned.mp4 --tag _cleaned`. | https://github.com/MickWest/MH370x-Camera-Shake/blob/main/docs/STABILIZE.md | [`7e7a84c13b35f161fbfe6f0741e11f275c4afd71`](https://github.com/MickWest/MH370x-Camera-Shake/commit/7e7a84c13b35f161fbfe6f0741e11f275c4afd71) |

"Commit that we tested" is the saved state of each repository whose files we copied for the run of 2 December 2026.
The documents of this repository name these two commits: `fea95acf` (grain) and `7e7a84c1` (shake). The `main` branch
of each repository can move on, and the tools of a later commit can give other outputs. [`REPRODUCE.md`](REPRODUCE.md)
gives the commands, the times and what each command prints.

## The photo

| What | Value |
|---|---|
| Name | Textures.com Aerials0022 |
| Page | https://www.textures.com/download/aerials-0022/53163 |
| Seller | The terms of use say: "Access to the contents of the library (the “Service”) is offered by the company CGTextures BV (“Textures.com”)." |
| In this repository | [`photo/TCom_Aerials0022_XL.jpg`](../photo/TCom_Aerials0022_XL.jpg), the XL file, included with permission from Textures.com. It is **not** under the MIT License: the Textures.com Terms of Use (https://www.textures.com/about/terms-of-use) cover it ([`photo/README.md`](../photo/README.md); [`LICENSE`](../LICENSE), exception 3). |

| File | Pixels | Bytes | SHA-256 |
|---|---|---:|---|
| `TCom_Aerials0022_XL.jpg` (size XL; in this repository, in `photo/`) | 4500 x 2943 | 3,909,179 | `3448b4eced725cbe8c4db279b2c071a68c43f06711cd10b59fd3e172075a890d` |
| `TCom_Aerials0022_L.jpg` (size L; not in this repository; the tools accept it) | 3000 x 1962 | 2,226,928 | `1ca23ee5198801f20267cc5ac64590361b757627f9c8c6915a201e30dcfa7b8b` |

**L and XL.** The XL file is exactly 1.5 times the L file, with the same frame (x_XL = 1.5 x_L + 0.25, and the same
for y). Reduced to 3000 x 1962 pixels, it agrees with the L file to a correlation of 0.99994 (measured). The first
search used the L file. The crop, the figures and the tools of this repository use the included XL file; the tools
reduce it to 3000 x 1962 first. The tools also accept the L file, and check either file against the two SHA-256 values
above; [`REPRODUCE.md`](REPRODUCE.md#the-photo) says what they do when a copy differs. We have not tested whether a new
download today gives the same bytes as our copies. Photo coordinates on these pages are pixels of the L file; for the
XL file, multiply them by 1.5.

**Sizes and prices.** We read the page on 2 December 2026, not logged in. All four sizes cost Premium Credits: S
1024 x 669, 1 credit; M 1600 x 1046, 2 credits; L 3000 x 1962, 4 credits; XL 4500 x 2943, 8 credits. No size was free.
The page "How it works" says: "Premium Credits can be purchased in the form of a subscription". We did not check the
price of a plan, or what the page shows to a logged-in free account. To repeat this work you need to buy nothing: the
XL file is included.

**What the page shows.** The path Library \ Landscapes \ Aerials \ Aerials0022, keywords, "Content type: Regular
Photo" and "IP-Warranty: Offers IP Warranty". It shows no upload date and no photographer. The site's page of 2013
credited the photo to Jonas De Ro ([`PROVENANCE.md`](PROVENANCE.md), record B3).

**What the file's own metadata records.** Metadata is self-reported: anyone can edit it. This file's metadata records
a Canon EOS 5D Mark II, a camera clock of 16 April 2010, 20:56 (the camera's time zone is not recorded), and saves with
Photoshop CS5 on 13 and 19 August 2010. The L file itself is a resized copy (two thirds) of a 4500 x 2943 image, with
the metadata blocks of the larger file kept. Photoshop did not compress its pixels. Photoshop writes its own compression
tables and an Adobe marker; this file has the standard tables of the free IJG JPEG library (at quality 99) and no Adobe
marker. So another program, probably the site's, wrote the pixels of this file.

**The file's date on the site.** The site's database gives the L file the date 23 October 2014, four months after
the drone video was posted (12 June 2014). In the same database, the files of 20 other items that the site added from
2010 to 2013 also carry dates from 20 to 27 October 2014. So the date marks a change of the site's files at that time,
not the age of the picture (the site has published no notice of such a change). The L file that the site sells today
was probably made then (an inference). If so, the video's maker used an earlier copy of the same picture: the page of
25 May 2013 already lists the sizes Large 3000 x 1962 and Huge 4500 x 2943, and the site's thumbnail, archived from
20 October 2010 to 14 February 2014, shows the same picture with the same frame ([`PROVENANCE.md`](PROVENANCE.md)).

**The camera.** The metadata also holds the serial number of the camera body. It differs from the serial number of
the camera that took the control photos ([below](#the-control-photos-not-in-this-repository)). This page does not
print either number, because a serial number can link photos to one person's camera.

**Why it is here.** Textures.com gave permission to include the XL file in this repository, so that anyone can check
the match against the exact file. Its own license alone does not allow sharing it
([Rights](#rights-the-photos-license-and-the-permission), below). The MIT License of this repository does not apply to
it. For any other use, get the photo and its license from Textures.com.

**Other files that show pixels of the photo.** The crop of the cloud group in the colors of the drone video,
`data/aerials0022_crop.png`; and the figures that show pixels of the photo,
[`figures/fig1_frames_and_photo.png`](../figures/fig1_frames_and_photo.png) (parts of the photo, recolored and placed
beside frames of the video) and [`figures/fig2_where_in_photo.png`](../figures/fig2_where_in_photo.png) (a small copy of
the whole photo, and the recolored crop). Exception 3 of the [`LICENSE`](../LICENSE) covers them as it covers the photo:
they are not under the MIT License.

## The second photo, Aerials0005_5

The candidate source of pieces of the near clouds ([RESULTS.md](RESULTS.md#a-second-photo-for-the-near-clouds-a-candidate)).

- **In this repository.** [`photo/TCom_Aerials0005_5_XL.jpg`](../photo/TCom_Aerials0005_5_XL.jpg): Textures.com, set
  Aerials0005 (https://www.textures.com/download/aerials-0005/78237), photo 5, XL size, 5432 x 3424 pixels, 7,987,319
  bytes, SHA-256 `f2050eec07c201ded0d8961b10047bf376ded96729b84b4401ca836722e6f10e`, downloaded on 2 December 2026 and
  not changed. It is included with permission from Textures.com and is not under the MIT License
  ([`photo/README.md`](../photo/README.md), [Rights](#rights-the-photos-license-and-the-permission)).
- **The panorama of the same scene (not in this repository).** Textures.com Aerials0018_6, 3XL size:
  `TCom_Aerials0018_6_3XL.jpg`, 16408 x 1877 pixels, 13,518,298 bytes, SHA-256
  `ee3414da7f547dd65e9b5f11fa2c94c8d83db06ff36d63c5e6572cd247972232`, downloaded on 2 December 2026. Photos 1-5 and 7 of
  the set Aerials0005 fit into it, each with one map.
- **Credit and date.** CGTextures announced the set Aerials0005 as "landscape and aerials by Jonas de Ro" on 17
  September 2012 (https://web.archive.org/web/20121002162137/http://cgtextures.com/news.php).

## The model weights (not in this repository)

| What | Value |
|---|---|
| Repository on Hugging Face | `ETH-CVG/lightglue_superpoint`, https://huggingface.co/ETH-CVG/lightglue_superpoint |
| Revision | `5f5f626efee99f37dbc9eafea879d24d297aeab8` |
| `model.safetensors` | 55,016,112 bytes (55 MB); 32-bit floating-point numbers, 13.7 million trained values: SuperPoint 1.3 million, LightGlue 12.4 million |
| Other files | `config.json`, `preprocessor_config.json` |
| Software that runs them | transformers (tested: 4.53.2; the weights' `config.json` names 4.53) and PyTorch (tested: 2.7, on the CPU) |
| Install line of the Hugging Face model card | `pip install -U transformers accelerate`. The environment in which the first search ran has no `accelerate`, so this repository does not list it. |

SuperPoint finds distinctive points in an image and describes each one. LightGlue pairs the points of two images.
`tools/fetch_model.py` downloads the three files at this revision and checks each one against a fixed SHA-256 value
([`REPRODUCE.md`](REPRODUCE.md)). This page will list those values after GitHub's first run has checked them against
the values that Hugging Face shows for this revision.

**License.** The weights are not in this repository, and its MIT license does not cover them. LightGlue's code and
weights are under the Apache-2.0 license. SuperPoint's weights are under Magic Leap's license "ACADEMIC OR NON-PROFIT
ORGANIZATION NONCOMMERCIAL RESEARCH USE ONLY"
(https://github.com/magicleap/SuperPointPretrainedNetwork/blob/master/LICENSE). The Hugging Face model card says that
the combined model carries that license. Whoever downloads the weights accepts it.

**References.** SuperPoint: Daniel DeTone, Tomasz Malisiewicz and Andrew Rabinovich, "SuperPoint: Self-Supervised
Interest Point Detection and Description", CVPR Workshops 2018. LightGlue: Philipp Lindenberger, Paul-Edouard Sarlin
and Marc Pollefeys, "LightGlue: Local Feature Matching at Light Speed", ICCV 2023.

## The control photos (not in this repository)

**What they are.** 20 aerial photos of clouds that are not the photo. The search treats each one exactly as it treats
the photo, and their best scores give the chance level ([`METHOD.md`](METHOD.md#step-5-the-chance-level)).

- 19 exposures from another flight (25 January 2012), taken within about 75 minutes by the camera clock, with another
  camera body than the photo; and one edited copy of one of them (IMG_1845a, an edit of IMG_1845 made in 2025).
  IMG_1845a stays in the set: its score is part of the chance level.
- JPEG copies of raw files that the photographer Jonas De Ro made public, 2808 x 1872 pixels (three of them upright,
  1872 x 2808). Our records do not say who made the JPEG copies.
- The files: IMG_1827, IMG_1828, IMG_1829, IMG_1830, IMG_1831, IMG_1832, IMG_1833, IMG_1834, IMG_1837, IMG_1839,
  IMG_1840, IMG_1841, IMG_1842, IMG_1843, IMG_1844, IMG_1845, IMG_1845a, IMG_1853, IMG_1854 and IMG_1855.
- **Three of them are stock photos.** IMG_1842, IMG_1843 and IMG_1844 are Textures.com Aerials0028 _2, _3 and _4: the
  cloud photos of the satellite video, mirrored and stretched there. In the first search, the strongest control photo
  (best score 3.73) is IMG_1844, which is Aerials0028 _4.
- **Who found the satellite video's clouds.** In December 2023 a Reddit user found that set on the stock site. Lead
  Stories and Skeptical Inquirer name the finder as the Reddit user u/DI370DPX3709DDYB2I6L, and the Metabunk member Max
  Phalange relayed the find to Metabunk: https://www.metabunk.org/threads/alleged-flight-mh370-ufo-teleportation-videos-hoax.13104/post-307124
  (post #900). Lead Stories matched photos _2 and _3 to the video (17 July 2024):
  https://leadstories.com/hoax-alert/2024/07/fact-check-video-does-not-show-malaysia-airlines-flight-370-vanishing-in-2014-its-fake.html.
  Skeptical Inquirer, February 2024: https://skepticalinquirer.org/2024/02/the-mh370-teleport-hoax/. Textures.com wrote
  on X on 9 December 2023 that Jonas De Ro sold it the raw files: https://x.com/Texturescom/status/1733438576598127015.
- **The same photographer as the photo, probably.** The stock site's page of 25 May 2013 credits Aerials0022 to Jonas De
  Ro ([`PROVENANCE.md`](PROVENANCE.md), record B3). The camera body and the year differ.

**Why they are not here.** Jonas De Ro made the raw files of that flight publicly downloadable, with no license text
that we found. That is not a license to share them. Three of them are also under the stock site's license
([Rights](#rights-the-photos-license-and-the-permission)), and the permission of Textures.com covers Aerials0022 only.

**What is here instead.** The best score of each control photo, in [`EXPECTED.md`](EXPECTED.md). Readers can also
bring their own control photos: the search tool treats any photo with the same freedom
([`METHOD.md`](METHOD.md#step-5-the-chance-level), [`REPRODUCE.md`](REPRODUCE.md)).

## Archived copies of the photo

**In short.** The stock site was then called CGTextures. The Internet Archive's Wayback Machine captured the site's own
thumbnail of the photo (300 x 196 pixels) on 20 October 2010, under the photo's earlier name Skies0348, and the same
bytes 11 more times, up to 14 February 2014 under its present name, Aerials0022. Its pixels are this photo, with the
same frame. These are the earliest dated pixels of the photo: 1,234 days before MH370 took off. The item number, 53163,
is the same then and now. Pages of 2010 and 2013, a Flickr image of 2011, a music video of 2011-2012 and an
illustration of 2013 add more dated records. Every record, its strength, its checks and the commands to repeat them: [`PROVENANCE.md`](PROVENANCE.md).

The sources that [`PROVENANCE.md`](PROVENANCE.md) cites (all Wayback addresses in the raw `id_` form, which gives the
bytes as captured):

| ID | Record | Address |
|---|---|---|
| A1 | The site's thumbnail, 20 Oct 2010, 16:08:35 UTC (name Skies0348) | https://web.archive.org/web/20101020160835id_/http://cgtextures.com/thumbnails/textures/skies/Skies0348_thumblarge.jpg |
| A2 | The index of all 11 captures under the name Skies0348 (2010-2012) | https://web.archive.org/cdx/search/cdx?url=cgtextures.com/thumbnails/textures/skies/Skies0348_thumblarge.jpg&output=json |
| A3 | The same thumbnail, 14 Feb 2014, 00:41:35 UTC (name Aerials0022) | https://web.archive.org/web/20140214004135id_/http://cgtextures.com/thumbnails/textures/Landscapes/Aerials/Aerials0022_thumblarge.jpg |
| B1 | The site's start page, 21 Aug 2010 | https://web.archive.org/web/20100821043251/http://www.cgtextures.com:80/textures.php? |
| B2 | A list page of the category Skies Partial, 20 Oct 2010 | https://web.archive.org/web/20101020154603/http://cgtextures.com/textures.php?t=browse&q=1345 |
| B3 | The item page in Common Crawl, 25 May 2013 (one record of a data file, read by byte range: [`PROVENANCE.md`](PROVENANCE.md#repeat-the-checks)) | https://data.commoncrawl.org/crawl-data/CC-MAIN-2013-20/segments/1368705618968/warc/CC-MAIN-20130516120018-00095-ip-10-60-113-184.ec2.internal.warc.gz (bytes 393558828-393561436) |
| B4 | A list page of the category Landscapes \ Aerials, 6 Sep 2013 | https://web.archive.org/web/20130906180343/http://cgtextures.com/textures.php?t=browse&q=78279 |
| C1 | The Flickr image "DAME" by Jack Crossing (account graphics_designed), uploaded 27 Jul 2011 | https://www.flickr.com/photos/graphics_designed/5980635381/ |
| C1 | His Flickr photostream as archived on 1 Sep 2011 | https://web.archive.org/web/20110901162709/http://www.flickr.com:80/photos/graphics_designed/ |
| C1 | Flickr's help page on replaced images, archived 31 Jul 2011 and 5 Oct 2015 | https://web.archive.org/web/20110731011048/http://www.flickr.com/help/photos/ and https://web.archive.org/web/20151005154359/https://www.flickr.com/help/photos/ |
| C2 | TinEye's search, with its first index of the Flickr file (17 Jun 2013) | https://tineye.com/search/e0b0880f7bdc5bd290d6b5ca6c356e9f57861154?sort=score&order=desc&page=1 |
| E1 | The *Newsweek Polska* gallery of the Flaris LAR 1 (the publisher's own date fields on the live page: published 21 Jun 2013, updated 12 Jul 2013) | https://www.newsweek.pl/galerie/flaris-unikalny-odrzutowiec-z-polski-galeria/kbp1lnl |
| E2 | The Flaris brochure (the PDF's own creation date: 25 Jun 2013), pages 10-11 | https://flaris.pl/wp-content/uploads/2019/07/FLARIS-LAR-1_brochure.pdf#page=10 |
| E3 | The crop of the Flaris illustration, 12 Dec 2013, 22:42:15 UTC (SHA-1 in the archive's index: `2NNVPYEC6OKKTEMC5LTYSZUKQN7XJEYB`) | https://web.archive.org/web/20131212224215id_/http://www.flaris.pl/wp-content/uploads/2013/08/IMG_6888__.jpg |
| E4 | A *Newsweek Polska* thumbnail of the Flaris illustration, 300 x 200, 22 Jun 2013, 04:39:21 UTC (SHA-1 in the archive's index: `NZK55Q3VBOWAG6YHWDJNCW2I4RATFG3N`) | https://web.archive.org/web/20130622043921id_/http://www.newsweek.pl/bins/Media/Pictures/b2/b22b/b22b499d488b44f09db0feeb72efd51a_thb11.jpg |
| F | Who found the music video: the X user 1030, in a reply to the author, 3 Dec 2026, 03:08:50 UTC: "The same asset appears to have been used in a 2012 music video (timecode 0:15)" | https://x.com/1030/status/2128325561802203559 |
| F1 | The Vimeo page of the music video "Roll It, Light It", 5 Apr 2012, 07:43:35 UTC ("Uploaded Tue November 15, 2011"; SHA-1 in the archive's index: `NQXKJFJJJD7EEO2WJYDVDAMZFPPI4O4T`) | https://web.archive.org/web/20120405074335id_/http://vimeo.com:80/32132847 |
| F1b | The same Vimeo page, 11 May 2012, 03:23:51 UTC (SHA-1 in the archive's index: `BWER62HSHFKPRF4DXX54XIVCND5WXDLV`) | https://web.archive.org/web/20120511032351id_/http://vimeo.com/32132847 |
| F2 | The YouTube page of the music video, 22 Feb 2012, 17:43:02 UTC ("Uploaded by CypressHillVideo on Feb 21, 2012"; SHA-1 in the archive's index: `W2QM7UP2TJXD3BVC5VPFYBDZBMI4LCXW`) | https://web.archive.org/web/20120222174302id_/http://www.youtube.com/watch?v=iX9MG86lg44&gl=US&hl=en |
| F | The music video today | https://vimeo.com/32132847 and https://youtu.be/iX9MG86lg44 |
| - | The Flaris illustration as it is served today (a 2022 address; it dates nothing) | https://flaris.pl/wp-content/uploads/2022/07/Flaris_LAR-1_1600px-3.jpg |
| - | The photo's page on Textures.com today | https://www.textures.com/download/aerials-0022/53163 |

The Flickr, Flaris, *Newsweek Polska* and TinEye pages, the music video and the post on X show other people's work.
This repository links them and copies none of them, except one screenshot of the music video
(`figures/cypress_hill_vimeo_screenshot.jpg`; `LICENSE`, exception 7). This repository holds no copy of the files of E1 to E4. E1 to E3 were checked again on
2 December 2026, and E4 on 3 December 2026
([`PROVENANCE.md`](PROVENANCE.md#a-second-use-outside-the-site-flaris-and-newsweek-polska-2013)).

## Rights: the photo's license and the permission

**In short.** The license of Textures.com does not allow anyone to share its photos, and we found no clause about
thumbnails, crops or quotation in a report. Textures.com gave this repository permission to include the XL files of
Aerials0022 and Aerials0005_5 ([`photo/README.md`](../photo/README.md)). The photos, the crop and the figures that show
pixels of them are not under the MIT License: the Textures.com Terms of Use cover them ([`LICENSE`](../LICENSE),
exception 3). The permission covers these two photos only, not the other photos of the site (not the panorama
Aerials0018_6, nor the control photos). This is not legal advice.

We read these on 2 December 2026: the Terms of Service "Rev3-22", a PDF made on 22 October 2026
(https://www.textures.com/static/terms/TexturesCom%20-%20Terms%20of%20Service%20Rev3-22.pdf); the terms-of-use page
(https://www.textures.com/about/terms-of-use); the license FAQ (https://www.textures.com/support/faq-license); and the
page "How it works" (https://www.textures.com/about/how-it-works). These are today's terms, not those of 2010 to 2014.

From the license FAQ:

> Can I put some of your materials on my own website? No, redistribution of the materials is not allowed. We want to
> keep the materials in one place (this website). That way everybody knows where they came from and what the license
> terms are.

> Can I release the materials under an Open Source (Creative Commons, GPL, etc) license? No. These materials may not be
> released under Open Source licenses. Almost all Open-Source licenses allow unlimited redistribution of the materials,
> and redistribution is not allowed for these textures.

From the Terms of Service, section 6.2 (what is permitted):

> (a) use Content in 2D or 3D computer graphics, website design, advertising banners, movies, television shows and
> printed media;

> (e) have any of the uses described in 6.2(a) to 6.2(d) carried out by an AI-agent or other automated tool acting on
> your behalf. All actions of such an agent are deemed to be your actions, and you are responsible for them. You may
> only provide Content to AI-services that do not use it to train or improve their models.

Section 6.3 (what is not permitted):

> (a) sell or distribute any Content (modified or not) by themselves or in a texture pack, material, shader, scale
> modelling papers (pre-printed or digital), scrapbooking pack;

> (i) use the Content to train, fine-tune, or otherwise develop or improve any artificial intelligence system, machine
> learning model, neural network or image recognition system, or allow any third party to do so

> (k) release the Content or derivative products with Content under Open Source Licences;

> (n) Bulk downloading or scraping; use a program, script or AI-agent to systematically or bulk download or scrape
> Content, previews or other material from the website, or to download more Content than you need for your own
> projects;

Section 7.1:

> All intellectual property rights to all Content belong solely to Textures.com or its licensors.

The terms-of-use page has a summary, which the page says is not part of the legal terms:

> You are not allowed to share or license downloaded Content to other people or companies, unless it is required for
> the production of your project.

From "How it works":

> To download free samples you need a free account. With your free account, you can download content from our free
> sample selection. ... If you need to download other content, then you must purchase Premium Credits. Premium Credits
> can be purchased in the form of a subscription (where the number of credits is reset every month).

**What this repository does because of them:**

- It holds one file of the site: the XL file of Aerials0022, with permission from Textures.com. It holds no preview from
  the site. [`PROVENANCE.md`](PROVENANCE.md) links the site's archived thumbnail in the Wayback Machine, and does not
  copy it.
- No tool downloads anything from Textures.com, and no tool collects previews or other files from the site. A reader
  who wants another size of the photo, or wants the photo for another use, gets it and its license from Textures.com.
- No tool trains or fine-tunes a network. The weights of SuperPoint + LightGlue are fixed.
- The LICENSE excludes the photo, the crop and the figures that show pixels of the photo from the MIT License by name
  (exception 3).

## Software

- **The full path, 2 December 2026:** Python 3.11.13; NumPy 2.4.6; opencv-python-headless 5.1.0.95; matplotlib 3.10.7;
  FFmpeg 7.1.1 with libx264 core 164 r3108; macOS on arm64, 14 logical processors. One Python environment served both
  repositories.
- **The first search, 2 December 2026:** Python 3.11, transformers 4.53.2 and PyTorch 2.7, on the CPU.
- **The tools of this repository:** [`requirements.txt`](../requirements.txt) gives the packages and the tested
  versions.
- **The two other repositories' own `requirements.txt`:** `numpy>=1.24` and `opencv-python-headless>=4.8` (grain);
  `numpy>=1.24`, `matplotlib>=3.7` and `opencv-python-headless>=4.8` (shake). They are not pinned, so your versions
  can differ from ours.
