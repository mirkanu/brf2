import rss from "@astrojs/rss";
import { getCollection } from "astro:content";
import type { APIContext } from "astro";

/**
 * The conference-audio feed.
 *
 * One feed carries every conference recording, with a season for each
 * conference year and the episode number set to the recording's place within
 * that year.  This is the convention the old site's own feed used, extended
 * to the years the old podcast collection did not cover.
 */

type Recording = {
  title: string;
  speaker?: string | null;
  kind?: string | null;
  mp3Url?: string | null;
  mp3DurationSeconds?: number | null;
  mp3Bytes?: number | null;
};

const KIND_LABEL: Record<string, string> = {
  "special-lecture": "Special lecture",
  "lords-day": "Lord's Day sermon",
  speech: "Speech",
  outro: "Closing",
};

function toDate(value: unknown): Date | null {
  if (typeof value !== "string" || value.length === 0) return null;
  const d = new Date(value.replace(" ", "T"));
  return Number.isNaN(d.getTime()) ? null : d;
}

export async function GET(context: APIContext) {
  const conferences = await getCollection("conferences");

  type Item = {
    title: string;
    link: string;
    pubDate: Date;
    description: string;
    enclosure: { url: string; type: string; length: number };
    customData: string;
  };

  const items: Item[] = [];

  for (const conference of conferences) {
    const year = conference.data.year;
    // A conference with no year, or one with no audio, carries nothing.
    if (!year || year <= 0) continue;
    const pub = toDate(conference.data.datePublished);
    if (!pub) continue;

    const recordings = (conference.data.recordings ?? []) as Recording[];
    let episode = 0;
    for (const recording of recordings) {
      // A recording with no audio file of its own (the 2024 closing words)
      // is not in the feed: there is nothing to play.
      if (!recording.mp3Url) continue;
      episode += 1;
      const label = KIND_LABEL[recording.kind ?? "speech"] ?? "Recording";
      const speaker = recording.speaker ? ` — ${recording.speaker}` : "";
      items.push({
        title: `${recording.title}${speaker}`,
        link: `/conferences/${year}/`,
        pubDate: pub,
        description: `${label} — ${conference.data.title ?? String(year)}.`,
        enclosure: {
          url: recording.mp3Url,
          type: "audio/mpeg",
          length: recording.mp3Bytes ?? 0,
        },
        customData: `<itunes:season>${year}</itunes:season><itunes:episode>${episode}</itunes:episode>`,
      });
    }
  }

  // Newest season first, and within a season the order the speeches were
  // given at the conference.
  items.sort((a, b) => {
    const seasonA = Number(a.customData.match(/<itunes:season>(\d+)<\/itunes:season>/)![1]);
    const seasonB = Number(b.customData.match(/<itunes:season>(\d+)<\/itunes:season>/)![1]);
    if (seasonA !== seasonB) return seasonB - seasonA;
    const episodeA = Number(a.customData.match(/<itunes:episode>(\d+)<\/itunes:episode>/)![1]);
    const episodeB = Number(b.customData.match(/<itunes:episode>(\d+)<\/itunes:episode>/)![1]);
    return episodeA - episodeB;
  });

  return rss({
    title: "BRF Conference Audio",
    description:
      "Every recording from every British Reformed Fellowship conference, with a season for each conference year.",
    site: context.site ?? "https://brf2.pages.dev",
    xmlns: { itunes: "http://www.itunes.com/dtds/podcast-1.0.dtd" },
    items,
    customData: `<language>en-gb</language><itunes:author>British Reformed Fellowship</itunes:author><itunes:explicit>false</itunes:explicit>`,
  });
}
