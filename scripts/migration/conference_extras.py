"""The conference programmes and venue photographs.

The old site holds a programme PDF for some conferences and a photograph for
a few.  Each is mirrored to R2 under the project's own key scheme:

    pdfs/conferences/<year>/BRF-<year>-Programme.pdf
    images/conferences/<year>-<venue>.jpg

The 2014 conference has no programme PDF on the old site, so none is
published for it: the conference page renders no programme link rather than
a link that does not resolve.
"""

from __future__ import annotations

import argparse
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

import old_site
import r2

REPO = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
CACHE = old_site.DEFAULT_CACHE
STAGING = os.path.join(CACHE, "staging")

# (name, old site URL, R2 key)
EXTRAS = [
    (
        "2012 programme",
        "https://www.britishreformed.org/s/BRF-Conference-Programme-2012.pdf",
        "pdfs/conferences/2012/BRF-2012-Programme.pdf",
    ),
    (
        "2024 programme",
        "https://www.britishreformed.org/s/brf_conference_programme_2024.pdf",
        "pdfs/conferences/2024/BRF-2024-Programme.pdf",
    ),
    (
        "2012 photograph",
        "https://images.squarespace-cdn.com/content/v1/5359681be4b04d0a00bdd9ad/1398496051898-VGM1920Y2VA3P5AGH7VD/front_of_house.jpg",
        "images/conferences/2012-lorne-house.jpg",
    ),
    (
        "2014 photograph",
        "https://images.squarespace-cdn.com/content/v1/5359681be4b04d0a00bdd9ad/1398496264906-MG74HRVHM27K32XTL67C/image-asset.jpeg",
        "images/conferences/2014-gartmore-house.jpg",
    ),
]


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--dry-run", action="store_true")
    args = parser.parse_args()

    client = r2.client()
    os.makedirs(STAGING, exist_ok=True)

    for name, url, key in EXTRAS:
        local = os.path.join(STAGING, key.replace("/", "_"))
        sha, size = old_site.download(url, local)
        present = r2.head(client, key)
        if present is not None:
            print(f"{name}: already on R2 ({present} bytes) {key}")
            continue
        if args.dry_run:
            print(f"{name}: would upload {size} bytes to {key}")
            continue
        uploaded = r2.upload(client, local, key)
        print(f"{name}: uploaded {uploaded} bytes to {key}")

    return 0


if __name__ == "__main__":
    raise SystemExit(main())
