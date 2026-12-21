"""Read the old Squarespace site.

The old site is the only source of the conference audio, the 2012 and 2014
conference programmes and the article PDFs that are not yet on R2, so the
migration reads it directly.  Everything here is read-only: pages are cached
on disk, fetched with a browser user agent, and parsed with a small HTML
walker that understands just enough of the Squarespace markup.

Two shapes of markup carry audio:

* a paragraph or list item whose text links to an ``.mp3`` (the conference
  pages of the older years), and
* a ``sqs-audio-embed`` block, which carries the title, the author and the
  duration in ``data-`` attributes (the newer conference pages).

Both are reduced to the same record: a title, a speaker, the kind of
recording, the position within the conference and the file's URL.
"""

from __future__ import annotations

import hashlib
import os
import re
import subprocess
import time
from dataclasses import dataclass, field
from html import unescape
from html.parser import HTMLParser
from typing import Iterable

ORIGIN = "https://www.britishreformed.org"
USER_AGENT = (
    "Mozilla/5.0 (X11; Linux x86_64) AppleWebKit/537.36 (KHTML, like Gecko) "
    "Chrome/126.0 Safari/537.36"
)

# The default cache.  The old site is the only copy of these files, so the
# pages are kept on disk between runs: a fetch that fails halfway through
# does not throw away what has already been read.
DEFAULT_CACHE = os.environ.get(
    "BRF_ASSET_CACHE",
    os.path.join(os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__)))), "scratch", "asset-migration"),
)

MP3_RE = re.compile(r"\.mp3$", re.IGNORECASE)


# --------------------------------------------------------------------------
# fetching
# --------------------------------------------------------------------------


def cache_path(path: str, cache: str = DEFAULT_CACHE) -> str:
    return os.path.join(cache, "pages", path.strip("/").replace("/", "_") + ".html")


def fetch(path: str, cache: str = DEFAULT_CACHE, refresh: bool = False) -> str:
    """Return the HTML of an old-site path, from the cache when possible."""
    fn = cache_path(path, cache)
    os.makedirs(os.path.dirname(fn), exist_ok=True)
    if refresh or not os.path.exists(fn) or os.path.getsize(fn) == 0:
        url = path if path.startswith("http") else ORIGIN + path
        for attempt in range(5):
            if os.path.exists(fn):
                os.remove(fn)
            subprocess.run(
                ["curl", "-sL", "--fail", "-A", USER_AGENT, url, "-o", fn],
                check=False,
            )
            if os.path.exists(fn) and os.path.getsize(fn) > 0:
                break
            time.sleep(2 * (attempt + 1))
        else:
            raise RuntimeError(f"the old site did not return {url}")
    with open(fn, encoding="utf-8", errors="replace") as fh:
        return fh.read()


def resolve(url: str) -> tuple[str, int]:
    """Follow a Squarespace ``/s/`` short link to the file it serves.

    Returns the final URL and its content length.  ``/s/`` links redirect to
    ``static1.squarespace.com``; the same file is sometimes reachable under
    several names, so the final URL is what identifies the file.
    """
    full = url if url.startswith("http") else ORIGIN + url
    head = subprocess.run(
        ["curl", "-sIL", "-A", USER_AGENT, full], capture_output=True, text=True
    ).stdout
    locations = re.findall(r"(?im)^location:\s*(\S+)", head)
    lengths = re.findall(r"(?im)^content-length:\s*(\d+)", head)
    return (locations[-1] if locations else full), (int(lengths[-1]) if lengths else 0)


def download(url: str, dest: str) -> tuple[str, int]:
    """Fetch a file to disk.  Returns its SHA-256 and its size."""
    os.makedirs(os.path.dirname(dest), exist_ok=True)
    full = url if url.startswith("http") else ORIGIN + url
    subprocess.run(
        ["curl", "-sL", "--fail", "-A", USER_AGENT, full, "-o", dest], check=True
    )
    digest = hashlib.sha256()
    size = 0
    with open(dest, "rb") as fh:
        for chunk in iter(lambda: fh.read(1 << 20), b""):
            digest.update(chunk)
            size += len(chunk)
    return digest.hexdigest(), size


# --------------------------------------------------------------------------
# a very small HTML tree
# --------------------------------------------------------------------------


class Node:
    __slots__ = ("tag", "attrs", "children", "parent", "text")

    def __init__(self, tag: str, attrs: dict[str, str] | None = None, parent: "Node | None" = None):
        self.tag = tag
        self.attrs = attrs or {}
        self.children: list["Node | str"] = []
        self.parent = parent
        self.text = ""

    def walk(self):
        yield self
        for child in self.children:
            if isinstance(child, Node):
                yield from child.walk()

    def inner_text(self) -> str:
        parts: list[str] = []
        for chunk in self.children:
            parts.append(chunk if isinstance(chunk, str) else chunk.inner_text())
        return "".join(parts)

    def find_all(self, tag: str) -> list["Node"]:
        return [n for n in self.walk() if n.tag == tag]


