---
name: fulltext
description: Extract full-text Markdown bodies for British Reformed Journal articles from PDFs, repair OCR damage, run the LLM pass to rebuild paragraphs and footnotes, and validate every article against the full-text checklist. Use when adding, fixing, or auditing the body of any article in src/content/journal/, when running the full-text pipeline over a new issue, or when checking that an article passes the seven checks (headings, footnote parity, no truncation, scripture ranges, author names, JSON-LD, typography). Scripts live alongside this SKILL.md and are runnable from the repo root.
---

# fulltext

Turn journal article PDFs into Markdown bodies that pass the seven
full-text checks. The pipeline has four stages, and the validator
(`validate.py`) is what proves an article is shippable.

## When to use

- A `src/content/journal/<slug>.md` has a one-line placeholder body and
  the underlying PDF exists (R2 or otherwise).
- You need to verify whether an existing substantive body passes the
  checklist.
- You are processing a new journal issue end-to-end.
- A new failure mode appears in `validate.py` output and you need to
  reproduce/fix it.

## Pipeline stages

1. **Extract.** `scripts/extract.py`. Downloads the PDF from R2 and
   converts it with `pdftotext -bbox-layout`, so the page furniture,
   the footnotes, the headings and the columns are told apart by the
   PDF's own geometry rather than by guesswork. One page per file in
   `scratch/fulltext/raw/issue-NN/<slug>/pNNN.{txt,json}`.
   The journal prints several articles on the same page, so the
   extractor also decides **which blocks belong to the article** —
   that is `scripts/ownership.py`, and it is load-bearing.
2. **Normalize.** `scripts/normalize.py`. Headings become `##` markers,
   footnotes become explicit `[^name]: text` definitions, superscript
   markers are rewritten, and words hyphenated across a line break are
   rejoined. Output: `scratch/fulltext/normalized/issue-NN/<slug>.txt`.
3. **LLM pass.** `scripts/llm_pass.py`. Rebuilds the paragraphs, repairs
   the OCR damage, and pairs the footnotes. Two pages per call; every
   slice is checked against the source afterwards.
4. **Validate.** `scripts/validate.py src/content/journal/<slug>.md` —
   mechanical check against the seven-rule checklist below.

## Requirements

- `pdftotext` — `sudo apt-get install -y poppler-utils`. These PDFs are
  born-digital, so no OCR fallback is needed.
- `BRF2_ANTHROPIC_API_KEY` in the environment — on this box, `secret run --` from this checkout, which injects this project's vault. That is the default provider (Anthropic messages API, `claude-sonnet-5-5`). **It does not exist yet**, and the pass fails with that name rather than borrowing another project's key. The shared Anthropic key was removed on 2026-12-16: its owner had granted permission for prc only, and this pipeline is not prc.
- `BRF2_OPENAI_API_KEY` for the OpenAI path (`FULLTEXT_PROVIDER=openai`). It does not exist in the vault yet either, and it must: this project's transcription must never run against a key that belongs to another project (2026-12-13).
  Create both keys in this project's own Doppler project (`brf2`), one key per provider.

## Seven-rule checklist

A full-text article is shippable when `validate.py --strict` exits 0.
Each rule has a validator check and a default severity:

| # | Rule | Default severity |
| --- | --- | --- |
| 1 | Headings present (`h2`/`h3` derived from layout) | warning |
| 2 | Footnote markers ↔ definitions parity (no orphans either side) | **error** |
| 3 | No mid-sentence truncation, body ends with terminal punctuation | **error** |
| 4 | Scripture refs in canonical ranges (e.g. `Rom. 8:28–39`) | warning |
| 5 | Author names canonical (no "Dr." / stray initials) | warning |
| 6 | JSON-LD host page renders without warnings | warning |
| 7 | Reading-time spacing / typography intact | warning |

Errors block; warnings are surfaced but allowed through. Override with
`--strict` (warnings also block) or `--lenient` (errors become warnings).

Rule 3 checks the prose, not the trailing block of footnote definitions:
a body that ends `[^1]: Some citation` has ended properly even though
the citation has no full stop.

## Quick start

```sh
# One issue, end to end.
python3 docs/agent-handbook/skills/fulltext/scripts/extract.py --issue 1
python3 docs/agent-handbook/skills/fulltext/scripts/normalize.py --issue 1
secret run -- python3 docs/agent-handbook/skills/fulltext/scripts/llm_pass.py --issue 1
python3 docs/agent-handbook/skills/fulltext/scripts/validate.py \
    src/content/journal/*.md --summary

# One article.
python3 docs/agent-handbook/skills/fulltext/scripts/extract.py --slug <slug>
python3 docs/agent-handbook/skills/fulltext/scripts/normalize.py --slug <slug>
secret run -- python3 docs/agent-handbook/skills/fulltext/scripts/llm_pass.py --slug <slug>
python3 docs/agent-handbook/skills/fulltext/scripts/validate.py \
    src/content/journal/<slug>.md -v

# Check the pipeline's wiring without calling the model.
python3 docs/agent-handbook/skills/fulltext/scripts/llm_pass.py --slug <slug> --dry-run
```

## Shared pages — the rule that catches everyone

The BRJ prints several articles on one page, and a reprint resumes many
pages later on a page shared with two others:

    journal page 32
      - the tail of "The Work of the Measbro Dyke Congregation"
      - "SIN AND ITS CONSEQUENCES [Continued from page 1]"
      - "THE COVENANT OF GRACE [Continued from page 27]"

An article's own PDF from R2 carries all three. The journal's own
furniture says what belongs where — `[Continued on page N]` at the foot
of an article's last page, `[Continued from page N]` as a heading —
and `scripts/ownership.py` reads it:

- the text before the first continued heading on a page belongs to the
  article that ran onto that page;
- the text under a continued heading belongs to the article that ran on
  the page the heading names;
- an article's own pages are a run of consecutive journal page numbers,
  and a page that breaks the run belongs to another article.

Where an article's continuation page is not in its own PDF at all, the
page is taken from the issue PDF and trimmed the same way.

## Files

- `scripts/extract.py` — PDF to structured text, using the PDF geometry.
- `scripts/ownership.py` — which blocks on a page belong to the article.
- `scripts/normalize.py` — headings, footnote definitions, markers,
  de-hyphenation.
- `scripts/llm_pass.py` — the LLM driver, the coverage check and the
  assembler.
- `scripts/typography.py` — scripture ranges in en dashes, shared by the
  pass and the validator.
- `scripts/validate.py` — the seven-rule checklist.
- `references/recipe.md` — the verified recipe, with the measurements
  behind each choice.
- `references/open-issues.md` — the failure modes, what they look like
  and what to do about them.

## Read before changing the pipeline

`references/open-issues.md` records the failures that have already
happened. The two that bite hardest:

- The instruction to begin at the first word must come **after** the
  text in the user message. The model continues from the end of what it
  is given.
- `gpt-4o` is the model. `gpt-4.1` dropped a third of a slice while
  still reporting `finish_reason: stop`.

## Out of scope

- R2 PDF hosting wiring.
- Search/grep over full-text bodies.
- PDF reader overlay / annotation.
- Slug or section-schema changes.
