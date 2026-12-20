# Migrate assets to R2

## Why

The audit on 2026-12-19 found that a large part of the archive still lives on Squarespace's servers. It works today and breaks the moment the old site is taken down — which is the entire point of the migration.

Three kinds of asset are still there: 57 article PDFs that are a reader's only way to read 57 articles, 134 unique conference audio files, and the 2012 and 2014 conference pages with their programmes and photos. The podcast collection's 87 files are 84 duplicates of files already on the conference pages — the same audio, published twice.

Decisions already taken: the conference audio is displayed on each conference page and published as one podcast with a season per conference year, rather than as a separate collection of standalone speech pages. The News Alert photocopies are mirrored to R2 rather than left on Google Drive.

## What Changes

- **The 57 article PDFs move to R2** and each article's `pdfLink` points at R2. Their bodies stop linking `static.squarespace.com` directly.
- **The 134 unique conference audio files move to R2**, replacing 36 that are already there.
- **The conference pages become the home of the audio.** The 88 entries in the podcast collection — which are conference speeches for 1992 to 2014 — become `recordings[]` on the conference entries for those years, and the standalone `/podcasts/<slug>/` pages go away.
- **One conference-audio podcast feed replaces the old collection**, with a season per conference year: 1992, 1994, 1996, 1998, 2000, 2002, 2003, 2004, 2006, 2008, 2010, 2012, 2014, 2016, 2018, 2022, 2024. The old site already used `itunes:season` set to the conference year, so this follows its own convention and extends it.
- **The 2012 and 2014 conferences are created**, with their metadata, programme PDFs, photos and recordings.
- **Three broken 2024 assets are fixed** — two MP3s uploaded under names the JSON does not use, and the programme PDF.
- **Every conference year from 1992 onward carries its own audio on its own page**, and the seasons line up with the pages.

**Out of scope.** The article bodies and the full-text pipeline — this change moves files, it does not generate prose. The topic taxonomy and search, which depend on the route shapes settled in the publish change. The redirect map, which is cutover-time work.

## Capabilities

**New Capabilities:**

- `asset-hosting` — where every PDF and every audio file the site serves lives, and the rule that nothing is served from Squarespace or Google Drive.
- `conference-archive` — the shape of a conference page, and the single podcast feed that carries the audio with one season per conference year.

**Modified Capabilities:**

None.

## Impact

- `src/content/journal/*.json` — `pdfLink` on 57 entries; the `[View this article](...)` link in the matching `.md` bodies
- `src/content/conferences/*.json` — `recordings[]` for 1992 to 2014, and the three corrected 2024 URLs
- `src/content/podcasts/*.json` and `.md` — the 88 entries, folded into the conference entries
- `src/pages/podcasts/` — the collection's index and detail routes, replaced by the conference pages
- `src/pages/rss.xml.ts` — the feed, and the new conference-audio feed
- `src/content/pages/speeches.md` — points at the podcast platforms; needs to point at the new feed
- R2 bucket `brf2-assets` — 57 PDF objects, 134 audio objects, the 2012 and 2014 programmes, and the News Alert photocopies
- The old site — every asset is read from it and nothing is left to read from it
