#!/usr/bin/env python3
"""ownership.py — decide which blocks of a page belong to which article.

Why this exists
---------------

The British Reformed Journal prints several articles on the same journal
page. The reprints from other journals make this worse: an article that
runs from page 1 to page 3 is interrupted, and its continuation is
printed later, on a page shared with two other articles.

    journal page 32
      - the tail of "The Work of the Measbro Dyke Congregation"   (page 28 on)
      - "SIN AND ITS CONSEQUENCES [Continued from page 1]"          (page 1 on)
      - "THE COVENANT OF GRACE [Continued from page 27]"           (page 27 on)

An article PDF downloaded from R2 therefore carries text that belongs to
other articles. Left in, the LLM pass transcribes a neighbour's prose
into the middle of the article, and the reader gets an article that
changes subject half way through.

The rules
---------

The journal prints its own furniture to say what belongs where:

  * `[Continued on page N]` at the foot of an article's last page says
    that the article resumes on page N. That page is the article's
    continuation, and it may be shared with other articles.

  * `[Continued from page N]` as a heading says that the text under it
    is the continuation of the article that ran on page N.

So the owner of a heading's segment is the article that ran on the page
the heading names, and the owner of the text before the first heading on
a page is the article that ran onto that page.

The article's own pages are recognised by the journal page number: they
are a run of consecutive pages. A page whose number breaks that run
belongs to another article, unless it is the page the article's own cue
names.

Where the article's continuation page is not in the article's own PDF at
all, the page is taken from the issue PDF and trimmed the same way.

The page numbers used here are the journal's own, not the folio printed
on the page: the reprints carry the page numbers of the journal they
were taken from, which are not the BRJ's.
"""

from __future__ import annotations

import re
from typing import Iterable

# A heading that announces the continuation of an article. The journal
# shortens the word in the later issues — "[Cont. from page 35]" — so
# the spelling varies and the pattern has to be tolerant of it.
CONTINUED_HEADING_RE = re.compile(
    r"[\[(]\s*Cont(?:inued|inue|\.|'d|d)?\.?\s*from\s+(?:page\s+|p\.?\s*)?(\d+)\s*[\])]?",
    re.IGNORECASE,
)

# A note at the foot of an article's last page saying where it resumes.
CONTINUED_CUE_RE = re.compile(
    r"[\[(]\s*(?:To be\s+)?Cont(?:inued|inue|\.|'d|d)?\.?\s*(?:on|over)\s+"
    r"(?:page\s+|p\.?\s*)?(\d+)\s*[\])]?",
    re.IGNORECASE,
)

# A note at the foot of an article's last page in a different wording.
TO_BE_CONTINUED_RE = re.compile(r"[\[(]To be continued[\])]", re.IGNORECASE)

# How well a continued heading has to name the article before it is
# taken for the article's own text, when there is no cue to go by.
HEADING_MATCH = 0.3

# The words of a title, for matching a heading against an article title.
_WORD_RE = re.compile(r"[a-z0-9']+")


def title_tokens(text: str) -> set[str]:
    """The words of a text, lowercased and stripped of punctuation."""
    return set(_WORD_RE.findall(text.lower()))


def heading_match_score(heading: str, title: str) -> float:
    """How well a heading names an article, from 0 to 1.

    The score is the share of the heading's words that the article's
    title also carries. The journal shortens the titles of the reprints
    — "THE COVENANT OF GRACE" for "The Development of the Covenant of
    Grace" — so the heading's words are the ones that must be found.
    """
    heading_words = title_tokens(heading)
    if not heading_words:
        return 0.0
    title_words = title_tokens(title)
    return len(heading_words & title_words) / len(heading_words)


def page_text(page: dict) -> str:
    """All the text of a page, blocks joined."""
    return "\n".join(block.get("text", "") for block in page.get("blocks", []))


def _split_blocks(blocks: list[dict]) -> list[dict]:
    """Split the blocks at a continued heading that shares a block.

    In the later issues the continued heading is set in the body's own
    type and runs on into the paragraph it introduces, so the heading
    and the prose under it are one block in the PDF's text layer. The
    block is cut at the line where the heading is.
    """
    out: list[dict] = []
    for block in blocks:
        lines = block.get("lines", [])
        index = None
        for position, line in enumerate(lines):
            if CONTINUED_HEADING_RE.search(line["text"]):
                index = position
                break
        if index is None:
            out.append(block)
            continue
        head_lines = lines[: index + 1]
        tail_lines = lines[index + 1 :]
        out.append(
            {
                **block,
                "text": "\n".join(line["text"] for line in head_lines),
                "lines": head_lines,
            }
        )
        if tail_lines:
            out.append(
                {
                    **block,
                    "text": "\n".join(line["text"] for line in tail_lines),
                    "lines": tail_lines,
                }
            )
    return out


def segments(page: dict) -> list[tuple[dict | None, list[dict]]]:
    """Split a page's blocks into segments at the continued headings.

    Each segment is a pair: the heading that opened it (or None for the
    text before the first heading) and the blocks that follow it.
    """
    result: list[tuple[dict | None, list[dict]]] = []
    current_heading: dict | None = None
    current: list[dict] = []
    for block in _split_blocks(page.get("blocks", [])):
        text = block.get("text", "")
        if CONTINUED_HEADING_RE.search(text):
            result.append((current_heading, current))
            current_heading = block
            current = []
            continue
        current.append(block)
    result.append((current_heading, current))
    return result


