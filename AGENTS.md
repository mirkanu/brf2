## Agent handbook

The canonical BRF skill lives at `docs/agent-handbook/`. Sub-skills live under `docs/agent-handbook/skills/<name>/` (each with its own `SKILL.md` and optional `references/`). There is no `Skills/` directory at the repo root — edit the handbook path directly.

## Development

When starting the dev server, use background mode:

```
astro dev --background
```

Manage the background server with `astro dev stop`, `astro dev status`, and `astro dev logs`.

## Project routing index

Updated 2026-09-04. The project no longer keeps a `.planning/` directory; this file and `docs/agent-handbook/` are the canonical sources of project state. Issue and milestone state lives on GitHub (Issues and Milestones are the planning layer).

The project has an OpenSpec root at `openspec/`. `openspec/config.yaml`
carries the project context — the private-beta state, the deploy budget,
the rule that a body is never hand-edited to make the validator pass, the
cost gate on the model's tokens, and the fact that `brf/` and
`brf-site-migration/` beside this repository are predecessors kept as
reference. A change is proposed in `openspec/changes/<name>/` and grows
the spec in `openspec/specs/`. The OpenSpec skills are machine-wide:
`openspec-propose`, `openspec-apply-change`, `openspec-verify-change`
and the rest. `openspec` is at `/home/gsd/.npm-global/bin/openspec`.

### The current work — milestone #4, three planned changes

**Read this before starting anything.** The cutover milestone's twelve
issues are planned as three OpenSpec changes, in `openspec/changes/`. All
three are planned and validated; the first is applied and archived.

| Change | Issues | Depends on |
| --- | --- | --- |
| `publish-migrated-content` | #37, #38, #39, #46 | — (applied, PR #50, archived 2026-12-21) |
| `migrate-assets-to-r2` | #40, #42, #43, #44 | `publish-migrated-content` |
| `content-discovery` | #45, #47, #48, #19 | both of the above |

Apply them in that order. `openspec/changes/README.md` holds the dependency
map. To start the next one:

    openspec-apply-change migrate-assets-to-r2

The route shapes the first change settled are recorded in
`docs/agent-handbook/references/route-shapes.md`, one row per collection
entry, with its old URL and its URL now — the redirect map at cutover is
generated from it (`npm run route-shapes` regenerates it). `npm run
check:links` is the site's own link check. The behaviour it established is
the capability spec `openspec/specs/content-routing/spec.md`.

`STATUS.md` has the full picture, including the two dependencies that live
outside this repository: the old site must stay up for the asset change to
fetch 191 files from it, and the R2 bucket cannot be listed with the
vault's token, so assets are worked by known object name.

**The corpus pipeline — issue #7, the remaining ~409 bodies — is not part of
this.** It is deferred to the end of the cutover and needs its own costed
proposal and approval.

### Collections (`src/content.config.ts`)

| Collection | Loader pattern | Required fields | Collection-specific fields |
| --- | --- | --- | --- |
| `journal` | `src/content/journal/*.json` | base + `issueNumber`, `issueYear?`, `pdfLink?` | (none) |
| `journalIssues` | `src/content/journal-issues/*.json` | `issueNumber`, `coverImage` | `issueDate?`, `pdfUrl?`, `legacyPath?` |
| `conferences` | `src/content/conferences/*.json` | base + `year` | `venue?`, `subtitle?`, `theme?`, `dates?`, `description?` |
| `pages` | `src/content/pages/*.json` | base | (none — rendered as a content collection) |

Base schema (`src/content.config.ts`): `title`, `legacyPath`, `datePublished`, `authors[]`, `tags[]`, `rawCategories[]`, `primaryCategory?`, `section`. Articles with `section !== 'journal-article'` are excluded from journal routes.

### Routes

| Path | Source | Notes |
| --- | --- | --- |
| `/` | `src/pages/index.astro` | Hero + upcoming conference + latest journal + past conferences |
| `/about/`, `/beliefs/`, `/contact/`, `/donate/` | top-level pages | Static editorial |
| `/journal/` | `src/pages/journal/index.astro` | Issue grid (newest first) |
| `/journal/issue/issue-NN/` | `src/pages/journal/issue/[issue]/index.astro` | Articles in issue, sorted oldest first; JSON-LD `Article` w/ `hasPart` |
| `/journal/issue/issue-NN/[slug]/` | `src/pages/journal/issue/[issue]/[slug].astro` | Article body; JSON-LD `Article` w/ `encoding` if PDF present |
| `/author/[name]/` | `src/pages/author/[name].astro` | Author landing (slug = lowercase-hyphenated display name) |
| `/conferences/` | `src/pages/conferences/index.astro` | Upcoming + past by decade |
| `/conferences/[year]/` | `src/pages/conferences/[year].astro` | Year page, JSON-LD `Event` w/ parsed `startDate` |
| `/conferences/[...slug]/` | `src/pages/conferences/[...slug].astro` | Spread pages for non-year entries (reviews, group items) |
| `/conference-audio.xml` | `src/pages/conference-audio.xml.ts` | The conference audio: one season per conference year, the episode number set to the recording's place in that year |
| `/speeches/` | `src/pages/speeches.astro` | The feed and the podcast platforms |
| `/literature/`, `/literature/[slug]/` | `src/pages/literature/` | Literature collection |
| `/rss.xml` | `src/pages/rss.xml.ts` | Single RSS, two categories (journal / conferences) |
| `/sitemap-index.xml` + `/sitemap-N.xml` | `scratch/phase-2/gen-sitemaps.mjs` (postbuild) | Generated from `dist/` |
| `/404` | `src/pages/404.astro` | Friendly not-found |

