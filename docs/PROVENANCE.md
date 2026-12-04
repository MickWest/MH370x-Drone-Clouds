# Provenance of the photo before MH370

**The question.** Did the stock photo Aerials0022 exist before MH370 took off (7 March 2014, 16:42 UTC, which was
00:42 on 8 March in Kuala Lumpur), and before the drone video was posted on YouTube (12 June 2014)? A match between a
photo and a video does not say which of the two came first. If the photo came first, the video's maker could have
taken it from a stock site, and that part of the video's sky is not a recording of the sky on the day of the flight.

**The answer.** Yes, by 20 October 2010 at the latest. The earliest dated copy is the stock site's own small preview of
the photo, a thumbnail. The Internet Archive's Wayback Machine captured it on 20 October 2010, and its pixels are this
photo, with the same frame. That is 1,234 days (about 3 years and 4 months) before MH370 took off, and 1,331 days before
the drone video was posted. The archive holds the same file, byte for byte, 11 more times, up to 14 February 2014.
Outside the stock site, other people's work used the photo too: an image on Flickr in 2011, a music video that Vimeo
dates to 15 November 2011 and YouTube to 21 February 2012, and an illustration of June 2013. The music video shows
almost the whole photo, not mirrored, with the cloud group that the drone video shows; its dates are the platforms'
records, kept on archived pages. The Wayback Machine captured a small copy of the illustration on 22 June 2013. It
shows the whole photo, mirrored, with the same cloud group, 258 days before MH370 took off: the first archived pixels
of those clouds from outside the stock site ([C1, C2](#a-use-of-the-photo-outside-the-site-flickr),
[F1-F3](#a-third-use-outside-the-site-a-music-video-2011-2012),
[E1-E4](#a-second-use-outside-the-site-flaris-and-newsweek-polska-2013)).

Anyone can repeat the checks by hand: [Repeat the checks](#repeat-the-checks) gives the plain addresses and commands.
This first release has no tool for them. Other words are explained in [`GLOSSARY.md`](GLOSSARY.md).

## In short

Click a record to see it. Click the kind to read how it was checked.

| Date (UTC) | Record | Kind |
|---|---|---|
| 16 Apr 2010 | The photo's metadata: the camera clock ([the photo](../photo/TCom_Aerials0022_XL.jpg)) | self-reported ([details](#the-photos-own-metadata-support-only)) |
| 13 and 19 Aug 2010 | The photo's metadata: two saves in Photoshop ([the photo](../photo/TCom_Aerials0022_XL.jpg)) | self-reported ([details](#the-photos-own-metadata-support-only)) |
| 19 Aug 2010 | The site's server: the file date of the photo's thumbnail, in the [header of the 2010 capture](https://web.archive.org/web/20101020160835id_/http://cgtextures.com/thumbnails/textures/skies/Skies0348_thumblarge.jpg) | a claim of the server ([details](#the-websites-own-file-date)) |
| **20 Oct 2010, 16:08:35** | **Wayback Machine: [the site's thumbnail, then named Skies0348](https://web.archive.org/web/20101020160835id_/http://cgtextures.com/thumbnails/textures/skies/Skies0348_thumblarge.jpg)** | **the first dated pixels ([A1](#the-thumbnail-archived-image-bytes))** |
| 27 Oct 2010 to 7 May 2012 | Wayback Machine: the same 4,256 bytes, 10 more times ([index of all captures](https://web.archive.org/cdx/search/cdx?url=cgtextures.com/thumbnails/textures/skies/Skies0348_thumblarge.jpg&output=json)) | dated pixels ([A2](#the-thumbnail-archived-image-bytes)) |
| 27 Jul 2011 | Flickr: Jack Crossing posts ["DAME"](https://www.flickr.com/photos/graphics_designed/5980635381/), an image made with the photo | Flickr's date, which the owner can edit; the photo's number, which the owner cannot change, gives the same day ([how the date is supported](#how-its-date-is-supported)) |
| 1 Sep 2011, 16:27:09 | Wayback Machine: [his Flickr page](https://web.archive.org/web/20110901162709/http://www.flickr.com:80/photos/graphics_designed/). Its [source](https://web.archive.org/web/20110901162709id_/http://www.flickr.com:80/photos/graphics_designed/) names that image file, `http://farm7.static.flickr.com/6149/5980635381_35a1e54d34_s.jpg`, as an album cover; the file itself was not archived, so the page shows no picture | an archived page ([C1](#a-use-of-the-photo-outside-the-site-flickr)) |
| 15 Nov 2011 | Vimeo: the music video ["Roll It, Light It"](https://vimeo.com/32132847) by Cypress Hill and Rusko, with the photo behind a skydiver; the Wayback Machine [keeps the page on 5 April 2012](https://web.archive.org/web/20120405074335/http://vimeo.com:80/32132847) with the same upload date | Vimeo's date (an owner can replace the file); an archived page ([F1](#a-third-use-outside-the-site-a-music-video-2011-2012)) |
| 21 Feb 2012 | YouTube: [the same music video](https://youtu.be/iX9MG86lg44?t=14); the Wayback Machine [keeps the page on 22 February 2012](https://web.archive.org/web/20120222174302/http://www.youtube.com/watch?v=iX9MG86lg44&gl=US&hl=en) | YouTube's date; an archived page ([F2](#a-third-use-outside-the-site-a-music-video-2011-2012)) |
| 25 May 2013, 07:21:31 | Common Crawl: the item page, now named Aerials0022 ([how to fetch it](#repeat-the-checks)) | an archived page ([B3](#archived-pages-they-name-the-item-and-hold-no-image-of-it)) |
| 17 Jun 2013 | TinEye: [its first index of the Flickr file of "DAME"](https://tineye.com/search/e0b0880f7bdc5bd290d6b5ca6c356e9f57861154?sort=score&order=desc&page=1) | TinEye's record ([C2](#a-use-of-the-photo-outside-the-site-flickr)) |
| 21 Jun 2013 | Newsweek Polska: [a gallery](https://www.newsweek.pl/galerie/flaris-unikalny-odrzutowiec-z-polski-galeria/kbp1lnl) shows an illustration of the jet Flaris LAR 1, made with the photo, mirrored | the publisher's own date field, live page ([E1](#a-second-use-outside-the-site-flaris-and-newsweek-polska-2013)) |
| **22 Jun 2013, 04:39:21** | **Wayback Machine: [a Newsweek Polska thumbnail of that illustration](https://web.archive.org/web/20130622043921id_/http://www.newsweek.pl/bins/Media/Pictures/b2/b22b/b22b499d488b44f09db0feeb72efd51a_thb11.jpg), 300 x 200 pixels** | **dated pixels of the matched cloud group, mirrored: the first from outside the stock site ([E4](#a-second-use-outside-the-site-flaris-and-newsweek-polska-2013))** |
| 25 Jun 2013 | Flaris: [a brochure (PDF)](https://flaris.pl/wp-content/uploads/2019/07/FLARIS-LAR-1_brochure.pdf#page=10) with the same illustration | the PDF's own date: self-reported ([E2](#a-second-use-outside-the-site-flaris-and-newsweek-polska-2013)) |
| 6 Sep 2013, 18:03:43 | Wayback Machine: [a list page of the site](https://web.archive.org/web/20130906180343/http://cgtextures.com/textures.php?t=browse&q=78279) shows the item | an archived page ([B4](#archived-pages-they-name-the-item-and-hold-no-image-of-it)) |
| 12 Dec 2013, 22:42:15 | Wayback Machine: [a crop of the Flaris illustration](https://web.archive.org/web/20131212224215id_/http://www.flaris.pl/wp-content/uploads/2013/08/IMG_6888__.jpg) | dated pixels of the photo's sea, mirrored; not its clouds ([E3](#a-second-use-outside-the-site-flaris-and-newsweek-polska-2013)) |
| 14 Feb 2014, 00:41:35 | Wayback Machine: [the thumbnail under its new name, same bytes](https://web.archive.org/web/20140214004135id_/http://cgtextures.com/thumbnails/textures/Landscapes/Aerials/Aerials0022_thumblarge.jpg) | dated pixels ([A3](#the-thumbnail-archived-image-bytes)) |
| **7 Mar 2014, 16:42** | **MH370 takes off from Kuala Lumpur (00:42 on 8 March, local time) and is lost** | |
| 12 Jun 2014 | The drone video is posted on YouTube ([the copy used](SOURCES.md)) | |

The stock site was then called CGTextures (cgtextures.com). It is now Textures.com. In all these records the photo has
one item number, 53163. Its name was Skies0348 in 2010, and Aerials0022 by May 2013
([The two names of the photo](#the-two-names-of-the-photo)).

**See the archived thumbnail:**
[the stock site's own thumbnail of the photo, 300 x 196 pixels, as the Wayback Machine captured it on 20 October 2010 at 16:08:35 UTC](https://web.archive.org/web/20101020160835id_/http://cgtextures.com/thumbnails/textures/skies/Skies0348_thumblarge.jpg)
(row A1). This page links the archived thumbnail. It does not show it, and this repository keeps no copy of it. The
photo itself is in this repository, [`photo/TCom_Aerials0022_XL.jpg`](../photo/TCom_Aerials0022_XL.jpg), included with
permission from Textures.com and not under the MIT License
([`SOURCES.md`](SOURCES.md#rights-the-photos-license-and-the-permission)). The cloud group of the match is the group of
small cumulus clouds at the right of the cloud band, above the horizon. A small copy of the photo that this repository
made, with the cloud group boxed: [figure 2](../figures/fig2_where_in_photo.png).

## Two questions, tested apart

1. **Is the archived image this photo?** This is a test of the pixels. It needs the image bytes and the photo (this
   repository includes it, in `photo/`).
2. **When did the archive receive those bytes?** This is a test of the date. It needs the archive's record of the
   capture, and a check that the bytes that we have are the bytes that the archive received.

An archived page can pass the second test and fail the first: it has a date, but it holds no image.

## How a web archive dates a file

- **A capture.** A web archive's crawler asks a website for a page or a file, and stores the answer as it came, with
  the time in UTC. The Internet Archive's Wayback Machine (https://web.archive.org) and Common Crawl
  (https://commoncrawl.org) are public web archives of this kind.
- **A page and its images are separate captures.** A captured page holds its own text: names, numbers and the addresses
  of its images. It does not hold the images. When you view an archived page, the Wayback Machine fills in each image
  from the capture of that image that is nearest in time. That capture can be weeks or years away from the page, and it
  can be a later file at the same address. For example, the list page of 6 September 2013 (B4) shows the thumbnail
  that the archive captured on 14 February 2014, five months later. So a page dates a name and an image address, not
  pixels. To date pixels, we date the capture of the image file itself.
- **The index.** The Wayback Machine's index (the CDX index) lists each capture of an address. This is its row for the
  first capture of the thumbnail (A1):

  ```text
  ["com,cgtextures)/thumbnails/textures/skies/skies0348_thumblarge.jpg","20101020160835",
   "http://cgtextures.com/thumbnails/textures/skies/Skies0348_thumblarge.jpg","image/jpeg","200",
   "OBWQUKYOM4LN2QJERBPHNJ3ZPTO7BQRK","4512"]
  ```

  The fields are: the address in the archive's sort order; the capture time, `20101020160835`, which is 20 October 2010,
  16:08:35 UTC; the address as captured; the type of the answer (`image/jpeg`: an image); the status (`200`: the
  website served the file); the digest; and a length. The length is the size of the archive's own compressed record,
  headers included. The image itself is 4,256 bytes.
- **The digest.** The digest is a fingerprint of the bytes that the archive received: their SHA-1, written in base 32.
  The archive computed it when it stored the bytes. If you download the capture today and compute the same fingerprint,
  an equal value shows that you have the bytes that the archive received at that time. For each file we also give its
  SHA-256, a second fingerprint.
- **The raw form.** Add `id_` after the time in a Wayback address
  (`https://web.archive.org/web/20101020160835id_/http://...`) to get the bytes as captured, with no change by the
  archive.
- **Check what you got.** When it is busy, the Wayback Machine can answer "Temporarily Offline" with the status 200.
  That answer is a page, not the file, and its fingerprint is not the digest. A later capture that found the same bytes
  again is stored as a "revisit": a row with the type `warc/revisit` and the same digest, which points to the earlier
  copy.
- **The website's own clock.** Each stored answer also keeps the headers that the website sent: its `Date` (the
  website's clock at that moment) and, for a file, its `Last-Modified` time and its `ETag` (a tag that the server
  program makes for each file). The Wayback Machine shows them as `x-archive-orig-date`, `x-archive-orig-last-modified`
  and `x-archive-orig-etag`. The website's clock checks the capture times, and it does not depend on the archive
  ([The capture times are right](#the-capture-times-are-right)).

## The evidence

**Strength.** *Strong*: image bytes that an archive dated, and that are this photo. *Supporting*: a dated record that
ties the name, the item number or a file name to the photo, but holds no image of it from that date. *Weak*: a dated
record that does not show the item itself.

Agents whose task was to refute these records fetched each record again with their own code, and checked its date, its
digest and, for an image, its pixels. Every row of the tables A, B and C1 survived. On 3 December 2026 (UTC) we fetched
A1, B3 and C1 once more, and the index rows of A1 to A3, B2 and B4: all were as below. The row C2 rests on TinEye's
record. The rows E1 to E3 were added from the notes of the work, and a later check on 2 December 2026 fetched E3 again
and read the date fields of E1 and E2; the refuting agents did not test them
([Flaris and Newsweek Polska](#a-second-use-outside-the-site-flaris-and-newsweek-polska-2013)).

### The thumbnail: archived image bytes

| ID | Captured (UTC) | What the archive holds | Digest check | Pixel check | Strength |
|---|---|---|---|---|---|
| A1 | 20 Oct 2010, 16:08:35 | The site's thumbnail of item 53163 under its 2010 name, `http://cgtextures.com/thumbnails/textures/skies/Skies0348_thumblarge.jpg`: a JPEG of 300 x 196 pixels, 4,256 bytes. It is the archive's first capture of this address. [Raw capture](https://web.archive.org/web/20101020160835id_/http://cgtextures.com/thumbnails/textures/skies/Skies0348_thumblarge.jpg) | Equal: `OBWQUKYOM4LN2QJERBPHNJ3ZPTO7BQRK`. SHA-256 `cd117186690e5b9c0ad36b0b45e6527ca78fb0b50974e08c88c85d274a56cafb` | This photo, with the same frame: 0.87 for the whole picture, 0.92 for the cloud group ([The pixel check](#the-pixel-check)) | Strong |
| A2 | 27 Oct 2010, 06:34:15; 20 Nov 2010, 20:31:48; 13 Dec 2010, 09:16:03; 16 Oct 2011, 07:05:16; 3 May 2012, 06:32:58; 4 May 2012, 01:54:04, 12:03:26 and 18:47:23; 6 May 2012, 06:29:06; 7 May 2012, 01:42:51 | The same address, 10 more times. [Index of all 11 captures](https://web.archive.org/cdx/search/cdx?url=cgtextures.com/thumbnails/textures/skies/Skies0348_thumblarge.jpg&output=json) | Equal, all 10. Each is the same 4,256 bytes as A1 | The same bytes as A1 | Strong |
| A3 | 14 Feb 2014, 00:41:35 | The thumbnail under its present name, `http://cgtextures.com/thumbnails/textures/Landscapes/Aerials/Aerials0022_thumblarge.jpg`. [Raw capture](https://web.archive.org/web/20140214004135id_/http://cgtextures.com/thumbnails/textures/Landscapes/Aerials/Aerials0022_thumblarge.jpg); [index](https://web.archive.org/cdx/search/cdx?url=cgtextures.com/thumbnails/textures/Landscapes/Aerials/Aerials0022_thumblarge.jpg&output=json) | Equal. The same 4,256 bytes as A1 | The same bytes as A1 | Strong |

- **No earlier copy.** A search of the archive's index for these exact bytes, under any name in the site's thumbnail
  folder and at any time, finds the 12 captures above and one revisit of the address of A3 (22 October 2015). None is
  earlier than A1. A scan of every archived address of the site for the names Skies0348 and Aerials0022 and for the
  number 53163 finds no other capture of the image.
- **Later rows.** In 2023 the address of A3 gave a web page (type `text/html`), not an image. Rows after June 2014 do
  not date the photo.
- **How A3 was captured.** The archive fetched A3 live from the website ("liveweb" in its record), with 17 other
  thumbnails of the category Aerials, all within 13 seconds. The archive does this when a person views an archived page
  whose images it does not hold yet (an inference). The time of A3 is checked in the same way as the others.

### Archived pages: they name the item, and hold no image of it

| ID | Captured (UTC) | What the page shows | Digest check | Pixel check | Strength |
|---|---|---|---|---|---|
| B1 | 21 Aug 2010, 04:32:51 | The site's start page, `http://www.cgtextures.com:80/textures.php?`. A news item, "Cloud photos by Jonas, 19th of August", announces new cloud photos, with two photos of the same set (then Skies0344 and Skies0345, now Aerials0018 and Aerials0019). It does not show item 53163. [Page](https://web.archive.org/web/20100821043251/http://www.cgtextures.com:80/textures.php?) | Equal: `K37SFDY4JFYIM4QSPQSFVOVZ7NBVLBRE` | None: a page | Weak |
| B2 | 20 Oct 2010, 15:46:03 | A list page of the category Skies Partial (164 items), `http://cgtextures.com/textures.php?t=browse&q=1345`. Item 53163 is at position 16, with the thumbnail address of A1. The archive took this page 22 minutes before A1. [Page](https://web.archive.org/web/20101020154603/http://cgtextures.com/textures.php?t=browse&q=1345) | Equal: `KMDXZLCR5MWYL3RN4IOWYNJT2NRLS24S` | None: a page | Supporting |
| B3 | 25 May 2013, 07:21:31 | Common Crawl: the item page `http://www.cgtextures.com/texview.php?id=53163`. It reads "Name: Aerials0022 (Texture: #53163)", gives the category Landscapes \ Aerials, the credit "Author: Jonas De Ro" and the sizes 1024x670, 1600x1046, 3000x1962 and 4500x2943, and shows the thumbnail address of A3. [How to fetch it](#repeat-the-checks) | Equal: the page's digest is `Q4EKUDS6CQ4OC52VH3PNNZAT7GNRLPUQ`, as in the crawl's own record | None: a page | Supporting |
| B4 | 6 Sep 2013, 18:03:43 | A list page of the category Landscapes \ Aerials (92 items), `http://cgtextures.com/textures.php?t=browse&q=78279`. Item 53163 is at position 12, with the thumbnail address of A3. [Page](https://web.archive.org/web/20130906180343/http://cgtextures.com/textures.php?t=browse&q=78279) | Equal: `DHMZNIS34XMC5JGWG6TEDFJGXXFATH3R` | None: a page | Supporting |

The Wayback Machine also holds the item page itself, `texview.php?id=53163`, from 2010 to 2012. Each of those captures
is a page of 232 bytes with the title "Banned!": the site refused the archive's crawler. They hold nothing about the
photo.

**The credit.** The item page of 2013 (B3) credits the photo to Jonas De Ro: "Author: Jonas De Ro". The start page of
August 2010 (B1) announces "Cloud photos by Jonas". These are the site's credits. This page does not test who took the
photo.

### A use of the photo outside the site: Flickr

| ID | Captured (UTC) | What it shows | Digest check | Pixel check | Strength |
|---|---|---|---|---|---|
| C1 | 1 Sep 2011, 16:27:09 | The Flickr photostream of the account graphics_designed (Jack Crossing), `http://www.flickr.com:80/photos/graphics_designed/`. The cover of its album "Typography" is the file `5980635381_35a1e54d34`: the image "DAME", https://www.flickr.com/photos/graphics_designed/5980635381/, which Flickr says was uploaded on 27 July 2011. [Page](https://web.archive.org/web/20110901162709/http://www.flickr.com:80/photos/graphics_designed/) | Equal: `P4HKKO27RXLNE43XT6BLNQCJMPZUNJMO` | Flickr's copy of that file today is this photo, the same exposure; no copy from before 2014 is archived ([The copy on Flickr](#the-copy-on-flickr)) | Supporting |
| C2 | 17 Jun 2013 (TinEye's date) | TinEye, a reverse image search service, says that it first indexed the Flickr file of "DAME" (`5980635381_35a1e54d34.jpg`, 500 x 312 pixels) on 17 June 2013: "First indexed by TinEye on June 17, 2013". [TinEye search](https://tineye.com/search/e0b0880f7bdc5bd290d6b5ca6c356e9f57861154?sort=score&order=desc&page=1) | None: a record of TinEye, not of an archive. We have it as the author's screenshot of 2 December 2026; a TinEye result page may not stay online | Not tested for this page | Supporting |

### A second use outside the site: Flaris and Newsweek Polska (2013)

The Polish company Flaris used the photo, mirrored left to right, as the sky of an illustration of two of its LAR 1
jets.

| ID | Date | What it shows | Digest check | Pixel check | Strength |
|---|---|---|---|---|---|
| E1 | 21 Jun 2013 (the publisher's own date fields on today's live page: published 21 Jun 2013, 18:00 +02:00; updated 12 Jul 2013, 11:07 +02:00) | A gallery of the magazine *Newsweek Polska* about the Flaris LAR 1 shows the illustration. [Gallery](https://www.newsweek.pl/galerie/flaris-unikalny-odrzutowiec-z-polski-galeria/kbp1lnl) | None: a live page. The same page also holds a third date field, published 25 Feb 2018. No archived copy from 2013 was checked, and a live page can show a picture that was replaced later | Not checked for this page | Supporting |
| E2 | 25 Jun 2013 (the PDF's own creation date) | The manufacturer's brochure shows the same illustration across pages 10 and 11. [Brochure, page 10](https://flaris.pl/wp-content/uploads/2019/07/FLARIS-LAR-1_brochure.pdf#page=10) | None: the creation and change dates (25 Jun 2013, 14:58:05 +02:00) are the PDF file's own metadata, which anyone can edit. The file is now at an address of July 2019 | Pages 10 and 11 hold the photo, mirrored: its horizon and sea | Weak |
| E3 | 12 Dec 2013, 22:42:15 | A crop of the illustration, 1134 x 304 pixels, 108,199 bytes, from the manufacturer's website: `http://www.flaris.pl/wp-content/uploads/2013/08/IMG_6888__.jpg`. [Raw capture](https://web.archive.org/web/20131212224215id_/http://www.flaris.pl/wp-content/uploads/2013/08/IMG_6888__.jpg) | Equal: `2NNVPYEC6OKKTEMC5LTYSZUKQN7XJEYB`. SHA-256 `a2cf68740de5a91661f8ada86c1e3c32d55f624a514dbef01d98821d5ddb8d50` | This photo, mirrored, but only its sea: 43 matched points (RootSIFT) agree with one placement of the mirrored photo, against 3 for the photo not mirrored. The matched cloud group is not in the picture | Strong for the photo's sea; it does not show the cloud group |
| E4 | 22 Jun 2013, 04:39:21 | A thumbnail of the illustration, 300 x 200 pixels, 8,195 bytes, from the magazine's website: `http://www.newsweek.pl/bins/Media/Pictures/b2/b22b/b22b499d488b44f09db0feeb72efd51a_thb11.jpg`. The stored server headers give the file date Fri, 21 Jun 2013 15:09:48 GMT. The archived home page of *Newsweek Polska* of 22 June 2013, 01:21:24 UTC, shows it with the caption "Flaris świetnie poradzi sobie z każdą podróżą (Źródło: Materiały prasowe)" ("Flaris will do well on every journey (source: press material)"). [Raw capture](https://web.archive.org/web/20130622043921id_/http://www.newsweek.pl/bins/Media/Pictures/b2/b22b/b22b499d488b44f09db0feeb72efd51a_thb11.jpg) | Equal: `NZK55Q3VBOWAG6YHWDJNCW2I4RATFG3N`. SHA-256 `2d3ade6e5f54547adfc6a33f64ba6e61fdb6a872654dc4bcec00d041416b38c5` | The whole photo, mirrored, with the sky: 180 matched points (RootSIFT) agree with one placement of the mirrored photo, against 4 for the photo not mirrored. The matched cloud group lies inside the thumbnail (below) | Strong: dated pixels of the matched cloud group, at the detail of a 300-pixel thumbnail |

- **What E4 adds.** It is the first copy in archived pixels from outside the stock site that shows the part of the
  photo that the video uses. The site's own thumbnail (A1) already shows the whole photo in 2010; E4 shows that another party used the
  photo, with the same clouds, by June 2013. The thumbnail is the whole photo, mirrored, at about 0.068 of the XL size: one pixel of the
  thumbnail covers about 10 pixels of the L size, about as much detail as the stock site's own 300-pixel thumbnail
  (A1). The cloud group lies at thumbnail x 33-123, y 25-47 (a box of about 90 x 22 pixels). Two checks of that box:
  - The box of the thumbnail compared with the same box of the mirrored photo, by the correlation of fine detail:
    0.948. The same comparison with the box moved by its own width or height to other parts of the sky: -0.19 to 0.12.
  - A search without matched points: the box of the thumbnail was searched at every place of the mirrored photo, at
    the thumbnail's scale (39,820 places). Its best place is its own place in the photo (correlation 0.85 to 0.90,
    after two blurs of the fine detail); the best other place reaches 0.22 to 0.29.
  - Three smaller thumbnails of the same image, captured on 22 June 2013 (138 x 97), 24 June 2013 (144 x 100) and
    1 August 2013 (229 x 159), give the same result: 0.928 to 0.950 for the box, at most 0.22 elsewhere.
  - What it does not show: detail finer than about 10 pixels of the L size, when Textures.com put the photo online, or
    who made the illustration. The full-size files of the gallery were not captured; only the thumbnails were.
- **What E3 adds.** Dated pixels of the photo from outside the stock site: 12 December 2013, 85 days before MH370 took
  off (84.75 days, calculated). The crop shows a mirrored part of the photo inside another picture, behind two
  aircraft: the photo's horizon and sea (photo y about 766 to 1744 of 1962), at about 3.2 photo pixels for each pixel
  of the crop. That is about 3 times the detail of the 300-pixel thumbnail. The cloud group that the video uses (photo
  y 286-451) lies above the crop, so E3 dates the photo but not the part of it that the video shows (E4 does). It is
  not a copy of the photo itself.
- **The records of E1 to E3.** These three items were first recorded in the notes of the work on 2 December 2026.
  Later that day a separate check fetched E3 again, compared its SHA-1 with the archive's index and its pixels with the
  photo (RootSIFT points with a fitted placement of turn, scale and shift), and read the date fields of E1 and E2. The
  agents that tried to refute the other rows did not test them. E4 was found on 3 December 2026 by a Claude agent that
  searched the archive for copies of the illustration. A second Claude agent downloaded it again, compared its SHA-1
  with the archive's index, and searched for its box without matched points, with its own code (the second check
  above). This repository holds no copy of their files and no code for these tests. You can check the captures and
  their digests by hand ([Repeat the checks](#repeat-the-checks)).
- **Today's file of the illustration**, for comparison:
  https://flaris.pl/wp-content/uploads/2022/07/Flaris_LAR-1_1600px-3.jpg. Its address is of 2022, so it dates nothing.
- **Links only.** These pictures belong to their owners. This page links them, and this repository copies none of
  them.

### A third use outside the site: a music video (2011-2012)

The music video "Roll It, Light It" by Cypress Hill and Rusko, directed by Jodeb, uses the photo as the background of
a skydiving shot at 0:14 to 0:16. The X user 1030 found it and posted it in a reply to the author on 3 December 2026,
03:08:50 UTC: "The same asset appears to have been used in a 2012 music video (timecode 0:15)", with the YouTube link
(https://x.com/1030/status/2128325561802203559). The author passed it on to this work the same day.

| ID | Date | What it shows | Digest check | Pixel check | Strength |
|---|---|---|---|---|---|
| F1 | 15 Nov 2011 (Vimeo's upload date); page captured 5 Apr 2012, 07:43:35 | The director's copy on Vimeo, https://vimeo.com/32132847. The archived page reads "Uploaded Tue November 15, 2011" and gives the file as "1920x1080, 1562.75MB". [Page](https://web.archive.org/web/20120405074335/http://vimeo.com:80/32132847) | Equal: `NQXKJFJJJD7EEO2WJYDVDAMZFPPI4O4T`. SHA-256 `82c6439e57ce6500ee027be0dbed4888b662ddce28b1a75c4c6ef7a0a1a2f6ce` | None on the archived page. Today's Vimeo player: a screenshot of the shot ([figure](../figures/cypress_hill_vimeo_screenshot.jpg)) matches the photo, not mirrored, with 129 point pairs (5 mirrored); band-passed correlation 0.87 in the box of the cloud group (at most 0.11 with the placement moved by 60 pixels). Today's Vimeo file (H.264, 1920 x 1080, 23.976 frames a second, 4,465 frames, 111,362,923 bytes, SHA-256 `c0c9e2753c41529d6ad1b35ddab9a0654c1e77b03009ce32a852cf282b120cda`; not included): the shot is frames 344-390, every second frame matches with 106-222 point pairs (4-6 mirrored), 32-62 of them in the cloud group, and the correlation in the box is 0.84-0.90 (at most 0.13 moved). The file's own creation time is 14 Nov 2011, 11:03:15 UTC, a day before the upload date; a file states that about itself. It is not the uploaded file of 1,562.75 MB | Supporting |
| F2 | 21 Feb 2012 (YouTube's upload date); page captured 22 Feb 2012, 17:43:02 | The official video on YouTube, https://www.youtube.com/watch?v=iX9MG86lg44. The archived page reads "Uploaded by CypressHillVideo on Feb 21, 2012", with the title "Cypress x Rusko - "Roll It, Light It"" and "Directed by: Jodeb". Today's YouTube record gives the upload time as 22 Feb 2012, 02:04:27 UTC. [Page](https://web.archive.org/web/20120222174302/http://www.youtube.com/watch?v=iX9MG86lg44&gl=US&hl=en) | Equal: `W2QM7UP2TJXD3BVC5VPFYBDZBMI4LCXW`. SHA-256 `684cc8fb9ccbf8f82da3bc1fb6fca9e34e9649cf03db4c7d70b4248223281d76` | None on the archived page; see F3 | Supporting |
| F3 | Downloaded 3 Dec 2026 | Today's YouTube file of F2 (AV1, 1920 x 1080, 23 frames a second, 4,283 frames; SHA-256 `1e4f4fdd50627f4a1e6685b8fa338dfda7eecbf86f7fd9b4736a9f2297523b7a`). The shot is frames 330-374 | None: a download of today | Eleven frames (332-372, every 4th) each match the photo with 88-96 point pairs, against 4-5 for the photo mirrored; 24-30 of the pairs lie in the cloud group. Band-passed correlation in the box of the cloud group: 0.84-0.85, against at most 0.13 with the placement moved | Supporting (its date is F2's) |

- **What F1-F3 add.** The earliest dated use of the cloud group outside the stock site, at full HD: the frame shows
  almost the whole photo, at about 2.3 pixels of the XL photo for each pixel of the video. It is not mirrored, as in
  the drone video.
- **What the dates rest on.** F1 and F2 are the platforms' own dates, kept on archived pages. They are not archived
  pixels of the shot. The Wayback Machine kept the 2012 thumbnail of the Vimeo page
  (`http://b.vimeocdn.com/ts/252/262/252262599_1280.jpg`, captured 11 Aug 2012), but it shows a different shot. YouTube
  gives an uploader no way to replace the video file of an upload, so today's YouTube file (F3) shows the pixels of
  February 2012 (our understanding of YouTube's service; not tested here). On Vimeo an owner can replace the file, so
  F1 dates the page and the upload, not today's pixels.
- **The method of F3** is the method of the near-cloud search: CLAHE, RootSIFT points, a ratio test, then a
  homography by USAC MAGSAC (4 px), with the frame as it is and mirrored. The box of the cloud group is x 2663-3975,
  y 375-705 of the XL photo. These rows were added on 3 December 2026 from the notes of the work; no refuting agent has
  tested them, and this repository has no tool for them.

## The pixel check

**What it shows.** The archived thumbnail (A1, and so A2 and A3, which are the same bytes) is this photo, with the same
frame.

**How.** The photo is reduced to the size of the thumbnail, 300 x 196, by averaging. Both images are turned to gray.
The smooth changes of brightness are taken out (each image minus a blur of itself, a Gaussian of 3 pixels), so that
only the fine detail is left. Then the fine detail of the two is compared by a correlation (NCC: 1 = the same pattern,
0 = unrelated).

| Comparison | Correlation |
|---|---|
| The whole thumbnail and the photo, at the same frame | 0.87 |
| The same, with the photo moved by 1, 3 or 5 pixels of the thumbnail | at most 0.84, 0.74 and 0.64. Of the 121 placements from -5 to +5 pixels across and down, none scores higher than no move |
| The photo mirrored left to right; mirrored top to bottom | 0.08; -0.01 |
| 10 other thumbnails of the site (Aerials0012 to Aerials0029, captured on 14 February 2014) | -0.002 to 0.039 |
| The cloud group alone, at its own place (thumbnail x 200-265, y 28-45, which is photo x 2000-2650, y 280-450) | 0.92 |
| The same part of the thumbnail, at the 39,180 other places in the photo | at most 0.42 |

- The L file (3000 x 1962) and the XL file (4500 x 2943) of the photo give the same values.
- Three other checks, with other filters, gave 0.86 to 0.95 for the whole thumbnail and 0.92 to 0.98 for the cloud
  group. Each was highest with no move, to within a fraction of a pixel of the thumbnail.
- **A second test, on the numbers in the JPEG file.** A JPEG file stores a picture as rounded numbers for small blocks
  of pixels. The thumbnail's own comment names the program that made it: the image library GD of PHP, with the IJG
  JPEG library at quality 70. When we make the thumbnail again from the photo in that way, 57.5 % of the nonzero
  numbers are equal to those in the archived file. With two values of that process fitted (the bottom 5 rows of the
  photo left out, and the brightness 2 levels lower), 77.5 % are equal. For the 10 other thumbnails, 2.3 % to 5.1 % are
  equal; for the photo mirrored, 13.6 % to 14.1 %, also with its own fit.

**What it does not show.** The thumbnail is small. One of its pixels covers 10 x 10 pixels of the photo, and the cloud
group is about 65 x 17 of its pixels. At this size, another exposure of the same scene, taken a moment later from the
same aircraft, would look almost the same. The thumbnail alone cannot exclude such a twin. The copy on Flickr (below)
is not a twin, but its pixels from 2011 are not archived.

## The capture times are right

Each capture time comes from the archive's own clock. The website's own clock, in the stored headers, checks it.

- In 2010 the website's clock ran 6.8 to 12.8 minutes slow. The difference grew steadily, by about 3 seconds a day,
  over 7 records from two crawlers (21 August to 13 December 2010). Each record lies within 0.04 minute of the line
  through the others.
- From 2011 to 2014 the website's clock ran 64 to 83 minutes fast, again on a steady line. Each of 10 records lies
  within 1.2 minutes of the line through the others. One of them is the Common Crawl record B3, from a different
  organization with its own crawler: it lies 1.0 minute from the line through the Wayback records alone.
- So each capture time is right to about a minute. A time in local time instead of UTC would be hours off, and a wrong
  day 1,440 minutes off.
- The archive also names the crawl file of each capture, and each file name holds a time shortly before its capture,
  on the same day. For A1 it is 16:00:58 UTC on 20 October 2010, 7.6 minutes before the capture.

## The website's own file date

Each of the captures A1 to A3 holds the header `Last-Modified: Thu, 19 Aug 2010 16:05:56 GMT`: the website's own time
for the thumbnail file. The archive first recorded it on 20 October 2010, not only in 2014. It is a claim of the
server, not a measurement.

- The website's clock ran about 7 minutes slow at that time (the 2010 line above, extended back by 1.5 days). So the
  file time is about 16:12 UTC on 19 August 2010.
- The site's database today gives item 53163 the date 19 August 2010, with a time 6 seconds before the file time. The
  database of today can be changed; the file time was recorded in 2010.
- The `ETag` of the thumbnail changed between December 2010 and October 2011, when the website's clock also jumped by
  more than an hour: probably a new server. The `ETag` of A3 (2014, the new name) is equal to that of the captures of
  2011 and 2012 under the old name. The server program (lighttpd) makes this tag from the size of a file, its time and
  its place on the disk. So the file of 2014 is probably the same file as in 2011 and 2012, with a new name (an
  inference).

## The two names of the photo

- In 2010 the item was Skies0348, in the category Skies Partial (A1, B2). By 25 May 2013 it was Aerials0022, in the
  category Landscapes \ Aerials (B3, B4, A3). Its number, 53163, did not change. Today it is Textures.com Aerials0022:
  https://www.textures.com/download/aerials-0022/53163.
- The whole set was renamed in the same way. The 2010 list page (B2) shows the items Skies0338 to Skies0349, and their
  item numbers are those of Aerials0012 to Aerials0023 today. For 10 of these 12 items the archive holds the thumbnail
  under both names, and in each of the 10 pairs the two files are the same bytes.
- The name changed after 7 May 2012, 01:42:51 (the last capture under the old name) and by 25 May 2013, 07:21:31 (the
  first record of the new name). These are the times when the archives saw each name, not the time of the change.

## The photo's own metadata: support only

The file that the site sells today records:

| Field | Value |
|---|---|
| Camera and lens | Canon EOS 5D Mark II; EF50mm f/1.4 USM |
| Camera clock at the exposure | 16 April 2010, 20:56:06 (no time zone) |
| Saves in Photoshop CS5 | 13 August 2010, 03:50:16 +02:00, and 19 August 2010, 17:35:29 +02:00 (15:35:29 UTC) |
| Raw file | IMG_9978.CR2 |
| Size of the saved image | 4500 x 2943 pixels |

Why this is support, not proof:

- Anyone can edit these values, and a camera clock can be wrong.
- The L file that the site sells today (3000 x 1962) is a copy of a 4500 x 2943 image, reduced to two thirds, and it
  keeps the metadata of that image. The site's database dates today's L file to 23 October 2014, after the video. So
  today's file is probably a later copy of the 2010 picture, made by the site (an inference).
- What agrees: the last save (15:35 UTC on 19 August 2010) comes before the website's file time of the thumbnail (about
  16:12 UTC on the same day), and both come before the first capture (20 October 2010).

## The copy on Flickr

The author found this copy with TinEye, a reverse image search service, on 2 December 2026: a TinEye search with the
stock photo itself gave this Flickr file as its one result.

**What it is.** Flickr photo 5980635381, "DAME", by Jack Crossing (Flickr account graphics_designed):
https://www.flickr.com/photos/graphics_designed/5980635381/. Its description is "Just finished a new typeface.
Available soon". The letters of the typeface are set over the picture of sea and clouds. The page names no source for
the picture.

### How its date is supported

Flickr's page says "Uploaded on July 27, 2011" (11:38 UTC). **The owner of a photo can edit that date**, so alone it
proves nothing. Three other records support it. The owner of the photo cannot change any of them, and each comes from
a different place: Flickr's photo counter, the Wayback Machine and TinEye.

**1. The photo's number: 27 July 2011.** Flickr gives every photo a number at upload, from one counter for the whole
site. The counter only goes up (in mid-2011 by about 40 numbers a second), and no one can change a photo's number after
upload. It works like a ticket from a ticket machine: a photo whose number lies between two others was uploaded between
them. The photos with the nearest numbers, 4 on each side:

| Photo number | Flickr's upload date (UTC) | Note |
|---|---|---|
| 5852902005 | 20 Jun 2011, 16:09 | |
| 5926179535 | 11 Jul 2011, 15:31 | |
| 5932718075 | 13 Jul 2011, 09:05 | |
| 5980633761 | 27 Jul 2011, 11:37 | the designer's sample sheet of the same typeface, uploaded one minute earlier |
| **5980635381** | **27 Jul 2011, 11:38** | **this photo** |
| 6004865191 | 3 Aug 2011, 13:36 | |
| 6077154478 | 24 Aug 2011, 16:57 | |
| 6103000260 | 1 Sep 2011, 12:00 | |
| 6123938674 | 7 Sep 2011, 13:43 | |

- Each of the 16 pairs of one neighbor below and one above, joined by a straight line, puts number 5980635381 on
  **27 July 2011**, between 10:06 and 20:51 UTC. Flickr's own date, 11:38 UTC, is inside that range.
- The neighbors' dates are Flickr dates too, and could be edited. But an edited date shows, because it breaks the order
  of the numbers. Of 125 photos that we read (100 of this account and 25 of other accounts), 5 break the order by weeks
  or more: their owners edited the dates. None of the 5 is near this number, and the 8 neighbors agree with one another.
- Photos of other accounts follow the same counter (for example number 4987034922 on 13 September 2010 and 7088642113
  on 17 April 2012).

**2. The Wayback Machine: online by 1 September 2011 (C1).** The Wayback Machine captured Jack Crossing's photostream
on 1 September 2011, 16:27:09 UTC, by its own clock, not Flickr's. The cover of the album "Typography" on that page is
the image `http://farm7.static.flickr.com/6149/5980635381_35a1e54d34_s.jpg`: the same photo number and the same file
name (`35a1e54d34`) as today. A capture of 17 May 2012 shows the same cover. A capture of 2 July 2011 shows another
cover, which agrees with an upload between 2 July and 1 September 2011.

**3. TinEye: seen by 17 June 2013 (C2).** TinEye is a company that crawls the web for images and records when its
crawler first finds each image file. For this file, `5980635381_35a1e54d34.jpg` (500 x 312 pixels), its result page
says "First indexed by TinEye on June 17, 2013". Its crawler found the file on a Flickr page of another user, who had
marked the photo as a favorite. Neither that user nor the owner of the photo can change TinEye's record. TinEye also
gives the size of the file that its crawler saw: 69 kB. The file at that address today is 28,945 bytes, because Flickr
made its size files again on 21 February 2019 (the `Last-Modified` date of every size today; an inference). So TinEye
saw an earlier file at the same address.

**Together.** The number puts the upload on 27 July 2011. The Wayback Machine shows the photo online by 1 September
2011. TinEye's crawler saw the file by 17 June 2013. These records come from three different sources and agree with
Flickr's date, so the edit that the owner could make has not moved it.

**What they do not show: the pixels.** All three date the photo number and its file. None of them keeps the image as
it was then: no archive holds the image file from before 2014, and TinEye does not publish what its crawler saw. An
owner can replace the image behind a photo number. Flickr's help page, archived on 31 July 2011
(https://web.archive.org/web/20110731011048/http://www.flickr.com/help/photos/) and on 5 October 2015
(https://web.archive.org/web/20151005154359/https://www.flickr.com/help/photos/), says: "As of April 20, 2007,
replacing an image will change the image file name." So the same file name in 2011 and today shows that the image was
not replaced, as long as that rule held. We did not check the rule after October 2015. Two more records agree: the
image file of today says that Photoshop saved it on 27 July 2011, six minutes before the upload (a date that the file
states about itself), and TinEye's 2013 file was a different file from today's at the same address.

We have TinEye's record as the author's screenshot of its result page, made on 2 December 2026. A TinEye result page
needs a browser, and it may not stay online.

### What the Flickr copy is

- **The pixels of today's copy.** Flickr's copy today (1024 x 639 pixels) is the stock photo itself. With the letters masked, its fine detail correlates with the photo at 0.95 over the
  whole picture, and at 0.97 for the cloud group, against at most 0.43 at 6,662 other places; the photo mirrored gives
  0.035. It is the same exposure, not a twin: the near sea and the far clouds line up to about 0.4 pixel of the photo,
  where an exposure a quarter of a second later, from a moving aircraft, would differ by about 8 to 11 pixels (an
  estimate, which depends on the height, speed and direction of the aircraft). It is not turned (less than 0.0001
  degree), its tones are those of the photo (gains 1.000 to 1.002), and its frame is photo x 149-3000, y 184-1962: its
  right and bottom edges are the photo's own edges.
- **Strength: supporting.** This copy does not depend on the stock site's records. Its date rests on the photo number,
  an archived page that names the file, and TinEye's record ([above](#how-its-date-is-supported)), not on archived
  pixels.

## What this does and does not establish

It establishes:

- A picture with the content and the frame of the photo was on the stock site, as item 53163, by 20 October 2010 at the
  latest: the archive received the site's thumbnail of it then (A1).
- The site served the same thumbnail file, byte for byte, until at least 14 February 2014, first as Skies0348 and later
  as Aerials0022 (A2, A3).
- Dated pages of 2010 and 2013 tie the item number to both names and both thumbnail addresses, and list the item's
  sizes up to 4500 x 2943 (B2 to B4).
- Apart from the site's records, Jack Crossing's image "DAME" on Flickr, which holds the photo today, has a dated
  record from 2011 (C1). Its link to 2011 is a file name and a rule of Flickr, not archived pixels.
- Also apart from the site's records, an illustration of the company Flaris holds the photo, mirrored. The publisher's
  date fields of a magazine gallery and the brochure's own file date put it in June 2013 (E1, E2). The Wayback Machine
  holds a thumbnail of it from 22 June 2013 that shows the whole photo with the matched cloud group (E4), and a crop of
  it from 12 December 2013 that shows the photo's sea (E3).
- Also apart from the site's records, a music video shows almost the whole photo, with the matched cloud group, at
  full HD. Vimeo dates its upload to 15 November 2011 and YouTube to 21 February 2012, and the Wayback Machine keeps
  both pages from 2012 (F1, F2). Its link to 2012 is a video address and a rule of YouTube, not archived pixels (F3).

It does not establish:

- **When the photo was taken.** An archive's time dates the bytes that it received, not the photo. The camera date is
  self-reported.
- **That a large file of the photo existed before 2014.** We know of no archived copy of the photo itself larger than
  the 300 x 196 thumbnail from before 2014. The Flaris crop of 12 December 2013 (E3) is 1134 x 304 pixels, but it shows
  a mirrored part of the photo inside another picture, behind two aircraft: the sea, not the matched cloud group. The
  Newsweek thumbnail of June 2013 (E4) shows the cloud group, but only at 300 x 200 pixels. The 2013 item page lists
  the larger sizes by name only, and the Flickr copy's pixels from 2011 are not archived. The music video shows the
  photo at full HD, but its pixels from 2011-2012 are not archived either: its date rests on the platforms' records
  (F1-F3).
- **That the thumbnail is this exposure, and not a twin taken a moment later** ([The pixel check](#the-pixel-check)).
- **How, when, or in which size the video's maker got the photo.**
- **When the photo was renamed,** beyond the dates above.
- **That no other copy exists.** We did not search archive.today or national web archives, the Wayback index for these
  bytes outside the site's thumbnail folder, all of Common Crawl's indexes of 2008 to 2014 (several requests failed),
  or reverse image search services other than TinEye and Yandex. A Yandex search with three copies of the photo
  (3 December 2026) gave 212 pictures and no copy of the photo; 34 of them could not be downloaded and were judged
  from Yandex's own small previews only.
- **Anything about the fate of MH370.**

## Repeat the checks

**The tool.** `python3 tools/check_provenance.py` fetches the records A1, A3, B1-B4, C1, E3, E4, F1, F1b (a second
capture of the Vimeo page, 11 May 2012) and F2, and tests the four things below, the text, and the pixels of A1, A3,
E3 and E4 against the included photo; F4 is the screenshot in `figures/`. Its values are in
[`EXPECTED.md`](EXPECTED.md#the-dated-records). For each record it checks: the status is 200 and the answer is not a
"Temporarily Offline" page or a redirect; `Memento-Datetime` is the capture time; the SHA-1 (base 32) of the bytes is
the archive's digest; and, where this page gives one, the SHA-256 is the listed one.

**When an automated fetch fails.** The Wayback Machine refuses or redirects many automated requests ("Temporarily
Offline", HTTP 429 or 503, or a redirect to another capture), and the web-fetch tools of AI agents often cannot reach
it, or return a summary in place of the bytes. Such a failure says nothing against a record: the tool reports it as
NOT REACHED. Try again later, or check by hand in a browser: [`VERIFY.md`](VERIFY.md#when-an-automated-fetch-fails)
gives, for each record, the page to open, what to read on it, and the index row with its digest.

**By hand.** A browser opens each address below; the index answers are plain text. In a terminal (Mac, Linux, or
Windows with WSL):

```bash
# The index: each capture of the thumbnail under its 2010 name (11 rows, 2010-2012)
curl -s "https://web.archive.org/cdx/search/cdx?url=cgtextures.com/thumbnails/textures/skies/Skies0348_thumblarge.jpg&output=json"

# The index: each capture under its present name (3 rows: the 2014 image, a 2015 revisit, a 2023 web page)
curl -s "https://web.archive.org/cdx/search/cdx?url=cgtextures.com/thumbnails/textures/Landscapes/Aerials/Aerials0022_thumblarge.jpg&output=json"

# A1: the bytes as the archive received them on 20 October 2010, and the stored headers
# Each download below prints its HTTP status. It must be 200 (206 for B3). A 302 means that the archive sent another
# capture, and "Temporarily Offline", 429 or 503 that it refused for now: wait and try again (docs/VERIFY.md).
curl -s -w "%{http_code}\n" -D a1_headers.txt -o a1.jpg "https://web.archive.org/web/20101020160835id_/http://cgtextures.com/thumbnails/textures/skies/Skies0348_thumblarge.jpg"
shasum -a 256 a1.jpg                       # on Linux: sha256sum a1.jpg
python3 -c "import base64,hashlib,sys; print(base64.b32encode(hashlib.sha1(open(sys.argv[1],'rb').read()).digest()).decode())" a1.jpg
grep -i "memento-datetime\|x-archive-orig-date\|x-archive-orig-last-modified\|x-archive-orig-etag" a1_headers.txt

# The index rows of the list pages B2 (2010) and B4 (2013)
curl -s "https://web.archive.org/cdx/search/cdx?url=cgtextures.com/textures.php%3Ft%3Dbrowse%26q%3D1345&output=json&from=2010&to=2010"
curl -s "https://web.archive.org/cdx/search/cdx?url=cgtextures.com/textures.php%3Ft%3Dbrowse%26q%3D78279&output=json"

# B3: the item page of 25 May 2013, one record in a Common Crawl file (2,609 bytes, read by byte range).
# Common Crawl's index server (index.commoncrawl.org) did not answer us on 2 and 3 December 2026, so the command
# reads the record from the data file directly, at the place that the crawl's index gave earlier.
curl -s -w "%{http_code}\n" -r 393558828-393561436 -o b3.warc.gz "https://data.commoncrawl.org/crawl-data/CC-MAIN-2013-20/segments/1368705618968/warc/CC-MAIN-20130516120018-00095-ip-10-60-113-184.ec2.internal.warc.gz"
shasum -a 256 b3.warc.gz
gzip -dc b3.warc.gz | grep -a -o "WARC-Date: [0-9TZ:-]*\|Aerials0022 (Texture: #53163)\|[0-9]\{3,4\}x[0-9]\{3,4\}" | sort -u

# C1: the designer's Flickr photostream of 1 September 2011, and the file name in it
curl -s "https://web.archive.org/cdx/search/cdx?url=flickr.com/photos/graphics_designed/&from=2011&to=2011&output=json"
curl -s "https://web.archive.org/web/20110901162709id_/http://www.flickr.com:80/photos/graphics_designed/" | grep -o "5980635381_35a1e54d34_s.jpg"

# E3: the index row of the Flaris crop, and its bytes as the archive received them on 12 December 2013
curl -s "https://web.archive.org/cdx/search/cdx?url=www.flaris.pl/wp-content/uploads/2013/08/IMG_6888__.jpg&output=json"
curl -s -w "%{http_code}\n" -o e3.jpg "https://web.archive.org/web/20131212224215id_/http://www.flaris.pl/wp-content/uploads/2013/08/IMG_6888__.jpg"
python3 -c "import base64,hashlib,sys; print(base64.b32encode(hashlib.sha1(open(sys.argv[1],'rb').read()).digest()).decode())" e3.jpg

# E4: the index row of the Newsweek thumbnail, and its bytes as the archive received them on 22 June 2013
curl -s "https://web.archive.org/cdx/search/cdx?url=newsweek.pl/bins/Media/Pictures/b2/b22b/b22b499d488b44f09db0feeb72efd51a_thb11.jpg&output=json"
curl -s -w "%{http_code}\n" -D e4_headers.txt -o e4.jpg "https://web.archive.org/web/20130622043921id_/http://www.newsweek.pl/bins/Media/Pictures/b2/b22b/b22b499d488b44f09db0feeb72efd51a_thb11.jpg"
python3 -c "import base64,hashlib,sys; print(base64.b32encode(hashlib.sha1(open(sys.argv[1],'rb').read()).digest()).decode())" e4.jpg
grep -i "memento-datetime\|x-archive-orig-last-modified" e4_headers.txt

# F1 and F2: the Vimeo page of 5 April 2012 and the YouTube page of 22 February 2012, as the archive received them
curl -s -w "%{http_code}\n" -o f1.html "https://web.archive.org/web/20120405074335id_/http://vimeo.com:80/32132847"
# If F1 gives 302, take its second capture (11 May 2012; digest BWER62HSHFKPRF4DXX54XIVCND5WXDLV), and use f1b.html below:
#   curl -s -w "%{http_code}\n" -o f1b.html "https://web.archive.org/web/20120511032351id_/http://vimeo.com/32132847"
grep -o "Uploaded [A-Za-z]* [A-Za-z]* [0-9]*, [0-9]*\|<strong>1920x1080</strong>\|<strong>[0-9.]*MB</strong>" f1.html
curl -s -w "%{http_code}\n" -o f2.html "https://web.archive.org/web/20120222174302id_/http://www.youtube.com/watch?v=iX9MG86lg44&gl=US&hl=en"
grep -o 'Uploaded by <a[^>]*>CypressHillVideo</a> on <span[^>]*>[^<]*' f2.html
python3 -c "import base64,hashlib,sys; [print(f, base64.b32encode(hashlib.sha1(open(f,'rb').read()).digest()).decode()) for f in sys.argv[1:]]" f1.html f2.html
```

What you should get:

- The index rows of A1 to A3, B2, B4 and C1, with the times and digests of the tables above. In those rows the length
  is the size of the archive's record, not of the file.
- `a1.jpg`: 4,256 bytes; SHA-256 `cd117186690e5b9c0ad36b0b45e6527ca78fb0b50974e08c88c85d274a56cafb`; digest
  `OBWQUKYOM4LN2QJERBPHNJ3ZPTO7BQRK`; and the headers `memento-datetime: Wed, 20 Oct 2010 16:08:35 GMT`,
  `x-archive-orig-date: Wed, 20 Oct 2010 15:58:38 GMT`, `x-archive-orig-last-modified: Thu, 19 Aug 2010 16:05:56 GMT`
  and `x-archive-orig-etag: "2051553140"`.
- `b3.warc.gz`: 2,609 bytes; SHA-256 `c0618373d9d5f33c465f06573fac4b4d0fe89cf73fb6be21fd8ddf7b1c37f51d`; the lines
  `WARC-Date: 2013-05-25T07:21:31Z` and `Aerials0022 (Texture: #53163)`, and the four sizes.
- For C1: the file name `5980635381_35a1e54d34_s.jpg`.
- For E3: an index row with the capture time `20131212224215` and the digest `2NNVPYEC6OKKTEMC5LTYSZUKQN7XJEYB`; the
  last command should print the same for `e3.jpg`. The image should be 1134 x 304 pixels, 108,199 bytes, SHA-256
  `a2cf68740de5a91661f8ada86c1e3c32d55f624a514dbef01d98821d5ddb8d50`.
- For E4: an index row with the capture time `20130622043921` and the digest `NZK55Q3VBOWAG6YHWDJNCW2I4RATFG3N`; the
  next command should print the same for `e4.jpg`, and the headers should give `memento-datetime: Sat, 22 Jun 2013
  04:39:21 GMT` and `x-archive-orig-last-modified: Fri, 21 Jun 2013 15:09:48 GMT`. The image should be 300 x 200
  pixels, 8,195 bytes, SHA-256 `2d3ade6e5f54547adfc6a33f64ba6e61fdb6a872654dc4bcec00d041416b38c5`. If the archive
  answers "Too many requests", wait a minute and try again.
- For F1 and F2: the lines `<strong>1920x1080</strong>`, `<strong>1562.75MB</strong>` and
  `Uploaded Tue November 15, 2011` from `f1.html`; the line that ends `on <span ...>Feb 21, 2012` from `f2.html`; and
  the digests `NQXKJFJJJD7EEO2WJYDVDAMZFPPI4O4T` (f1.html) and `W2QM7UP2TJXD3BVC5VPFYBDZBMI4LCXW` (f2.html).

**The search for the same bytes under any name.** The index can list each capture in the site's thumbnail folder that
has the digest of A1. The answer comes in 7 pages, and each page can take a minute:

```bash
curl -s "https://web.archive.org/cdx/search/cdx?url=cgtextures.com/thumbnails/&matchType=prefix&filter=digest:OBWQUKYOM4LN2QJERBPHNJ3ZPTO7BQRK&showNumPages=true"
for p in 0 1 2 3 4 5 6; do
  curl -s "https://web.archive.org/cdx/search/cdx?url=cgtextures.com/thumbnails/&matchType=prefix&filter=digest:OBWQUKYOM4LN2QJERBPHNJ3ZPTO7BQRK&output=json&page=$p"
  sleep 5
done
```

The first command prints 7. The 7 pages hold 13 rows in all: the 11 captures under Skies0348 (A1, A2), the capture
under Aerials0022 (A3) and its revisit of 22 October 2015.

Be gentle with the archives: one request every few seconds is enough. If an answer is "Temporarily Offline", wait and
try again.

## Who did this

This page was drafted on 2 December 2026 by Claude (Anthropic's AI), directed by the author, Mick West. The records
come from the work of Claude agents on the same day. One checked the records that earlier work on the case had found
(the pages of 2013 and the thumbnail of 2014). One traced the item from the start, and found its 2010 name and the
captures of 2010 to 2012. One read the photo's metadata and the site's page of today. Two tried to refute the dates
and the identity, each with its own code and its own downloads. Others dated the Flickr copy and compared its pixels
with the photo. The agent that drafted this page fetched the main records again, and repeated the pixel check of A1
with its own code. The agents are AIs, not persons. The independent cross-checks were made by separate Claude agents
that wrote their own code, not by a different AI. This repository had no Codex audit. The rows C2 and E1 to E3 were
added later the same day from the notes of the work, and a later Claude agent checked E1 to E3 again that day. Row E4
was added on 3 December 2026 ([What E4 adds](#a-second-use-outside-the-site-flaris-and-newsweek-polska-2013)). The
author found the Flickr copy with TinEye, decided to name its
owner, and made the other decisions. No person outside the work has checked this page by hand. An outside replication
ran `tools/check_provenance.py` on 3 December 2026: 13 of 13 records passed, none NOT REACHED
([issue 1](https://github.com/MickWest/MH370x-Drone-Clouds/issues/1)).
