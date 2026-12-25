import {
  extractYoutubeId,
  getYoutubeVideos,
  type YoutubeVideoRecord,
} from "@/lib/youtube-videos";

export const dynamic = "force-static";

const BASE_URL = "https://digiguvenlik.company";

function escapeXml(value: string): string {
  return value
    .replace(/&/g, "&amp;")
    .replace(/</g, "&lt;")
    .replace(/>/g, "&gt;")
    .replace(/"/g, "&quot;")
    .replace(/'/g, "&apos;");
}

function resolveSiteUrl(record: YoutubeVideoRecord): string {
  if (record.type === "product" && record.slug) {
    return `${BASE_URL}/urun/${record.slug}`;
  }
  if (record.type === "blog" && record.slug) {
    return `${BASE_URL}/blog/${record.slug}`;
  }
  if ((record.type === "category" || record.type === "theme") && record.categorySlug) {
    return `${BASE_URL}/kategori/${record.categorySlug}`;
  }
  return BASE_URL;
}

export async function GET() {
  const feedUrl = `${BASE_URL}/videos/rss.xml`;
  const videos = getYoutubeVideos()
    .filter((v) =>
      Boolean(
        v.videoId16x9 ||
          extractYoutubeId(v.youtubeUrl) ||
          v.shortsId9x16 ||
          extractYoutubeId(v.shortsUrl)
      )
    )
    .sort((a, b) => {
      const tA = a.publishedAt ? new Date(a.publishedAt).getTime() : 0;
      const tB = b.publishedAt ? new Date(b.publishedAt).getTime() : 0;
      return tB - tA;
    });

  const latestDate =
    videos.length > 0 && videos[0].publishedAt
      ? new Date(videos[0].publishedAt).toUTCString()
      : new Date().toUTCString();

  const itemsXml = videos
    .map((video) => {
      const siteUrl = resolveSiteUrl(video);
      const ytId =
        video.videoId16x9 ||
        extractYoutubeId(video.youtubeUrl) ||
        video.shortsId9x16 ||
        extractYoutubeId(video.shortsUrl);
      const watchUrl =
        video.youtubeUrl ||
        (ytId ? `https://www.youtube.com/watch?v=${ytId}` : "") ||
        video.shortsUrl ||
        "";
      const thumbUrl = ytId ? `https://i.ytimg.com/vi/${ytId}/hqdefault.jpg` : "";
      const pubDate = video.publishedAt
        ? new Date(video.publishedAt).toUTCString()
        : new Date().toUTCString();
      const guid = `${video.key}:${ytId || video.slug}`;
      const descriptionText = [
        video.title,
        watchUrl ? `YouTube: ${watchUrl}` : "",
        `Ürün & Detay: ${siteUrl}`,
        `Telefon & WhatsApp: 0 216 825 10 57`,
        `#DigiGüvenlik #GüvenlikSistemleri`,
      ]
        .filter(Boolean)
        .join(" | ");

      return [
        "    <item>",
        `      <title>${escapeXml(video.title)}</title>`,
        `      <link>${escapeXml(siteUrl)}</link>`,
        `      <guid isPermaLink="false">${escapeXml(guid)}</guid>`,
        `      <pubDate>${pubDate}</pubDate>`,
        `      <description>${escapeXml(descriptionText)}</description>`,
        thumbUrl
          ? `      <enclosure url="${escapeXml(thumbUrl)}" length="0" type="image/jpeg" />`
          : "",
        thumbUrl
          ? `      <media:content url="${escapeXml(thumbUrl)}" medium="image" type="image/jpeg" />`
          : "",
        "    </item>",
      ]
        .filter(Boolean)
        .join("\n");
    })
    .join("\n");

  const rssXml = `<?xml version="1.0" encoding="UTF-8"?>
<rss version="2.0" xmlns:atom="http://www.w3.org/2005/Atom" xmlns:media="http://search.yahoo.com/mrss/">
  <channel>
    <title>Digi Güvenlik Videoları</title>
    <link>${BASE_URL}</link>
    <description>Digi Güvenlik günlük ürün inceleme, teknik rehber ve güvenlik sistemleri video akışı.</description>
    <language>tr-TR</language>
    <lastBuildDate>${latestDate}</lastBuildDate>
    <atom:link href="https://pubsubhubbub.appspot.com/" rel="hub" />
    <atom:link href="${feedUrl}" rel="self" type="application/rss+xml" />
${itemsXml}
  </channel>
</rss>
`;

  return new Response(rssXml, {
    headers: {
      "Content-Type": "application/rss+xml; charset=utf-8",
      "Cache-Control": "public, max-age=300, s-maxage=300",
    },
  });
}
