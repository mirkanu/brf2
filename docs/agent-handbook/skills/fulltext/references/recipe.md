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

**Whose text is it?** The journal prints several articles on one page,
so the extractor also decides which blocks belong to the article being
extracted. It uses the journal's own furniture:

| The journal prints | The extractor reads it as |
| --- | --- |
| `[Continued on page N]` at the foot of an article's last page | the article resumes on page N |
| `[Continued from page N]` as a heading | the text under it is the article that ran on page N |
| a run of consecutive journal page numbers | the article's own pages |
| a page number that breaks the run | another article's page |

Where the article's continuation page is not in the article's own PDF,
the page is taken from the issue PDF. The issue PDF is downloaded once
per issue and cached in `scratch/fulltext/raw/issue-NN/_issue/`; the
journal page number of every page comes from it, because the reprints
carry the page numbers of the journal they were taken from.

Output, per article:

```
scratch/fulltext/raw/issue-NN/<slug>/pNNN.txt    the page's text
scratch/fulltext/raw/issue-NN/<slug>/pNNN.json   the page's structure
scratch/fulltext/raw/issue-NN/<slug>/meta.json   the summary
```

The JSON records each block's class (`body`, `heading`, `footnote`,
`head`, `folio`), its position, and the words set smaller than the body
type — the superscript footnote markers. `meta.json` records the pages
kept and, in `notes`, the decision taken for each page.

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

**The instruction also says that the text may begin in the middle of a
sentence.** A page that carries on from the page before it begins with
the tail of a sentence, and the model reads those words as words it has
already transcribed and begins at the first sentence that stands whole.
Measured on page 24 of "The Inspiration of Scripture" (2026-12-13): the
model returned 433 of 1030 characters, every attempt, and the article's
conclusion lost its first paragraph. With the sentence named in the
instruction the same page returned 986 of 1030 characters. The
instruction is now:

> Transcribe the text above exactly, from its very first word to its
> very last word. The text may begin in the middle of a sentence, because
> the sentence began on an earlier page; transcribe those words as they
> stand, and do not leave anything out.

**`gpt-4o` is the model.** `gpt-4.1` was measured dropping a third of the
source on the same slice while still reporting `finish_reason: stop`
(622 completion tokens against gpt-4o's 1245). `gpt-5-mini` is not
usable from this account: the organisation is not verified for it.

**The provider can be changed: `FULLTEXT_PROVIDER=anthropic`.** The
OpenAI account ran out of credit on 2026-12-13 (`credit_balance_exhausted`,
"You have no credits remaining"), so the pass was measured against the
Anthropic messages API. On the same 2-page slice, `claude-sonnet-5-5`
returned 4476 characters against the source's 4446 and began at the
first word — the whole slice, transcribed. The key is this project's own,
`BRF2_ANTHROPIC_API_KEY`, in the `brf2` Doppler project. It does not exist
yet: the shared key this used to fall back to was removed on 2026-12-16,
because its owner had granted permission for prc only, and the pass now
fails with the name of the key it needs instead of borrowing one.
`ANTHROPIC_MODEL` overrides the model.

The Anthropic model echoes the `<<<PAGE ...>>>` marker it is given, so
the instruction asks it not to, and the assembler drops the marker if it
appears anyway.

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

Run 2026-12-12, after the ownership rules were added.

| Article | Pages | Calls | Body | Result |
| --- | --- | --- | --- | --- |
| Calvinism and Preaching (1): Total Depravity | 5 | 3 | 9639 chars | clean |
| Who Was John Calvin? | 5 | 3 | 9739 chars | clean |
| Why Another Reformed Journal? | 3 | 2 | 4840 chars | 1 warning (no heading — the article has none) |
| Why Another Reformed Journal? (2) | 8 | 4 | 14740 chars | clean |
| The Blessed Name "Jesus" | 1 | 1 | 1710 chars | 1 warning (no heading — the article has none) |

## Measured results — journal issue 2

Run 2026-12-12. Every article here is a reprint, and three of them
share journal page 32.

| Article | Pages | Calls | Body | Result |
| --- | --- | --- | --- | --- |
| Sin and Its Consequences | 2 | 1 | 1995 chars | 1 warning (no heading) |
| Who Was John Knox? | 5 | 3 | 8819 chars | clean |
| Calvinism and Preaching (2): Unconditional Election | 6 | 3 | 10552 chars | 1 warning (no heading) |
| Westminster Confession of Faith Ch. 2 | 7 | 4 | 12995 chars | clean |
| The Development of the Covenant of Grace (1) | 8 | 4 | 14506 chars | clean |
| The Work of the Measbro Dyke Congregation in Barnsley | 5 | 3 | 8051 chars | clean |

Without the ownership rules these bodies were 40% longer: they carried
the neighbouring articles' text off the shared page.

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
