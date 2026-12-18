#!/usr/bin/env python3
"""extract.py — stage 1 of the BRJ full-text pipeline.

Downloads the source PDF for a journal article and converts it to text,
using the PDF's own geometry rather than text heuristics to work out the
page furniture.

Why geometry
------------

The BRJ corpus spans four decades of typesetting, and the plain-text
output of `pdftotext` is ambiguous in ways that cost real accuracy:

  * **Running heads and folios.** Every page carries the journal name and
    a page number. A folio sits alone on a line at the foot of the page,
    which is indistinguishable from a footnote marker that happens to
    be the last line. Position settles it: a folio is in the bottom margin.
  * **Footnote text.** The BRJ prints footnotes at the foot of the page in
    a smaller type. Their size is visible in the PDF and nowhere else.
  * **Headings.** Section headings are set in a larger type than the body
    prose, and on their own line.
  * **Columns.** Some articles (the correspondence pages especially) are
    set in two columns. `pdftotext -layout` renders the two columns side
    by side on the same physical line, which interleaves the text and
    destroys the reading order. The x-coordinate of each block says which
    column it belongs to.

`pdftotext -bbox-layout` gives us the bounding box of every block, so all
four are decided by measurement rather than guesswork.

Shared pages
------------

The journal prints several articles on the same page, and a reprinted
article may resume many pages later on a page shared with two others.
The article's own PDF therefore carries text that belongs to its
neighbours. `ownership.py` decides which blocks are the article's, using
the journal's own `[Continued on page N]` and `[Continued from page N]`
furniture.

Output
------

    scratch/fulltext/raw/issue-NN/<slug>/pNNN.txt   the page's text
    scratch/fulltext/raw/issue-NN/<slug>/pNNN.json  the page's structure

The JSON records, per page, the reading-order blocks with their class
(`body`, `heading`, `footnote`, `head`, `folio`), the column each block
came from, whether a line carries a superscript footnote marker, and
the journal page number the page belongs to.

Usage:
    python3 scripts/extract.py --slug <slug>
    python3 scripts/extract.py --issue 1
    python3 scripts/extract.py --issue 1 --force
"""

from __future__ import annotations

import argparse
import json
import re
import statistics
import subprocess
import sys
import urllib.request
import xml.etree.ElementTree as ET
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import ownership  # noqa: E402

REPO_ROOT = Path(__file__).resolve().parents[5]
RAW_ROOT = REPO_ROOT / "scratch" / "fulltext" / "raw"
PDF_CACHE = REPO_ROOT / "scratch" / "fulltext" / "pdfs"
ISSUE_DIR = REPO_ROOT / "src" / "content" / "journal-issues"

XHTML = "{http://www.w3.org/1999/xhtml}"

# The journal name, in the shapes the corpus sets it.
JOURNAL_HEAD_RE = re.compile(
    r"^\s*(?:british\s+reformed\s+journ?a?l?|reformed\s+journal|brj)\b",
    re.IGNORECASE,
)

# A bare number: a folio, or a footnote marker.
BARE_NUMBER_RE = re.compile(r"^\s*(\d{1,4})\s*$")

# A running folio with the rule that sometimes follows it, mistaken for
# a row of underscores in the PDF's text layer.
FOLIO_RULE_RE = re.compile(r"^\s*(\d{1,4})\s*_+\s*$")

# The bottom margin, as a fraction of page height, that holds the folio.
FOLIO_BAND = 0.90

# The band at the top of the page that holds the running head.
HEAD_BAND = 0.08

# The band at the top of the page that holds a running folio — a page
# number set on its own line. Some of the reprinted articles carry their
# original journal's page numbers at the head of the page rather than at
# the foot, and those numbers are set larger than the body prose, so they
# would otherwise be mistaken for headings.
TOP_FOLIO_BAND = 0.15

# The type size below which a block is ornament rather than text: the
# shaded title boxes in the early issues produce blocks of rules, dashes
# and stray marks at a fraction of the body size.
ORNAMENT_HEIGHT = 0.75

# The type size of the article's own title box, as a multiple of the body
# prose. The site supplies the title, so the box is page furniture.
TITLE_HEIGHT = 1.40

# A heading may run to two or three lines, so the test is on the block's
# type size, not on the number of lines.
HEADING_MAX_CHARS = 200

# Footnotes sit in the lower part of the page.
FOOTNOTE_BAND = 0.70

# The notes the journal prints to say where an article resumes. They are
# furniture, not prose. The word is shortened in the later issues —
# "[Cont. on page 37]" — so the pattern is tolerant of the spelling.
CONTINUED_CUE_RE = re.compile(
    r"[\[(]\s*(?:To be\s+)?Cont(?:inued|inue|\.|'d|d)?\.?\s*(?:on|over)\s+"
    r"(?:page\s+|p\.?\s*)?(\d+)\s*[\])]?",
    re.IGNORECASE,
)

FURNITURE_LINE_RES = (
    re.compile(r"^\s*[\[(]Continued on page \d+[\])]\s*$", re.IGNORECASE),
    re.compile(r"^\s*[\[(]To be cont[a-z]*[\])]\s*$", re.IGNORECASE),
    re.compile(r"^\s*[\[(]Continued overleaf[\])]\s*$", re.IGNORECASE),
)

# A line with no word in it: a rule, a row of asterisks, a stray mark.
# The scan leaves these in the text layer.
EMPTY_LINE_RE = re.compile(r"^[^\w]*$", re.UNICODE)

# The contents page of an issue names every article and the page it
# starts on. It is the front matter the journal page numbers count from.
CONTENTS_RE = re.compile(r"^\s*CONTENTS\s*$", re.IGNORECASE)


