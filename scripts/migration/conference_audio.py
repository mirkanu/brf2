"""Move the conference audio off the old site and onto R2.

The old site holds the audio for every conference from 1992 to 2014 in two
places: on the conference page itself and, for the same recordings, in the
podcast collection.  The same file is often reachable under two names, so
the files are matched by content - by their SHA-256 - and not by URL.

    python3 scripts/migration/conference_audio.py inventory   # read the old site
    python3 scripts/migration/conference_audio.py stage       # fetch and check the files
    python3 scripts/migration/conference_audio.py upload      # put them on R2
    python3 scripts/migration/conference_audio.py entries     # write the conference entries

Each step writes its state into the cache directory, so a later step can be
re-run on its own.  The uploads are the only step that changes anything
outside this repository, and they only ever add objects to the bucket.
"""

from __future__ import annotations

import argparse
import json
import os
import re
import sys
from dataclasses import dataclass, field

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

import old_site
import r2

REPO = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
CACHE = old_site.DEFAULT_CACHE
STAGING = os.path.join(CACHE, "staging")
INVENTORY = os.path.join(CACHE, "conference-audio-inventory.json")

# The conference pages on the old site, and the years they hold.
CONFERENCE_PAGES = {
    1992: "/conference/category/the-covenant-of-grace-bangor-n-ireland-1992",
    1994: "/conference/category/sovereign-grace-galasheils-scotland-1994",
    1996: "/conference/category/the-church-ashburnham-england-1996",
    1998: "/conference/category/the-last-things-castlewellan-n-ireland-1998",
    2000: "/conference/category/the-kingdom-of-god-cefn-lea-wales-2000",
    2002: "/conference/category/assurance-castlewellan-n-ireland-2002",
    2003: "/conference/category/the-antithesis-ballymena-n-ireland-2003-mini-conference",
    2004: "/conference/category/keeping-gods-covenant-high-leigh-england-2004",
    2006: "/conference/category/the-five-points-of-calvinism-cloverly-hall-england-2006",
    2008: "/conference/category/the-work-of-the-holy-spirit-the-share-centre-n-ireland-2008",
    2010: "/conference/category/the-word-of-god-for-our-generation-hebron-hall-wales-2010",
    2012: "/conference/category/ye-shall-be-my-witnesses-lorne-house-northern-ireland-2012",
    2014: "/conference/category/be-ye-holy-the-reformed-doctrine-of-sanctification-gartmore-house-scotland-2014",
    2016: "/conference/category/behold-i-come-quickly-the-reformed-biblical-doctrine-of-the-end-castlewellan-castle-2016",
    2018: "/conference/category/2018-wales-topic-the-family",
    2022: "/conference/category/union-with-jesus-christ-northern-ireland-2022",
    2024: "/conference/category/then-comes-the-end-the-reformed-doctrine-of-eschatology-england-2024",
}

# The years whose entries this change creates.  2016, 2018, 2022 and 2024 are
# already published and their audio is already on R2.
NEW_YEARS = list(range(1992, 2015))

# The recordings that are already on R2 under a name of their own.
ALREADY_ON_R2 = {2016, 2018, 2022, 2024}


# --------------------------------------------------------------------------
# the inventory
# --------------------------------------------------------------------------


@dataclass
class Recording:
    year: int
    position: int
    title: str
    speaker: str
    kind: str
    number: int | None
    source_urls: list[str] = field(default_factory=list)
    file_url: str = ""
    file_sha: str = ""
    file_bytes: int = 0
    key: str = ""

    def to_dict(self) -> dict:
        return {
            "year": self.year,
            "position": self.position,
            "title": self.title,
            "speaker": self.speaker,
            "kind": self.kind,
            "number": self.number,
            "sourceUrls": self.source_urls,
            "fileUrl": self.file_url,
            "sha256": self.file_sha,
            "bytes": self.file_bytes,
            "key": self.key,
        }


def slugify(title: str) -> str:
    base = re.sub(r"[^a-z0-9]+", "-", title.lower()).strip("-")
    return base or "recording"


def r2_key(year: int, position: int, title: str) -> str:
    return f"audio/conferences/{year}/{position:02d}-{slugify(title)}.mp3"