VOID = {"area", "base", "br", "col", "embed", "hr", "img", "input", "link", "meta", "param", "source", "track", "wbr"}
SKIP = {"script", "style"}


class TreeBuilder(HTMLParser):
    def __init__(self) -> None:
        super().__init__(convert_charrefs=True)
        self.root = Node("#root")
        self.stack = [self.root]
        self.skip_depth = 0

    def handle_starttag(self, tag, attrs):
        if tag in SKIP:
            self.skip_depth += 1
            return
        if self.skip_depth:
            return
        node = Node(tag, {k: (v or "") for k, v in attrs}, self.stack[-1])
        self.stack[-1].children.append(node)
        if tag not in VOID:
            self.stack.append(node)

    def handle_startendtag(self, tag, attrs):
        if tag in SKIP or self.skip_depth:
            return
        node = Node(tag, {k: (v or "") for k, v in attrs}, self.stack[-1])
        self.stack[-1].children.append(node)

    def handle_endtag(self, tag):
        if tag in SKIP:
            self.skip_depth = max(0, self.skip_depth - 1)
            return
        if self.skip_depth:
            return
        for i in range(len(self.stack) - 1, 0, -1):
            if self.stack[i].tag == tag:
                del self.stack[i:]
                return

    def handle_data(self, data):
        if self.skip_depth:
            return
        self.stack[-1].children.append(data)


def parse_tree(html: str) -> Node:
    builder = TreeBuilder()
    builder.feed(html)
    return builder.root


def clean(text: str) -> str:
    text = unescape(text)
    text = text.replace(" ", " ").replace("“", '"').replace("”", '"')
    text = text.replace("‘", "'").replace("’", "'").replace("—", "-").replace("–", "-")
    text = re.sub(r"\s+", " ", text)
    return text.strip()


# --------------------------------------------------------------------------
# the old site's conference audio
# --------------------------------------------------------------------------


@dataclass
class Item:
    """One recording on a conference page."""

    year: int
    title: str
    speaker: str = ""
    kind: str = "speech"
    number: int | None = None
    urls: list[str] = field(default_factory=list)
    section: str = ""

    @property
    def slug(self) -> str:
        base = re.sub(r"[^a-z0-9]+", "-", self.title.lower()).strip("-")
        return base or "recording"

    def to_dict(self) -> dict:
        return {
            "year": self.year,
            "title": self.title,
            "speaker": self.speaker,
            "kind": self.kind,
            "number": self.number,
            "urls": self.urls,
            "section": self.section,
        }


# Section headings the old site uses, and the kind of recording they hold.
KIND_BY_SECTION = [
    (r"lord'?s day|sunday sermon|sunday service|morning service|evening service", "lords-day"),
    (r"special lecture", "special-lecture"),
    (r"introduction|introductory|opening address|welcome", "special-lecture"),
    (r"video|outro|thank", "outro"),
]

SPEAKER_RE = re.compile(
    r"\(\s*((?:Prof|Rev|Dr|Mr|Mrs|Mrn)\.?\s+[A-Z][\w.'\-]*(?:\s+[A-Z][\w.'\-]*)*)\s*\)"
)
DASHED_SPEAKER_RE = re.compile(
    r"\s*[-–]\s*((?:Prof|Rev|Dr|Mr|Mrs|Mrn)\.?\s+[A-Z][\w.'\-]*(?:\s+[A-Z][\w.'\-]*)*)\s*$"
)

# The speakers the old site names, in the form this project publishes them.
SPEAKERS = {
    "prof. d. engelsma": "Prof. D. Engelsma",
    "prof. david engelsma": "Prof. D. Engelsma",
    "prof. david j. engelsma": "Prof. D. Engelsma",
    "engelsma": "Prof. D. Engelsma",
    "prof. engelsma": "Prof. D. Engelsma",
    "prof. h. engelsma": "Prof. D. Engelsma",
    "prof. hanko": "Prof. H. Hanko",
    "prof. h. hanko": "Prof. H. Hanko",
    "prof. h. hanko": "Prof. H. Hanko",
    "prof. herman hanko": "Prof. H. Hanko",
    "hanko": "Prof. H. Hanko",
    "prof. b. gritters": "Prof. B. Gritters",
    "prof. barry gritters": "Prof. B. Gritters",
    "gritters": "Prof. B. Gritters",
    "rev. a. stewart": "Rev. A. Stewart",
    "rev. angus stewart": "Rev. A. Stewart",
    "angus stewart": "Rev. A. Stewart",
    "stewart": "Rev. A. Stewart",
    "rev. a. lanning": "Rev. A. Lanning",
    "rev. angus lanning": "Rev. A. Lanning",
    "lanning": "Rev. A. Lanning",
    "rev. m. mcgeown": "Rev. M. McGeown",
    "rev. martyn mcgeown": "Rev. M. McGeown",
    "mcgeown": "Rev. M. McGeown",
    "dr. d. allen": "Dr. D. Allen",
    "dr. david allen": "Dr. D. Allen",
}