class Block:
    """One laid-out block of text on a page."""

    def __init__(self, element: ET.Element):
        self.x0 = float(element.get("xMin"))
        self.y0 = float(element.get("yMin"))
        self.x1 = float(element.get("xMax"))
        self.y1 = float(element.get("yMax"))
        self.lines: list[dict] = []
        for line in element.iter(f"{XHTML}line"):
            words = []
            for word in line.iter(f"{XHTML}word"):
                text = word.text or ""
                if not text:
                    continue
                words.append(
                    {
                        "text": text,
                        "height": float(word.get("yMax")) - float(word.get("yMin")),
                        "x0": float(word.get("xMin")),
                        "x1": float(word.get("xMax")),
                        "y0": float(word.get("yMin")),
                    }
                )
            if not words:
                continue
            self.lines.append(
                {
                    "text": " ".join(w["text"] for w in words),
                    "x0": float(line.get("xMin")),
                    "y0": float(line.get("yMin")),
                    "y1": float(line.get("yMax")),
                    "height": float(line.get("yMax")) - float(line.get("yMin")),
                    "words": words,
                }
            )
        self.text = "\n".join(line["text"] for line in self.lines)
        self.heights = [line["height"] for line in self.lines] or [0.0]

    @property
    def median_height(self) -> float:
        return statistics.median(self.heights)

    @property
    def median_word_height(self) -> float:
        """The size of the type the block is set in.

        The line box carries the leading, so the line is taller than its
        words; a word's height is the size of the type itself.
        """
        heights = [
            word["height"] for line in self.lines for word in line["words"]
        ]
        if not heights:
            return 0.0
        return statistics.median(heights)

    @property
    def is_single_line(self) -> bool:
        return len(self.lines) == 1

    def to_json(self) -> dict:
        return {
            "text": self.text,
            "x0": round(self.x0, 1),
            "y0": round(self.y0, 1),
            "x1": round(self.x1, 1),
            "y1": round(self.y1, 1),
            "median_height": round(self.median_height, 2),
            "lines": [
                {
                    "text": line["text"],
                    "height": round(line["height"], 2),
                    "y0": round(line["y0"], 1),
                    "y1": round(line["y1"], 1),
                    "superscripts": [
                        w["text"]
                        for w in line["words"]
                        if w["height"] < self._superscript_threshold()
                    ],
                }
                for line in self.lines
            ],
        }

    _threshold_cache: float | None = None

    def _superscript_threshold(self) -> float:
        if self._threshold_cache is None:
            self._threshold_cache = self.median_word_height * 0.75
        return self._threshold_cache


def _parse_pdf(path: Path) -> list[dict]:
    """Run pdftotext -bbox-layout and return one dict per page."""
    result = subprocess.run(
        ["pdftotext", "-bbox-layout", str(path), "-"],
        capture_output=True,
        text=True,
    )
    if result.returncode != 0:
        raise RuntimeError(result.stderr.strip() or "pdftotext failed")
    root = ET.fromstring(result.stdout)

    pages = []
    for page in root.iter(f"{XHTML}page"):
        height = float(page.get("height"))
        width = float(page.get("width"))
        blocks = [Block(element) for element in page.iter(f"{XHTML}block")]
        blocks = [b for b in blocks if b.text.strip()]
        pages.append({"width": width, "height": height, "blocks": blocks})
    return pages


def _body_median_height(page: dict) -> float:
    """The dominant type size on the page.

    Headings, footnotes and folios are all set at a different size from the
    body, so the modal line height of the page is the body's size and
    anything else is measured against it.
    """
    heights: list[float] = []
    for block in page["blocks"]:
        heights.extend(block.heights)
    if not heights:
        return 0.0
    counter: dict[float, int] = {}
    for height in heights:
        key = round(height, 1)
        counter[key] = counter.get(key, 0) + 1
    return max(counter.items(), key=lambda item: (item[1], -item[0]))[0]


def _candidate_blocks(page: dict, body_height: float) -> list[Block]:
    """The blocks of a page that could carry body prose."""
    height = page["height"]
    candidates: list[Block] = []
    for block in page["blocks"]:
        # Skip the page furniture: the running head and the folio.
        if block.y1 <= height * HEAD_BAND or block.y0 >= height * FOLIO_BAND:
            continue
        if block.median_height < body_height * 0.9:
            continue
        # Skip short blocks: a salutation or a signature is narrow
        # enough to look like a column on its own.
        if len(block.text) < 24:
            continue
        candidates.append(block)
    return candidates


def _cluster(blocks: list[Block]) -> list[list[Block]]:
    """Group blocks by horizontal overlap."""
    clusters: list[list[Block]] = []
    for block in sorted(blocks, key=lambda b: b.x0):
        placed = False
        for cluster in clusters:
            if any(
                block.x0 < other.x1 and other.x0 < block.x1 for other in cluster
            ):
                cluster.append(block)
                placed = True
                break
        if not placed:
            clusters.append([block])
    return clusters


def _gutter_of(clusters: list[list[Block]]) -> float | None:
    """The x of the gutter between two clusters, if they are two columns.

    The test is deliberately strict. A heading is narrower than the body
    prose around it, and a full-width title is wider, so naive
    centre-splitting mistakes both for columns.
    """
    if len(clusters) != 2:
        return None
    left, right = clusters
    left_edge = max(b.x1 for b in left)
    right_edge = min(b.x0 for b in right)
    if left_edge >= right_edge - 2:
        return None
    return right_edge


def _detect_gutters(pages: list[dict], body_height: float) -> list[float]:
    """The gutters of the document's two-column pages.

    A two-column page has two clusters of blocks that do not overlap
    horizontally, each carrying several blocks, running down the page
    side by side. A single-column page has one cluster.

    The decision is made across the whole document rather than page by
    page, because a page can carry only one block in its left column —
    the running head and the folio bridge the gutter, and a page-by-page
    test sees one column where there are two. The gutters found this way
    are then used on the pages the per-page test is not sure about.
    """
    gutters: list[float] = []
    for page in pages:
        candidates = _candidate_blocks(page, body_height)
        if len(candidates) < 6:
            continue
        clusters = _cluster(candidates)
        if len(clusters) != 2:
            continue
        if min(len(cluster) for cluster in clusters) < 3:
            continue
        gutter = _gutter_of(clusters)
        if gutter is not None:
            gutters.append(gutter)
    return gutters