Redirect rule (binding): redirects are only built **from `britishreformed.org` (Squarespace) → `brf2.pages.dev`**. No redirects are generated from `brf2.pages.dev` routes or `legacyPath` fields.

### Assets

- `src/assets/issue-covers/issue-NN.svg` — placeholder covers. Replace when real covers arrive.
- PDFs and audio live on Cloudflare R2, bucket `brf2-assets`: `pdfs/issues/issue-NN.pdf`,
  `pdfs/articles/{slug}.pdf`, `pdfs/conferences/{year}/BRF-{year}-Programme.pdf`,
  `images/conferences/{year}-{venue}.jpg` and
  `audio/conferences/{year}/{nn}-{title-slug}.mp3`. The key scheme, the scripts
  that write to the bucket and how to read its credentials are in
  `docs/agent-handbook/references/r2-and-assets.md`.
- Every conference recording is a `recordings[]` entry on its conference; there
  is no podcast collection. One feed, `/conference-audio.xml`, carries them all
  with a season per conference year and the episode number set to the
  recording's place in that year.

### Full-text pipeline

Journal article bodies are generated from the article's PDF on R2 by the
scripts in `docs/agent-handbook/skills/fulltext/scripts/`:

    extract.py  →  normalize.py  →  llm_pass.py  →  validate.py

Read `docs/agent-handbook/skills/fulltext/SKILL.md` before running or
changing any of them. Two things in there are load-bearing and easy to
get wrong:

- `extract.py` uses `pdftotext -bbox-layout` and the PDF's geometry to
  tell body prose, headings, footnotes, running heads, folios and
  columns apart. **`pdftotext -layout` must not be used for the body
  text** — on the two-column pages it interleaves the columns.
- The LLM pass uses `gpt-4o` and puts the instruction to begin at the
  first word *after* the text in the user message. Both choices are
  measured; see `references/recipe.md` and `references/open-issues.md`.

Requires `pdftotext` (`sudo apt-get install -y poppler-utils`) and
`OPENAI_API_KEY` in the environment (`secret run --` on this box).

The validator (`validate.py`) is what proves an article is shippable.
Its seven rules, and their severities, are in the SKILL.md.

### Launch state — pre-cutover (private beta)

`brf2.pages.dev` is **not** the live site and is not publicly indexed or shared. It is in private beta until phase 5 cutover. While in this state:

- **No redirects in or out of `brf2.pages.dev`.** Until launch, only `britishreformed.org → brf2.pages.dev` redirects matter (binding rule above).
- **Slug changes do not require 301s.** Renaming URLs (e.g. replacing `-amp-` with `-` in article slugs) is safe as a hard cut. Internal links pointing at old slugs must be updated directly in the source rather than relying on redirects.
- **Cosmetic-only changes can land without migration concerns.** Titles, slug spelling, layout, fonts — anything that does not affect R2/PDF/audio URLs — may change freely without preserving a back-compat path.

This rule is binding until phase 5. After cutover, slugs become load-bearing and redirects in both directions must be maintained.

### Build & deploy

- Build: `npm run build` (Astro 7 static). 696 pages, 0 errors. Postbuild script writes `dist/sitemap-index.xml`.
- Hosted on Cloudflare Pages (project: `brf2`, branch: `main`).

## Documentation

Full documentation: https://docs.astro.build

Consult these guides before working on related tasks:

- [Adding pages, dynamic routes, or middleware](https://docs.astro.build/en/guides/routing/)
- [Working with Astro components](https://docs.astro.build/en/basics/astro-components/)
- [Using React, Vue, Svelte, or other framework components](https://docs.astro.build/en/guides/framework-components/)
- [Adding or managing content](https://docs.astro.build/en/guides/content-collections/)
- [Adding styles or using Tailwind](https://docs.astro.build/en/guides/styling/)
- [Supporting multiple languages](https://docs.astro.build/en/guides/internationalization/)

### Cloudflare Pages preview URL pattern

Preview deploys are **not** keyed off the branch name. Each commit triggers a build that gets its own URL of the form:

`https://<first-8-chars-of-deployment-id>.brf2.pages.dev`

The deployment ID is unrelated to the commit SHA. Use the Cloudflare Pages API to find the latest preview URL for a given branch:

```sh
CF="https://api.cloudflare.com/client/v4"
ACC="$CLOUDFLARE_ACCOUNT_ID"
curl -s -H "Authorization: Bearer $CLOUDFLARE_API_TOKEN" \
  "$CF/accounts/$ACC/pages/projects/brf2/deployments?per_page=5" \
  | jq -r '.result[]
      | select(.environment=="preview" and (.latest_stage.status=="success"))
      | "\(.id[:8])  \(.created_on)  \(.url)"'
```

The first listed preview is the most recent. Never tell the user the preview URL is `<branch>.brf2.pages.dev` — that does not resolve.

### Deploys — `brf2.pages.dev` is not production, so deploy it freely

**`brf2.pages.dev` is not the live site.** `britishreformed.org` is still served by Squarespace and only moves to this site at cutover. A deploy of `brf2.pages.dev` therefore reaches no audience and changes nothing anyone is using: it is a development deployment, not a production one.

The rule that follows from that: **deploy to `brf2.pages.dev` immediately.** Commit, push, and let the build land as soon as the work is ready to look at — no preview-branch discipline, no waiting for a milestone to close, no separate approval for the deploy itself. The 500-per-month Cloudflare production budget is not a constraint here, because these are not production deploys in any sense that matters.

Two things this does **not** license:

- **Merging to `main` is still the operator's call.** A merge closes issues and lands a milestone; the operator decides when a milestone is done. Push freely, merge deliberately.
- **Cutover changes everything.** When `britishreformed.org` starts pointing here, `brf2.pages.dev` becomes the live site and this rule ends. From that point the approval contract applies to it like any other production deploy.