def _speaker_from(text: str) -> str:
    """Pull the speaker out of a line such as ``... (Prof. D. Engelsma)``."""
    matches = SPEAKER_RE.findall(text)
    if matches:
        return matches[-1].strip()
    dashed = DASHED_SPEAKER_RE.findall(text)
    if dashed:
        return dashed[-1].strip()
    return ""


def _kind_from_section(section: str, title: str) -> str:
    for pattern, kind in KIND_BY_SECTION:
        if re.search(pattern, section, re.IGNORECASE):
            return kind
    if re.search(r"lord'?s day", title, re.IGNORECASE):
        return "lords-day"
    if re.search(r"special lecture", title, re.IGNORECASE):
        return "special-lecture"
    if re.search(r"introduction|opening address|welcome", title, re.IGNORECASE):
        return "special-lecture"
    return "speech"


def _speaker_from(text: str) -> str:
    """Pull the speaker out of a line such as ``... (Prof. D. Engelsma)``."""
    tail = text[-140:]
    matches = SPEAKER_RE.findall(tail)
    if matches:
        return matches[-1].strip()
    dashed = re.search(
        r"\s*[-–]\s*((?:Prof|Rev|Dr|Mr|Mrs|Mrn)\.?\s*[A-Z][\w.\- ]{2,40})\s*$", tail
    )
    if dashed:
        return dashed.group(1).strip()
    return ""


def _abbreviate_speaker(name: str) -> str:
    """``Prof. David Engelsma`` -> ``Prof. D. Engelsma``.

    The conference entries in this project name their speakers with the
    initial, which is how the old site's own conference pages write them.
    """
    name = name.strip()
    if not name:
        return name
    key = re.sub(r"\s+", " ", name.lower()).replace("  ", " ")
    if key in SPEAKERS:
        return SPEAKERS[key]
    parts = name.split()
    honorific = ""
    if parts and parts[0].rstrip(".") in {"Prof", "Rev", "Dr", "Mr", "Mrs", "Mrn"}:
        honorific = parts[0]
        parts = parts[1:]
    if len(parts) < 2:
        return name
    first, last = parts[0], " ".join(parts[1:])
    if len(first) == 1:
        return f"{honorific} {first}. {last}".strip()
    return f"{honorific} {first[0]}. {last}".strip()


def _section_of(node: Node, sections: list[tuple[int, str]]) -> str:
    """The heading that precedes a node in the document."""
    best = ""
    for index, text in sections:
        if index < node._index:  # type: ignore[attr-defined]
            best = text
    return best


LINK_LABELS = {"improved", "original", "download", "here", "audio", "mp3", "listen", "notes", "click here"}


def _title_for(anchors: list[Node], block: str) -> str:
    """The title of a recording.

    Most links carry the title in their own text.  The 1992 conference page
    is the exception: there the links are labelled "improved" and "original"
    and the title is in the text of the line.
    """
    anchor_text = clean(anchors[0].inner_text()).strip('"“”')
    if anchor_text.lower() not in LINK_LABELS and len(anchor_text) > 2:
        title = anchor_text
        # Some pages put the speaker inside the link text.
        speaker_in_link = re.search(
            r"\s*[-–]\s*((?:Prof|Rev|Dr|Mr|Mrs|Mrn)\.?\s*[A-Z][\w.\- ]{2,40})\s*$", title
        )
        if speaker_in_link:
            title = title[: speaker_in_link.start()].strip()
        return title
    text = block
    for label in LINK_LABELS:
        text = re.sub(r"\b" + re.escape(label) + r"\b", " ", text, flags=re.IGNORECASE)
    text = text.replace("|", " ")
    text = clean(text)
    # Drop the speaker: either "Title - Prof. X" or "Title (Prof. X)".
    text = re.sub(r"\s*[-–]\s*(?:Prof|Rev|Dr|Mr|Mrs|Mrn)\.?\s*[A-Z][\w.\- ]{2,40}$", "", text)
    text = re.sub(r"\s*\((?:Prof|Rev|Dr|Mr|Mrs|Mrn)\.?\s*[A-Z][\w.\- ]{2,40}\)\s*$", "", text)
    text = re.sub(r"^\d{1,2}[.)]?\s+", "", clean(text))
    return clean(text).strip('"“”')