def _page_columns(
    page: dict, body_height: float, gutters: list[float]
) -> list[tuple[float, float]]:
    """The x-ranges of the text columns on one page.

    The page decides for itself: two clusters of blocks that do not
    overlap horizontally, each carrying at least two blocks, is two
    columns. Failing that, the document's gutters are tried: a page
    that carries blocks wholly to the left of a gutter and none across
    it is two columns on that gutter.
    """
    width = page["width"]
    candidates = _candidate_blocks(page, body_height)
    clusters = _cluster(candidates) if candidates else []
    if len(clusters) == 2 and min(len(cluster) for cluster in clusters) >= 2:
        gutter = _gutter_of(clusters)
        if gutter is not None:
            return [(0.0, gutter), (gutter, width)]

    for gutter in gutters:
        left = [b for b in candidates if b.x1 <= gutter + 2]
        right = [b for b in candidates if b.x0 >= gutter - 2]
        across = [
            b for b in candidates if b.x0 < gutter - 2 and b.x1 > gutter + 2
        ]
        if left and right and not across:
            return [(0.0, gutter), (gutter, width)]

    return [(0.0, width)]


# The distance, in points, that separates two columns' left edges. An
# indent is a few points in from the margin, and a line of the right
# column can start further in than the first, so the lanes are split on
# a gap this wide rather than on a fixed tolerance.
LANE_GAP = 60.0

# A block is split into lanes only when each lane carries several lines:
# a single indented line is not a column.
LANE_MIN_LINES = 3

# How close together two words must start to count as the same margin.
EDGE_WINDOW = 4.0


def _word_lanes(block: Block) -> tuple[list[dict], list[dict], float] | None:
    """The lanes of a block whose lines are all merged with each other.

    When every line of the block opens with the left column's first
    word, the lines carry no sign of the columns — but the words do.
    Each column's lines start at the column's margin, so the words
    start there again and again: the margins are the places where the
    most words begin.

    The gutter is the second margin, and every line is cut at it.
    """
    words = [word for line in block.lines for word in line.get("words", [])]
    if not words:
        return None

    edges = sorted({round(word["x0"], 1) for word in words})

    # The margins: the places where the most words begin. A column's
    # lines all begin at the column's margin, so the margin carries a
    # word for every line of the column.
    groups: list[list[float]] = []
    for edge in edges:
        if groups and edge - groups[-1][-1] <= EDGE_WINDOW * 1.5:
            groups[-1].append(edge)
            continue
        groups.append([edge])

    total = len(words)
    margins = []
    for group in groups:
        low, high = group[0] - EDGE_WINDOW, group[-1] + EDGE_WINDOW
        count = sum(1 for word in words if low <= word["x0"] <= high)
        margins.append((count, group[0]))

    strongest = max(margins, key=lambda item: item[0])
    second = None
    for count, edge in sorted(margins, key=lambda item: item[0], reverse=True):
        if abs(edge - strongest[1]) >= LANE_GAP and (second is None or count > second[0]):
            second = (count, edge)
    if second is None:
        return None

    # Two columns, and not a single column of prose: both margins carry
    # a good share of the words, and the gutter falls between the
    # margins of the page.
    if strongest[0] < total * 0.05 or second[0] < total * 0.05:
        return None
    width = block.x1
    gutter = max(strongest[1], second[1]) - 4.0
    if not width * 0.25 < gutter < width * 0.75:
        return None

    left_lines: list[dict] = []
    right_lines: list[dict] = []
    for line in block.lines:
        line_words = line.get("words", [])
        if not line_words:
            continue
        # A word belongs to the column it ends in: a word that hangs
        # into the gutter — the tail of a hyphenated word — ends in the
        # right column even though it begins before the gutter.
        left = [word for word in line_words if word["x1"] <= gutter]
        right = [word for word in line_words if word["x1"] > gutter]
        if left:
            left_lines.append(
                {**line, "text": " ".join(w["text"] for w in left), "words": left}
            )
        if right:
            right_lines.append(
                {**line, "text": " ".join(w["text"] for w in right), "words": right}
            )

    if len(left_lines) < LANE_MIN_LINES or len(right_lines) < LANE_MIN_LINES:
        return None
    left_count = sum(len(line["words"]) for line in left_lines)
    right_count = sum(len(line["words"]) for line in right_lines)
    if min(left_count, right_count) < total * 0.2:
        return None
    return left_lines, right_lines, gutter


def _balanced(
    split: tuple[list[dict], list[dict], float], block: Block
) -> bool:
    """Whether a split gives the two columns a fair share of the words.

    A split that puts almost every word on one side is not a pair of
    columns: it is a heading or a short line that the lanes took for
    the second column.

    The two lanes of a page of two columns stand side by side: every
    line of one has a line of the other at the same height. The side
    headings of a single-column page — the journal sets them in the
    margin, beside the paragraph they belong to — do not: they are a
    handful of lines spread down the page, and no line of the prose has
    a counterpart at its height.
    """
    left_lines, right_lines, gutter = split
    total = sum(len(line.get("words", [])) for line in block.lines)
    if not total:
        return False
    left = sum(len(line["words"]) for line in left_lines)
    right = sum(len(line["words"]) for line in right_lines)
    if min(left, right) < total * 0.2:
        return False

    # The gutter is a gutter: the measure on one side ends at it. The
    # side headings of a single-column page stand in the margin, a long
    # way from the prose they label, and they are not a column. The
    # measure is taken from the words that begin on that side: the tail
    # of a hyphenated word hangs across the gutter and ends in the
    # column it belongs to.
    left_edge = max(
        (
            word["x1"]
            for line in left_lines
            for word in line["words"]
            if word["x0"] <= gutter
        ),
        default=0.0,
    )
    if abs(gutter - left_edge) > 30:
        return False

    # The two lanes are two columns: their measures do not overlap. The
    # side headings of a single-column page stand in the margin beside
    # the prose, and the measures of the two overlap.
    left_min = min(
        (word["x0"] for line in left_lines for word in line["words"]),
        default=0.0,
    )
    left_max = left_edge
    right_min = min(
        (
            word["x0"]
            for line in right_lines
            for word in line["words"]
            if word["x0"] > gutter
        ),
        default=0.0,
    )
    right_max = max(
        (word["x1"] for line in right_lines for word in line["words"]),
        default=0.0,
    )
    if not right_min or left_max > right_min + 10 or right_max < left_min - 10:
        return False

    # Each column has its own margin: the lines of a lane begin at that
    # lane's margin, again and again. A lane whose lines begin here and
    # there is not a column — it is the tail of a line, cut at an
    # arbitrary point.
    if min(_margin_score(left_lines), _margin_score(right_lines)) < 0.55:
        return False

    # The second column's margin is to the right of the first's. A lane
    # that begins further left than the other is not a column: it is the
    # rest of a line whose first words have been taken away.
    left_margin = min(
        (word["x0"] for line in left_lines for word in line["words"]),
        default=0.0,
    )
    right_margin = min(
        (word["x0"] for line in right_lines for word in line["words"]),
        default=0.0,
    )
    if right_margin < left_margin + 20:
        return False

    return _side_by_side(left_lines, right_lines) and _side_by_side(
        right_lines, left_lines
    )


