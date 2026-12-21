"""Move the article PDFs off Squarespace and onto R2.

Sixty articles still link their PDF on Squarespace.  Each of those files is
fetched, checked, uploaded to R2 under the article's own key, and the
article's ``pdfLink`` is pointed at it.

The bodies that already carried a link to the old site - some to
``static.squarespace.com``, some to the old site's own ``/s/`` path - are
given the same R2 link, so that no body points at a file that is not ours
and no body links to a page that does not exist here.
"""

from __future__ import annotations

import json
import os
import re
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

import old_site
import r2

REPO = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
CACHE = old_site.DEFAULT_CACHE
STAGING = os.path.join(CACHE, "staging")
JOURNAL = os.path.join(REPO, "src", "content", "journal")

# A link to a PDF on the old site: the Squarespace CDN, or the old site's
# own /s/ path for a file it serves.
OLD_PDF = re.compile(
    r"(?:https?://static\.squarespace\.com[^)\s\"]+|\(/s/[^)\s\"]+\))"
)
SQUARESPACE_PDF = re.compile(r"https?://static\.squarespace\.com[^)\s\"]+")


def slug_for(name: str) -> str:
    """The slug an article is published under: its file name, less the prefix.

    The same rule the route uses (``src/lib/routes.ts``): the file name with
    the ``article-`` prefix taken off.
    """
    return re.sub(r"^article-", "", name[: -len(".json")])


def r2_key(slug: str) -> str:
    return f"pdfs/articles/{slug}.pdf"


def main() -> int:
    dry_run = "--dry-run" in sys.argv
    client = r2.client()

    fetched = 0
    linked = 0
    rewritten = 0
    problems: list[str] = []

    for name in sorted(os.listdir(JOURNAL)):
        if not name.endswith(".json"):
            continue
        json_path = os.path.join(JOURNAL, name)
        body_path = os.path.join(JOURNAL, name[: -len(".json")] + ".md")
        if not os.path.exists(body_path):
            continue
        with open(json_path, encoding="utf-8") as fh:
            entry = json.load(fh)
        with open(body_path, encoding="utf-8") as fh:
            body = fh.read()

        links = OLD_PDF.findall(body)
        if not links:
            continue

        pdf_link = entry.get("pdfLink")
        if not pdf_link:
            # The article's PDF is still on Squarespace: fetch it, check it,
            # and put it on R2 under the article's own key.
            source = SQUARESPACE_PDF.search(body)
            if not source:
                problems.append(f"{name}: a PDF link that is not a Squarespace file")
                continue
            url = source.group(0)
            slug = slug_for(name)
            key = r2_key(slug)
            local = os.path.join(STAGING, f"{slug}.pdf")
            if not os.path.exists(local) or os.path.getsize(local) == 0:
                try:
                    old_site.download(url, local)
                except Exception:
                    problems.append(f"{name}: the PDF is no longer on the old site ({url})")
                    continue
            with open(local, "rb") as fh:
                magic = fh.read(5)
            size = os.path.getsize(local)
            if magic[:4] != b"%PDF" or size < 10_000:
                problems.append(f"{name}: not a usable PDF (magic={magic!r}, size={size})")
                continue
            if r2.head(client, key) is None:
                if not dry_run:
                    r2.upload(client, local, key)
            pdf_link = r2.public_url(key)
            entry["pdfLink"] = pdf_link
            with open(json_path, "w", encoding="utf-8") as fh:
                json.dump(entry, fh, indent=2, ensure_ascii=False)
                fh.write("\n")
            fetched += 1

        new_body = body
        for link in links:
            target = link if link.startswith("(") else link
            replacement = f"({pdf_link})" if link.startswith("(") else pdf_link
            new_body = new_body.replace(target, replacement)
        if new_body != body:
            with open(body_path, "w", encoding="utf-8") as fh:
                fh.write(new_body)
            rewritten += 1
        linked += len(links)

    print(f"articles given an R2 PDF: {fetched}")
    print(f"links repointed: {linked} in {rewritten} bodies")
    for problem in problems:
        print(f"! {problem}")
    return 1 if problems else 0


if __name__ == "__main__":
    raise SystemExit(main())
