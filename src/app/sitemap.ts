import { MetadataRoute } from "next";
import { getCategories, getProducts } from "@/lib/db";
import { getBlogPosts } from "@/lib/blog";
import { getCategoryArticle } from "@/lib/category-articles";

import { SITE_CONFIG } from "@/config/site";

export const dynamic = "force-static";

export default function sitemap(): MetadataRoute.Sitemap {
  const baseUrl = SITE_CONFIG.url;
  const products = getProducts();
  const categories = getCategories();
  const blogPosts = getBlogPosts();

  const staticUrls: MetadataRoute.Sitemap = [
    { url: `${baseUrl}/`, lastModified: new Date(), changeFrequency: "daily", priority: 1.0 },
    { url: `${baseUrl}/urunler`, lastModified: new Date(), changeFrequency: "daily", priority: 0.9 },
    { url: `${baseUrl}/blog`, lastModified: new Date(), changeFrequency: "daily", priority: 0.9 },
    { url: `${baseUrl}/iletisim`, lastModified: new Date(), changeFrequency: "monthly", priority: 0.6 },
    { url: `${baseUrl}/sss`, lastModified: new Date(), changeFrequency: "weekly", priority: 0.75 },
    { url: `${baseUrl}/kampanyalar`, lastModified: new Date(), changeFrequency: "weekly", priority: 0.75 },
    { url: `${baseUrl}/kurumsal/gizlilik-politikasi`, lastModified: new Date(), changeFrequency: "yearly", priority: 0.4 },
    { url: `${baseUrl}/kurumsal/teslimat-kosullari`, lastModified: new Date(), changeFrequency: "yearly", priority: 0.4 },
    { url: `${baseUrl}/kurumsal/hakkimizda`, lastModified: new Date(), changeFrequency: "monthly", priority: 0.5 },
    { url: `${baseUrl}/kurumsal/mesafeli-satis`, lastModified: new Date(), changeFrequency: "yearly", priority: 0.4 },
    { url: `${baseUrl}/kurumsal/on-bilgilendirme`, lastModified: new Date(), changeFrequency: "yearly", priority: 0.4 },
    { url: `${baseUrl}/kurumsal/kvkk-veri-koruma`, lastModified: new Date(), changeFrequency: "yearly", priority: 0.4 },
    { url: `${baseUrl}/kurumsal/cerez-politikasi`, lastModified: new Date(), changeFrequency: "yearly", priority: 0.4 },
    { url: `${baseUrl}/kurumsal/kullanim-sartlari`, lastModified: new Date(), changeFrequency: "yearly", priority: 0.4 },
  ];

  const categoryUrls: MetadataRoute.Sitemap = categories
    .filter((c) => c.slug !== "canli-izleme-wifi-kameralari")
    .map((c) => {
    const article = getCategoryArticle(c.slug);
    return {
      url: `${baseUrl}/kategori/${c.slug}`,
      lastModified: article?.updatedAt ? new Date(article.updatedAt) : new Date(),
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
      lastModified: new Date(),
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