def _chain(pages: list[dict]) -> list[int]:
    """The indices of the pages that are the article's own run.

    The run is the article's first page and the pages that follow it
    consecutively. A break ends the run: the page after a break belongs
    to another article, unless the article's own cue names it.
    """
    chain: list[int] = []
    previous: int | None = None
    for index, page in enumerate(pages):
        number = page.get("number") or 0
        if not number:
            # A page that could not be matched to the issue. It is
            # assumed to be the article's own.
            chain.append(index)
            continue
        if previous is None:
            chain.append(index)
            previous = number
            continue
        if number == previous + 1:
            chain.append(index)
            previous = number
            continue
        break
    return chain


def _cue(pages: list[dict], own: Iterable[int]) -> tuple[int, int] | None:
    """The article's own continuation cue, as (page index, target page).

    Only the article's own pages are searched: a neighbour's page in the
    same PDF carries the neighbour's own cue.
    """
    for index in own:
        for target in pages[index].get("cues", []):
            return index, int(target)
    return None


def _owner_segment_index(
    page: dict,
    cue_page_number: int | None,
    title: str,
) -> int | None:
    """Which segment of a page carries the article's own text.

    The page may carry one or more continued headings. The one that names
    the article's own last page is the article's; failing that, the one
    whose title matches the article's title best is.
    """
    best: tuple[float, int] | None = None
    for index, (heading, _) in enumerate(segments(page)):
        if heading is None:
            continue
        match = CONTINUED_HEADING_RE.search(heading.get("text", ""))
        if not match:
            continue
        source_page = int(match.group(1))
        if cue_page_number is not None:
            # The article resumes from a page it names; a heading that
            # names another page belongs to another article, however
            # much its title resembles this one's.
            if source_page != cue_page_number:
                continue
            score = 10.0 + heading_match_score(heading.get("text", ""), title)
        else:
            # No cue to go by: the heading has to name the article.
            score = heading_match_score(heading.get("text", ""), title)
            if score < HEADING_MATCH:
                continue
        if best is None or score > best[0]:
            best = (score, index)
    if best is None:
        return None
    return best[1]


def _continuation_owner(
    page: dict,
    cue_page_number: int | None,
    title: str,
) -> tuple[dict | None, list[dict]] | None:
    """The segment of a continuation page that belongs to the article.

    The page carries one or more continued headings. The one that names
    the article's own last page is the article's; failing that, the one
    whose title matches the article's title best is.
    """
    index = _owner_segment_index(page, cue_page_number, title)
    if index is None:
        return None
    return segments(page)[index]


def _without_heading(blocks: list[dict]) -> list[dict]:
    """The blocks of a segment.

    The heading that opened the segment is not one of them: `segments`
    keeps it apart, because it is the furniture that says whose text
    follows.
    """
    return [dict(block) for block in blocks]


def trim_article(
    pages: list[dict],
    title: str,
    issue_pages: dict[int, dict] | None = None,
) -> tuple[list[dict], list[str]]:
    """Reduce a set of pages to the blocks that belong to one article.

    Returns the trimmed pages and the notes taken while trimming, one
    per decision that was made.
    """
    notes: list[str] = []
    chain = _chain(pages)
    prefix = [index for index in range(len(pages)) if index not in chain]
    own_pages = sorted(set(chain) | set(prefix))

    cue = _cue(pages, own_pages)
    cue_page_index, cue_target = cue if cue else (None, None)

    cue_page_number: int | None = None
    if cue_page_index is not None:
        cue_page_number = pages[cue_page_index].get("number") or None

    trimmed: list[dict] = []

    for index, page in enumerate(pages):
        number = page.get("number") or 0

        if index in chain:
            # The article's own page. The text before the first
            # continued heading is the article's; the rest belongs to
            # the article that resumes there. But when the article
            # resumes on this very page — the journal prints its
            # continuation under a heading that names it — that
            # segment is the article's own.
            page_segments = segments(page)
            head, first = page_segments[0]
            kept = first
            if len(page_segments) > 1:
                owner_index = _owner_segment_index(
                    page, cue_page_number, title
                )
                if owner_index is not None and owner_index > 0:
                    kept = page_segments[owner_index][1]
                    notes.append(f"page {number}: own continuation segment")
            trimmed.append({**page, "blocks": list(kept)})
            notes.append(f"page {number}: own page")
            continue

        if cue_target is not None and number == cue_target:
            # A page the article resumes on. It is shared with other
            # articles, and the article's own text is the segment under
            # the heading that names the article's last page.
            owner = _continuation_owner(page, cue_page_number, title)
            if owner is None:
                notes.append(f"page {number}: continuation found no owner")
                continue
            heading, kept = owner
            trimmed.append({**page, "blocks": _without_heading(kept), "_continuation": True})
            notes.append(f"page {number}: continuation segment kept")
            continue

        notes.append(f"page {number}: not this article's page — dropped")

    # A continuation page that the article's own PDF does not carry is
    # taken from the issue PDF.
    if cue_target is not None and issue_pages:
        have = {page.get("number") for page in trimmed}
        if cue_target not in have:
            page = issue_pages.get(cue_target)
            if page is not None:
                owner = _continuation_owner(page, cue_page_number, title)
                if owner is not None:
                    heading, kept = owner
                    trimmed.append(
                        {
                            **page,
                            "blocks": _without_heading(kept),
                            "_continuation": True,
                        }
                    )
                    notes.append(
                        f"page {cue_target}: continuation taken from the issue PDF"
                    )

    # The reading order: the article's own pages in order, then the
    # continuation page, wherever in the journal it falls.
    trimmed.sort(
        key=lambda page: (
            1 if page.get("_continuation") else 0,
            page.get("number") or 0,
        )
    )
    return [page for page in trimmed if page.get("blocks")], notes