def _margin_score(lines: list[dict]) -> float:
    """The share of a lane's lines that begin at the lane's margin."""
    starts = [
        line["words"][0]["x0"] for line in lines if line.get("words")
    ]
    if not starts:
        return 0.0
    margin = min(starts)
    return sum(1 for start in starts if start <= margin + 6) / len(starts)


def _measure_width(lines: list[dict]) -> float:
    """The width of the measure a set of lines is set to."""
    lefts = [
        word["x0"] for line in lines for word in line.get("words", [])
    ]
    rights = [
        word["x1"] for line in lines for word in line.get("words", [])
    ]
    if not lefts or not rights:
        return 0.0
    return max(rights) - min(lefts)


def _side_by_side(lines: list[dict], others: list[dict]) -> bool:
    """Whether the lines have counterparts at their own height."""
    if not lines or not others:
        return False
    heights = [(line.get("y0", 0.0), line.get("y1", 0.0)) for line in others]
    matched = 0
    for line in lines:
        y0 = line.get("y0", 0.0)
        y1 = line.get("y1", 0.0)
        if any(
            not (other_y1 < y0 - 3 or other_y0 > y1 + 3)
            for other_y0, other_y1 in heights
        ):
            matched += 1
    return matched >= len(lines) * 0.6


def _split_lanes(block: Block) -> list[Block]:
    """Split a block whose lines come from two columns.

    `pdftotext -bbox-layout` sometimes gathers the two columns of a
    page into one block, because the lines are close enough together.
    The block's text then interleaves: the left column's first line,
    the right column's first line, the left column's second line, and
    so on.

    The lanes are decided by the lines' left edges. A block whose lines
    all share one edge is left alone, and so is one where a lane holds
    only a line or two — an indented first line is not a column.

    Where a line of the left column and a line of the right column sit
    at the same height, the PDF's text layer joins them into one line.
    Such a line is cut at the gutter: the words to the left of it are
    the left column's and the words to the right are the right
    column's.
    """
    lines = block.lines
    if len(lines) < LANE_MIN_LINES * 2:
        return [block]

    lanes = _line_lanes(lines)
    split = None
    if len(lanes) >= 2:
        candidate = _split_at_gutter(lines, lanes)
        if candidate is not None and _balanced(candidate, block):
            split = candidate
    if split is None:
        # The lines do not carry two columns, or the split they give is
        # lopsided: every line of the block opens with the left
        # column's first word, and the lanes are found in the words.
        split = _word_lanes(block)
        if split is not None and not _balanced(split, block):
            split = None
    if split is None:
        return [block]

    left_lines, right_lines, gutter = split
    if len(left_lines) < LANE_MIN_LINES or len(right_lines) < LANE_MIN_LINES:
        return [block]

    out: list[Block] = []
    region = f"{id(block)}"
    for number, lane_lines in enumerate((left_lines, right_lines)):
        new_block = _rebuild_block(Block.__new__(Block), lane_lines)
        new_block._class = getattr(block, "_class", "body")  # type: ignore[attr-defined]
        new_block._lane = number  # type: ignore[attr-defined]
        new_block._region = region  # type: ignore[attr-defined]
        new_block._gutter = gutter  # type: ignore[attr-defined]
        out.append(new_block)
    return out


def _line_lanes(lines: list[dict]) -> list[list[dict]]:
    """The lanes of a block, by the left edges of its lines."""
    lanes: list[list[dict]] = []
    for line in sorted(lines, key=lambda l: l["x0"]):
        if lanes and line["x0"] - lanes[-1][-1]["x0"] <= LANE_GAP:
            lanes[-1].append(line)
            continue
        lanes.append([line])
    return lanes


def _column_edge(edges: list[float]) -> float:
    """The left edge of a column, from the left edges of its lines.

    The edge is the largest cluster of the edges, not the smallest: a
    column's lines mostly start at its margin, and now and then one is
    set further in.
    """
    ordered = sorted(edges)
    cluster = [ordered[0]]
    largest = cluster
    for edge in ordered[1:]:
        if edge - cluster[-1] <= 20:
            cluster.append(edge)
            continue
        if len(cluster) > len(largest):
            largest = cluster
        cluster = [edge]
    if len(cluster) > len(largest):
        largest = cluster
    return largest[0]


def _split_at_gutter(
    lines: list[dict], lanes: list[list[dict]]
) -> tuple[list[dict], list[dict], float] | None:
    """Cut a block's lines into the two columns they carry."""
    gutter = _column_edge([line["x0"] for line in lanes[1]]) - 8.0

    left_lines: list[dict] = []
    right_lines: list[dict] = []
    for line in lines:
        words = line.get("words", [])
        left = [word for word in words if word["x0"] < gutter]
        right = [word for word in words if word["x0"] >= gutter]
        if left:
            left_lines.append(
                {**line, "text": " ".join(w["text"] for w in left), "words": left}
            )
        if right:
            right_lines.append(
                {**line, "text": " ".join(w["text"] for w in right), "words": right}
            )
    return left_lines, right_lines, gutter


