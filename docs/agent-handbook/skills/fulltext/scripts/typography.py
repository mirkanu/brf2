#!/usr/bin/env python3
"""typography.py — scripture-range normalisation for BRJ article bodies.

A shared helper used by two places:

* `llm_pass.py` calls `fix_scripture_ranges()` on the assembled body before
  it is written, so a range comes out with an en dash every time.
* `validate.py` imports `BOOK_NAMES` for rule 4, so the check and the
  fix agree on what a scripture reference looks like.

Why it is a script and not a prompt instruction
-----------------------------------------------

The LLM prompt already asks for en dashes in ranges, and the model mostly
complies. It does not comply everywhere: measured over journal issue 2,
`Matthew 3:16-17`, `Isaiah 63:7-10` and eight other ranges came back with
an ASCII hyphen while the rest of the article was clean. A rule that the
model satisfies *usually* is not a rule; the range is a mechanical
transformation over a known pattern, so it is done mechanically.

What is converted
-----------------

`<book> <chapter>:<verse>-<verse>` becomes `<book> <chapter>:<verse>–<verse>`,
with the dash an en dash (U+2013). `<book> <chapter>-<chapter>` is converted
the same way.

What is deliberately *not* converted
------------------------------------

Anything that is not a book name followed by numbers. In particular date
ranges such as `(1616-1683)` and hyphenated words are left alone: the
pattern requires a known book name immediately before the numbers, so a
date cannot match it.

Usage:
    python3 scripts/typography.py src/content/journal/*.md
    python3 scripts/typography.py --check src/content/journal/*.md
"""

from __future__ import annotations

import argparse
import re
import sys
from pathlib import Path

EN_DASH = "–"

# The book names, spelled out and abbreviated, as they appear in the
# journal. The spelled-out forms are what the LLM usually writes; the
# abbreviations are what the editor's house style uses in shorter notes.
#
# Kept in one list so the fixer and the validator's rule 4 cannot drift
# apart: a range the fixer handles is a range rule 4 can see.
BOOK_NAMES = [
    # Old Testament
    "Genesis", "Gen", "Genes",
    "Exodus", "Exod", "Ex",
    "Leviticus", "Lev",
    "Numbers", "Num",
    "Deuteronomy", "Deut", "Deut",
    "Joshua", "Josh",
    "Judges", "Judg",
    "Ruth",
    "1 Samuel", "2 Samuel", "Samuel", "1 Sam", "2 Sam",
    "1 Kings", "2 Kings", "Kings", "1 Kings", "2 Kings",
    "1 Chronicles", "2 Chronicles", "Chronicles", "1 Chron", "2 Chron",
    "Ezra", "Nehemiah", "Neh", "Esther", "Esth",
    "Job", "Psalms", "Psalm", "Ps", "Proverbs", "Prov",
    "Ecclesiastes", "Eccl", "Song of Solomon", "Song",
    "Isaiah", "Isa", "Jeremiah", "Jer", "Lamentations", "Lam",
    "Ezekiel", "Ezek", "Daniel", "Dan", "Hosea", "Hos",
    "Joel", "Amos", "Obadiah", "Obad", "Jonah",
    "Micah", "Mic", "Nahum", "Nah", "Habakkuk", "Hab",
    "Zephaniah", "Zeph", "Haggai", "Hag", "Zechariah", "Zech",
    "Malachi", "Mal",
    # New Testament
    "Matthew", "Matt", "Mark", "Luke", "John",
    "Acts", "Romans", "Rom",
    "1 Corinthians", "2 Corinthians", "Corinthians", "1 Cor", "2 Cor",
    "Galatians", "Gal", "Ephesians", "Eph",
    "Philippians", "Phil", "Colossians", "Col",
    "1 Thessalonians", "2 Thessalonians", "Thessalonians", "1 Thess", "2 Thess",
    "1 Timothy", "2 Timothy", "Timothy", "1 Tim", "2 Tim",
    "Titus", "Philemon", "Phlm",
    "Hebrews", "Heb",
    "James", "Jas",
    "1 Peter", "2 Peter", "Peter", "1 Pet", "2 Pet",
    "1 John", "2 John", "3 John",
    "Jude", "Revelation", "Rev",
]

# Longest first, so "1 Corinthians" is tried before "Corinthians" and
# before a bare "John" inside "1 John".
_ALTERNATION = "|".join(
    re.escape(name) for name in sorted(set(BOOK_NAMES), key=len, reverse=True)
)

# "1 Cor. 5:11-12", "Gen 1:1-2", "Ps. 104:8-10", "John 1:14-18".
# The optional leading digit covers the numbered books ("1 John 3:2-4"),
# and the optional dot covers the abbreviated house style.
_RANGE_RE = re.compile(
    r"\b((?:\d\s)?(?:" + _ALTERNATION + r")\.?)\s+(\d+):(\d+)\s*-\s*(\d+)"
    r"|"
    r"\b((?:\d\s)?(?:" + _ALTERNATION + r")\.?)\s+(\d+)\s*-\s*(\d+)"
)


def fix_scripture_ranges(text: str) -> str:
    """Replace the ASCII hyphen in a scripture range with an en dash.

    Only ranges are touched. A date range or a hyphenated word has no
    book name in front of it, so it does not match.
    """
    def _verse(match: re.Match) -> str:
        book, chapter, verse, end = match.group(1), match.group(2), match.group(3), match.group(4)
        return f"{book} {chapter}:{verse}{EN_DASH}{end}"

    def _chapter(match: re.Match) -> str:
        book, start, end = match.group(5), match.group(6), match.group(7)
        return f"{book} {start}{EN_DASH}{end}"

    return _RANGE_RE.sub(lambda m: _verse(m) if m.group(1) else _chapter(m), text)


def find_scripture_ranges(text: str) -> list[str]:
    """Return the scripture ranges in `text` that still use an ASCII hyphen."""
    hits: list[str] = []
    for match in _RANGE_RE.finditer(text):
        hits.append(match.group(0))
    return hits


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("files", nargs="+", type=Path)
    parser.add_argument(
        "--check",
        action="store_true",
        help="report the ranges that would change; do not write anything",
    )
    args = parser.parse_args(argv)

    changed = 0
    for path in args.files:
        try:
            original = path.read_text(encoding="utf-8")
        except OSError as exc:
            print(f"{path}: read failed: {exc}", file=sys.stderr)
            return 2
        fixed = fix_scripture_ranges(original)
        if fixed == original:
            continue
        changed += 1
        if args.check:
            print(f"{path}: {len(find_scripture_ranges(original))} range(s) to fix")
        else:
            path.write_text(fixed, encoding="utf-8")
            print(f"{path}: {len(find_scripture_ranges(original))} range(s) fixed")
    if not changed:
        print("no scripture ranges to fix")
    return 0


if __name__ == "__main__":
    sys.exit(main())
