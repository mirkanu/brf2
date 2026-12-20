# Archived content

Four entries in the `journal` collection have content and no route. They
are archived: the content stays in the repository and in version control,
and nothing publishes it.

| Entry | Old URL |
| --- | --- |
| Welcome to the British Reformed Journal Editor's Blog | `/blog-/category/welcome-to-the-british-reformed-journal-editors-blog` |
| Upcoming: BRJ 76 — the 30th Anniversary Issue | `/blog-/category/upcoming-brj-76-the-30th-anniversary-issue` |
| Recap: Evolutionism's Effect on Education | `/blog-/category/recap-evolutionisms-effect-on-education` |
| Editorial: On Controversy | `/journal/articles/category/editorial` |

## The decisions

**The three blog posts stay unpublished.** The old site had a separate
`/blog-` collection with its own place in the navigation. The new site has
no blog, and the decision recorded in the `publish-migrated-content`
change is that it does not grow one: the posts stay in the repository as an
archive, with no route and no link from anywhere. The third post has a
substantial body (7.9 KB) and it is intact.

**`Editorial: On Controversy` is kept unpublished, alongside the blog.**
It is in the old site's journal collection, but it belongs to no issue: its
old URL is a bare category, with no issue in it, and the issue listings on
the old site do not place it. Publishing it under `/journal/` would mean
inventing a home for it — an issue it was never in, or a route of its own
that no old URL could point at. It stays archived with the blog.

**`Free Will?` is published under issue 11.** The old site's own issue
listing names "Issue 11 (July - September 1995)", and the article's old
path carries the same issue. It had lost its issue number in the
migration, which is why it had no route. It now has `issueNumber: 11` and
is published at
`/journal/issue/issue-11/british-reformed-journal-issue-11-july-september-1995-free-will/`.

## How the exclusion is enforced

The rule is in one place: `isPublishedArticle()` in `src/lib/routes.ts`.
A journal entry is published only when it is a journal article **and** it
has an issue number.

Every consumer of the collection uses that rule, so an archived entry
cannot leak into a listing by accident:

| Consumer | Where |
| --- | --- |
| The article route | `src/pages/journal/issue/[issue]/[slug].astro` |
| The issue index and the journal index | `src/pages/journal/issue/[issue]/index.astro`, `src/pages/journal/index.astro` |
| The RSS feed | `src/pages/rss.xml.ts` |
| The author pages | `src/pages/author/[name].astro` |
| The homepage's journal cards | `src/pages/index.astro` |

The site's search does not exist yet — it comes with the discovery change
(#48) — and the rule it has to use is the same one, so that the archived
entries stay out of the search results as well.
