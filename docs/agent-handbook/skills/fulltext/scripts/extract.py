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
    which is indistinguishable from a footnote marker that happens to be
    the last line. Position settles it: a folio is in the bottom margin.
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

Output
------

    scratch/fulltext/raw/issue-NN/<slug>/pNNN.txt   the page's text
    scratch/fulltext/raw/issue-NN/<slug>/pNNN.json  the page's structure

The JSON records, per page, the reading-order blocks with their class
(`body`, `heading`, `footnote`, `head`, `folio`), the column each block
came from, and whether a line carries a superscript footnote marker.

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

REPO_ROOT = Path(__file__).resolve().parents[5]
RAW_ROOT = REPO_ROOT / "scratch" / "fulltext" / "raw"
PDF_CACHE = REPO_ROOT / "scratch" / "fulltext" / "pdfs"

XHTML = "{http://www.w3.org/1999/xhtml}"

# The journal name, in the shapes the corpus sets it.
JOURNAL_HEAD_RE = re.compile(
    r"^\s*(?:british\s+reformed\s+journ?a?l?|reformed\s+journal|brj)\b",
    re.IGNORECASE,
)

# A bare number: a folio, or a footnote marker.
BARE_NUMBER_RE = re.compile(r"^\s*(\d{1,4})\s*$")

# The bottom margin, as a fraction of page height, that holds the folio.
FOLIO_BAND = 0.90

# The band at the top of the page that holds the running head.
HEAD_BAND = 0.08

# Footnotes sit in the lower part of the page.
FOOTNOTE_BAND = 0.70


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
            self._threshold_cache = self.median_height * 0.75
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


def _detect_columns(pages: list[dict], body_height: float) -> list[tuple[float, float]]:
    """Return the x-ranges of the text columns, decided document-wide.

    A two-column page has two clusters of blocks that do not overlap
    horizontally, each carrying several blocks, running down the page side
    by side. A single-column page has one cluster.

    The decision is made across the whole document rather than page by
    page. A correspondence page can carry only one block in its left
    column, and the running head and folio bridge the gutter — a
    page-by-page test sees one column where there are two.

    The test is deliberately strict. A heading is narrower than the body
    prose around it, and a full-width title is wider, so naive
    centre-splitting mistakes both for columns.
    """
    candidates: list[Block] = []
    for page in pages:
        height = page["height"]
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

    if len(candidates) < 6:
        return [(0.0, pages[0]["width"])]

    # Cluster the blocks by horizontal overlap.
    clusters: list[list[Block]] = []
    for block in sorted(candidates, key=lambda b: b.x0):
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

    if len(clusters) != 2:
        return [(0.0, pages[0]["width"])]

    clusters.sort(key=lambda c: min(b.x0 for b in c))
    left, right = clusters

    # The columns must not overlap horizontally.
    left_edge = max(b.x1 for b in left)
    right_edge = min(b.x0 for b in right)
    if left_edge >= right_edge - 2:
        return [(0.0, pages[0]["width"])]

    return [(0.0, right_edge), (right_edge, pages[0]["width"])]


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

    # The column geometry is a property of the document, not the page.
    document_height = statistics.median(
        [b.median_height for page in pages for b in page["blocks"]] or [0.0]
    )
    columns = _detect_columns(pages, document_height)

    output = []
    for page in pages:
        height = page["height"]
        width = page["width"]
        body_height = _body_median_height(page)

        for block in page["blocks"]:
            key = re.sub(r"\s+", " ", block.text).strip().lower()

            # A folio: a bare number in the bottom margin.
            if BARE_NUMBER_RE.match(block.text) and block.y0 >= height * FOLIO_BAND:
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
            # than the body prose.
            elif (
                block.y0 >= height * FOOTNOTE_BAND
                and block.median_height < body_height * 0.94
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
            # A heading: a single line, set larger than the body prose.
            elif (
                block.is_single_line
                and block.median_height > body_height * 1.02
                and len(block.text) < 160
            ):
                block_class = "heading"
            else:
                block_class = "body"

            block._class = block_class  # type: ignore[attr-defined]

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
        ordered: list[Block] = []
        for index, (left, right) in enumerate(columns):
            column_blocks = [
                b
                for b in page["blocks"]
                if _column_index(b, columns) == index
                and getattr(b, "_class", "body") not in ("head", "folio")
            ]
            column_blocks.sort(key=lambda b: (b.y0, b.x0))
            ordered.extend(column_blocks)

        # A block that spans both columns (a full-width title) comes first.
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

    pages = _classify(_parse_pdf(pdf_path), title=data.get("title", ""))
    if not pages:
        return {"slug": slug, "status": "skipped", "reason": "no text extracted"}

    if out_dir.exists():
        for old in list(out_dir.glob("p*.txt")) + list(out_dir.glob("p*.json")):
            old.unlink()
    out_dir.mkdir(parents=True, exist_ok=True)

    counts = {"body": 0, "heading": 0, "footnote": 0, "head": 0, "folio": 0}
    for page in pages:
        number = page["number"]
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
        "pages": len(pages),
        "columns": sorted({page["columns"] for page in pages}),
        "blocks": counts,
        "chars": sum(len(b["text"]) for p in pages for b in p["blocks"]),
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
            f"  {article['slug']}: {result['pages']} pages, "
            f"cols={result['columns']}, "
            f"body={blocks['body']} head={blocks['heading']} "
            f"fn={blocks['footnote']} folio={blocks['folio']}{extra}"
        )
    return 1 if failures else 0


if __name__ == "__main__":
    sys.exit(main())
