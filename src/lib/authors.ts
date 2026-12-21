import { getCollection } from 'astro:content';
import { authorSlug } from './speakers';
import { isPublishedArticle } from './routes';

/**
 * The people the site has pages for: the authors of the published journal
 * articles, and the speakers at the conferences. The conference pages link
 * speakers to `/author/<slug>/`, so a speaker without an article still needs
 * a page — the one place that knows both name spaces is here.
 */
export async function collectPeople() {
  const articles = await getCollection('journal');
  const conferences = await getCollection('conferences');

  const names = new Map<string, Set<string>>();

  const add = (raw: string | null | undefined) => {
    if (!raw) return;
    const clean = raw.trim();
    if (!clean) return;
    const lower = clean.toLowerCase();
    if (lower === 'unknown' || lower === 'admin' || lower === 'tbd') return;
    const slug = authorSlug(clean);
    if (!slug) return;
    const set = names.get(slug) ?? new Set<string>();
    set.add(clean);
    names.set(slug, set);
  };

  for (const entry of articles) {
    if (!isPublishedArticle(entry)) continue;
    for (const name of entry.data.authors ?? []) add(name);
  }

  for (const entry of conferences) {
    const d = entry.data as any;
    for (const name of d.speakers ?? []) add(name);
    for (const rec of d.recordings ?? []) add(rec?.speaker);
    for (const rev of d.reviews ?? []) add(rev?.author);
  }

  return { articles, conferences, names };
}
