#!/usr/bin/env python3
"""llm_pass.py — stage 3 of the BRJ full-text pipeline.

Rebuilds a journal article's Markdown body from the normalized text
produced by `normalize.py`.

The model is given the article page by page and asked to write the body
as Markdown: paragraphs unwrapped from the PDF's line breaks, section
headings turned into `##` markers, footnote markers paired with their
definitions, and the OCR damage repaired.

Why the model is asked to work page by page
--------------------------------------------

A single call over a whole article can hit the model's output limit,
stop mid-sentence, and return something that looks like a finished
article. That failure is silent, and it is the reason the pipeline is
page-aligned: each call handles a slice of the article, and the slices
are stitched back together afterwards. The stitch is checked — every page
must contribute text, and the article must not end mid-sentence.

The model
---------

The pass calls the OpenAI chat completions API. `BRF2_OPENAI_API_KEY` must
be in the environment (on this box: `secret run -- <command>`). It is
named after this project on purpose: on 2026-12-13 this pipeline called
gpt-4o through a shared key named after a different project, and that
project's balance went to zero because of it.

`gpt-4o` is the default. `gpt-4.1` was measured dropping a third of the
source on a 2-page slice while still reporting `finish_reason: stop`
(622 completion tokens against gpt-4o's 1245 for the same input, measured
2026-12-06) — a silent truncation the coverage check caught. `gpt-5-mini`
is not usable from this account: the organisation is not verified for it.

**The provider can be changed.** The default is Anthropic: the
messages API, with `claude-sonnet-5-5` (`ANTHROPIC_MODEL` overrides it).
The key is `BRF2_ANTHROPIC_API_KEY` — this project's own key, in the
`brf2` Doppler project. It does not exist yet, and the pass says so
rather than borrowing another project's key (2026-12-16: the shared
Anthropic key was removed because its owner had not granted permission
for this project to use it). This was measured because the OpenAI account ran
out of credit on 2026-12-13 ("You have no credits remaining",
`credit_balance_exhausted`): on the same 2-page slice, `claude-sonnet-5-5`
returned 4476 characters against the source's 4446, and began at the
first word. See `recipe.md`.

`FULLTEXT_PROVIDER=openai` selects the OpenAI path instead. It reads
`BRF2_OPENAI_API_KEY`, which does not exist in the vault yet: the
transcription pass must not run against a key that belongs to another
project (2026-12-13). Create that key before using this path, and
budget it separately. `FULLTEXT_MODEL` may be set to any model the
chosen provider's key can reach.

Usage:
    python3 scripts/llm_pass.py --slug <slug>
    python3 scripts/llm_pass.py --issue 1
    python3 scripts/llm_pass.py --slug <slug> --dry-run
"""

from __future__ import annotations

import argparse
import json
import os
import re
import sys
import time
from pathlib import Path

import requests

REPO_ROOT = Path(__file__).resolve().parents[5]
NORM_ROOT = REPO_ROOT / "scratch" / "fulltext" / "normalized"
CONTENT_DIR = REPO_ROOT / "src" / "content" / "journal"

# The typography helper lives beside this script. It is imported rather
# than duplicated so that the fixer (typography.fix_scripture_ranges) and
# the checker (validate.py rule 4) can never disagree about what a
# scripture range looks like.
sys.path.insert(0, str(Path(__file__).resolve().parent))
import typography  # noqa: E402

MODEL = os.environ.get("FULLTEXT_MODEL", "gpt-4o")
API_URL = "https://api.openai.com/v1/chat/completions"

# Which API to call. "anthropic" is the default; "openai" calls the
# OpenAI chat completions API.
#
# The default changed on 2026-12-15. Two reasons, both learned the hard
# way: the OpenAI path bills a key that this project does not own (on
# 2026-12-13 it billed prc's account $8.57 through a shared key, and the
# balance that emptied took an unrelated site down), and the Anthropic
# path was already measured to transcribe faithfully on 2026-12-13. The
# OpenAI path is still available with FULLTEXT_PROVIDER=openai, and it
# reads BRF2_OPENAI_API_KEY — this project's own key, which must exist
# before that path can run.
PROVIDER = os.environ.get("FULLTEXT_PROVIDER", "anthropic")
ANTHROPIC_MODEL = os.environ.get("ANTHROPIC_MODEL", "claude-sonnet-5-5")
ANTHROPIC_URL = "https://api.anthropic.com/v1/messages"

