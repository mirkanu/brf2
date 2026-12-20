# Publish migrated content

## Why

A full audit on 2026-12-19 compared the live old site against the live new site and found that a large part of the migration is *already done but invisible*. The content is in the repository, with its bodies and metadata; what is missing is the route that publishes it.

Twenty-nine entries carry content but no route. The Literature page renders "No literature entries yet." The homepage's five journal cards all point at URLs that 404. Ten static pages are 404s. The blog's three posts are unreachable by design.

This is the cheapest and highest-visibility group of work in the cutover milestone, and it is a precondition for the redirect map: the old URLs can only be mapped to targets once the targets exist and their shapes are settled.

## What Changes

- **The journal article route is derived from the issue, not the collection.** `ArticleCard` currently builds `/journal/<slug>`, which matches no route. Journal articles are routed at `/journal/issue/issue-NN/<slug>/`. A single helper owns that mapping, and every caller uses it.
- **The ten literature entries are filed under `section: "literature"`**, so the Literature index and detail route include them. Their `section` value is what both routes filter on, and all ten carry the wrong one.
- **Ten static pages get routes.** Their content is already migrated in the `pages` collection; only `home` has a route today. Pages that the new site already supersedes — `/about-us`, `/contact` — are folded in rather than duplicated.
- **The three blog posts stay unpublished by decision.** They remain in the repository as an archive, with no route and no link from anywhere, and are excluded from the journal index, the RSS feed and the search index.
- **`Free Will?` is published under issue 11**, where the old site filed it.
- **`Editorial: On Controversy` is kept in the repository unpublished**, alongside the blog.
- **The conference index stops listing year 0.** One conference entry carries `year: 0` and renders as `/conferences/0`.
- **The BRF News Alert photocopies are mirrored to R2** and linked from there, removing a Google Drive dependency from the cutover.

**Out of scope.** The 2012 and 2014 conferences, which do not exist yet (asset migration change). The topic taxonomy and search, which depend on the route shapes settled here (discovery change). The redirect map, which is cutover-time work.

## Capabilities

**New Capabilities:**

- `content-routing` — how every migrated item is addressed: journal articles by issue, literature by slug, static pages by their own path, and the rules that decide which collection a piece of content belongs to.

**Modified Capabilities:**

None — this project has no specs yet. This is the first.

## Impact

- `src/components/ArticleCard.astro` — the link construction, and the `year: 0` filter
- `src/pages/index.astro`, `src/pages/journal/index.astro`, `src/pages/literature/index.astro` — callers
- `src/pages/literature/index.astro`, `src/pages/literature/[slug].astro` — the `section` filter
- `src/content/journal/*.json` — `section` on ten literature entries; `issueNumber` on `Free Will?`
- `src/content/pages/*.md` — the bodies of the ten unrouted pages, and their old-style links rewritten
- `src/pages/journal/issue/[issue]/[slug].astro` — skips entries with no issue number, which is what keeps the blog and `Editorial: On Controversy` unpublished
- `src/pages/rss.xml.ts` — the feed enumerates the journal collection wholesale
- `src/lib/` — a new helper that maps a collection entry to its route