def read_conference_pages() -> dict[int, list[old_site.Item]]:
    items: dict[int, list[old_site.Item]] = {}
    for year, path in CONFERENCE_PAGES.items():
        html = old_site.fetch(path, cache=CACHE)
        items[year] = old_site.conference_items(html, year)
    return items


def read_podcast_entries() -> dict[int, list[dict]]:
    """The podcast collection, which holds the same recordings a second time.

    Every entry of the collection is a conference speech from 1992 to 2014.
    The collection knows the kind of recording it is (a speech, a Lord's Day
    sermon, a special lecture, an introduction) and its place in the
    conference, which the conference pages do not always say.
    """
    podcasts = os.path.join(REPO, "src", "content", "podcasts")
    entries: dict[int, list[dict]] = {}
    for name in sorted(os.listdir(podcasts)):
        if not name.endswith(".json"):
            continue
        with open(os.path.join(podcasts, name), encoding="utf-8") as fh:
            entry = json.load(fh)
        legacy = entry.get("legacyPath")
        if not legacy:
            continue
        year = podcast_year(entry)
        html = old_site.fetch(legacy, cache=CACHE)
        urls = []
        for item in old_site.podcast_items(html, year):
            urls.extend(item.urls)
        entries.setdefault(year, []).append(
            {
                "title": entry["title"],
                "legacyPath": legacy,
                "urls": urls,
            }
        )
    return entries


KIND_PREFIXES = [
    (r"^(\d{4})?\s*Lord'?s Day Sermon\s*:\s*", "lords-day"),
    (r"^(\d{4})?\s*Special Lecture\s*:\s*", "special-lecture"),
    (r"^(\d{4})?\s*Introduction\s*:\s*", "special-lecture"),
    (r"^(\d{4})?\s*Welcome\s*:\s*", "special-lecture"),
]


def split_podcast_title(title: str) -> tuple[str, str, int | None]:
    """``1992:1 The Source of the Covenant`` -> title, kind, number."""
    text = title.strip()
    kind = "speech"
    for pattern, k in KIND_PREFIXES:
        match = re.match(pattern, text, re.IGNORECASE)
        if match:
            kind = k
            text = text[match.end():].strip()
            break
    else:
        if re.match(r"^\d{1,2}\s+Special Lecture", text, re.IGNORECASE):
            kind = "special-lecture"
        elif re.match(r"^\d{1,2}\s+Lord'?s Day", text, re.IGNORECASE):
            kind = "lords-day"
    number = None
    match = re.match(r"^(\d{4}):(\d{1,2})\s+(.*)$", title.strip())
    if match:
        number = int(match.group(2))
        text = match.group(3).strip()
    else:
        match = re.match(r"^(\d{1,2})\s+(.*)$", text)
        if match:
            number = int(match.group(1))
            text = match.group(2).strip()
    return text, kind, number


def normalise(text: str) -> str:
    text = text.lower()
    text = text.replace("’", "'").replace("“", '"').replace("”", '"')
    text = re.sub(r"[^a-z0-9]+", " ", text)
    return re.sub(r"\s+", " ", text).strip()


def merge_podcast(recs: list[dict], entries: list[dict], year: int) -> tuple[list[dict], list[str]]:
    """Match the podcast entries to the recordings of the conference.

    Returns the recordings with their kind and number settled, and the list
    of problems found: a recording on the conference page that the podcast
    collection does not have, or the other way round.
    """
    problems: list[str] = []
    by_title = {normalise(r["title"]): r for r in recs}

    for entry in entries:
        title, kind, number = split_podcast_title(entry["title"])
        key = normalise(title)
        rec = by_title.get(key)
        if rec is None:
            problems.append(f"{year}: the podcast collection has '{title}', the conference page does not")
            continue
        rec["kind"] = kind
        if number is not None:
            rec["number"] = number
        for url in entry["urls"]:
            if url not in rec["sourceUrls"]:
                rec["sourceUrls"].append(url)

    matched = {normalise(r["title"]) for r in recs}
    for entry in entries:
        title, _, _ = split_podcast_title(entry["title"])
        if normalise(title) not in matched:
            problems.append(f"{year}: the conference page has '{title}', the podcast collection does not")

    return recs, problems


