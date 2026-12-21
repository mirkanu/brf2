# Design

## Context

See `proposal.md` — Why.

### Where this change sits in the sequence

This is the **first** of three changes that cover milestone #4. It has no dependencies.

| Change | Issues | Depends on |
| --- | --- | --- |
| `publish-migrated-content` | #37, #38, #39, #46 | — |
| `migrate-assets-to-r2` | #40, #42, #43, #44 | `publish-migrated-content` |
| `content-discovery` | #45, #47, #48, #19 (link half) | `publish-migrated-content`, `migrate-assets-to-r2` |

The two later changes need the route shapes settled here: the asset change attaches the conference audio to conference pages whose shape this change fixes, and the discovery change builds topic and search routes over the same shapes.

### The audit that prompted this found four separate mistakes, all of which present as "the content is there, the site cannot show it":

| Symptom | Cause |
| --- | --- |
| Homepage journal cards 404 | `ArticleCard` builds `/${collection}/${id}`, but journal articles are routed by issue |
| Literature says "No literature entries yet" | Ten entries carry `section: "journal-article"`; both literature routes filter on `section === 'literature'` |
| Ten static pages 404 | Only `home` has a route; the `pages` collection has no catch-all |
| The blog is unreachable | Correct today — the decision is to keep it that way, but the exclusion has to be explicit |

## Goals / Non-Goals

**Goals**

- One place knows how a collection entry is addressed.
- Every listing on the site has no dead links.
- The route shapes are settled, because the redirect map is generated from them.

**Non-Goals**

- Deciding what the topic URLs will look like — that is the discovery change, and it builds on the shapes settled here.
- Moving any assets — the asset migration change.
- Publishing the blog.

## Decisions

### A route helper in `src/lib/`, not a prop threaded through every call site

`ArticleCard` takes an optional `href` today, which means every caller can get it wrong — and `src/pages/index.astro` did. The alternative is a helper that takes a collection entry and returns its URL.

**Chosen:** a helper in `src/lib/`, used by `ArticleCard` and by the literature and conference cards.

**Rejected:** threading `href` through every call site. It keeps the decision at each call site, which is where the bug came from, and there are four callers of the journal card alone.

**Rejected:** a `url` field on each content entry, computed at build time by a migration script. It would make the URL queryable, but it duplicates the issue number and the slug into two places that can disagree, and every route change then needs a content migration.

### The literature entries move by `section`, and stay in the `journal` collection

Ten entries with `/literature/...` legacy paths sit in `src/content/journal/`. They could move to a new collection, or stay and be marked.

**Chosen:** stay where they are, with `section: "literature"`.

**Rejected:** a new `literature` collection. It is the tidier shape, but the entries have no `issueNumber`, and the journal article route keys on `issueNumber` — so the collection boundary is doing no work here. Changing the collection means rewriting the ten files' paths and every import that touches them, for no behavioural gain. The `section` field already exists and is already the discriminator both routes use.

### `section` is set on the ten entries, and the journal route keeps its own filter

The journal article route filters on `section === 'journal-article'` and skips entries with no issue number. Both filters stay.

**Chosen:** set `section: "literature"` on the ten entries. They then fail the journal route's `section` check *and* its `issueNum == null` check, so they cannot appear under a journal issue even if one were created for them.

**Rejected:** relying on the `issueNum == null` check alone. It works today, but a future entry with an issue number and a literature `legacyPath` would then be published twice.

### The blog is unpublished by explicit exclusion, not by accident

The blog posts currently have no route because they have no issue number. That is the right outcome, but it is an accident of missing data, not a decision — and the RSS feed and the search index both enumerate the journal collection wholesale, so they could pick them up.

**Chosen:** make the exclusion explicit where each consumer enumerates the collection. The RSS feed and the search index filter on the same rule the article route uses: it has an issue number and it is a journal article.

### The News Alert photocopies are mirrored to R2, with the Drive folder kept as a reference

The old page promises photocopies and links a Google Drive folder. Mirroring to R2 removes a third-party dependency from the cutover.

**Chosen:** download the folder to R2, link the R2 objects from the page, and keep the Drive folder in the body as a secondary reference so nothing is lost if R2 needs re-seeding.

### The unrouted pages are triaged individually, not uniformly

Ten pages, three different answers. `/about/` already exists and covers the old `/about-us`; `/contact/` is a superset of the old contact page. The rest need routes.

**Chosen:** triage per page. Pages already covered by a dedicated route get folded in, with their content carried across and a note on the old page's status. Pages with real content of their own get a route.

**Rejected:** a catch-all `/[...slug].astro` over the `pages` collection. It would publish all ten at once, including the two that duplicate `/about/` and `/contact/`, and it would publish pages whose content is a link farm of old URLs.

## Risks / Trade-offs

- **A route helper can drift from the routes.** A helper that builds a URL is a second source of truth next to the route files. → Mitigation: the helper is the only place that builds URLs, and the acceptance check is a link crawl over every built page, not a unit test of the helper.

- **Changing `section` on ten entries could affect other consumers.** The RSS feed and the search index both read the collection. → Mitigation: the acceptance check confirms the ten appear under `/literature/` and do not appear in the feed or the journal index.

- **Folding the old `/about-us` content into `/about/` loses the old page's own wording.** → Mitigation: the content is carried across verbatim, and the redirect map records the old path.

- **`Free Will?` may not belong to issue 11.** The old site's path says issue 11, but that is a scrape artefact, not an editorial decision. → Mitigation: check the old page's issue listing before setting the number; if it does not belong to an issue, it joins the archived-not-published set instead.

## Migration Plan

Every step is a single commit with its issue number. The change is applied in order; each step is independently reversible.

1. The route helper, and `ArticleCard` using it — the homepage 404s go first, because they are visible on the live site now.
2. The literature `section` values, and the literature index and detail routes.
3. The ten static page routes, with the per-page triage.
4. The explicit exclusions for the blog and `Editorial: On Controversy`, in the RSS feed and the search index.
5. `Free Will?` and `Editorial: On Controversy` settled.
6. The conference index's `year: 0` filter.
7. The News Alert mirror to R2.

**Rollback:** every commit is independent, and the content changes are a `section` value and one `issueNumber`. Reverting any single commit restores the previous state without touching the others.

## Open Questions

None. The open questions in the tracker issues — which pages are superseded, whether `Editorial: On Controversy` is published — are resolved within this change's tasks, and neither changes the approach or the spec.
