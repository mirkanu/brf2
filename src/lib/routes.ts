import type { CollectionEntry } from 'astro:content';

/**
 * One place knows how a collection entry is addressed.
 *
 * The route shapes live in `src/pages/**`, and this module mirrors them:
 *
 *   journal article (has an issue)  /journal/issue/issue-NN/<slug>/
 *   literature entry                /literature/<slug>/
 *   conference (has a year)         /conferences/<year>/
 *   conference (no year)            /conferences/<slug>/
 *   podcast                         /podcasts/<slug>/
 *   page                            the path its legacyPath names
 *
 * The rule that decides whether a piece of content is published at all lives
 * here too: a journal entry is published only when it is a journal article
 * *and* it has an issue number. The blog posts and `Editorial: On Controversy`
 * have no issue, so no route publishes them and every index, feed and search
 * result skips them.
 */

export type JournalEntry = CollectionEntry<'journal'>;
export type ConferenceEntry = CollectionEntry<'conferences'>;
export type PodcastEntry = CollectionEntry<'podcasts'>;
export type PageEntry = CollectionEntry<'pages'>;
export type RoutableEntry = JournalEntry | ConferenceEntry | PodcastEntry | PageEntry;

/** The entry's own name: its filename without the extension. */
export function entrySlug(entry: { id: string }): string {
  return entry.id.replace(/\.json$/, '');
}

/**
 * The slug a journal article is published under: the filename without the
 * `article-` prefix, exactly as the article route builds it.
 */
export function journalArticleSlug(entry: { id: string }): string {
  return entrySlug(entry).replace(/^article-/, '');
}

/** The path of a journal issue. */
export function issuePath(issueNumber: number): string {
  return `/journal/issue/issue-${String(issueNumber).padStart(2, '0')}/`;
}

/** The slug of an author, as the author route builds it. */
export function authorSlug(name: string): string {
  return name
    .trim()
    .replace(/([a-z])([A-Z])/g, '$1 $2')
    .toLowerCase()
    .replace(/[^a-z0-9]+/g, '-')
    .replace(/^-+|-+$/g, '');
}

/** A journal entry that is published as an article under an issue. */
export function isPublishedArticle(entry: JournalEntry): boolean {
  return entry.data.section === 'journal-article' && entry.data.issueNumber != null;
}

/** A journal entry filed as literature. */
export function isLiteratureEntry(entry: JournalEntry): boolean {
  return entry.data.section === 'literature';
}

/**
 * The published URL of a collection entry, or `null` when the entry is not
 * published (no issue number, or a conference with no year and no spread
 * page of its own).
 */
export function entryUrl(entry: RoutableEntry): string | null {
  switch (entry.collection) {
    case 'journal': {
      if (isLiteratureEntry(entry)) return `/literature/${entrySlug(entry)}/`;
      if (!isPublishedArticle(entry)) return null;
      return `${issuePath(entry.data.issueNumber!)}${journalArticleSlug(entry)}/`;
    }
    case 'conferences': {
      const year = entry.data.year;
      if (year > 0) return `/conferences/${year}/`;
      return `/conferences/${entrySlug(entry)}/`;
    }
    case 'podcasts':
      return `/podcasts/${entrySlug(entry)}/`;
    case 'pages':
      return entry.data.legacyPath;
    default:
      return null;
  }
}
