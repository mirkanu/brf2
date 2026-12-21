"""Check every asset the content points at.

Every URL under ``src/content/`` that names an object in this project's R2
bucket is fetched and checked, and every reference to a file hosted by
Squarespace or Google Drive is reported.
"""

from __future__ import annotations

import os
import re
import subprocess
import sys
import concurrent.futures

REPO = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
CONTENT = os.path.join(REPO, "src", "content")

R2_URL = re.compile(r"https://pub-[0-9a-z]+\.r2\.dev/[^\s\"')>]+")
FOREIGN_FILE_HOSTS = re.compile(
    r"https?://(?:static\d?\.squarespace\.com|file\.squarespace-cdn\.com|images\.squarespace-cdn\.com|drive\.google\.com|docs\.google\.com)[^\s\"')>]*"
)


def content_files() -> list[str]:
    found = []
    for root, _dirs, names in os.walk(CONTENT):
        for name in names:
            if name.endswith((".json", ".md")):
                found.append(os.path.join(root, name))
    return sorted(found)


def head(url: str) -> tuple[str, str]:
    code = subprocess.run(
        ["curl", "-sI", "-A", "Mozilla/5.0", "-o", "/dev/null", "-w", "%{http_code}", url],
        capture_output=True,
        text=True,
    ).stdout.strip()
    return url, code


def main() -> int:
    urls: set[str] = set()
    foreign: list[tuple[str, str]] = []
    for path in content_files():
        with open(path, encoding="utf-8") as fh:
            text = fh.read()
        for url in R2_URL.findall(text):
            urls.add(url.rstrip(".,)"))
        for url in FOREIGN_FILE_HOSTS.findall(text):
            foreign.append((os.path.relpath(path, REPO), url))

    with concurrent.futures.ThreadPoolExecutor(12) as ex:
        results = list(ex.map(head, sorted(urls)))

    broken = [(url, code) for url, code in results if code != "200"]
    print(f"R2 objects referenced: {len(urls)}")
    print(f"references to a file hosted elsewhere: {len(foreign)}")
    for path, url in foreign:
        print(f"  ! {path}: {url}")
    print(f"references that do not resolve: {len(broken)}")
    for url, code in broken:
        print(f"  ! {code} {url}")
    return 1 if (broken or foreign) else 0


if __name__ == "__main__":
    raise SystemExit(main())
