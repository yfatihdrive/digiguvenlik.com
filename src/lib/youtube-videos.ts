import youtubeVideosRaw from "@/data/youtube-videos.json";

export type VideoEntityType = "product" | "blog" | "category" | "theme";

export interface YoutubeVideoRecord {
  key: string;
  type: VideoEntityType;
  slug: string;
  title: string;
  categorySlug?: string;
  videoId16x9?: string | null;
  shortsId9x16?: string | null;
  youtubeUrl?: string | null;
  shortsUrl?: string | null;
  publishedAt?: string;
  source?: string;
  social?: Record<string, unknown>;
}

interface YoutubeVideosStore {
  updatedAt: string;
  channelId: string;
  items: YoutubeVideoRecord[];
}

const store = youtubeVideosRaw as YoutubeVideosStore;

export function getYoutubeVideos(): YoutubeVideoRecord[] {
  return Array.isArray(store?.items) ? store.items : [];
}

export function getYoutubeVideoForEntity(
  type: VideoEntityType,
  slug: string
): YoutubeVideoRecord | undefined {
  if (!slug) return undefined;
  const items = getYoutubeVideos();
  const exact = items.find((item) => item.type === type && item.slug === slug);
  if (exact) return exact;
  if (type === "category") {
    return (
      items.find((item) => item.type === "theme" && item.categorySlug === slug) ||
      items.find((item) => item.categorySlug === slug && Boolean(item.videoId16x9 || item.youtubeUrl))
    );
  }
  return undefined;
}

export function extractYoutubeId(urlOrId?: string | null): string | null {
  if (!urlOrId) return null;
  const trimmed = urlOrId.trim();
  if (/^[a-zA-Z0-9_-]{11}$/.test(trimmed)) return trimmed;
  const match = trimmed.match(
    /(?:youtube\.com\/(?:watch\?v=|shorts\/|embed\/)|youtu\.be\/)([a-zA-Z0-9_-]{11})/
  );
  return match ? match[1] : null;
}

export function getYoutubeEmbedUrl(record?: YoutubeVideoRecord | null): string | null {
  if (!record) return null;
  const id = record.videoId16x9 || extractYoutubeId(record.youtubeUrl) || record.shortsId9x16 || extractYoutubeId(record.shortsUrl);
  return id ? `https://www.youtube.com/embed/${id}?rel=0&modestbranding=1` : null;
}