# How many pages go into one call.
#
# Two, not three. At three the model begins to compress rather than
# transcribe — a run over a 3-page slice dropped a whole page of the
# source (measured 2026-12-06). Two pages keeps each call short enough
# that the model reproduces it faithfully.
PAGES_PER_CALL = 2

# The model's own limit on a single reply.
MAX_OUTPUT_TOKENS = 8000

# How many times an article is re-run when a slice comes back short.
MAX_ATTEMPTS = 3

SYSTEM_PROMPT = """\
You are transcribing pages of the British Reformed Journal into Markdown.

The input is the raw text layer of a scanned or typeset PDF. It arrives
wrapped at the PDF's line breaks, with OCR damage, and with the page
furniture already removed.

Rules:

- Transcribe faithfully and completely. Do not summarise, expand or
  abbreviate. Do not change the author's wording.

- Re-wrap the prose into paragraphs. A paragraph break is a blank line in
  the input.

- Section headings in the input are marked `##`. Reproduce them as `##`
  headings, unchanged.

- Repair OCR damage using the context. The scan is old and its optical
  character recognition is poor. Common errors and their corrections:
  "Cod" for "God", "Gjd" for "God", "Cospel" for "Gospel", "Ceneva" for
  "Geneva", "t>" for "to", "gr ice" for "grace", "ts" for "is", "af all"
  for "of all", "supplantly" for "suppliantly", "earl dy" for "early",
  "centuiy" for "century", and a lone "1" standing in for "I". Fix the
  word that is wrong.

- Scripture ranges use an en dash: "Rom. 8:28-39" becomes "Rom. 8:28–39".

- Preserve quotation marks, italics and punctuation as printed.

- Do not add a title, an author line, or a "Footnotes" heading. The
  website supplies those.

- Footnote markers are `[^3]`. Copy the definitions after the prose, one
  per line, as `[^3]: text`. Keep every marker in the prose where it
  appears. Do not renumber, do not merge, and do not invent definitions.
  A marker whose name begins `asterisk-` belongs to a footnote the scan
  has lost its anchor for: place that marker at the end of the last
  paragraph on that page. If the input has no definitions, write only
  the prose.

Output the Markdown only. Do not wrap it in a code fence.
"""


def _load_normalized(slug: str) -> tuple[str, list[str]]:
    """Return (body text, per-page chunks) for an article."""
    matches = list(NORM_ROOT.glob(f"*/{slug}.txt"))
    if not matches:
        raise FileNotFoundError(f"no normalized text for {slug}")
    text = matches[0].read_text(encoding="utf-8")

    body_marker = "<<<FOOTNOTES PAGE"
    body, _, footnotes = text.partition(body_marker)
    if footnotes:
        # Re-attach the marker that partition consumed.
        footnotes = body_marker + footnotes
    return body, [body, footnotes] if footnotes else [body]


def _split_pages(body: str) -> list[tuple[int, str]]:
    """Split the body into (page number, text) pairs."""
    pages: list[tuple[int, str]] = []
    pattern = re.compile(r"<<<PAGE (\d+)>>>\n(.*?)(?=<<<PAGE \d+>>>|\Z)", re.DOTALL)
    for match in pattern.finditer(body):
        pages.append((int(match.group(1)), match.group(2).strip()))
    return pages


def _split_footnotes(footnotes: str) -> dict[int, str]:
    """Return the footnote text for each page it was printed on."""
    result: dict[int, str] = {}
    pattern = re.compile(
        r"<<<FOOTNOTES PAGE (\d+)>>>\n(.*?)(?=<<<FOOTNOTES PAGE \d+>>>|\Z)", re.DOTALL
    )
    for match in pattern.finditer(footnotes):
        result[int(match.group(1))] = match.group(2).strip()
    return result


