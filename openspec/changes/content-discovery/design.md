# Design

## Context

See `proposal.md` — Why.

### Where this change sits in the sequence

This is the **third** of three changes that cover milestone #4. It depends on both earlier changes.

| Change | Issues | Depends on |
| --- | --- | --- |
| `publish-migrated-content` | #37, #38, #39, #46 | — |
| `migrate-assets-to-r2` | #40, #42, #43, #44 | `publish-migrated-content` |
| `content-discovery` | #45, #47, #48, #19 (link half) | `publish-migrated-content`, `migrate-assets-to-r2` |

`publish-migrated-content` settles the route shapes this change builds topic and search routes over. `migrate-assets-to-r2` is a hard dependency for the search half: the PDF text extraction reads the articles' PDFs, and those PDFs live on R2 only after the asset change has moved them.

### The topic pages

The old site's 140 tag pages, and where they came from:

| Collection | Tag pages | Tags in the migrated data |
| --- | --- | --- |
| Journal | 101 | 119 distinct tags across 119 articles |
| Conferences | 18 | per-year tags, one per conference |
| Blog | 15 | mostly the journal's own topics; `info` and `teaser` are blog-only |
| Literature | 6 | per-author tags |

The journal's 101 are the ones that matter — `calvinism` alone lists 33 articles. The other three sets are small and follow the same pattern.

### The search

Two things were tested before proposing this:

- **`pdftotext` on the R2 PDFs.** Five random article PDFs were extracted: 25,963, 42,422, 27,152, 17,492 and 43,905 characters. All five clean. These are born-digital, so there is no OCR.
- **The distinction from the full-text pipeline.** The pipeline's `extract → normalize → LLM pass → validate` rebuilds an article into publishable prose. Search only needs readable text. `pdftotext` output has imperfect column order and misplaced footnote markers, which does not matter for a reader searching for "hypo-calvinism".

So the search index covers all 426 articles **without** the LLM pass, and without spending anything.

### The outbound links

The old site's five: Spotify, Apple Podcasts, the YouTube channel, the YouTube playlist, and `cprc.co.uk`. The new site's footer has two entries, both internal.

## Goals / Non-Goals

**Goals**

- Every tag is reachable, and every article is findable by what is in it.
- The site's outbound links are restored.
- The topic routes are settled in time for the redirect map.

**Non-Goals**

- Article bodies. Search reads the PDFs; it does not replace them.
- The redirect map.
- Moving assets.

## Decisions

### One topic route per collection, generated from the tags in the data

The tags are already on the articles. The topic pages are derived from them at build time, not authored.

**Chosen:** a route per collection — `/journal/topic/<slug>/` and the same shape for the others — generated from the tags the published articles carry.

**Rejected:** a single `/topics/<slug>/` route for everything. A journal topic and a conference topic are different things, and merging them would give a page that mixes an article list with a conference list.

**Rejected:** authoring topic pages by hand. There are 140, and the tags change whenever an article changes.

### The topic slug is the tag, normalised

The old tags are human text: `church history`, `creeds & confessions`, `charismaticism/pentecostalism` — that last one contains a slash. One tag on the old site, `needs tag`, is a Squarespace placeholder.

**Chosen:** slugify the tag — lowercase, non-alphanumerics to hyphens, collapsed. `church history` becomes `church-history`, `creeds & confessions` becomes `creeds-confessions`, `charismaticism/pentecostalism` becomes `charismaticism-pentecostalism`. `needs tag` is dropped.

**Rejected:** using the tag verbatim in the URL. It produces `%20` and `&` and `/` in paths, which are awkward to link and to redirect.

### Search covers the PDF-only articles by extracting their text at build time

**Chosen:** a build step that, for each article without inline text, runs `pdftotext` on its PDF and emits the text into the article page in a visually hidden element that the index reads.

**Rejected:** indexing the PDFs separately from the pages. The index would then have entries that are not pages, and the result links would not be the article links.

**Rejected:** running the full-text pipeline over the 363 articles so they have real bodies, and indexing those. It costs model tokens, needs a key that does not exist yet, and is a different piece of work with a different approval gate.

**Rejected:** the third option — using the PDF text as the article's visible body. It would make all 426 articles read as articles rather than placeholders, but the text is not clean, and it changes the site's character. That is a decision for the corpus work, not for search.

### The topics index replaces the migrated "Issues, Authors & Topics" page

That page is already migrated as an 11.7 KB file, listing all 77 issues with links in the old URL scheme.

**Chosen:** rewrite it as the topics index — issues, authors and topics — with its links pointing at the new routes. It becomes the site map a visitor uses.

### The footer and homepage carry the outbound links, and issue #19 lands in the same pass

Issue #19 asks for the BRF's YouTube and Facebook in the footer, plus possibly a Facebook feed on the homepage. It touches the same file as the missing podcast links.

**Chosen:** one pass over the footer that adds all of them — Spotify, Apple Podcasts, YouTube, Facebook, the bookshop — and a homepage link to the podcast platforms. Issue #19 is closed by this change rather than worked separately.

**Rejected:** two passes over the same component, one for the footer links and one for #19. It would mean two conflicting edits to one file.

**Note:** the Facebook feed on the homepage is *not* included — a live feed needs an API and a decision about whether the BRF wants one. Issue #19's feed half stays open.

## Risks / Trade-offs

- **The topic pages multiply the site's URL surface.** 140 new routes, each of which needs a redirect target from the old site's tag URLs. → Mitigation: the routes are generated from the tags, so the same generator produces both the pages and the map entries.

- **`pdftotext` output may not match what a reader expects.** Column order can be wrong in two-column pages, so a phrase spanning a column boundary may not be found as a phrase. → Mitigation: the index is over words, not phrases, and the article link is what the reader gets — the search narrows, the page shows the PDF.

- **Extracting 363 PDFs at build time slows the build.** Each is a network fetch and a text conversion. → Mitigation: the extracted text is cached against the PDF's checksum, so only a changed PDF is re-extracted.

- **Search results may point at articles that are still placeholders.** A reader searching for a term finds an article whose page shows a PDF link, not the text they searched. → Mitigation: the search result shows the PDF link, so the reader can get to the text. The alternative — hiding PDF-only articles from the index — would make the archive less findable, not more.

- **The topics index inherits the old page's stale content.** The migrated file lists 77 issues with old-style links and mentions topics that may not exist. → Mitigation: it is regenerated from the data rather than hand-edited.

## Migration Plan

Every step is one commit with its issue number.

1. The topic route and the journal topic pages.
2. The topics index, replacing the migrated page.
3. The search route, the Pagefind index, and the PDF-text extraction step.
4. The footer and homepage outbound links, and issue #19's YouTube and Facebook.
5. The remaining collections' topic pages.

**Rollback:** each step is independent and reversible. The PDF-text cache is additive.

## Open Questions

None. Whether search covers the PDF-only articles is settled by the decision recorded on issue #48.