def conference_items(html: str, year: int) -> list[Item]:
    """Every recording listed on a conference page, in conference order."""
    root = parse_tree(html)

    # Document order for every node, so a heading can be tied to what follows.
    order: dict[int, int] = {}
    for i, node in enumerate(root.walk()):
        order[id(node)] = i

    sections: list[tuple[int, str]] = []
    for node in root.walk():
        if node.tag in {"p", "h1", "h2", "h3", "h4", "strong", "b"}:
            text = clean(node.inner_text())
            if text and len(text) < 80 and not MP3_RE.search(text):
                sections.append((order[id(node)], text))

    items: list[Item] = []
    seen: set[int] = set()

    def section_before(index: int) -> str:
        best = ""
        for pos, text in sections:
            if pos < index:
                best = text
            else:
                break
        return best

    # 1. paragraphs and list items that link to an mp3.
    for node in root.walk():
        if node.tag not in {"p", "li"}:
            continue
        anchors = [
            a
            for a in node.find_all("a")
            if MP3_RE.search(a.attrs.get("href", "").split("?")[0])
        ]
        if not anchors:
            continue
        # A nested <p> inside an <li> would otherwise give the same link twice.
        if id(node) in seen:
            continue
        seen.add(id(node))
        block = clean(node.inner_text())
        urls = []
        for a in anchors:
            href = a.attrs.get("href", "")
            if href not in urls:
                urls.append(href)
        title = _title_for(anchors, block)
        section = section_before(order[id(node)])
        number_match = re.match(r"^(\d{1,2})[.)]?\s", block)
        speaker_text = block
        for label in LINK_LABELS:
            speaker_text = re.sub(r"\b" + re.escape(label) + r"\b", " ", speaker_text, flags=re.IGNORECASE)
        speaker_text = speaker_text.replace("|", " ")
        items.append(
            Item(
                year=year,
                title=title,
                speaker=_abbreviate_speaker(_speaker_from(speaker_text)),
                kind=_kind_from_section(section, title),
                number=int(number_match.group(1)) if number_match else None,
                urls=urls,
                section=section,
            )
        )

    # 2. audio blocks, which carry their own title, author and duration.
    for node in root.walk():
        if node.attrs.get("class", "") != "sqs-audio-embed":
            continue
        url = node.attrs.get("data-asset-url", "")
        if not url or not MP3_RE.search(url):
            continue
        title = clean(node.attrs.get("data-title", ""))
        author = _abbreviate_speaker(clean(node.attrs.get("data-author", "")))
        section = section_before(order[id(node)])
        items.append(
            Item(
                year=year,
                title=title.strip('"“”'),
                speaker=author,
                kind=_kind_from_section(section, title),
                number=None,
                urls=[url],
                section=section,
            )
        )

    return _order_items(_merge_items(items))


def _merge_items(items: list[Item]) -> list[Item]:
    """One recording, one item.

    The same recording can be reached in more than one way: a list item and
    the paragraph inside it, or a link and an audio block for the same file.
    Items that carry the same title and the same speaker are the same
    recording, and their links are gathered together.
    """
    merged: list[Item] = []
    index: dict[tuple[str, str], Item] = {}
    for item in items:
        key = (item.title.strip().lower(), item.speaker.strip().lower())
        existing = index.get(key)
        if existing is None:
            index[key] = item
            merged.append(item)
            continue
        for url in item.urls:
            if url not in existing.urls:
                existing.urls.append(url)
    return merged


def _order_items(items: list[Item]) -> list[Item]:
    """Put the recordings in the order they were given at the conference.

    The older conference pages list their speeches in reverse (6 down to 1),
    so numbered items are sorted by their number and unnumbered ones (the
    opening address, the Lord's Day sermons, the special lectures) keep the
    order they appear in on the page, after the numbered speeches.
    """
    numbered = [item for item in items if item.number is not None]
    unnumbered = [item for item in items if item.number is None]
    numbered.sort(key=lambda item: item.number or 0)
    return numbered + unnumbered


def podcast_items(html: str, year: int) -> list[Item]:
    """Every recording listed on a page of the old podcast collection."""
    root = parse_tree(html)
    items: list[Item] = []
    for node in root.walk():
        if node.attrs.get("class", "") != "sqs-audio-embed":
            continue
        url = node.attrs.get("data-asset-url", "")
        if not url or not MP3_RE.search(url):
            continue
        title = clean(node.attrs.get("data-title", ""))
        author = _abbreviate_speaker(clean(node.attrs.get("data-author", "")))
        items.append(
            Item(year=year, title=title, speaker=author, kind="speech", urls=[url])
        )
    return items


def unique_urls(items: Iterable[Item]) -> list[str]:
    seen: list[str] = []
    for item in items:
        for url in item.urls:
            if url not in seen:
                seen.append(url)
    return seen