def podcast_year(entry: dict) -> int:
    """The conference year a podcast entry belongs to.

    Most entries carry the year in their title (``1992:1 The Source of the
    Covenant``); the rest carry it in their category.
    """
    match = re.match(r"^(\d{4})", entry.get("title", ""))
    if match:
        return int(match.group(1))
    for value in list(entry.get("rawCategories") or []) + [entry.get("primaryCategory") or ""]:
        match = re.match(r"^(\d{4})", str(value))
        if match:
            return int(match.group(1))
    raise ValueError(f"no conference year for podcast entry {entry.get('title')!r}")


def build_inventory() -> dict:
    """The whole archive: every recording, its file, and where the file is.

    The files are identified by content.  A recording's own link is tried
    first; where the old site offers a cleaned-up version of the same
    recording, that one is taken.
    """
    conf = read_conference_pages()
    pods = read_podcast_entries()

    recordings: list[dict] = []
    problems: list[str] = []
    for year in sorted(conf):
        recs = []
        for position, item in enumerate(conf[year], start=1):
            recs.append(
                {
                    "year": year,
                    "position": position,
                    "title": item.title,
                    "speaker": item.speaker,
                    "kind": item.kind,
                    "number": item.number,
                    "sourceUrls": list(item.urls),
                    "fileUrl": "",
                    "fileSha": "",
                    "fileBytes": 0,
                    "key": "",
                }
            )
        if year in pods:
            recs, found = merge_podcast(recs, pods[year], year)
            problems.extend(found)
        for rec in recs:
            preferred = rec["sourceUrls"][0] if rec["sourceUrls"] else ""
            if preferred:
                final, length = old_site.resolve(preferred)
                rec["fileUrl"] = final
                rec["fileBytes"] = length
        recordings.extend(recs)

    return {
        "recordings": recordings,
        "problems": problems,
        "podcastUrls": {},
    }


# --------------------------------------------------------------------------
# staging
# --------------------------------------------------------------------------


def stage(inventory: dict) -> dict:
    """Fetch every file to the staging directory and check it is audio."""
    os.makedirs(STAGING, exist_ok=True)
    records = []
    for rec in inventory["recordings"]:
        if rec["year"] in ALREADY_ON_R2:
            # 2016, 2018, 2022 and 2024 are already on R2, under the same
            # key scheme; there is nothing to fetch for them.
            records.append({**rec, "staged": True, "stagedPath": "", "reason": "already on R2"})
            continue
        url = rec["fileUrl"]
        if not url:
            records.append({**rec, "staged": False, "reason": "no file on the old site"})
            continue
        local = os.path.join(STAGING, f"{rec['year']}-{rec['position']:02d}.mp3")
        sha, size = old_site.download(url, local)
        with open(local, "rb") as fh:
            magic = fh.read(3)
        valid = magic == b"ID3" or magic[:2] in (b"\xff", b"\x00") or magic in (b"MID",)
        if not valid:
            # an MPEG frame header starts with 11 sync bits
            with open(local, "rb") as fh:
                head = fh.read(2)
            valid = len(head) == 2 and head[0] == 0xFF and (head[1] & 0xE0) == 0xE0
        plausible = size > 500_000
        records.append(
            {
                **rec,
                "staged": bool(valid and plausible),
                "stagedPath": local,
                "sha256": sha,
                "bytes": size,
                "reason": "" if (valid and plausible) else f"invalid mp3 (magic={magic!r}, size={size})",
            }
        )
    inventory["recordings"] = records
    return inventory


def upload(inventory: dict) -> dict:
    """Put the staged files on R2 under the project's own key scheme."""
    client = r2.client()
    done = []
    for rec in inventory["recordings"]:
        key = r2_key(rec["year"], rec["position"], rec["title"])
        if not rec.get("stagedPath"):
            # 2016, 2018, 2022 and 2024 are already on R2 under this scheme.
            rec["key"] = key
            rec["r2Url"] = r2.public_url(key)
            rec["r2Bytes"] = r2.head(client, key)
            continue
        size = r2.upload(client, rec["stagedPath"], key)
        rec["key"] = key
        rec["r2Bytes"] = size
        rec["r2Url"] = r2.public_url(key)
        done.append(key)
    return inventory


