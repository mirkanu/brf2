# Add content discovery

## Why

The old site is browsable by topic, searchable by text, and links out to the platforms where the BRF's audio is actually consumed. None of that exists on the new site. The audit found 140 tag pages on the old site — 101 journal topics, 18 conference tags, 15 blog tags, 6 literature tags — and the new site has none of them.

The topic pages are not an artefact: `/journal/articles?tag=calvinism` lists 33 articles, and the tags are already in the migrated data. The search is now more valuable than it was, because 426 articles carry either inline text or a PDF, and a reader who cannot find an article by what is in it has no way in.

The footer carries five links on the old site — Spotify, Apple Podcasts, the YouTube channel, the YouTube playlist and the bookshop — and none of them on the new one.

## What Changes

- **Journal, conference, blog and literature topics get pages**, at `/journal/topic/<slug>/` and the equivalent for the other collections. 140 pages, generated from the tags already in the data.
- **Search covers every article** — 63 with inline text and 363 whose text is inside a PDF. The PDF text is extracted at build time with `pdftotext`, which needs no model and no key.
- **The topics index becomes the old site's "Issues, Authors & Topics" page**, which already exists as a migrated 11.7 KB file with the old URL scheme inside it.
- **The footer links out**, to Spotify, Apple Podcasts, the YouTube channel and the bookshop, and the homepage links to the podcast platforms too.
- **The YouTube and Facebook links from issue #19 land in the same pass**, rather than in a separate edit of the same file.

**Out of scope.** The redirect map, which is cutover-time work. The article bodies and the full-text pipeline — search extracts PDF text without the LLM pass, so the articles stay placeholders until the corpus work. Moving any assets.

## Capabilities

**New Capabilities:**

- `content-discovery` — how a visitor finds content: by topic, by author, by text, and by the site's own navigation.

**Modified Capabilities:**

None.

## Impact

- `src/pages/journal/topic/` — a new route, generated from the tags on journal articles
- `src/pages/conferences/topic/`, `src/pages/podcasts/topic/`, `src/pages/literature/topic/` — the same for the other collections, if their tag sets earn a page
- `src/pages/search/` — a new route, with a Pagefind index built at build time
- `package.json` — Pagefind, and a build step that extracts PDF text for the 363 articles that have none inline
- `src/content/pages/journal-issues-authors-topics.md` — the topics index, with its old-style links rewritten
- `src/components/Footer.astro` — the external links
- `src/pages/index.astro` — the podcast platform links
- `src/pages/journal/issue/[issue]/[slug].astro` — the extracted PDF text, in a form the index can read