def _reading_order(blocks: list[Block], columns: list[tuple[float, float]]) -> list[Block]:
    """Put a page's blocks in the order a reader would.

    A page that carries two columns is read down the left column and
    then down the right. A page whose columns the PDF's text layer
    gathered into one block is read the same way: the block was split
    into its lanes, and the lanes are read in turn.

    Where a page carries a full-width section above the columns, that
    section comes first.
    """
    regions: dict[str, dict] = {}
    plain: list[Block] = []
    for block in blocks:
        region_id = getattr(block, "_region", None)
        if region_id is None:
            plain.append(block)
            continue
        region = regions.setdefault(
            region_id,
            {"y0": block.y0, "y1": block.y1, "gutter": 0.0, "lanes": {}},
        )
        region["y0"] = min(region["y0"], block.y0)
        region["y1"] = max(region["y1"], block.y1)
        region["gutter"] = getattr(block, "_gutter", 0.0)
        region["lanes"].setdefault(getattr(block, "_lane", 0), []).append(block)

    if not regions:
        ordered: list[Block] = []
        for index, (left, right) in enumerate(columns):
            column_blocks = [
                b
                for b in blocks
                if _column_index(b, columns) == index
                and getattr(b, "_class", "body") not in ("head", "folio")
            ]
            column_blocks.sort(key=lambda b: (b.y0, b.x0))
            ordered.extend(column_blocks)
        return ordered

    # A block that is not part of a region but sits inside one belongs
    # to the lane it is set in.
    assigned: set[int] = set()
    for block in plain:
        for region in regions.values():
            if region["y0"] - 2 <= block.y0 <= region["y1"] + 2:
                lane = 0 if block.x0 < region["gutter"] else 1
                region["lanes"].setdefault(lane, []).append(block)
                assigned.add(id(block))
                break

    items: list[tuple[float, int, list[Block]]] = []
    for region in regions.values():
        for lane, lane_blocks in region["lanes"].items():
            lane_blocks.sort(key=lambda b: (b.y0, b.x0))
            items.append((region["y0"], lane, lane_blocks))
    for block in plain:
        if id(block) in assigned:
            continue
        items.append((block.y0, -1, [block]))
    items.sort(key=lambda item: (item[0], item[1]))

    ordered = []
    for _, _, item_blocks in items:
        ordered.extend(item_blocks)
    return ordered


def _classify(
    pages: list[dict],
    title: str = "",
) -> list[dict]:
    """Label every block on every page.

    The running head is found document-wide: a block in the top margin
    that repeats on a later page is a running head. A head that appears
    only on the first page is the article's title, which stays.
    """
    # Which top-margin blocks repeat?
    top_texts: dict[str, int] = {}
    for page in pages:
        height = page["height"]
        for block in page["blocks"]:
            if block.y1 <= height * HEAD_BAND:
                key = re.sub(r"\s+", " ", block.text).strip().lower()
                top_texts[key] = top_texts.get(key, 0) + 1

    title_key = re.sub(r"\s+", " ", title).strip().lower()

    # The column geometry is a property of the document as a whole, but
    # each page decides for itself: an issue carries one-column pages
    # and two-column pages side by side.
    document_height = statistics.median(
        [b.median_height for page in pages for b in page["blocks"]] or [0.0]
    )
    gutters = _detect_gutters(pages, document_height)

    output = []
    for page_index, page in enumerate(pages):
        height = page["height"]
        width = page["width"]
        body_height = _body_median_height(page)

        for block in page["blocks"]:
            key = re.sub(r"\s+", " ", block.text).strip().lower()

            # A folio: a bare number in the bottom margin.
            if BARE_NUMBER_RE.match(block.text) and block.y0 >= height * FOLIO_BAND:
                block_class = "folio"
            # A running folio: a page number at the head of the page. The
            # reprinted articles carry their original journal's page
            # numbers up top, and they are set larger than the body prose,
            # so without this they would be read as section headings.
            elif (
                block.y0 < height * TOP_FOLIO_BAND
                and (
                    BARE_NUMBER_RE.match(block.text)
                    or FOLIO_RULE_RE.match(block.text)
                )
            ):
                block_class = "folio"
            # A running head: in the top margin, and either repeating across
            # pages, naming the journal, or an abbreviation of the article
            # title (the correspondence pages carry one of those).
            elif block.y1 <= height * HEAD_BAND and (
                top_texts.get(key, 0) > 1
                or JOURNAL_HEAD_RE.match(block.text)
                or (title_key and title_key.startswith(key) and len(key) >= 4)
            ):
                block_class = "head"
            # A footnote: in the lower part of the page and set smaller
            # than the body prose. A block of prose is exempt: a shared
            # page may carry an article's continuation at the foot of
            # the page, in a smaller type than the rest of it.
            elif (
                block.y0 >= height * FOOTNOTE_BAND
                and block.median_height < body_height * 0.94
                and not (len(block.lines) >= 4 and len(block.text) >= 120)
            ):
                block_class = "footnote"
            # A footnote marked with an asterisk, in the early issues. These
            # are set at the same size as the body, so the marker is the
            # only thing that distinguishes them.
            elif (
                block.y0 >= height * FOOTNOTE_BAND
                and block.text.lstrip().startswith("* ")
            ):
                block_class = "footnote"
            # A heading. A heading may run to two or three lines, so the
            # test is that every line of the block is set larger than the
            # body prose — not that the block is one line.
            elif (
                block.median_height > body_height * 1.02
                and all(line["height"] > body_height * 1.02 for line in block.lines)
                and len(block.text) < HEADING_MAX_CHARS
            ):
                block_class = "heading"
            else:
                block_class = "body"

            block._class = block_class  # type: ignore[attr-defined]

        # A block that gathers two columns is split into its lanes, so
        # that the reading order can put one column before the other.
        expanded: list[Block] = []
        for block in page["blocks"]:
            expanded.extend(_split_lanes(block))
        page["blocks"] = expanded

        # A footnote may be set inside the body block rather than as its
        # own block. The early issues print footnotes marked with an
        # asterisk, and the PDF's text layer runs them straight on from
        # the last paragraph of the page. Split them out here.
        for block in page["blocks"]:
            if getattr(block, "_class", "body") != "body":
                continue
            split_at = _asterisk_footnote_line(block, height)
            if split_at is None:
                continue
            head, tail = block.lines[:split_at], block.lines[split_at:]
            if not head or not tail:
                continue
            _rebuild_block(block, head)
            footnote = _rebuild_block(Block.__new__(Block), tail)
            footnote._class = "footnote"  # type: ignore[attr-defined]
            page["blocks"].append(footnote)

        # Reading order: by column, then top to bottom within the column.
        # The running head and the folio are page furniture, not content,
        # so they stay out of the column flow entirely.
        columns = _page_columns(page, body_height, gutters)
        ordered = _reading_order(page["blocks"], columns)

        # A block that spans both columns (a full-width title) comes first.
        if len(columns) > 1 and not any(
            getattr(b, "_region", None) for b in page["blocks"]
        ):
            left, right = columns[0][0], columns[-1][1]
            full_width = [
                b for b in ordered if b.x0 <= left + 2 and b.x1 >= right - 2
            ]
            spanning = [b for b in full_width if _spans_columns(b, columns)]
            spanning.sort(key=lambda b: b.y0)
            ordered = [b for b in ordered if b not in spanning] + spanning

        output.append(
            {
                "number": len(output) + 1,
                "width": round(width, 1),
                "height": round(height, 1),
                "body_height": round(body_height, 2),
                "columns": len(columns),
                "blocks": [
                    {**b.to_json(), "class": getattr(b, "_class", "body")}
                    for b in ordered
                ],
                "furniture": {
                    "heads": [
                        b.text
                        for b in page["blocks"]
                        if getattr(b, "_class", "body") == "head"
                    ],
                    "folios": [
                        b.text
                        for b in page["blocks"]
                        if getattr(b, "_class", "body") == "folio"
                    ],
                },
            }
        )
    return output


