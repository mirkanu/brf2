# Migrated pages — the triage

Ten pages in the `pages` collection had their content migrated but no
route: every one of them was a 404. This is the record of what was decided
for each, and why.

The rule applied was the one in the change's design: a page whose content
a dedicated route already carries is **folded in** — its content is carried
across and no duplicate route publishes it — and a page with content of its
own **gets its own route**.

## The ten pages

| Page | Old URL | Decision | Now at |
| --- | --- | --- | --- |
| Translations | `/translations` | Own route | `/translations/` |
| Issues, Authors & Topics | `/journal/issues-authors-topics` | Own route | `/journal/issues-authors-topics/` |
| Books & Pamphlets | `/books-pamphlets` | Own route | `/books-pamphlets/` |
| BRJ Articles | `/brj-articles` | Own route | `/brj-articles/` |
| Conference Speeches | `/speeches` | Own route | `/speeches/` |
| Membership & Subscriptions | `/membership` | Own route | `/membership/` |
| About the Journal | `/journal/about` | Own route | `/journal/about/` |
| Subscribe | `/journal/subscribe` | Own route | `/journal/subscribe/` |
| About Us | `/about-us` | Folded into `/about/` | `/about/#aims-objectives` |
| Doctrinal Basis | `/doctrinal-basis` | Folded into `/about/` | `/about/#doctrinal-basis` |

### Folded

- **About Us** carried the Fellowship's *Aims & Objectives* — four points
  that had no equivalent on the new site. They are now the first section of
  `/about/`, carried across word for word, with their links repointed at
  `/about/#doctrinal-basis`, `/journal/` and `/conferences/`.
- **Doctrinal Basis** is already a section of `/about/`, in fuller form
  than the migrated page held. Publishing it twice would give the same
  words two URLs, so it is folded in rather than routed.

The old `/contact` page is a third fold: `/contact/` already existed with
the role addresses, and the old page's list of people — the Webmaster, the
General Council Chairman, the Secretary, the Treasurer, the Journal Editor
and the Conference Secretary, with their direct addresses — is now carried
on `/contact/` under "Who to contact".

### Their own routes

Each of the other eight pages has content that nothing else on the site
carries, so each has a route of its own. The bodies live in the `pages`
collection and are loaded by the `pagesBodies` collection; the route files
are thin and share `src/components/MigratedPage.astro`.

Two of them generate part of their content from the data rather than
carrying it in the body:

- `/journal/issues-authors-topics/` — the issue links in the body are
  repointed at the issue routes, the topic list is carried as text (topic
  routes arrive with the discovery change), and the author list is
  generated from the articles themselves, linking to each author's page.
- `/translations/` — the book and pamphlet list is the migrated body; the
  list of translated articles is generated from the language tags the
  articles carry.

## The pages that are not part of the ten

| Page | Old URL | Why it is not published |
| --- | --- | --- |
| Search | `/search-` | Search belongs to the discovery change (#48), which builds the topic and search routes this change settles. The page is a note about the old site's Google search box and has nothing to publish. |
| Editor's Blog | `/blog` | The blog is unpublished by decision (see `docs/agent-handbook/references/route-shapes.md`). A landing page for an archive nothing links to would be a dead end. |
| Membership & Subscriptions (OLD) | `/membership-old` | Superseded by `/membership/`. Its cheque-payment addresses are out of date, so the content stays in the repository as history and is not published. |

## Redirect targets

The redirect map is cutover-time work (issue #49), and it is generated from
the route shapes recorded in `route-shapes.md`. The two folded pages —
`/about-us` and `/doctrinal-basis` — point at their anchors on `/about/`;
the other eight point at their own routes.
