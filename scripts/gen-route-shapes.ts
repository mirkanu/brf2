/**
 * gen-route-shapes — write the settled route shapes to
 * `docs/agent-handbook/references/route-shapes.md`.
 *
 * The redirect map (issue #49) is generated from that record, so it lists
 * every collection entry: the old address it had, and the address it has
 * now. An entry with no route is listed as archived, with the reason.
 *
 * Run: node scripts/gen-route-shapes.ts
 */
import { readdirSync, readFileSync, writeFileSync } from 'node:fs';
import { join } from 'node:path';
import { entryUrl, isPublishedArticle, isLiteratureEntry } from '../src/lib/routes.ts';

type Entry = {
  id: string;
  data: Record<string, any>;
  collection: string;
};

function load(dir: string, collection: string): Entry[] {
  return readdirSync(dir)
    .filter((f) => f.endsWith('.json'))
    .map((f) => ({
      id: f.replace(/\.json$/, ''),
      data: JSON.parse(readFileSync(join(dir, f), 'utf8')),
      collection,
    }));
}

const journal = load('src/content/journal', 'journal');
const conferences = load('src/content/conferences', 'conferences');
const pages = load('src/content/pages', 'pages');

/**
 * The podcast collection is gone: its 88 entries are the recordings of the
 * conferences from 1992 to 2014, and each one lives on its conference's page
 * now. The old addresses are kept here, because the redirect map is
 * generated from this record.
 */
type FormerPodcast = { title: string; legacyPath: string; year: number | null };
const formerPodcasts: FormerPodcast[] = JSON.parse(
  readFileSync('docs/agent-handbook/references/former-podcast-pages.json', 'utf8'),
);

function routeOf(entry: Entry): string {
  return entryUrl(entry as any) ?? '';
}

function titleOf(entry: Entry): string {
  return String(entry.data.title ?? '').replace(/\|/g, '\\|').replace(/\s+/g, ' ').trim();
}

function table(rows: string[]): string {
  return ['| Entry | Old URL | Route |', '| --- | --- | --- |', ...rows].join('\n');
}

const archivedJournal = journal
  .filter((e) => !isPublishedArticle(e as any) && !isLiteratureEntry(e as any))
  .map((e) => `| ${titleOf(e)} | \`${e.data.legacyPath}\` | *not published* — no issue number |`);

const literature = journal
  .filter((e) => isLiteratureEntry(e as any))
  .map((e) => `| ${titleOf(e)} | \`${e.data.legacyPath}\` | \`${routeOf(e)}\` |`);

const articles = journal
  .filter((e) => isPublishedArticle(e as any))
  .map((e) => `| ${titleOf(e)} | \`${e.data.legacyPath}\` | \`${routeOf(e)}\` |`);

const doc = `# Route shapes

The settled route shapes, one row per collection entry. The redirect map
(cutover, issue #49) is generated from this record: every row is an old URL
and the URL it now lives at.

Regenerate with \`node scripts/gen-route-shapes.ts\`.

The rules, in one place:

| Content | Route |
| --- | --- |
| Journal article with an issue | \`/journal/issue/issue-NN/<slug>/\` |
| Literature entry | \`/literature/<slug>/\` |
| Conference with a year | \`/conferences/<year>/\` |
| Conference with no year | \`/conferences/<slug>/\` |
| Page | the path its \`legacyPath\` names, or the route it was folded into |

The helper that owns these rules is \`src/lib/routes.ts\`. A route is never
written by hand at a call site.

## Journal articles

${table(articles)}

## Literature

${table(literature)}

## Archived — in the repository, not published

These entries keep their content in the repository and in version control,
and no route publishes them. They are absent from the journal index, the
RSS feed and — when it is built — the search index, because every consumer
of the journal collection filters with \`isPublishedArticle\` from
\`src/lib/routes.ts\`: a journal article needs an issue number.

${table(archivedJournal)}

The three blog posts and \`Editorial: On Controversy\` are archived by
decision: the blog is not part of the new site, and the editorial has no
issue to belong to.

## Conferences

${table(conferences.map((e) => `| ${titleOf(e)} | \`${e.data.legacyPath}\` | \`${routeOf(e)}\` |`))}

A conference with a year of 0 is a review with no conference year. It has
no page under \`/conferences/0/\` — that URL is not published, and nothing
links to it.

## Podcast pages, now on their conference page

The old podcast collection held one page per conference speech. Those pages
are gone: the audio lives on the conference's own page, and each old address
now points at the conference it belongs to.

${table(
  formerPodcasts.map(
    (e) =>
      `| ${String(e.title).replace(/\|/g, '\\|').replace(/\s+/g, ' ').trim()} | \`${e.legacyPath}\` | \`/conferences/${e.year}/\` |`,
  ),
)}

## Pages

${table(
  pages.map((e) => {
    const folded: Record<string, string> = {
      'about-us': '/about/#aims-objectives',
      'doctrinal-basis': '/about/#doctrinal-basis',
      'membership-old': '/membership/',
      search: '/journal/',
      blog: '',
    };
    const key = e.id;
    const target = folded[key] ?? routeOf(e);
    const note = key in folded ? ` (folded)` : '';
    return `| ${titleOf(e)}${note} | \`${e.data.legacyPath}\` | ${target ? `\`${target}\`` : '*not published*'} |`;
  }),
)}

The three pages that are folded rather than routed, and why, are recorded
in \`migrated-pages-triage.md\`.
`;

writeFileSync('docs/agent-handbook/references/route-shapes.md', doc);
console.log(
  `Wrote docs/agent-handbook/references/route-shapes.md — ${articles.length} articles, ` +
    `${literature.length} literature, ${archivedJournal.length} archived, ` +
    `${conferences.length} conferences, ${formerPodcasts.length} former podcast pages, ${pages.length} pages.`,
);
