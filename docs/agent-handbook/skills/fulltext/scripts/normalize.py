#!/usr/bin/env python3
"""normalize.py — stage 2 of the BRJ full-text pipeline.

Takes the structured extraction produced by `extract.py` and renders it
into the text the LLM pass consumes.

The extractor has already done the hard structural work using the PDF's
own geometry: it knows which blocks are body prose, which are headings,
which are footnotes, and which are page furniture (running heads and
folios), and it has put the blocks into reading order. This stage turns
that structure into prose:

  * headings become `##` markers, so the LLM pass does not have to guess
    which lines are headings;
  * footnote blocks are moved out of the body and gathered under the page
    they came from, with their markers;
  * superscript footnote markers — which the extractor finds by their
    smaller type size — are made explicit;
  * words hyphenated across a line break are rejoined;
  * soft hyphens (U+00AD) left inside words by the PDF's text layer are
    removed.

Output is one text file per article:

    scratch/fulltext/normalized/issue-NN/<slug>.txt

with the body and the footnotes separated, and the pages kept apart so
the LLM pass can stay page-aligned. Page alignment is the pipeline's
defence against silent truncation — a single long call can stop mid
sentence and still look complete (see `references/fulltext-pipeline.md`).

Usage:
    python3 scripts/normalize.py --slug <slug>
    python3 scripts/normalize.py --issue 1
"""

from __future__ import annotations

import argparse
import json
import re
import sys
from pathlib import Path

REPO_ROOT = Path(__file__).resolve().parents[5]
RAW_ROOT = REPO_ROOT / "scratch" / "fulltext" / "raw"
NORM_ROOT = REPO_ROOT / "scratch" / "fulltext" / "normalized"

SOFT_HYPHEN = "\u00ad"

# A word split across a line break: a letter, a hyphen, then the end of
# the line. The join is done after the layout is gone, on the joined
# paragraph text, so the hyphen that ends a line is unambiguous.
HYPHEN_BREAK_RE = re.compile(r"([A-Za-z\u00c0-\u024f])[-‐‑]\s*\n\s*")

# A superscript marker rendered as its own word.
MARKER_RE = re.compile(r"(?<![\w.])([^\s]{1,12})(?=\s|$)")

# The section of notes at the foot of an article: the article's
# footnotes, printed as a list.
NOTES_HEADING_RE = re.compile(r"^#{0,6}\s*(?:notes|footnotes)\s*$", re.IGNORECASE)

# One entry of that list: "1. The text of the note."
NOTE_ENTRY_RE = re.compile(r"^\s*(\d{1,3})[.)]\s+(.*)$")


def _note_definitions(text: str) -> list[str]:
    """Render a list of notes as `[^N]: text` definitions."""
    definitions: list[str] = []
    current: str | None = None
    for line in text.split("\n"):
        stripped = line.strip()
        if not stripped:
            continue
        match = NOTE_ENTRY_RE.match(stripped)
        if match:
            current = f"[^{match.group(1)}]: {match.group(2).strip()}"
            definitions.append(current)
            continue
        if current is not None:
            # The note carries on to the next line.
            definitions[-1] += " " + stripped
            continue
        current = None
    return definitions


def _dehyphenate(text: str) -> str:
    """Rejoin words that were hyphenated across a line break."""
    return HYPHEN_BREAK_RE.sub(r"\1", text)


def _mark_superscripts(text: str, lines: list[dict]) -> str:
    """Flag the superscript footnote markers the extractor found.

    The extractor reports, per line, the words set smaller than the body
    type — the footnote markers. They are rewritten as `[^N]` so the LLM
    pass can pair them with the footnote definitions without having to
    infer which stray digits are markers.
    """
    markers: list[str] = []
    for line in lines:
        for word in line.get("superscripts", []):
            word = word.strip()
            if word and word not in markers:
                markers.append(word)
    if not markers:
        return text
    for marker in markers:
        # A marker is a bare token; only replace it where it stands alone.
        text = re.sub(
            rf"(?<![\w.]){re.escape(marker)}(?![\w])",
            f"[^{marker}]",
            text,
            count=1,
        )
    return text


