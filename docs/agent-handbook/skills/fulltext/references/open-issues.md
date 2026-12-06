# Full-text pipeline — known failure modes

Each entry is a failure that has actually occurred, with what it looks
like and what to do about it. Dates are when it was found.

## The model begins part-way through the source

**Looks like:** the body starts mid-sentence, or the article stops
several paragraphs in. The model's output is a fraction of the input's
length, and `finish_reason` is `stop` — there is no error, no warning,
nothing to suggest the reply is short.

**Cause:** the model continues from the end of whatever it is given. If
the text it is given is the last thing in the message, it starts its
reply from the end of that text.

**Fix:** put the instruction to begin at the first word **after** the
text, in the user message. See `recipe.md` for the measurements.

## The model drops a third of a slice

**Looks like:** the article is missing a page, or a run of paragraphs.
The reply is `finish_reason: stop` and well under the output limit.

**Cause:** measured with `gpt-4.1` on a 2-page slice — 622 completion
tokens against `gpt-4o`'s 1245 for the same input, with the same prompt
and the same input.

**Fix:** use `gpt-4o`. If a model is swapped in, re-measure on the same
slice before trusting it.

## The model compresses instead of transcribing

**Looks like:** a page's content is present but summarised — the right
ideas, half the words.

**Cause:** too much in one call. At three pages per call the model began
compressing; two pages holds.

**Fix:** `PAGES_PER_CALL = 2`. The coverage check catches it, but only
after the call is made.

## A page is missing from the output

**Looks like:** the article stops at a page boundary, or jumps.

**Fix:** the coverage check in `llm_pass.py` probes the source at
regular intervals down each page and compares the runs of words against
the output. A page whose probes do not survive is reported and the
article is re-run (up to `MAX_ATTEMPTS`, three).

**A false positive is possible:** the model repairs OCR damage, so a
probe containing a damaged word will not match verbatim. The check
compares runs of words with punctuation and case stripped, and only
reports a page when fewer than 60% of its probes survive.

## The model invents a footnote definition

**Looks like:** a body ends with `[^1]: The footnote text is missing
from the scan.` — or a bare `[^3]: *`.

**Cause:** the model is asked to copy the definitions and has none to
copy for that page, so it writes a placeholder.

**Fix:** the assembler drops any definition that says it has no
definition, and any definition whose marker does not appear in the
prose. The validator's rule 2 then checks the remaining pairings.

## A footnote's marker is missing from the prose

**Looks like:** `rule 2 [error] orphan footnote markers (no def):
['asterisk-p1-1']`.

**Cause:** the early issues mark their footnotes with an asterisk, and
the scan has lost the anchor that pointed at them in the prose.

**Fix:** the pipeline names those `[^asterisk-pN-M]` and the assembler
places the marker at the end of the last paragraph before the
definition — which is the paragraph the footnote belongs to.

## The definition lands in the middle of the prose

**Looks like:** a footnote's text appears between two paragraphs of the
article.

**Cause:** the model does not always put the definitions at the end.

**Fix:** the assembler walks the output and separates the definitions
from the prose wherever they appear, then puts the definitions at the
end of the article.

## A folio is mistaken for a footnote marker

**Looks like:** the page number ends up in the article's body.

**Cause:** both are a bare number on a line.

**Fix:** the extractor decides by position — a folio is in the bottom 10%
of the page — not by shape.

## Two-column pages come out interleaved

**Looks like:** the article's paragraphs are mixed with each other, and
sentences run into one another.

**Cause:** `pdftotext -layout` renders the two columns side by side on
the same physical line.

**Fix:** the extractor uses `pdftotext -bbox-layout` and orders the
blocks by column, then by position within the column.

## `pdftotext` is missing

**Looks like:** `FileNotFoundError` from the extractor.

**Fix:** `sudo apt-get install -y poppler-utils`. These PDFs are
born-digital, so OCR fallback is not needed.

## The Anthropic key is out of credit

**Looks like:** `Your credit balance is too low to access the Anthropic
API` (verified 2026-12-06).

**Fix:** the pass uses the OpenAI API. `FULLTEXT_MODEL` overrides the
model; `OPENAI_API_KEY` must be in the environment — on this box,
`secret run -- <command>`.