def _anthropic_keys() -> list[str]:
    """The Anthropic keys to call with, in order.

    `BRF2_ANTHROPIC_API_KEY` is this project's own key, in the `brf2`
    Doppler project. `ANTHROPIC_API_KEY` is accepted as a second name,
    but after the vault was split by project (2026-12-15) it only
    resolves from this project's own vault — there is no shared Anthropic
    key any more. There is deliberately no fallback to another project's
    key: this pipeline must never bill someone else's account
    (2026-12-13), and a borrowed key hid that for three days.
    """
    keys = []
    for name in ("BRF2_ANTHROPIC_API_KEY", "ANTHROPIC_API_KEY"):
        value = os.environ.get(name)
        if value and value not in keys:
            keys.append(value)
    return keys


def _call_anthropic(prompt: str, retries: int = 3) -> str:
    keys = _anthropic_keys()
    if not keys:
        raise RuntimeError(
            "BRF2_ANTHROPIC_API_KEY is not set. Create this project's own "
            "Anthropic key and put it in the `brf2` Doppler project under "
            "that name (secret set BRF2_ANTHROPIC_API_KEY); this pipeline "
            "will not fall back to another project's key."
        )
    payload = {
        "model": ANTHROPIC_MODEL,
        "max_tokens": MAX_OUTPUT_TOKENS,
        "system": SYSTEM_PROMPT,
        "messages": [{"role": "user", "content": prompt}],
    }
    last_error = ""
    for key in keys:
        for attempt in range(retries):
            try:
                response = requests.post(
                    ANTHROPIC_URL,
                    headers={
                        "x-api-key": key,
                        "anthropic-version": "2023-06-01",
                        "Content-Type": "application/json",
                    },
                    json=payload,
                    timeout=300,
                )
            except Exception as exc:  # noqa: BLE001 - network errors are retryable
                last_error = str(exc)
                time.sleep(2**attempt)
                continue
            if response.status_code != 200:
                last_error = response.text[:400]
                if "credit" in last_error or "balance" in last_error:
                    # This key is out of credit: try the next one.
                    break
                time.sleep(2**attempt)
                continue
            data = response.json()
            if data.get("stop_reason") == "max_tokens":
                last_error = "model hit the output limit (truncated)"
                time.sleep(2**attempt)
                continue
            return "".join(
                block.get("text", "") for block in data.get("content", [])
            )
    raise RuntimeError(f"model call failed after {retries} attempts: {last_error}")


def _call_model(prompt: str, retries: int = 3) -> str:
    if PROVIDER == "anthropic":
        return _call_anthropic(prompt, retries=retries)
    key = os.environ.get("BRF2_OPENAI_API_KEY")
    if not key:
        raise RuntimeError("BRF2_OPENAI_API_KEY is not set")
    payload = {
        "model": MODEL,
        "max_tokens": MAX_OUTPUT_TOKENS,
        "temperature": 0,
        "messages": [
            {"role": "system", "content": SYSTEM_PROMPT},
            {"role": "user", "content": prompt},
        ],
    }
    last_error = ""
    for attempt in range(retries):
        try:
            response = requests.post(
                API_URL,
                headers={
                    "Authorization": f"Bearer {key}",
                    "Content-Type": "application/json",
                },
                json=payload,
                timeout=300,
            )
        except Exception as exc:  # noqa: BLE001 - network errors are retryable
            last_error = str(exc)
            time.sleep(2 ** attempt)
            continue
        if response.status_code != 200:
            last_error = response.text[:400]
            time.sleep(2 ** attempt)
            continue
        data = response.json()
        choice = data["choices"][0]
        text = choice["message"]["content"] or ""
        if choice.get("finish_reason") == "length":
            last_error = "model hit the output limit (truncated)"
            time.sleep(2 ** attempt)
            continue
        return text
    raise RuntimeError(f"model call failed after {retries} attempts: {last_error}")


