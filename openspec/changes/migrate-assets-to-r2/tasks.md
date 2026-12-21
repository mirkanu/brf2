# Tasks

Each task is one commit, with the issue number in the commit message.

## 1. Inventory and staging

- [x] 1.1 Build the inventory of the old site's conference audio — the 134 unique files across the conference pages and the master index — and record each file's URL, conference year, and position within the conference, and verify the inventory holds 134 distinct files (#44)
- [x] 1.2 Map the 88 podcast collection entries to their conference year and speech order, checking each against the old site's own conference page for that year, and verify the per-year counts match the old pages (#44)
- [x] 1.3 Stage every audio file and every article PDF locally, and verify each staged file is a valid MP3 or PDF of a plausible size before anything is uploaded (#40, #44)

## 2. Conference audio onto R2

- [x] 2.1 Upload the staged conference audio to R2 under `audio/conferences/<year>/<nn>-<title-slug>.mp3`, and verify each uploaded object resolves 200 by fetching it back (#44)
- [x] 2.2 Correct the three broken 2024 asset URLs — the two MP3s stored under different names and the programme PDF — and verify all eleven 2024 assets resolve 200 (#43)
- [x] 2.3 Mirror the BRF News Alert photocopies from Google Drive to R2 under `pdfs/literature/news-alert/`, and verify each object resolves 200 (#38)

## 3. Conference entries for 1992 to 2014

- [x] 3.1 Create the conference entries for 1992, 1994, 1996, 1998, 2000, 2002, 2003, 2004, 2006, 2008 and 2010, with their metadata from the old site's pages, and verify each entry renders at `/conferences/<year>/` (#44)
- [x] 3.2 Attach the mapped recordings to each conference entry with their R2 URLs, and verify each conference page lists its speeches with a working player (#44)
- [x] 3.3 Fold the 88 podcast collection entries into the conference entries and remove the standalone `/podcasts/<slug>/` routes, and verify no speech has two pages (#44)

## 4. The 2012 and 2014 conferences

- [x] 4.1 Create the 2012 conference entry — "Ye Shall Be My Witnesses", Lorne House — with its metadata, and upload its programme PDF and photo to R2, and verify the page resolves and shows its speakers, venue, dates and programme (#42)
- [x] 4.2 Create the 2014 conference entry — "Be Ye Holy", Gartmore House — with its metadata, and upload its programme PDF and photo to R2, and verify the page resolves and shows its speakers, venue, dates and programme (#42)
- [x] 4.3 Attach the 2012 and 2014 recordings to their conference entries, and verify each of the twenty-one speeches plays from R2 (#42, #44)

## 5. The conference audio feed

- [x] 5.1 Build the conference-audio feed with every recording from every conference, setting each item's `itunes:season` to its conference year, and verify the seasons are exactly the seventeen conference years with audio (#44)
- [x] 5.2 Set each item's `itunes:episode` to its position within the year, following the source order, and verify the numbers ascend from 1 with no gaps (#44)
- [x] 5.3 Correct the old feed's bad season value of `204` and verify no item carries a season that is not a conference year (#44)
- [x] 5.4 Point the migrated `/speeches` page at the new feed and at the podcast platforms, and verify its links resolve (#44, #46)

## 6. Article PDFs onto R2

- [x] 6.1 Upload the 57 staged article PDFs to R2 under `pdfs/articles/<slug>.pdf`, and verify each object resolves 200 (#40)
- [x] 6.2 Set `pdfLink` on each of the 57 entries to its R2 URL, and verify each article page shows a working "Read PDF" link (#40)
- [x] 6.3 Replace the direct `static.squarespace.com` links in the 57 article bodies with the standard PDF handling, and verify no file under `src/content/` links to Squarespace (#40)

## 7. Verification

- [x] 7.1 Verify every asset URL referenced anywhere in `src/content/` resolves 200, and verify no reference points to Squarespace, Google Drive or a missing object (#40, #43, #44)
- [x] 7.2 Run `npm run build` and verify 0 errors, and verify the conferences index lists every conference in date order with the year navigation linking through them (#42, #44)
- [x] 7.3 Record the 88 former podcast URLs and their conference-page targets in the route-shape record, for the redirect map to be generated from at cutover (#49 groundwork)
