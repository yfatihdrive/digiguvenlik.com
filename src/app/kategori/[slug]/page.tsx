import React from "react";
import { Metadata } from "next";
import { notFound } from "next/navigation";
import { getCategories, getCategoryBySlug, getProducts } from "@/lib/db";
import { getCategoryArticle } from "@/lib/category-articles";
import { formatMetaDescription, formatPageTitle, slimProductForCard } from "@/lib/seo";
import CatalogBrowser from "@/components/CatalogBrowser";
import CategorySeoArticle from "@/components/CategorySeoArticle";
import BlogYoutubePlayer from "@/components/BlogYoutubePlayer";
import { getYoutubeVideoForEntity } from "@/lib/youtube-videos";

export const revalidate = 300;

export async function generateMetadata({
  params,
}: {
  params: Promise<{ slug: string }>;
}): Promise<Metadata> {
  const { slug } = await params;
  const category = getCategoryBySlug(slug);
  if (!category) {
    return { title: "Kategori Bulunamadı" };
  }
  const article = getCategoryArticle(slug);
  const rawTitle = article?.seoTitle || category.seoTitle || category.name;
  const title = formatPageTitle(rawTitle);
  const ogTitle = typeof title === "string" ? `${title} | Digi Güvenlik` : title.absolute;
  const rawDescription = article?.metaDescription || category.seoDescription || category.description;
  const description = formatMetaDescription(rawDescription);
  const canonicalUrl = `https://digiguvenlik.company/kategori/${category.slug}`;
  const ogImage = article?.ogImage
    ? {
        url: `https://digiguvenlik.company${article.ogImage}`,
        width: 1200,
        height: 675,
        alt: article.ogImageAlt,
      }
    : {
        url: "/digi-guvenlik-logo.png",
        width: 640,
        height: 160,
        alt: "Digi Güvenlik Logo",
      };

  return {
    title,
    description,
    alternates: {
      canonical: canonicalUrl,
    },
    openGraph: {
      title: ogTitle,
      description,
      url: canonicalUrl,
      type: "website",
      locale: "tr_TR",
      siteName: "Digi Güvenlik",
      images: [ogImage],
    },
    twitter: {
      card: "summary_large_image",
      title: ogTitle,
      description,
      images: [ogImage.url],
    },
  };
}

export default async function CategoryPage({
  params,
}: {
  params: Promise<{ slug: string }>;
}) {
  const { slug } = await params;
  const category = getCategoryBySlug(slug);
  if (!category) {
    notFound();
  }

  const allProducts = getProducts();
  const categories = getCategories();
  const article = getCategoryArticle(slug);

  const childSlugs = new Set(
    categories.filter((c) => c.parentSlug === slug).map((c) => c.slug)
  );
  let filteredCategoryProducts =
    slug === "indirimli-urunler"
      ? allProducts.filter((p) => p.discountPercent >= 35)
      : allProducts.filter(
          (p) =>
            p.categorySlug === slug ||
            childSlugs.has(p.categorySlug) ||
            Boolean(p.additionalCategorySlugs?.includes(slug)) ||
            (slug === "gizli-kameralar" && p.categorySlug.includes("kamera"))
        );
  if (category.bottomProductSlugs && category.bottomProductSlugs.length > 0) {
    const bottomIndex = new Map(category.bottomProductSlugs.map((s, i) => [s, i]));
    const normal = filteredCategoryProducts.filter((p) => !bottomIndex.has(p.slug));
    const bottom = filteredCategoryProducts
      .filter((p) => bottomIndex.has(p.slug))
      .sort((a, b) => bottomIndex.get(a.slug)! - bottomIndex.get(b.slug)!);
    filteredCategoryProducts = [...normal, ...bottom];
  }
  const slimCategoryProducts = filteredCategoryProducts.map(slimProductForCard);
  const categoryProducts = slimCategoryProducts.slice(0, 20);

  const graphNodes: Record<string, unknown>[] = [
    {
      "@type": "BreadcrumbList",
      itemListElement: [
        { "@type": "ListItem", position: 1, name: "Ana Sayfa", item: "https://digiguvenlik.company/" },
        { "@type": "ListItem", position: 2, name: category.name, item: `https://digiguvenlik.company/kategori/${category.slug}` },
      ],
    },
    {
      "@type": "CollectionPage",
      name: article?.h1 || category.name,
      description: article?.metaDescription || category.seoDescription || category.description,
      url: `https://digiguvenlik.company/kategori/${category.slug}`,
      mainEntity: {
        "@type": "ItemList",
        numberOfItems: categoryProducts.length,
        itemListElement: categoryProducts.map((p, idx) => ({
          "@type": "ListItem",
          position: idx + 1,
          url: `https://digiguvenlik.company/urun/${p.slug}`,
          name: p.name,
        })),
      },
    },
  ];

  if (article?.faqs && article.faqs.length > 0) {
    graphNodes.push({
      "@type": "FAQPage",
      mainEntity: article.faqs.map((f) => ({
        "@type": "Question",
        name: f.question,
        acceptedAnswer: {
          "@type": "Answer",
          text: f.answer,
        },
      })),
    });
  }

  const categoryJsonLd = {
    "@context": "https://schema.org",
    "@graph": graphNodes,
  };

  const categoryVideo = getYoutubeVideoForEntity("category", slug);

  return (
    <>
      <script
        type="application/ld+json"
        dangerouslySetInnerHTML={{ __html: JSON.stringify(categoryJsonLd).replace(/</g, "\\u003c") }}
      />
      <CatalogBrowser
        products={slimCategoryProducts}
        categories={categories}
        activeCategorySlug={slug}
        pageTitle={article?.h1 || category.name}
        pageDescription={category.description}
        totalCatalogCount={allProducts.length}
      />
      {categoryVideo?.youtubeUrl && (
        <div className="hb-container my-6">
          <BlogYoutubePlayer
            youtubeUrl={categoryVideo.youtubeUrl}
            title={`${category.name} — Tanıtım & Rehber Videosu`}
          />
        </div>
      )}
      {article && <CategorySeoArticle article={article} products={allProducts} />}
    </>
  );
}
