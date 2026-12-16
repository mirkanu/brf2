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

## The model drops the first paragraph of a page

**Looks like:** a page's first paragraph is missing from the body, and
the page's coverage check fails every time.

**Cause:** a page that carries on from the page before it begins with
the tail of a sentence. The model reads those words as words it has
already transcribed — the slice before it ended there — and begins at
the first sentence that stands whole.

**Fix:** the instruction says that the text may begin in the middle of
a sentence, and that those words are to be transcribed as they stand.
Measured 2026-12-13: page 24 of "The Inspiration of Scripture" returned
433 of 1030 characters every attempt without the sentence in the
instruction, and 986 of 1030 with it.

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

## Two columns come out interleaved

**Looks like:** the article's text reads "wished to have it. Moreover,
we / Thank you for so kindly sending" — two columns woven together — or
the paragraphs are mixed with each other and sentences run into one
another.

**Cause:** two faults. `pdftotext -layout` renders the two columns side
by side on the same physical line. And `pdftotext -bbox-layout` sometimes
gathers both columns into one *block*, because the lines are close enough
together, so the block's lines alternate between the columns.

**Fix:** the extractor uses `pdftotext -bbox-layout` and orders the
blocks by column, then by position within the column. A block that
gathered two columns is split into its lanes by the left edges of its
lines, and a line that carries both columns' words is cut at the
gutter. Where a page carries a full-width section above the columns,
that section comes first.

**When every line of the block opens with the same word.** Some pages
are merged so thoroughly that every line of the block begins with the
left column's first word, and the lines carry no sign of the columns
at all. The words carry it: each column's lines start at the column's
margin, so the words start there again and again. The two margins are
the places where the most words begin, and the gutter is the second of
them. A word belongs to the column it *ends* in — the tail of a
hyphenated word hangs into the gutter and ends in the right column.

**The other half of the fault is the article's own PDF.** The
per-article PDFs on R2 are re-rendered at A4 with their own line breaks,
and the issue PDFs are the journal's own pages. The two do not agree line
for line, so the pages are matched by their words, not by exact text.

## The article carries its neighbours' text

**Looks like:** the body changes subject half way through. A paragraph
about a congregation's building sits in the middle of an article about
the covenant of grace, and the article ends with a sentence that belongs
to neither.

**Cause:** the journal prints several articles on the same page, and an
article PDF downloaded from R2 carries the whole page. A reprint makes
it worse: the article resumes many pages later, on a page shared with
two other articles (issue 2, journal page 32, carries the tail of one
article and the openings of two more).

**Fix:** `scripts/ownership.py` decides the owner of every block, using
the journal's own furniture — `[Continued on page N]` at the foot of an
article's last page, `[Continued from page N]` as a heading. The text
before the first continued heading on a page belongs to the article that
ran onto that page; the text under a heading belongs to the article
that ran on the page the heading names.

**Check it:** the extractor records the decision it made for every page
in `scratch/fulltext/raw/issue-NN/<slug>/meta.json` under `notes`. A
page that says "not this article's page — dropped" was dropped on
purpose.

## The article's continuation page is missing from its own PDF

**Looks like:** the body stops a page or two early, with no obvious
break — the article simply ends.

**Cause:** the article PDF on R2 does not always carry the page the
article resumes on. "Who Was John Knox?" in issue 2 ends on journal
page 7 with `[Continued on page 13]`, and its own PDF carries journal
page 12 — a page that belongs to another article — instead of page 13.

**Fix:** the continuation page is taken from the issue PDF and trimmed
the same way. The issue PDF is downloaded once per issue and cached in
`scratch/fulltext/raw/issue-NN/_issue/`.

## The printed page number is not the journal's

**Looks like:** the ownership rules drop pages that belong to the
article, or keep pages that do not.

**Cause:** the reprints carry the page numbers of the journal they were
taken from, at the head of the page. Those are not the BRJ's page
numbers, and the BRJ's own folio may be absent from the page.

**Fix:** the journal page number of every page comes from the issue
PDF, not from the number printed on the page. The article's pages are
matched to the issue's pages by their words, not by exact text: the
two renders differ (the issue prints the author under the title, the
article PDF does not), so the match is by similarity.

## Furniture in the body text

**Looks like:** the body contains a row of asterisks, a rule of
underscores, a page number, or the note that says where the article
resumes.

**Cause:** the scan leaves ornament in the text layer, and the journal's
own furniture is in the text layer too.

**Fix:** the extractor drops it — the folios, the `[Continued on page
N]` and `[To be continued]` notes, the rules and the rows of asterisks,
and any block set in type far below the body's size. The continuation
note is kept as metadata (the page it names), because the ownership
rules need it.

