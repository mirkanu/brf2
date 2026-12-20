# Design

## Context

See `proposal.md` — Why.

### Where this change sits in the sequence

This is the **second** of three changes that cover milestone #4. It depends on `publish-migrated-content`, which settles the route shapes — the conference pages it fills in are the routes that change establishes.

| Change | Issues | Depends on |
| --- | --- | --- |
| `publish-migrated-content` | #37, #38, #39, #46 | — |
| `migrate-assets-to-r2` | #40, #42, #43, #44 | `publish-migrated-content` |
| `content-discovery` | #45, #47, #48, #19 (link half) | `publish-migrated-content`, `migrate-assets-to-r2` |

There is also an external dependency the repository cannot enforce: **the old site must stay up long enough to fetch 191 files from it** — 134 audio files and 57 article PDFs. If the old site's availability is ever in doubt, this change is the one to run first, because it is the only one that reads from the old site.

### The audit that prompted this found the old site's audio in two places, which is the source of the confusion:

| Where | Count | What it is |
| --- | --- | --- |
| Conference pages | 131 unique files | The actual audio, split across 20 pages plus a master index at `/conference/category/Lectures` |
| The `/podcast` collection | 87 files | **84 of the same files**, re-published as podcast items |

The collection was titled "Conference Podcast", and all 88 of its items are conference speeches. It existed because Squarespace could not display an MP3 on a normal page and as a podcast at once. The decision is to not reproduce that: the audio lives on the conference pages, and one feed carries it.

### What is already on R2

36 files, from the 2016, 2018, 2022 and 2024 conferences. Their object names are clean and ordered (`01-opening-address.mp3`), and the scheme generalises.

### What is not

- **57 article PDFs**, on `static.squarespace.com`, each the only way to read its article.
- **134 unique conference audio files**, on `static.squarespace.com`.
- **The 2012 and 2014 conference pages**, with their programmes, photos and audio.
- **The BRF News Alert photocopies**, in a Google Drive folder.

## Goals / Non-Goals

**Goals**

- Nothing the site serves lives on a third-party host.
- Every conference year has a page, and every page carries its own audio.
- One feed carries the audio, with seasons matching the years.

**Non-Goals**

- Generating article prose. The full-text pipeline is separate work.
- Deciding the topic URL shape — that is the discovery change.
- The redirect map.

## Decisions

### The 84 duplicate files are fetched once, not twice

The same MP3 appears under two URLs on the old site — once on the conference page, once in the podcast collection — with different filenames in 44 cases.

**Chosen:** fetch by content, not by URL. Build one inventory of the 134 unique audio files, mapping each to its conference year and its position within that conference, and upload each once under the R2 naming scheme.

**Rejected:** fetching both sets and uploading 221 files. It doubles the upload and leaves two objects for the same recording.

**Rejected:** matching the two lists by filename. 43 of 87 match exactly, but the rest differ — `sovereigngraceandpredestination+(2).mp3` against `sovereigngraceandpredestination.mp3` — and pairing them by title is what makes the fetch reliable.

### The 88 podcast entries become conference recordings, and their routes go away

The entries carry the year in their title (`2012:1 The Divine Calling to Witness`) and in their category. The conference entries carry `recordings[]`.

**Chosen:** each podcast entry is matched to its conference year and becomes a recording on that conference's entry. The `/podcasts/<slug>/` routes are removed, and the podcast index is replaced by the conferences index.

**Rejected:** keeping the podcast collection as a parallel presentation of the same audio. It is what Squarespace forced, and it means every recording has two homes.

**Rejected:** keeping the routes but redirecting them to the conference pages. The redirect map is cutover-time work; adding redirects now would breach the rule in `openspec/config.yaml` that no redirects are built while the site is in private beta.

### The feed replaces the old collection's feed, with the seasons the old feed already used

The old feed (`/podcast?format=rss`) already carries `itunes:season` set to the conference year, and `itunes:episode` ascending within it. It also has one bad value — a season tagged `204` that should be `2004`.

**Chosen:** follow the old convention, extended to the years the collection did not cover. The `204` is corrected rather than carried.

**Rejected:** a flat feed with no seasons. It loses the only structure the old feed had that a reader could use.

### The 2012 and 2014 conferences are created before their audio is uploaded

Both conferences exist on the old site with full pages. Their audio is in the podcast collection, under the 2012 and 2014 seasons.

**Chosen:** create the conference entries first — metadata, programme PDF, photos — with their recordings attached as the audio is fetched. The entry is the destination; the audio is what fills it.

### The three broken 2024 assets are fixed by naming, not by re-uploading

Two of the three exist on R2 under names the JSON does not use: `05-the-end-that-is-coming.mp3` is stored as `05-end-that-is-coming.mp3`. The third, `04-lords-day-evening.mp3`, was not found under any obvious name.

**Chosen:** list the bucket prefix to get the actual object names, and point the JSON at them. Where an object is genuinely absent, upload it from the old site's file.

**Note:** the R2 bucket cannot currently be listed with the vault's `CLOUDFLARE_API_TOKEN` — it returns an authentication error for the R2 API. Listing needs a token with R2 read scope, or the objects must be fetched by name from a known inventory.

### The News Alert photocopies are mirrored, and the Drive folder stays as a reference

**Chosen:** download the folder to R2, link the R2 objects, and keep the Drive link in the body so the source is not lost.

## Risks / Trade-offs

- **The old site could go down mid-migration, and the files with it.** The 134 audio files and 57 PDFs exist only there. → Mitigation: fetch everything to a local staging directory first, verify each file is a valid audio or PDF of a plausible size, and only then upload. Nothing is uploaded from a URL that was never staged and checked.

- **Matching 88 podcast entries to conference years by title is error-prone.** Titles carry a year prefix, but 9 of the 88 have no `rawCategories` and their year comes only from the title. → Mitigation: every mapping is checked against the old site's own conference page for that year, and the count per year is verified against the old page's speech list.

- **Removing 88 routes breaks 88 old URLs.** → Mitigation: the redirect map records every one of them against its conference page. The map is cutover-time work, so the old URLs keep working until then.

- **Uploading 134 audio files is slow and the bucket has no listing.** → Mitigation: fetch by a known inventory rather than by listing, and verify each upload by fetching it back.

- **The 57 articles lose their PDF if the fetch is incomplete.** → Mitigation: each of the 57 is verified to resolve 200 on R2 before its `pdfLink` is changed, and the body's direct link is replaced only after that.

## Migration Plan

Every step is one commit with its issue number.

1. Stage and upload the audio inventory, with the per-year mapping, and the conference entries for 1992 to 2014 created to receive it.
2. Fold the podcast entries into the conference entries, and remove the standalone routes.
3. Build the conference-audio feed with its seasons.
4. Create the 2012 and 2014 conference pages.
5. Fix the three broken 2024 assets.
6. Fetch, upload and re-point the 57 article PDFs.
7. Mirror the News Alert photocopies.

**Rollback:** each step is independent. The upload steps add objects to a bucket, which is additive and safe to leave in place. The steps that change what the site publishes can each be reverted alone.

## Open Questions

None. The question of whether the podcast audio is hosted or linked out is settled by the decision recorded on issue #44.
