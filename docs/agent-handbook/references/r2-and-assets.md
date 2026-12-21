# R2 and assets

PDFs and MP3s for the BRF site live on Cloudflare R2. Local copies in
`public/articles/` are the original pilot only — every new asset goes
to R2.

## Bucket layout

- **Bucket**: `brf2-assets`
- **Region**: WEUR (created 2026-09-01)
- **Public dev URL pattern**: `https://pub-<account-id>.r2.dev/pdfs/...`
  (the public-dev-url is the only public-read path until the custom
  domain `britishreformed.org/files/*` is wired in Phase 4)
- **Object key layout**:
  - `pdfs/issues/issue-NN.pdf` — full issue PDFs
  - `pdfs/articles/{slug}.pdf` — per-article PDFs
  - `pdfs/conferences/{year}/BRF-{year}-Programme.pdf` — conference programmes
  - `images/conferences/{year}-{venue}.{jpg,png}` — conference venue photographs
  - `audio/conferences/{year}/{nn}-{title-slug}.mp3` — conference audio,
    numbered by the recording's place in that year's conference
  - `pdfs/literature/news-alert/{name}.pdf` — the BRF News Alert photocopies
  - `images/literature/{name}.{jpg,webp}` — the covers of the literature entries

  The article PDFs that were uploaded before this scheme was settled keep
  their source file names (`pdfs/articles/BRJ-07-July-Sept-1994-….pdf`);
  the ones migrated since carry the article's own slug.

## Reading and writing the bucket

The R2 key pair lives in the vault's `psalter` project and carries object
read and write on every bucket of the account:

```bash
secret --profile psalter run -- python3 scripts/migration/verify_assets.py
```

The Cloudflare API token in the shared vault cannot list the bucket — it is
scoped for the Pages and Workers APIs, not for R2 — so every object is
addressed by name. The scripts under `scripts/migration/` do the work:

| Script | What it does |
| --- | --- |
| `old_site.py` | Reads the old Squarespace site: pages, audio links, files |
| `r2.py` | The bucket: upload, head, list, public URL |
| `conference_audio.py` | The conference audio: inventory, stage, upload, entries |
| `conference_extras.py` | The conference programmes and venue photographs |
| `article_pdfs.py` | The article PDFs that were still on Squarespace |
| `fill_sizes.py` | The size of every recording, for the podcast feed |
| `verify_assets.py` | Checks every asset the content points at |

## Required environment

| Variable | Purpose |
| --- | --- |
| `CLOUDFLARE_API_TOKEN` | Must have `Account → R2: Edit` scope. Set in [Settings → Advanced](/?t=settings&s=advanced). |

The Cloudflare MCP (`mcp:cloudflare`) exposes `tool_docs`,
`tool_search`, and `tool_execute_post`, but as of 2026-09-02 the
MCP-bound token does NOT include the r2.dev public-access scope. To
unblock: set `CLOUDFLARE_API_TOKEN` in Settings → Advanced with
`Account → R2: Edit`, or run `wrangler r2 bucket dev-url enable
brf2-assets` locally.

## Upload pipeline

The scripts under `scripts/migration/` do the work (see the table above).
To put one file on R2 by hand:

```bash
secret --profile psalter run -- python3 - <<'PY'
import sys; sys.path.insert(0, "scripts/migration")
import r2
r2.upload(r2.client(), "/path/to/local-file.pdf", "pdfs/issues/issue-78.pdf")
PY
```

After upload, verify the public URL:

```bash
curl -I https://pub-<account-id>.r2.dev/pdfs/issues/issue-78.pdf
# Expect: HTTP/2 200, content-type application/pdf, content-length matches
```

Then set `pdfUrl` (or `pdfLink` where legacy applies) on the JSON
metadata to that URL.

## Asset URL conventions in rendered pages

- During dev/pre-launch: `https://pub-<id>.r2.dev/pdfs/...`
- After Phase 4 cutover: `https://britishreformed.org/files/pdfs/...`

Don't hardcode the `<id>` segment in JSON. The convention is to
embed the full URL at upload time and not refactor until cutover —
the bucket dev URL is ephemeral and the cutover replaces the prefix.

## Storage budget

Free tier: 10 GB stored, 10M Class B reads/month, 1M Class A
writes/month. No egress charges on R2.

Projected corpus (per `1 Projects/brf2/.planning/PHASE-1.5-SIZING.md`):
~2–3 GB, ceiling 5 GB. Upgrade triggers at >8 GB.

## Cache TTLs

- Article HTML: 300 s
- PDF / MP3 objects on R2: 31536000 s (1 year, immutable)