def _asterisk_footnote_line(block: Block, page_height: float) -> int | None:
    """The index of the line that starts an asterisked footnote, if any.

    The early issues mark their footnotes with an asterisk. In the PDF's
    text layer the footnote runs on directly from the last paragraph of
    the page, with no block boundary, so it has to be found by the
    asterisk and its position near the foot of the page.
    """
    for index, line in enumerate(block.lines):
        if not line["text"].lstrip().startswith("* "):
            continue
        if line["y0"] < page_height * 0.80:
            continue
        # Only the tail of the block can be a footnote.
        if index < len(block.lines) // 2:
            continue
        return index
    return None


def _rebuild_block(block: Block, lines: list[dict]) -> Block:
    """Replace a block's geometry and text with that of a line subset."""
    block.lines = lines
    block.text = "\n".join(line["text"] for line in lines)
    block.x0 = min(line["x0"] for line in lines)
    block.x1 = max(line["x0"] + len(line["text"]) * 4 for line in lines)
    block.y0 = lines[0]["y0"]
    block.y1 = lines[-1]["y1"]
    block.heights = [line["height"] for line in lines]
    block._threshold_cache = None
    return block


def _column_index(block: Block, columns: list[tuple[float, float]]) -> int:
    centre = (block.x0 + block.x1) / 2
    for index, (left, right) in enumerate(columns):
        if left <= centre < right:
            return index
    return 0


def _spans_columns(block: Block, columns: list[tuple[float, float]]) -> bool:
    if len(columns) < 2:
        return False
    left, right = columns[0][0], columns[-1][1]
    return block.x0 <= left + 4 and block.x1 >= right - 4


def _strip_furniture(page: dict) -> dict:
    """Remove the page furniture and the scan's ornament from a page.

    The folios, the notes that say where an article resumes, the rules
    and the rows of asterisks the scan leaves behind, and the tiny blocks
    of the shaded title boxes are all furniture. What is left is prose.
    """
    height = page["height"]
    body_height = page["body_height"] or 1.0
    folio: int | None = None
    cues: list[int] = []

    kept_blocks: list[dict] = []
    for block in page["blocks"]:
        block_class = block.get("class", "body")
        if block_class == "head":
            continue
        if block_class == "folio":
            # The folio itself: the page number the journal prints.
            match = FOLIO_RULE_RE.match(block["text"].strip()) or BARE_NUMBER_RE.match(
                block["text"].strip()
            )
            if match and folio is None:
                folio = int(re.sub(r"\D", "", match.group(1)) or 0) or None
            continue
        # An ornament: type set far below the body's size. A footnote is
        # set below the body's size too, so it is exempt. So is a block
        # of prose: a shared page may carry an article's continuation in
        # a smaller type than the rest of the page.
        prose_block = len(block["lines"]) >= 3 and len(block["text"]) >= 60
        if (
            block_class != "footnote"
            and block["median_height"] < body_height * ORNAMENT_HEIGHT
            and not prose_block
        ):
            continue

        kept_lines: list[dict] = []
        for line in block["lines"]:
            text = line["text"].strip()
            if not text:
                continue
            # A folio: a bare number, at the head or the foot of the page.
            if BARE_NUMBER_RE.match(text) or FOLIO_RULE_RE.match(text):
                line_y = line.get("y0", 0.0)
                if not (line_y < height * TOP_FOLIO_BAND or line_y > height * FOLIO_BAND):
                    kept_lines.append(line)
                    continue
                number = int(re.sub(r"\D", "", text) or 0)
                if number:
                    if folio is None:
                        folio = number
                    continue
            # The notes that say where an article resumes. The page
            # number they name is kept: the ownership rules need it.
            cue = CONTINUED_CUE_RE.search(text)
            if cue:
                cues.append(int(cue.group(1)))
                continue
            if any(pattern.match(text) for pattern in FURNITURE_LINE_RES):
                continue
            # A rule, a row of asterisks, a stray mark.
            if EMPTY_LINE_RE.match(text):
                continue
            # Type set far below the body's size: ornament. A block of
            # prose is exempt: a shared page may carry an article's
            # continuation in a smaller type than the rest of the page.
            if not prose_block and line["height"] < body_height * ORNAMENT_HEIGHT:
                continue
            kept_lines.append(line)

        if not kept_lines:
            continue
        if len(kept_lines) != len(block["lines"]):
            block = dict(block)
            block["text"] = "\n".join(line["text"] for line in kept_lines)
            block["lines"] = kept_lines
        kept_blocks.append(block)

    page = dict(page)
    page["blocks"] = kept_blocks
    page["folio"] = folio
    page["cues"] = cues
    return page


def _issue_pdf_url(issue_number: int) -> str | None:
    """The URL of the whole issue's PDF, from the issue's own record."""
    path = ISSUE_DIR / f"issue-{issue_number:02d}.json"
    if not path.exists():
        return None
    data = json.loads(path.read_text(encoding="utf-8"))
    return data.get("pdfUrl")


