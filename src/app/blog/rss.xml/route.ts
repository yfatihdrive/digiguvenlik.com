import fs from "fs";
import path from "path";
import { getBlogPosts } from "@/lib/blog";

export const dynamic = "force-static";

function escapeXml(value: string): string {
  return value
    .replace(/&/g, "&amp;")
    .replace(/</g, "&lt;")
    .replace(/>/g, "&gt;")
    .replace(/"/g, "&quot;")
    .replace(/'/g, "&apos;");
}

export async function GET() {
  const baseUrl = "https://digiguvenlik.company";
  const feedUrl = `${baseUrl}/blog/rss.xml`;
  const posts = getBlogPosts();
  const latestDate =
    posts.length > 0
      ? new Date(posts[0].updatedAt || posts[0].publishedAt).toUTCString()
      : new Date().toUTCString();

  const itemsXml = posts
    .map((post) => {
      const link = `${baseUrl}/blog/${post.slug}`;
      const pubDate = new Date(post.publishedAt).toUTCString();
      const title = escapeXml(post.title);
      const description = escapeXml(post.metaDescription || post.tldrSummary || "");
      const category = escapeXml(post.categoryName || "Güvenlik Rehberi");
      const imageRel = post.featuredImage?.url || "";
      const imageUrl = imageRel ? `${baseUrl}${imageRel}` : "";
      let imageBytes = 0;
      if (imageRel) {
        try {
          const filePath = path.join(process.cwd(), "public", imageRel.replace(/^\//, ""));
          imageBytes = fs.statSync(filePath).size;
        } catch {
          imageBytes = 0;
        }
      }

      return [
        "    <item>",
        `      <title>${title}</title>`,
        `      <link>${escapeXml(link)}</link>`,
        `      <guid isPermaLink="true">${escapeXml(link)}</guid>`,
        `      <pubDate>${pubDate}</pubDate>`,
        `      <category>${category}</category>`,
        `      <description>${description}</description>`,
        imageUrl && imageBytes > 0
          ? `      <enclosure url="${escapeXml(imageUrl)}" length="${imageBytes}" type="image/webp" />`
          : "",
        "    </item>",
      ]
        .filter(Boolean)
        .join("\n");
    })
    .join("\n");

  const rssXml = `<?xml version="1.0" encoding="UTF-8"?>
<rss version="2.0" xmlns:atom="http://www.w3.org/2005/Atom">
  <channel>
    <title>Digi Güvenlik Blog &amp; Teknik Rehberler</title>
    <link>${baseUrl}/blog</link>
    <description>Gizli kameralar, dinleme cihazları, ses kayıt cihazları ve GPS takip sistemleri için teknik inceleme ve seçim rehberleri.</description>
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
