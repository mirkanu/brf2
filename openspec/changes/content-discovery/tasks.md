# Tasks

Each task is one commit, with the issue number in the commit message.

## 1. Topic pages

- [ ] 1.1 Add a `/journal/topic/[slug]/` route generated from the tags on published journal articles, and verify a topic page lists every article carrying that tag and that each article links to its own page (#45)
- [ ] 1.2 Show each article's topics on the article page, linked to their topic pages, and verify the tags resolve (#45)
- [ ] 1.3 Add topic routes for the conference, podcast and literature collections from their own tag sets, and verify each topic page lists the items carrying that tag (#45)

## 2. The topics index

- [ ] 2.1 Rewrite the migrated `journal-issues-authors-topics` page as the topics index — issues, authors and topics — with every link rewritten to the new routes, and verify each link resolves 200 (#45, #46)
- [ ] 2.2 Replace the migrated file's old-style issue links with the new issue routes, and verify all 77 issues are reachable from the index (#46, #45)

## 3. Search

- [ ] 3.1 Add Pagefind, and verify the index builds as part of `npm run build` with no separate manual step (#48)
- [ ] 3.2 Add a build step that extracts each PDF-only article's text with `pdftotext`, caching it against the PDF's checksum, and verify the cache means an unchanged PDF is not re-extracted (#48)
- [ ] 3.3 Emit the extracted text into the article page in a form the index reads, and verify a word from a PDF-only article is found by search and the result links to that article (#48)
- [ ] 3.4 Add the search route, with the old `/search-` handled by the route-shape record for the cutover redirect, and verify the search page resolves and returns results for a term in a PDF-only article (#48)
- [ ] 3.5 Verify the index contains an entry for every published article, and verify the articles with no PDF located are absent and recorded as such (#48)

## 4. Outbound links

- [ ] 4.1 Add Spotify, Apple Podcasts, the YouTube channel and the bookshop to the footer, and verify each resolves (#47)
- [ ] 4.2 Add the podcast platform links to the homepage, and verify each resolves (#47)
- [ ] 4.3 Add the BRF's YouTube and Facebook to the footer, closing issue #19's link half, and verify each resolves (#19)
- [ ] 4.4 Record that issue #19's Facebook feed on the homepage is not in scope, as a comment on the issue, and verify the comment is posted (#19)

## 5. Verification

- [ ] 5.1 Crawl every internal link on every built page and verify each resolves 200, including the 140 new topic pages (#45, #47, #48)
- [ ] 5.2 Run `npm run build` and verify 0 errors with the Pagefind index and the PDF extraction step included, and verify the build time is acceptable (#45, #48)
- [ ] 5.3 Record the 140 former tag URLs and their topic-page targets in the route-shape record, for the redirect map to be generated from at cutover (#49 groundwork)