def _issue_pages(issue_number: int, force: bool = False) -> list[dict]:
    """The extracted pages of a whole issue, cached on disk.

    The issue PDF is the journal itself: it carries the contents page
    that says which article starts on which page, and it carries the
    pages an article's own PDF leaves out.
    """
    cache_dir = RAW_ROOT / f"issue-{issue_number:02d}" / "_issue"
    meta_path = cache_dir / "meta.json"
    if meta_path.exists() and not force:
        meta = json.loads(meta_path.read_text(encoding="utf-8"))
        if meta.get("pages"):
            return [
                json.loads((cache_dir / name).read_text(encoding="utf-8"))
                for name in sorted(meta["pages"])
            ]

    url = _issue_pdf_url(issue_number)
    if not url:
        return []
    pdf_path = PDF_CACHE / f"issue-{issue_number:02d}.pdf"
    if not _download(url, pdf_path):
        return []

    pages = _strip_furniture_all(_classify(_parse_pdf(pdf_path)))
    pages = _number_pages(pages)

    cache_dir.mkdir(parents=True, exist_ok=True)
    names = []
    for page in pages:
        name = f"p{page['pdf_page']:03d}.json"
        (cache_dir / name).write_text(
            json.dumps(page, indent=1, ensure_ascii=False) + "\n", encoding="utf-8"
        )
        names.append(name)
    (cache_dir / "meta.json").write_text(
        json.dumps({"issue": issue_number, "pages": names}, indent=2) + "\n",
        encoding="utf-8",
    )
    return pages


def _strip_furniture_all(pages: list[dict]) -> list[dict]:
    return [_strip_furniture(page) for page in pages]


def _number_pages(pages: list[dict]) -> list[dict]:
    """Give every page of an issue its journal page number.

    The journal's page numbers count from the first page after the front
    matter. The contents page is the front matter's last page, so the
    first page after it is page 1.
    """
    offset = None
    votes: dict[int, int] = {}
    for index, page in enumerate(pages):
        folio = page.get("folio")
        if folio:
            votes[index - folio] = votes.get(index - folio, 0) + 1
    if votes:
        offset = max(votes.items(), key=lambda item: item[1])[0]
    if offset is None:
        # No folio to count from: the contents page is the front
        # matter's last page, so the page after it is page 1.
        for index, page in enumerate(pages):
            for block in page["blocks"]:
                if any(
                    CONTENTS_RE.match(line["text"].strip()) for line in block["lines"]
                ):
                    offset = index
                    break
            else:
                continue
            break
    if offset is None:
        offset = 2

    numbered = []
    for index, page in enumerate(pages):
        number = max(0, index - offset)
        page = dict(page)
        page["number"] = number
        page["pdf_page"] = index + 1
        numbered.append(page)
    return numbered


def _word_set(text: str) -> set[str]:
    return set(re.findall(r"[a-z0-9]+", text.lower()))


def _page_key(page: dict) -> str:
    """A key that identifies a page by its text."""
    text = "\n".join(block.get("text", "") for block in page.get("blocks", []))
    return re.sub(r"\s+", " ", text).strip()[:80]


def _match_issue_pages(
    article_pages: list[dict], issue_pages: list[dict]
) -> list[int]:
    """The journal page number of each page of an article's own PDF.

    The pages are matched to the issue by their words. The two renders
    are not identical — the article's PDF drops the author line under
    the title, and the scans differ in places — so the match is by
    similarity rather than by exact text. A page that matches nothing
    is reported as unknown.
    """
    issue_words = [_word_set(page_text_of(page)) for page in issue_pages]

    numbers: list[int] = []
    for page in article_pages:
        words = _word_set(page_text_of(page))
        if not words:
            numbers.append(0)
            continue
        best_number = 0
        best_score = 0.0
        for candidate, candidate_words in zip(issue_pages, issue_words):
            if not candidate_words:
                continue
            union = len(words | candidate_words)
            if not union:
                continue
            score = len(words & candidate_words) / union
            if score > best_score:
                best_score = score
                best_number = candidate["number"]
        numbers.append(best_number if best_score >= 0.35 else 0)
    return numbers


def page_text_of(page: dict) -> str:
    """All the text of a page, blocks joined."""
    return "\n".join(block.get("text", "") for block in page.get("blocks", []))


def _blocks_of_the_article(
    page: dict, article_words: dict[int, set[str]]
) -> list[dict]:
    """The blocks of a page that the article's own PDF carries.

    A page of the issue may carry matter that is not the article's: an
    announcement of a convention, a letter to the editor, the text of
    the article that shares the page. The article's own PDF is the
    article, so a block whose words the PDF does not carry is dropped.
    """
    words = article_words.get(page.get("number") or 0)
    if not words:
        return list(page.get("blocks", []))
    kept = []
    for block in page.get("blocks", []):
        block_words = [
            word
            for word in re.findall(r"[a-z0-9']+", block.get("text", "").lower())
            if len(word) > 2
        ]
        if len(block_words) >= 5:
            shared = sum(1 for word in block_words if word in words)
            if shared < len(block_words) * 0.5:
                continue
        kept.append(block)
    return kept


def _ends_a_sentence(text: str) -> bool:
    """Whether a block's text ends a sentence."""
    stripped = text.rstrip()
    return bool(stripped) and stripped[-1] in ".!?\"'"


def _drop_the_trailing_notice(blocks: list[dict]) -> list[dict]:
    """Drop the journal's announcement that follows an article.

    The journal prints its notices for a convention on the same page as
    the article that ends there. The notice is set in headings and
    short lines, it comes after the article's prose has finished, and
    it is not the article's.
    """
    last_prose = None
    for index, block in enumerate(blocks):
        if block.get("class") != "body":
            continue
        if _ends_a_sentence(block.get("text", "")):
            last_prose = index
    if last_prose is None or last_prose == len(blocks) - 1:
        return blocks
    trailing = blocks[last_prose + 1 :]
    if sum(len(block.get("text", "")) for block in trailing) > 600:
        return blocks
    if not any(block.get("class") == "heading" for block in trailing):
        return blocks
    return blocks[: last_prose + 1]


def _download(url: str, dest: Path) -> bool:
    if dest.exists() and dest.stat().st_size > 0:
        return True
    dest.parent.mkdir(parents=True, exist_ok=True)
    req = urllib.request.Request(url, headers={"User-Agent": "brf2-fulltext/1.0"})
    try:
        with urllib.request.urlopen(req, timeout=120) as resp:
            if resp.status != 200:
                return False
            dest.write_bytes(resp.read())
    except Exception as exc:  # noqa: BLE001 - network errors are expected
        print(f"    download failed: {exc}", file=sys.stderr)
        return False
    return True


