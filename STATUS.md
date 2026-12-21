# Project status — BRF2 Cloudflare Pages

## Start here — the second cutover change is applied, the last is waiting

**Milestone #4 on GitHub, "Cutover to britishreformed.org — closing the
migration gaps", is the current work.** Twelve issues, planned as three
OpenSpec changes. All three are planned and validated; the first two are
applied.

| Change | Issues | What it does | State |
| --- | --- | --- | --- |
| `publish-migrated-content` | #37, #38, #39, #46 | Makes already-migrated content reachable — the route helper, the Literature section, the ten unrouted pages, the blog's explicit exclusion | **Applied and merged** — PR #50, archived 2026-12-21; spec at `openspec/specs/content-routing/spec.md` |
| `migrate-assets-to-r2` | #40, #42, #43, #44 | Everything off Squarespace — the article PDFs, the conference audio, the 2012/2014 conferences, one season-per-year feed | **Applied** — branch `feat/migrate-assets-to-r2`, not merged yet |
| `content-discovery` | #45, #47, #48, #19 | 140 topic pages, search over all 426 articles, the outbound links | Planned |

**Apply them in that order.** The second and third build on the route shapes
the first settles. `openspec/changes/README.md` holds the dependency map,
and each change's `design.md` says what it depends on.

To start the last one, in a fresh session in this directory:

    openspec-apply-change content-discovery

Then, one change at a time, and only when you ask for it:

    openspec-verify-change migrate-assets-to-r2
    openspec-archive-change migrate-assets-to-r2

**Do not start with the corpus pipeline.** The remaining ~409 article bodies
are issue #7, which is deferred to the very end and is a costed batch that
needs its own approval.

### The one thing to read before touching the assets

`openspec/config.yaml` forbids building redirects while the site is in
private beta. That is why the redirect map (#49) is not in any of the three
changes: it is cutover-time work, generated from the route shapes these
changes settle. The handover between them is a route-shape record, which is
task 5.3, 7.3 and 5.3 in the three changes respectively.

### Two dependencies that were outside the repository

- **The old site had to stay up** while the asset change ran: it fetched
  147 files from `britishreformed.org` — the conference audio of thirteen
  conferences and the article PDFs that were still there — and they exist
  nowhere else. They are all on R2 now, and nothing the site serves is read
  from the old site any more.
- **The R2 bucket could not be listed** with the vault's
  `CLOUDFLARE_API_TOKEN`; it returns an authentication error for the R2
  API. The R2 key pair in the vault's `psalter` project can list it and
  write to it: `secret --profile psalter run -- python3
  scripts/migration/verify_assets.py`. The handbook's `r2-and-assets.md`
  records the key scheme and the scripts.

## Live state — 2026-12-21

- **Live URL**: https://brf2.pages.dev (`main`, commit `978bedf` — PR #50
  merged). This is **not** the production site: `britishreformed.org` is
  still served by Squarespace. A deploy of `brf2.pages.dev` reaches nobody,
  so deploys to it happen immediately without a separate approval.
- **Build**: 641 pages, 0 errors; `npm run check:links` passes — every
  internal link resolves, and the 275 links to PDFs that the old site served
  are gone with the migration.
- **Content**: 426 journal articles, **63 with a full-text body** — the
  complete first seven journal issues plus the earlier pilot bodies. Every
  article PDF is on R2 and every body that links one links R2.
  363 are still one-line placeholders.
- **Published by PR #50**: the route helper and every route shape it
  settled, the Literature section (ten books with covers, author names and
  CPRC store links, plus the 23 News Alert photocopies with their first
  pages as covers), the eight migrated pages that needed routes, and the
  blog's explicit exclusion.
- **Open follow-ups raised**: #51 (the Translations page) and #52 (the
  Issues, Authors & Topics page) — both migrated poorly because
  Squarespace could only present tags.

## What is live

The site runs the complete journal archive, the conference archive and the
literature section, with the journal article template, the table of
contents, the reading-progress bar, the footnote popups, the scripture
popups, and the dark/light/auto theme toggle.

Every conference from 1990 to 2024 has a page, and every conference from
1992 to 2024 carries its own audio on that page. The audio is published as
one feed, `/conference-audio.xml`, with a season for each conference year
and the episode number set to the recording's place in that year.

Journal issues 1 to 7 are published with real bodies. Spot check:
https://brf2.pages.dev/journal/issue/issue-07/category-arminianism-the-road-to-rome/

## The full-text pipeline

The pipeline is in the repo and runnable from a clean checkout:

    extract.py  →  normalize.py  →  llm_pass.py  →  validate.py

under `docs/agent-handbook/skills/fulltext/scripts/`. It was delivered as
PR #22, and the bodies for journal issues 1 to 7 were generated with it
and merged (PRs #22, #24, #25, #26, #33).

Read `docs/agent-handbook/skills/fulltext/SKILL.md` before running or
changing it. Two choices in it are load-bearing and easy to get wrong:

- `extract.py` reads the PDF's geometry with `pdftotext -bbox-layout`.
  `pdftotext -layout` must not be used for the body text — it interleaves
  the two-column pages.
- The LLM pass puts the instruction to begin at the first word *after*
  the text in the user message. This is measured; see
  `references/recipe.md`.

### The pipeline cannot run yet — no key

The pass defaults to the Anthropic path and reads `BRF2_ANTHROPIC_API_KEY`.
The OpenAI path reads `BRF2_OPENAI_API_KEY`. **Neither exists in the
vault.** They are named after this project on purpose: on 2026-12-13 the
pipeline called `gpt-4o` through a shared key belonging to another
project, and that project's balance went to zero because of it. The pass
now fails with a clear message rather than borrowing a key.

## Known blockers

- **363 of the 426 articles are still placeholders.** This is the
  remaining bulk of issue #7. It is deferred until the project's own
  model key exists, and it is a costed batch that needs an estimate and
  explicit approval before it runs.
- **One validator error remains**, pre-existing since #22:
  `articles-category-luther-concerning-rebaptism.md` ends mid-sentence
  (rule 3). A body is never hand-edited to make the validator pass, so
  this is fixed by re-running the pipeline for that article — which needs
  the key above.
- **69 articles have no `pdfLink`** and therefore no source PDF in the
  collection. Their PDFs need locating before they can go through the
  pipeline; one of them, the Baptism pamphlet, is no longer on the old
  site in any form.
- **iOS Safari's bottom URL-bar tint** (issues #10 and #11) is a
  cosmetic band of the wrong colour under the floating toolbar on
  article pages. Work was paused on it; it is not a blocker.
- **The Auto icon on the theme toggle is unclear** (issue #2). The
  mobile-toggle bug in the same issue was fixed and merged as #23.

## Where the planning state lives

Issue and milestone state is on GitHub — milestone #4 for the cutover work.
The OpenSpec root is at `openspec/`, and the three planned changes for
milestone #4 are in `openspec/changes/`, each with a proposal, a spec delta,
a design and tasks. `openspec/changes/README.md` holds the dependency map
between them, and the section at the top of this file says which to apply
first.

The corpus pipeline — issue #7, the remaining ~409 article bodies — is
deliberately not planned here. It is deferred to the end of the cutover and
needs its own costed proposal and approval.