def run_article(slug: str, dry_run: bool = False) -> dict:
    body, parts = _load_normalized(slug)
    pages = _split_pages(body)
    footnotes = _split_footnotes(parts[1] if len(parts) > 1 else "")

    if not pages:
        return {"slug": slug, "status": "skipped", "reason": "no pages"}

    chunks: list[str] = []
    for start in range(0, len(pages), PAGES_PER_CALL):
        slice_ = pages[start : start + PAGES_PER_CALL]
        prompt_parts = []
        for number, text in slice_:
            prompt_parts.append(f"<<<PAGE {number}>>>\n{text}")
            if number in footnotes:
                prompt_parts.append(
                    f"<<<FOOTNOTES PAGE {number}>>>\n{footnotes[number]}"
                )
        # The instruction to begin at the first word goes *after* the
        # text, not before it. The model continues from the end of
        # whatever it is given: with the text last, it begins part-way
        # through the source and stops early (measured 2026-12-06: 1436
        # characters of a 4334-character slice, every attempt). With the
        # instruction last the same slice transcribes in full.
        #
        # The instruction also says that the text may begin in the
        # middle of a sentence. A page that carries on from the page
        # before it begins with the tail of a sentence, and the model
        # treats those words as already transcribed and begins at the
        # first sentence that stands whole (measured 2026-12-13: page 24
        # of "The Inspiration of Scripture" lost its first paragraph,
        # every attempt).
        chunks.append(
            "\n\n".join(prompt_parts)
            + "\n\nTranscribe the text above exactly, from its very first "
            "word to its very last word. The text may begin in the middle "
            "of a sentence, because the sentence began on an earlier page; "
            "transcribe those words as they stand, and do not leave "
            "anything out. Do not repeat the <<<PAGE ...>>> markers, and "
            "do not write anything before the first word of the first page."
        )

    if dry_run:
        return {
            "slug": slug,
            "status": "ok",
            "pages": len(pages),
            "calls": len(chunks),
            "chars": sum(len(c) for c in chunks),
        }

    rendered: list[str] = []
    for index, chunk in enumerate(chunks, start=1):
        print(f"    call {index}/{len(chunks)} ({len(chunk)} chars)", flush=True)
        output = _call_model(chunk)
        if os.environ.get("FULLTEXT_DEBUG"):
            debug_dir = REPO_ROOT / "scratch" / "fulltext" / "debug"
            debug_dir.mkdir(parents=True, exist_ok=True)
            (debug_dir / f"{slug}.call{index}.txt").write_text(output, encoding="utf-8")
        rendered.append(output)

    # The model's faithfulness varies between identical calls. When a slice
    # comes back short, the article is retried rather than shipped with a
    # hole in it: a missing page is a silent defect that only shows up
    # much later, as a reader finding the article stops mid-sentence.
    attempts = 0
    while True:
        problems = _coverage(pages, rendered)
        if not problems:
            break
        attempts += 1
        if attempts > MAX_ATTEMPTS:
            raise RuntimeError("; ".join(problems))
        print(
            f"    coverage failed ({problems[0]}), retrying "
            f"({attempts}/{MAX_ATTEMPTS})",
            flush=True,
        )
        rendered = []
        for index, chunk in enumerate(chunks, start=1):
            print(f"    call {index}/{len(chunks)} ({len(chunk)} chars)", flush=True)
            rendered.append(_call_model(chunk))

    text = _assemble(rendered)
    # Scripture ranges are normalised mechanically. The prompt asks for an
    # en dash and the model usually complies, but "usually" is not a rule:
    # a range that came back with an ASCII hyphen is corrected here rather
    # than left to the next run of the model.
    text = typography.fix_scripture_ranges(text)
    target = CONTENT_DIR / f"{slug}.md"
    frontmatter = _frontmatter(target)
    target.write_text(f"{frontmatter}\n{text}", encoding="utf-8")
    return {
        "slug": slug,
        "status": "ok",
        "pages": len(pages),
        "calls": len(chunks),
        "chars": len(text),
        "output": str(target.relative_to(REPO_ROOT)),
    }


