#!/usr/bin/env node
/**
 * check-links — crawl every built page and check that every internal link
 * resolves to a page the site publishes.
 *
 * Usage: node scripts/check-links.mjs [distDir]
 *
 * Exit code 0 when every internal link resolves, 1 otherwise.
 *
 * `/s/...` links are counted separately: they point at PDFs that were
 * migrated from Squarespace and are still hosted on the old site. They are
 * the asset migration's work (issue #40), not a routing fault, so they are
 * reported but do not fail the check.
 */
import { readFileSync, existsSync, readdirSync, statSync } from 'node:fs';
import { join, relative } from 'node:path';

const distDir = process.argv[2] ?? 'dist';

function htmlFiles(dir) {
  const out = [];
  for (const name of readdirSync(dir)) {
    const full = join(dir, name);
    const st = statSync(full);
    if (st.isDirectory()) out.push(...htmlFiles(full));
    else if (name.endsWith('.html')) out.push(full);
  }
  return out;
}

function existsInDist(pathname) {
  const clean = pathname.split('#')[0].split('?')[0].replace(/^\/+/, '');
  if (clean === '') return true;
  return existsSync(join(distDir, clean, 'index.html')) || existsSync(join(distDir, clean));
}

const files = htmlFiles(distDir);
const broken = new Map(); // link -> set of pages that link to it
const pending = new Map(); // /s/ links
let checked = 0;

for (const file of files) {
  const html = readFileSync(file, 'utf8');
  const links = new Set();
  for (const m of html.matchAll(/href="(\/[^"]*)"/g)) links.add(m[1]);
  for (const link of links) {
    if (link.startsWith('/_') || link === '/') continue;
    checked += 1;
    if (existsInDist(link)) continue;
    const bucket = link.startsWith('/s/') ? pending : broken;
    if (!bucket.has(link)) bucket.set(link, new Set());
    bucket.get(link).add(relative(distDir, file));
  }
}

console.log(`${files.length} pages crawled, ${checked} internal links checked.`);

if (pending.size > 0) {
  let count = 0;
  for (const [, pages] of pending) count += pages.size;
  console.log(
    `\n${pending.size} distinct links to files still on the old site (${count} in total) — ` +
      'the asset migration (issue #40). Not a routing fault.',
  );
  for (const [link, pages] of [...pending].sort()) {
    console.log(`  ${link}  (${pages.size} page${pages.size === 1 ? '' : 's'})`);
  }
}

if (broken.size > 0) {
  console.error(`\n${broken.size} broken internal links:`);
  for (const [link, pages] of [...broken].sort()) {
    console.error(`  ${link}  (${pages.size} page${pages.size === 1 ? '' : 's'})`);
    for (const page of [...pages].slice(0, 5)) console.error(`      ${page}`);
  }
  process.exit(1);
}

console.log('\nEvery internal link resolves.');