def _footnote_definitions(text: str, page: int) -> str:
    """Render a page's footnotes as explicit `[^N]: text` definitions.

    The BRJ prints a footnote as its marker alone on a line, with the
    text beneath it. Spelling that out as a definition gives the LLM pass
    an unambiguous template to copy, instead of making it infer where one
    footnote stops and the next begins.

    The early issues mark their footnotes with an asterisk, and the scan
    has lost the anchor that pointed at them in the prose. Those are
    named `[^asterisk-pN]` so they cannot collide with each other, and
    the LLM pass places the anchor at the end of the page's last
    paragraph.
    """
    lines = text.split("\n")
    definitions: list[str] = []
    current: str | None = None
    asterisk_count = 0

    def _asterisk_name() -> str:
        nonlocal asterisk_count
        asterisk_count += 1
        return f"asterisk-p{page}-{asterisk_count}"

    for line in lines:
        stripped = line.strip()
        if not stripped:
            continue

        marker_match = re.match(r"^(\d{1,3})\s*$", stripped)
        if marker_match:
            current = f"[^{marker_match.group(1)}]:"
            definitions.append(current)
            continue

        if stripped.startswith("* "):
            current = f"[^{_asterisk_name()}]:"
            definitions.append(current)
            stripped = stripped[2:].strip()

        if current is None:
            current = f"[^{_asterisk_name()}]:"
            definitions.append(current)

        definitions[-1] += " " + stripped

    return "\n\n".join(definitions)


def normalize_article(slug: str) -> dict:
    matches = list(RAW_ROOT.glob(f"*/{slug}"))
    if not matches:
        return {"slug": slug, "status": "skipped", "reason": "no raw text (run extract.py)"}

    raw_dir = matches[0]
    meta = json.loads((raw_dir / "meta.json").read_text(encoding="utf-8"))
    issue_dir = raw_dir.parent.name

    body_pages: list[str] = []
    footnote_pages: list[str] = []
    in_notes = False

    for page_path in sorted(raw_dir.glob("p*.json")):
        page = json.loads(page_path.read_text(encoding="utf-8"))
        number = page["number"]

        body_parts: list[str] = []
        footnotes: list[str] = []

        for block in page["blocks"]:
            text = block["text"].replace(SOFT_HYPHEN, "")
            if block["class"] == "heading":
                body_parts.append(f"## {text.strip()}")
                continue
            if block["class"] == "footnote":
                footnotes.append(text.strip())
                continue
            if block["class"] not in ("body",):
                continue
            text = _mark_superscripts(text, block.get("lines", []))
            body_parts.append(text.strip())

        body = "\n\n".join(part for part in body_parts if part)
        body = _dehyphenate(body)

        # A section of notes at the foot of the article is the article's
        # footnotes, printed as a list rather than at the foot of the
        # page they belong to. They are moved to the definitions, where
        # the markers in the prose can find them.
        parts = body.split("\n\n")
        notes_index = None
        for index, part in enumerate(parts):
            if NOTES_HEADING_RE.match(part.strip()):
                notes_index = index
                break
        if notes_index is not None:
            prose = "\n\n".join(parts[:notes_index])
            notes = "\n\n".join(parts[notes_index + 1 :])
            in_notes = True
        elif in_notes:
            prose = ""
            notes = body
        else:
            prose = body
            notes = ""

        if prose:
            body_pages.append(f"<<<PAGE {number}>>>\n{prose}\n")

        if notes:
            definitions = _note_definitions(notes)
            if definitions:
                footnote_pages.append(
                    f"<<<FOOTNOTES PAGE {number}>>>\n" + "\n".join(definitions) + "\n"
                )

    out_dir = NORM_ROOT / issue_dir
    out_dir.mkdir(parents=True, exist_ok=True)
    out_path = out_dir / f"{slug}.txt"

    parts = ["\n".join(body_pages)]
    if footnote_pages:
        parts.append("\n".join(footnote_pages))
    out_path.write_text("\n".join(parts), encoding="utf-8")

    return {
        "slug": slug,
        "status": "ok",
        "issue": issue_dir,
        "pages": meta.get("pages"),
        "chars": len(out_path.read_text(encoding="utf-8")),
        "output": str(out_path.relative_to(REPO_ROOT)),
        "columns": meta.get("columns"),
    }


def _article_meta(slug: str) -> dict:
    path = REPO_ROOT / "src" / "content" / "journal" / f"{slug}.json"
    if not path.exists():
        return {}
    return json.loads(path.read_text(encoding="utf-8"))


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--slug")
    parser.add_argument("--issue", type=int)
    args = parser.parse_args(argv)

    slugs = sorted(p.stem for p in (REPO_ROOT / "src" / "content" / "journal").glob("*.json"))
    if args.slug:
        slugs = [args.slug]
    elif args.issue is not None:
        slugs = [
            slug
            for slug in slugs
            if _article_meta(slug).get("issueNumber") == args.issue
        ]

    failures = 0
    for slug in slugs:
        result = normalize_article(slug)
        if result["status"] != "ok":
            failures += 1
            print(f"  {slug}: {result['status']} ({result.get('reason', '')})")
            continue
        print(
            f"  {slug}: {result['pages']} pages, cols={result['columns']}, "
            f"{result['chars']} chars -> {result['output']}"
        )
    return 1 if failures else 0


if __name__ == "__main__":
    sys.exit(main())
