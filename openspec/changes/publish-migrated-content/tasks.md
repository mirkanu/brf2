# Tasks

Each task is one commit, with the issue number in the commit message.

## 1. Route helper and the homepage links

- [x] 1.1 Add a route helper in `src/lib/` that maps a journal, conference, podcast or literature collection entry to its published URL, and verify it returns `/journal/issue/issue-NN/<slug>/` for a journal article and `/literature/<slug>/` for a literature entry (#37)
- [x] 1.2 Make `ArticleCard` use the helper instead of building `/${collection}/${id}`, and verify the homepage's five latest-journal cards resolve 200 (#37)
- [x] 1.3 Exclude conference entries with `year: 0` from the conferences index, and verify `/conferences/0` is no longer linked and resolves 404 (#37)

## 2. Literature

- [x] 2.1 Set `section: "literature"` on the ten literature entries in `src/content/journal/`, and verify the journal issue pages do not list them (#38)
- [x] 2.2 Verify the literature index lists all ten entries and each `/literature/<slug>/` resolves 200, and verify the index no longer says "No literature entries yet" (#38)
- [x] 2.3 Download the BRF News Alert photocopies from the Google Drive folder, upload them to R2 under `pdfs/literature/news-alert/`, and rewrite the page body to link the R2 objects while keeping the Drive folder as a secondary reference (#38)

## 3. Static pages

- [x] 3.1 Triage the ten unrouted pages into "folded into an existing route" and "needs its own route", and record the triage in `docs/agent-handbook/` (#46)
- [x] 3.2 Fold the old `/about-us` content into `/about/` and the old `/contact` content into `/contact/`, and verify the carried-over content is present on each (#46)
- [x] 3.3 Add routes for the pages that need their own, including the Translations page with its full list of translated articles and books, and verify each resolves 200 (#46)
- [x] 3.4 Rewrite the old-style links inside the migrated page bodies to the new routes, and verify every internal link in the pages collection resolves 200 (#46)

## 4. Archived content

- [x] 4.1 Confirm the three blog posts have no route and are absent from the journal index, and verify they remain in the repository with their content intact (#39)
- [x] 4.2 Exclude entries without an issue number from the RSS feed and from the search index, and verify the blog posts appear in neither (#39)
- [x] 4.3 Set `issueNumber: 11` on `Free Will?` after confirming against the old site's issue listing, and verify it appears under `/journal/issue/issue-11/` (#39)
- [x] 4.4 Decide and apply the treatment of `Editorial: On Controversy` — published under `/journal/` or kept unpublished alongside the blog — and verify the outcome matches the decision (#39)

## 5. Whole-site verification

- [x] 5.1 Crawl every internal link on every built page and verify each resolves 200, and verify no page links to a URL the site does not publish (#37, #38, #39, #46)
- [x] 5.2 Run `npm run build` and verify 696 or more pages build with 0 errors, and verify the site's own link check passes (#37, #38, #39, #46)
- [x] 5.3 Record the settled route shapes in `docs/agent-handbook/` for the redirect map to be generated from, and verify the record lists the route for every collection entry (#49 groundwork)

## 6. Review follow-ups (operator review, 2026-12-21)

- [x] 6.1 Give the literature index and the books & pamphlets page the old page's presentation: a cover image per book, the book's real authors, and a link to the CPRC store (#38)
- [x] 6.2 Show the first page of each News Alert photocopy as a cover image in the listing (#38)
- [x] 6.3 Raise the follow-up issues for the two pages the operator found poor: the Translations page (#51) and the Issues, Authors & Topics page (#52)