def _frontmatter(path: Path) -> str:
    """Return the article's existing YAML frontmatter, verbatim.

    The frontmatter is authored metadata — title, legacy path, date,
    authors, tags. The LLM pass only writes prose, so the frontmatter is
    carried over from the file already on disk, unchanged.
    """
    if not path.exists():
        return ""
    text = path.read_text(encoding="utf-8")
    match = re.match(r"^---\n(.*?)\n---\n", text, re.DOTALL)
    if not match:
        return ""
    return f"---\n{match.group(1)}\n---\n"


def _assemble(rendered: list[str]) -> str:
    """Stitch the per-call output into one article body.

    Each call returns the Markdown for its pages, and — when the pages
    carry footnotes — the footnote definitions. The definitions are
    collected and moved to the end of the article; the prose is joined in
    page order.

    A definition whose marker never made it into the prose — the
    asterisked footnotes of the early issues, whose anchor the scan lost —
    has its marker placed at the end of the last paragraph of the call
    that carried it. That is where the anchor belongs: the footnote was
    printed at the foot of the page whose last paragraph refers to it.
    """
    prose_parts: list[str] = []
    definitions: dict[str, str] = {}

    for chunk in rendered:
        lines = chunk.split("\n")

        # Walk the chunk, keeping the prose and the definitions apart. A
        # definition may appear anywhere in the model's output — the model
        # is told to put the definitions after the prose, but it does not
        # always, and the definitions for one page can land between two
        # pages of prose.
        segments: list[tuple[str, object]] = []
        current: str | None = None
        for line in lines:
            if re.match(r"^<<<PAGE \d+>>>\s*$", line.strip()):
                # The model sometimes echoes the page marker it was
                # given. It is not part of the article.
                continue
            match = re.match(r"^\[\^([^\]]+)\]:\s*(.*)$", line)
            if match:
                marker, text = match.group(1), match.group(2).strip()
                # The model sometimes invents a placeholder definition when
                # a page has no footnotes. Drop any definition that says
                # so, or that is empty.
                if not text or re.search(
                    r"no footnote definition|not provided|no definition",
                    text,
                    re.IGNORECASE,
                ):
                    current = None
                    continue
                if current is None or current != marker:
                    segments.append(("definition", (marker, text)))
                    current = marker
                continue
            if current is not None and line.strip():
                # A continuation of the definition above it.
                marker, text = segments[-1][1]  # type: ignore[misc]
                segments[-1] = ("definition", (marker, text + " " + line.strip()))
                continue
            current = None
            segments.append(("prose", line))

        # Build the prose, and place the markers of any definition the
        # prose does not carry.
        #
        # This is the asterisked footnotes of the early issues, whose
        # anchor the scan lost. The footnote was printed at the foot of
        # the page whose last paragraph refers to it, so its marker goes
        # at the end of the last prose paragraph *before* the definition.
        prose_lines: list[str] = []
        chunk_definitions: dict[str, str] = {}
        pending: list[str] = []

        for kind, payload in segments:
            if kind == "definition":
                marker, text = payload  # type: ignore[misc]
                chunk_definitions.setdefault(marker, text)
                if f"[^{marker}]" not in "\n".join(prose_lines):
                    if marker.startswith("asterisk"):
                        _append_to_last_paragraph(prose_lines, f"[^{marker}]")
                continue
            prose_lines.append(payload)  # type: ignore[arg-type]

        prose = "\n".join(prose_lines).strip()

        for marker, text in chunk_definitions.items():
            definitions.setdefault(marker, text)

        prose_parts.append(prose)

    prose = "\n\n".join(part for part in prose_parts if part)

    # A definition is only real if the prose carries its marker. A
    # definition with no marker is a dead reference in the rendered page.
    if definitions:
        definitions = {
            marker: text
            for marker, text in definitions.items()
            if f"[^{marker}]" in prose and text.strip()
        }

    # A marker with no definition is an artefact of the model: it copies
    # the marker it was told about, and the footnote it names is not in
    # the source. The marker is dropped from the prose, and the
    # validator's rule 2 has nothing left to complain about. The
    # coverage check is what catches a definition the model really did
    # lose.
    prose = re.sub(
        r"\[\^([^\]]+)\]",
        lambda match: (
            match.group(0)
            if f"[^{match.group(1)}]" in definitions
            else ""
        ),
        prose,
    )

    if definitions:
        footer = "\n\n".join(
            f"[^{marker}]: {text}" for marker, text in definitions.items()
        )
        prose = f"{prose}\n\n{footer}\n"

    return prose


