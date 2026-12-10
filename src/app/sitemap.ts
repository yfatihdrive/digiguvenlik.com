import fs from "fs";
import path from "path";
import { MetadataRoute } from "next";
import { getCategories, getProducts } from "@/lib/db";
import { getBlogPosts } from "@/lib/blog";
import { getCategoryArticle } from "@/lib/category-articles";

function getDbLastModified(): Date {
  try {
    const stat = fs.statSync(path.join(process.cwd(), "data", "db.json"));
    return stat.mtime;
  } catch {
    return new Date("2026-12-01T00:00:00Z");
  }
}

export default function sitemap(): MetadataRoute.Sitemap {
  const baseUrl = "https://digiguvenlik.company";
  const products = getProducts();
  const categories = getCategories();
  const blogPosts = getBlogPosts();
  const dbLastMod = getDbLastModified();
  const latestBlogMod = blogPosts.reduce<Date>((latest, post) => {
    const d = new Date(post.updatedAt || post.publishedAt);
    return !Number.isNaN(d.getTime()) && d > latest ? d : latest;
  }, dbLastMod);

  const staticUrls: MetadataRoute.Sitemap = [
    { url: `${baseUrl}/`, lastModified: dbLastMod, changeFrequency: "daily", priority: 1.0 },
    { url: `${baseUrl}/urunler`, lastModified: dbLastMod, changeFrequency: "daily", priority: 0.9 },
    { url: `${baseUrl}/blog`, lastModified: latestBlogMod, changeFrequency: "daily", priority: 0.9 },
    { url: `${baseUrl}/iletisim`, lastModified: dbLastMod, changeFrequency: "monthly", priority: 0.6 },
    { url: `${baseUrl}/sss`, lastModified: dbLastMod, changeFrequency: "weekly", priority: 0.75 },
    { url: `${baseUrl}/kampanyalar`, lastModified: dbLastMod, changeFrequency: "weekly", priority: 0.75 },
    { url: `${baseUrl}/kurumsal/gizlilik-politikasi`, lastModified: dbLastMod, changeFrequency: "yearly", priority: 0.4 },
    { url: `${baseUrl}/kurumsal/teslimat-kosullari`, lastModified: dbLastMod, changeFrequency: "yearly", priority: 0.4 },
    { url: `${baseUrl}/kurumsal/hakkimizda`, lastModified: dbLastMod, changeFrequency: "monthly", priority: 0.5 },
    { url: `${baseUrl}/kurumsal/mesafeli-satis`, lastModified: dbLastMod, changeFrequency: "yearly", priority: 0.4 },
    { url: `${baseUrl}/kurumsal/on-bilgilendirme`, lastModified: dbLastMod, changeFrequency: "yearly", priority: 0.4 },
    { url: `${baseUrl}/kurumsal/kvkk-veri-koruma`, lastModified: dbLastMod, changeFrequency: "yearly", priority: 0.4 },
    { url: `${baseUrl}/kurumsal/cerez-politikasi`, lastModified: dbLastMod, changeFrequency: "yearly", priority: 0.4 },
    { url: `${baseUrl}/kurumsal/kullanim-sartlari`, lastModified: dbLastMod, changeFrequency: "yearly", priority: 0.4 },
  ];

  const categoryUrls: MetadataRoute.Sitemap = categories.map((c) => {
    const article = getCategoryArticle(c.slug);
    return {
      url: `${baseUrl}/kategori/${c.slug}`,
      lastModified: article?.updatedAt ? new Date(article.updatedAt) : dbLastMod,
      changeFrequency: "weekly",
      priority: 0.85,
      ...(article?.images && article.images.length > 0
        ? { images: article.images.map((im) => `${baseUrl}${im.url}`) }
        : {}),
    };
  });

  const productUrls: MetadataRoute.Sitemap = products
    .filter((p) => p.stock > 0)
    .map((p) => ({
      url: `${baseUrl}/urun/${p.slug}`,
      lastModified: dbLastMod,
      changeFrequency: "weekly",
      priority: 0.85,
      images: (p.images && p.images.length > 0 ? p.images : [p.image]).map(
        (img) => `${baseUrl}${img}`
      ),
    }));

  const blogUrls: MetadataRoute.Sitemap = blogPosts.map((post) => ({
    url: `${baseUrl}/blog/${post.slug}`,
    lastModified: new Date(post.updatedAt || post.publishedAt),
    changeFrequency: "weekly",
    priority: 0.8,
    images: (post.images || []).map((im) => `${baseUrl}${im.url}`),
  }));

  return [...staticUrls, ...categoryUrls, ...productUrls, ...blogUrls];
}
