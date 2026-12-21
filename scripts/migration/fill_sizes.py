"""Record the size of every conference recording in the conference entries.

The podcast feed needs the length of each enclosure, and the site is built
without credentials, so the size of every audio object is written into the
conference entry it belongs to.
"""

from __future__ import annotations

import json
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

import r2

REPO = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
DIRECTORY = os.path.join(REPO, "src", "content", "conferences")


def main() -> int:
    client = r2.client()
    changed = 0
    for name in sorted(os.listdir(DIRECTORY)):
        if not name.endswith(".json"):
            continue
        path = os.path.join(DIRECTORY, name)
        with open(path, encoding="utf-8") as fh:
            entry = json.load(fh)
        recordings = entry.get("recordings")
        if not recordings:
            continue
        touched = False
        for recording in recordings:
            url = recording.get("mp3Url")
            if not url:
                continue
            key = url.split(".r2.dev/", 1)[-1].lstrip("/")
            size = r2.head(client, key)
            if size is None:
                print(f"! {name}: {key} is not in the bucket")
                continue
            if recording.get("mp3Bytes") != size:
                recording["mp3Bytes"] = size
                touched = True
        if touched:
            with open(path, "w", encoding="utf-8") as fh:
                json.dump(entry, fh, indent=2, ensure_ascii=False)
                fh.write("\n")
            changed += 1
            print(f"updated {name}")
    print(f"{changed} entries updated")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