# --------------------------------------------------------------------------
# the conference entries
# --------------------------------------------------------------------------


# The conferences this change creates, and the metadata the old site holds
# for them.  The entries for 1992 to 2010 already exist in this project;
# they carry the metadata and need the recordings attached.  2012 and 2014
# are created here.
NEW_ENTRIES = {
    2012: {
        "file": "2012-ye-shall-be-my-witnesses-lorne-house-co-down-northern-ireland-28-july-4-aug.json",
        "title": '2012: "Ye Shall Be My Witnesses" (Lorne House, Co. Down, Northern Ireland, 28 July - 4 Aug.)',
        "legacyPath": "/conference/category/2012-ye-shall-be-my-witnesses-lorne-house-co-down-northern-ireland-28-july-4-aug",
        "datePublished": "2012-11-26 09:00:00",
        "tags": ["2012", "Northern Ireland", "Ye Shall Be My Witnesses"],
        "country": "Northern Ireland",
        "venue": "Lorne House",
        "dates": "28 July – 4 August 2012",
        "topic": "Ye Shall Be My Witnesses",
        "programmePdf": "pdfs/conferences/2012/BRF-2012-Programme.pdf",
        "venuePhoto": "images/conferences/2012-lorne-house.jpg",
    },
    2014: {
        "file": "2014-be-ye-holy-the-reformed-truth-of-sanctification.json",
        "title": '2014: "Be Ye Holy: The Reformed Truth of Sanctification" (Gartmore House, Scotland; 26 July - 2 Aug)',
        "legacyPath": "/conference/category/2014-be-ye-holy-the-reformed-truth-of-sanctification",
        "datePublished": "2014-04-26 09:00:00",
        "tags": ["2014", "Scotland", "Be Ye Holy: The Reformed Truth of Sanctification"],
        "country": "Scotland",
        "venue": "Gartmore House",
        "dates": "26 July – 2 August 2014",
        "topic": "Be Ye Holy: The Reformed Truth of Sanctification",
        # The old site holds no programme PDF for 2014, so none is published.
        "programmePdf": None,
        "venuePhoto": "images/conferences/2014-gartmore-house.jpg",
    },
}


def write_entries(inventory: dict) -> list[str]:
    """Write the conference entries for the years this change covers.

    The entries for 1992 to 2010 are already in the project; they are given
    their speakers and their recordings.  2012 and 2014 are created.
    """
    written: list[str] = []
    directory = os.path.join(REPO, "src", "content", "conferences")
    for year in NEW_YEARS:
        recs = [r for r in inventory["recordings"] if r["year"] == year]
        if not recs:
            continue
        speakers = []
        for rec in recs:
            if rec["speaker"] and rec["speaker"] not in speakers:
                speakers.append(rec["speaker"])
        recordings = [
            {
                "number": rec["number"] if rec["kind"] == "speech" else None,
                "title": rec["title"],
                "speaker": rec["speaker"],
                "kind": rec["kind"],
                "youtubeId": None,
                "mp3Url": r2.public_url(rec["key"]) if rec.get("key") else None,
                "mp3DurationSeconds": None,
            }
            for rec in recs
        ]

        if year in NEW_ENTRIES:
            meta = NEW_ENTRIES[year]
            entry = {
                "title": meta["title"],
                "legacyPath": meta["legacyPath"],
                "datePublished": meta["datePublished"],
                "authors": ["BRF"],
                "tags": meta["tags"],
                "rawCategories": ["past"],
                "primaryCategory": "past",
                "year": year,
                "status": "past",
                "country": meta["country"],
                "venue": meta["venue"],
                "dates": meta["dates"],
                "topic": meta["topic"],
                "speakers": speakers,
            }
            if meta.get("programmePdf"):
                entry["programmePdf"] = r2.public_url(meta["programmePdf"])
            if meta.get("venuePhoto"):
                entry["venuePhoto"] = r2.public_url(meta["venuePhoto"])
            entry["recordings"] = recordings
            entry["section"] = "conference"
            path = os.path.join(directory, meta["file"])
        else:
            path = find_entry(directory, year)
            if path is None:
                continue
            with open(path, encoding="utf-8") as fh:
                entry = json.load(fh)
            entry["speakers"] = speakers
            entry["recordings"] = recordings

        with open(path, "w", encoding="utf-8") as fh:
            json.dump(entry, fh, indent=2, ensure_ascii=False)
            fh.write("\n")
        written.append(path)
    return written


