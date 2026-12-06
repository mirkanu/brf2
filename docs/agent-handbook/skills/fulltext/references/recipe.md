# Full-text pipeline recipe

The verified recipe for turning a BRJ article PDF into a Markdown body.
Every step below was run on 2026-12-06; the numbers are from that run.

## The pipeline

```
extract.py  →  normalize.py  →  llm_pass.py  →  validate.py
```

Each stage is a separate script under
`docs/agent-handbook/skills/fulltext/scripts/`, and each can be run on
its own.

### 1. Extract

```sh
python3 docs/agent-handbook/skills/fulltext/scripts/extract.py --issue 1
```

Downloads the article's PDF from R2 and converts it with
`pdftotext -bbox-layout`, which gives the bounding box of every block.

The PDF's own geometry is what makes this reliable. The corpus spans four
decades of typesetting, and the plain-text output is ambiguous in ways
that cost real accuracy:

| What | How the geometry settles it |
| --- | --- |
| Running head | A block in the top 8% of the page that repeats across pages |
| Folio | A bare number in the bottom 10% of the page |
| Footnote | In the lower part of the page and set in a smaller type |
| Heading | A single line set in a larger type than the body prose |
| Two columns | Two clusters of blocks that do not overlap horizontally |

`pdftotext -layout` must **not** be used for the body text: on the
two-column pages (the correspondence sections especially) it renders the
columns side by side on the same physical line, which interleaves the
text and destroys the reading order.

Output, per article:

```
scratch/fulltext/raw/issue-NN/<slug>/pNNN.txt    the page's text
scratch/fulltext/raw/issue-NN/<slug>/pNNN.json   the page's structure
scratch/fulltext/raw/issue-NN/<slug>/meta.json   the summary
```

The JSON records each block's class (`body`, `heading`, `footnote`,
`head`, `folio`), its position, and the words set smaller than the body
type — the superscript footnote markers.

### 2. Normalize

```sh
python3 docs/agent-handbook/skills/fulltext/scripts/normalize.py --issue 1
```

Turns the structure into prose: headings become `##` markers, footnote
blocks become explicit `[^name]: text` definitions, superscript markers
are rewritten as `[^name]`, and words hyphenated across a line break are
rejoined.

Line wrapping is deliberately **not** undone here. The BRJ's indent
conventions differ between eras — the early issues indent the body prose
and set quotations *less* deep, while the later ones do the opposite — so
a mechanical re-flow corrupts some decades and fixes others. The LLM pass
rebuilds the paragraphs instead, with the whole article in view.

### 3. LLM pass

```sh
secret run -- python3 docs/agent-handbook/skills/fulltext/scripts/llm_pass.py --issue 1
```

Two pages per call. The model is asked to transcribe faithfully and to
repair the OCR damage.

**The instruction to begin at the first word goes *after* the text**, not
before it and not in the system prompt. The model continues from the end
of whatever it is given: with the text last, it begins part-way through
the source and stops early. Measured on the same 2-page slice
(2026-12-06):

| Placement | Characters returned of 4334 expected |
| --- | --- |
| Instruction before the text | 1064 |
| No instruction | 1436 |
| Instruction in the system prompt | 1385 |
| **Instruction after the text** | **4334** |

**`gpt-4o` is the model.** `gpt-4.1` was measured dropping a third of the
source on the same slice while still reporting `finish_reason: stop`
(622 completion tokens against gpt-4o's 1245). `gpt-5-mini` is not
usable from this account: the organisation is not verified for it.

The Anthropic key in the vault is out of credit ("Your credit balance is
too low", verified 2026-12-06), so the pass uses OpenAI.

Every slice is checked against the source afterwards. The check probes
the source at regular intervals down each page and compares the runs of
words against the model's output; a page whose probes do not survive is
reported and the article is re-run. This is what catches the silent
truncation the pipeline exists to prevent — a missing page is invisible
in the output but obvious to a reader.

### 4. Validate

```sh
python3 docs/agent-handbook/skills/fulltext/scripts/validate.py \
    src/content/journal/<slug>.md -v
```

The seven-rule checklist. Errors block; warnings are surfaced.

## Measured results — journal issue 1

| Article | Pages | Calls | Body | Result |
| --- | --- | --- | --- | --- |
| Calvinism and Preaching (1): Total Depravity | 5 | 3 | 9637 chars | clean |
| Who Was John Calvin? | 5 | 3 | 9737 chars | clean |
| Why Another Reformed Journal? | 3 | 2 | 5436 chars | clean |
| Why Another Reformed Journal? (2) | 8 | 4 | 14734 chars | clean |
| The Blessed Name "Jesus" | 1 | 1 | 1710 chars | 1 warning (no heading — the article has none) |

All five build, render their headings into the table of contents, and
carry their footnotes into the rendered page.

## Gotchas

- **`pdftotext` is not installed by default.** `sudo apt-get install
  -y poppler-utils`. These PDFs are born-digital; no OCR fallback is
  needed.
- **The early issues mark footnotes with an asterisk** and the scan has
  lost the anchor that pointed at them in the prose. The pipeline names
  them `[^asterisk-pN-M]` and places the marker at the end of the last
  paragraph of the page they were printed on.
- **The model invents footnote definitions** for pages that have none —
  "The footnote text is missing from the scan" turns up regularly. The
  assembler drops any definition with no matching marker in the prose.
- **`scratch/fulltext/` is gitignored.** The raw dumps and the PDFs are
  large and reproducible from R2.