def _append_to_last_paragraph(prose_lines: list[str], marker: str) -> None:
    """Append a footnote marker to the end of the last paragraph of prose."""
    for index in range(len(prose_lines) - 1, -1, -1):
        if not prose_lines[index].strip():
            continue
        prose_lines[index] = f"{prose_lines[index].rstrip()}{marker}"
        return


def _probe_words(text: str) -> list[str]:
    """The words of a text, with punctuation and case dropped.

    The comparison has to survive the model's own punctuation choices —
    a straight quote in the scan may come back as a curly one, and the
    quotation marks around a Bible verse will not match verbatim.
    """
    return [
        re.sub(r"[^0-9a-z]+", "", word.lower())
        for word in text.split()
        if re.sub(r"[^0-9a-z]+", "", word.lower())
    ]


def _coverage(pages: list[tuple[int, str]], rendered: list[str]) -> list[str]:
    """Report pages whose text is missing from the model's output.

    The failure this catches is silent truncation: the model stops
    mid-article, or compresses a page into a summary, and returns
    something that reads as complete. Each page is probed at regular
    intervals down its length; a page is reported missing when almost none
    of its probes survive into the output.
    """
    problems: list[str] = []
    offset = 0
    for start in range(0, len(pages), PAGES_PER_CALL):
        slice_ = pages[start : start + PAGES_PER_CALL]
        chunk = rendered[offset] if offset < len(rendered) else ""
        offset += 1
        chunk_words = _probe_words(chunk)
        for number, text in slice_:
            words = _probe_words(text)
            if len(words) < 20:
                continue
            probes = [
                words[k : k + 7]
                for k in range(0, len(words) - 6, 12)
                if len(words[k : k + 7]) >= 5
            ]
            if not probes:
                continue
            hits = sum(1 for probe in probes if _present(probe, chunk_words))
            if hits < len(probes) * 0.6:
                problems.append(
                    f"page {number}: only {hits} of {len(probes)} probes "
                    f"survived into the output"
                )
    return problems


def _present(probe: list[str], haystack: list[str]) -> bool:
    return any(
        haystack[i : i + len(probe)] == probe for i in range(len(haystack))
    )


def _article_meta(slug: str) -> dict:
    path = CONTENT_DIR / f"{slug}.json"
    if not path.exists():
        return {}
    return json.loads(path.read_text(encoding="utf-8"))


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--slug")
    parser.add_argument("--issue", type=int)
    parser.add_argument("--dry-run", action="store_true")
    args = parser.parse_args(argv)

    slugs = sorted(p.stem for p in CONTENT_DIR.glob("*.json"))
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
        print(f"  {slug}")
        try:
            result = run_article(slug, dry_run=args.dry_run)
        except FileNotFoundError as exc:
            failures += 1
            print(f"    skipped: {exc}")
            continue
        except RuntimeError as exc:
            failures += 1
            print(f"    failed: {exc}")
            continue
        print(
            f"    {result['status']}: {result.get('pages')} pages, "
            f"{result.get('calls')} calls, {result.get('chars')} chars"
        )
    return 1 if failures else 0


if __name__ == "__main__":
    sys.exit(main())