## A section of notes at the foot of the article

**Looks like:** the body ends with a numbered list — "1. Institutes,
11:8:28-33." — and the markers in the prose have no definitions.

**Cause:** some articles print their footnotes as a section of notes at
the end of the article rather than at the foot of the page they belong
to, and the extractor reads that section as body prose.

**Fix:** the normalizer moves a trailing section of notes into the
footnote definitions, where the markers in the prose can find them.

## The article's continuation comes before the article's own pages

**Looks like:** the body ends mid-sentence, and the sentence is
completed by a paragraph that came earlier in the body.

**Cause:** the continuation page is a page of the journal, and the
journal's page numbers are not the reading order. In issue 3 the
correspondence runs on journal pages 39 and 40 and resumes on page 33,
which the printer set among the other articles' notes.

**Fix:** the trimmed pages are ordered by the article's own run first
and the continuation page last, whatever page number it carries.

## A bracket the journal left open

**Looks like:** `rule 3 [error] body ends with unterminated '['`.

**Cause:** the editor's insertions — "[Italics mine - RH" — are printed
without their closing bracket in some issues, and the body carries the
journal's own typography.

**Fix:** the check is on the last line of the body, because that is
where a truncation shows: the body stops with a bracket open. A body
whose brackets are unbalanced further up is carrying the journal's own
typography.

## Every word is marked as a footnote marker

**Looks like:** the source text is `[^that] [^in] [^the] [^hundred]
[^years] [^prior] [^to]` — every word carries a marker.

**Cause:** the marker is found by comparing a word's height with the
height of its line. The line box carries the leading, so the line is
taller than its words, and on a page set in a small type every word
falls below the line's height and is read as a superscript.

**Fix:** the marker is found by comparing a word's height with the
height of the *words* around it — the type the block is set in — not
with the height of the line.

## The article resumes on a page its own PDF carries

**Looks like:** the body stops mid-sentence at the end of a page, and
the rest of the article is missing.

**Cause:** the journal prints the continuation of an article on a page
it shares with other articles, and the article's own PDF carries that
page. The page's text before the continued heading belongs to the
article that ran onto the page; the text under the heading belongs to
the article that resumes there.

**Fix:** the ownership rules look for the continued heading that names
the article's own last page, and keep the segment under it. The heading
must name that page: a heading that names another page belongs to
another article, however much its title resembles this one's.

## The note that says where the article resumes is in brackets or in parentheses

**Looks like:** the article stops early and the note that should have
pointed to its continuation was never seen.

**Cause:** the journal prints the note as `(Continued on page 24)` as
well as `[Continued on page 24]`, and the pattern only knew the
brackets.

**Fix:** both are read. The note is kept as metadata — the page it
names — because the ownership rules need it, and the article's own PDF
is a re-render that drops it, so the note is taken from the issue's
page.

## The journal's notice is printed after the article

**Looks like:** the body ends with "Bring own refreshments - cups of
tea provided", and the validator says the body ends mid-sentence.

**Cause:** the journal prints its announcement of a convention on the
page the article ends on, in headings and short lines.

**Fix:** the notice is dropped from the article's last page. The
article's prose ends with a sentence; what follows it, in headings, is
the journal's, not the article's.

## A page carries matter that is not the article's

**Looks like:** the body carries a paragraph that belongs to another
article, or the text of a notice.

**Cause:** an article PDF downloaded from R2 carries the whole journal
page, and the journal prints other matter on that page.

**Fix:** the article's own PDF is the article. A block whose words the
article's own PDF does not carry is not the article's, and is dropped.

## `pdftotext` is missing

**Looks like:** `FileNotFoundError` from the extractor.

**Fix:** `sudo apt-get install -y poppler-utils`. These PDFs are
born-digital, so OCR fallback is not needed.

## There is no Anthropic key for this project

**Looks like:** `BRF2_ANTHROPIC_API_KEY is not set` — the pass names the
key it needs (2026-12-16). Before that, the shared Anthropic key was
falling through to another project's key, and this project had no key of
its own; the shared key was removed when its owner was found not to have
granted permission for this project to use it.

**Fix:** create this project's own Anthropic key and put it in the `brf2`
Doppler project as `BRF2_ANTHROPIC_API_KEY`. `secret set
BRF2_ANTHROPIC_API_KEY` from this checkout writes it there. The
`FULLTEXT_PROVIDER=openai` path needs `BRF2_OPENAI_API_KEY` the same
way.