def extract(article: dict, force: bool = False) -> dict:
    slug = article["slug"]
    data = article["data"]
    pdf_link = data.get("pdfLink")
    issue_number = data.get("issueNumber")
    issue_dir = (
        f"issue-{issue_number:02d}" if isinstance(issue_number, int) else "issue-unknown"
    )
    out_dir = RAW_ROOT / issue_dir / slug

    if out_dir.exists() and any(out_dir.glob("p*.json")) and not force:
        meta_path = out_dir / "meta.json"
        if meta_path.exists():
            return {**json.loads(meta_path.read_text(encoding="utf-8")), "skipped": True}

    if not pdf_link:
        return {"slug": slug, "status": "skipped", "reason": "no pdfLink"}

    pdf_path = PDF_CACHE / f"{slug}.pdf"
    if not _download(pdf_link, pdf_path):
        return {"slug": slug, "status": "skipped", "reason": "download failed"}

    title = data.get("title", "")
    pages = _strip_furniture_all(_classify(_parse_pdf(pdf_path), title=title))

    # The journal page number of each page, so that the ownership rules
    # can tell the article's own pages from its neighbours'.
    issue_pages: list[dict] = []
    if isinstance(issue_number, int):
        issue_pages = _issue_pages(issue_number, force=force)
    numbers = _match_issue_pages(pages, issue_pages)
    issue_by_number = {page["number"]: page for page in issue_pages}
    for page, number in zip(pages, numbers):
        page["number"] = number or page.get("pdf_page", 0)
        page["folio"] = page.get("folio")
        # The article's own PDF is a re-render and it drops the note
        # that says where the article resumes; the issue's page has it.
        if not page.get("cues"):
            source = issue_by_number.get(page["number"])
            if source is not None:
                page["cues"] = list(source.get("cues", []))

    # Trim the pages to the blocks that belong to this article.
    trimmed, notes = ownership.trim_article(pages, title, issue_by_number)

    # The article's own PDF is the article; the issue's page may carry
    # other matter beside it — a notice of a convention, a letter to the
    # editor. A block whose words the article's own PDF does not carry
    # is not the article's.
    article_words = {
        page["number"]: _word_set(page_text_of(page))
        for page in pages
        if page.get("number")
    }
    trimmed = [
        {**page, "blocks": _blocks_of_the_article(page, article_words)}
        for page in trimmed
    ]

    # The journal's notices for a convention are printed on the page
    # the article ends on. They are not the article's.
    if trimmed:
        last = trimmed[-1]
        trimmed[-1] = {
            **last,
            "blocks": _drop_the_trailing_notice(last.get("blocks", [])),
        }

    # The article's own title box is page furniture: the site supplies
    # the title.
    if trimmed:
        first = trimmed[0]
        body_height = first.get("body_height") or 1.0
        kept = []
        for block in first["blocks"]:
            if (
                block["median_height"] > body_height * TITLE_HEIGHT
                and len(block["text"]) < 200
            ):
                continue
            kept.append(block)
        trimmed[0] = {**first, "blocks": kept}

    if out_dir.exists():
        for old in list(out_dir.glob("p*.txt")) + list(out_dir.glob("p*.json")):
            old.unlink()
    out_dir.mkdir(parents=True, exist_ok=True)

    counts = {"body": 0, "heading": 0, "footnote": 0, "head": 0, "folio": 0}
    for index, page in enumerate(trimmed, start=1):
        number = index
        body_text = "\n\n".join(
            block["text"]
            for block in page["blocks"]
            if block["class"] in ("body", "heading")
        )
        (out_dir / f"p{number:03d}.txt").write_text(body_text, encoding="utf-8")
        (out_dir / f"p{number:03d}.json").write_text(
            json.dumps(page, indent=1, ensure_ascii=False) + "\n", encoding="utf-8"
        )
        for block in page["blocks"]:
            counts[block["class"]] = counts.get(block["class"], 0) + 1
        counts["head"] += len(page["furniture"]["heads"])
        counts["folio"] += len(page["furniture"]["folios"])

    meta = {
        "slug": slug,
        "status": "ok",
        "pdf": str(pdf_path.relative_to(REPO_ROOT)),
        "pages": len(trimmed),
        "journal_pages": [page["number"] for page in trimmed],
        "notes": notes,
        "columns": sorted({page["columns"] for page in trimmed}),
        "blocks": counts,
        "chars": sum(len(b["text"]) for p in trimmed for b in p["blocks"]),
    }
    (out_dir / "meta.json").write_text(
        json.dumps(meta, indent=2) + "\n", encoding="utf-8"
    )
    return meta


def _load_articles() -> list[dict]:
    out = []
    for path in sorted((REPO_ROOT / "src" / "content" / "journal").glob("*.json")):
        data = json.loads(path.read_text(encoding="utf-8"))
        out.append({"slug": path.stem, "path": path, "data": data})
    return out


def _pick(articles: list[dict], slug: str | None, issue: int | None) -> list[dict]:
    if slug:
        hits = [a for a in articles if a["slug"] == slug]
        if not hits:
            sys.exit(f"extract: no article with slug {slug!r}")
        return hits
    if issue is not None:
        hits = [a for a in articles if a["data"].get("issueNumber") == issue]
        if not hits:
            sys.exit(f"extract: no articles in issue {issue}")
        return hits
    return articles


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--slug")
    parser.add_argument("--issue", type=int)
    parser.add_argument("--force", action="store_true", help="re-extract even if cached")
    args = parser.parse_args(argv)

    articles = _pick(_load_articles(), args.slug, args.issue)
    failures = 0
    for article in articles:
        result = extract(article, force=args.force)
        status = result.get("status", "ok")
        if status != "ok":
            failures += 1
            print(f"  {article['slug']}: {status} ({result.get('reason', '')})")
            continue
        extra = " (cached)" if result.get("skipped") else ""
        blocks = result["blocks"]
        print(
            f"  {article['slug']}: {result['pages']} pages "
            f"(journal {result.get('journal_pages')}), "
            f"cols={result['columns']}, "
            f"body={blocks['body']} head={blocks['heading']} "
            f"fn={blocks['footnote']} folio={blocks['folio']}{extra}"
        )
    return 1 if failures else 0


if __name__ == "__main__":
    sys.exit(main())
