# Project status — BRF2 Cloudflare Pages

## Live state — 2026-12-18

- **Live URL**: https://brf2.pages.dev (production, `main`, commit `607db6c`)
- **Build**: 696 pages, 0 errors; Cloudflare Pages build succeeded on the
  merged commit
- **Content**: 426 journal articles, **63 with a full-text body** — the
  complete first seven journal issues plus the earlier pilot bodies.
  363 are still one-line placeholders.

## What is live

The site runs the complete journal archive, the conference archive, the
podcast archive and the literature section, with the journal article
template, the table of contents, the reading-progress bar, the footnote
popups, the scripture popups, and the dark/light/auto theme toggle.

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
  pipeline.
- **iOS Safari's bottom URL-bar tint** (issues #10 and #11) is a
  cosmetic band of the wrong colour under the floating toolbar on
  article pages. Work was paused on it; it is not a blocker.
- **The Auto icon on the theme toggle is unclear** (issue #2). The
  mobile-toggle bug in the same issue was fixed and merged as #23.

## Where the planning state lives

Issue and milestone state is on GitHub. The OpenSpec root is at
`openspec/`; `openspec/changes/` is empty, so no proposal has been
written yet. The natural first proposal is the corpus pipeline, whose
M1–M6 plan currently lives in the body of issue #7.