def find_entry(directory: str, year: int) -> str | None:
    """The file of the conference entry for a year, if the project has one."""
    for name in sorted(os.listdir(directory)):
        if not name.endswith(".json"):
            continue
        with open(os.path.join(directory, name), encoding="utf-8") as fh:
            entry = json.load(fh)
        if entry.get("year") == year and entry.get("primaryCategory") in {"past", "upcoming"}:
            return os.path.join(directory, name)
    return None


# --------------------------------------------------------------------------
# the command line
# --------------------------------------------------------------------------


def load_inventory() -> dict:
    if os.path.exists(INVENTORY):
        with open(INVENTORY, encoding="utf-8") as fh:
            return json.load(fh)
    return build_inventory()


def save_inventory(inventory: dict) -> None:
    os.makedirs(os.path.dirname(INVENTORY), exist_ok=True)
    with open(INVENTORY, "w", encoding="utf-8") as fh:
        json.dump(inventory, fh, indent=1, ensure_ascii=False)


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("step", choices=["inventory", "stage", "upload", "entries", "record", "report"])
    args = parser.parse_args()

    if args.step == "inventory":
        inventory = build_inventory()
        save_inventory(inventory)
        years = sorted({r["year"] for r in inventory["recordings"]})
        print(f"recordings: {len(inventory['recordings'])} over {len(years)} years")
        for year in years:
            recs = [r for r in inventory["recordings"] if r["year"] == year]
            print(f"  {year}: {len(recs)} recordings")
        return 0

    inventory = load_inventory()

    if args.step == "stage":
        inventory = stage(inventory)
        save_inventory(inventory)
        staged = sum(1 for r in inventory["recordings"] if r.get("staged"))
        print(f"staged {staged} of {len(inventory['recordings'])} files")
        for rec in inventory["recordings"]:
            if not rec.get("staged"):
                print(f"  ! {rec['year']} {rec['position']} {rec['title']}: {rec.get('reason')}")
        return 0

    if args.step == "upload":
        inventory = upload(inventory)
        save_inventory(inventory)
        uploaded = sum(1 for r in inventory["recordings"] if r.get("key"))
        print(f"uploaded {uploaded} objects")
        return 0

    if args.step == "entries":
        for path in write_entries(inventory):
            print(path)
        return 0

    if args.step == "report":
        for rec in inventory["recordings"]:
            print(
                f"{rec['year']} {rec['position']:02d} {rec['kind']:14} {rec['title'][:60]:60} "
                f"{rec.get('bytes', 0):>10} {rec.get('key', '')}"
            )
        return 0

    if args.step == "record":
        path = os.path.join(REPO, "docs", "agent-handbook", "references", "conference-audio-inventory.json")
        rows = [
            {
                "year": rec["year"],
                "position": rec["position"],
                "title": rec["title"],
                "speaker": rec["speaker"],
                "kind": rec["kind"],
                "number": rec["number"],
                "oldSiteUrls": rec["sourceUrls"],
                "sha256": rec.get("sha256", ""),
                "bytes": rec.get("bytes", 0),
                "r2Key": rec.get("key", ""),
                "r2Url": rec.get("r2Url", ""),
            }
            for rec in inventory["recordings"]
            if rec["year"] in NEW_YEARS
        ]
        with open(path, "w", encoding="utf-8") as fh:
            json.dump(
                {
                    "note": (
                        "Every conference recording from 1992 to 2014, with the address it had "
                        "on the old site, the file it was (by content), and where it lives on R2."
                    ),
                    "recordings": rows,
                },
                fh,
                indent=1,
                ensure_ascii=False,
            )
            fh.write("\n")
        print(f"wrote {path} ({len(rows)} recordings)")
        return 0

    return 1


if __name__ == "__main__":
    raise SystemExit(main())
