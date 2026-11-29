import React from "react";
import { Metadata } from "next";
import { notFound } from "next/navigation";
import { getCategories, getCategoryBySlug, getProducts } from "@/lib/db";
import { getCategoryArticle } from "@/lib/category-articles";
import CatalogBrowser from "@/components/CatalogBrowser";
import CategorySeoArticle from "@/components/CategorySeoArticle";

export const dynamic = "force-dynamic";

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
  const cleanTitle = rawTitle.replace(/\s*[|—-]\s*Digi Güvenlik\s*$/i, "").trim();
  const description = article?.metaDescription || category.seoDescription;
  const canonicalUrl = `https://digiguvenlik.company/kategori/${category.slug}`;

  return {
    title: cleanTitle,
    description,
    alternates: {
      canonical: canonicalUrl,
    },
    ...(article?.ogImage
      ? {
          openGraph: {
            title: `${cleanTitle} | Digi Güvenlik`,
            description,
            url: canonicalUrl,
            type: "website",
            locale: "tr_TR",
            images: [
              {
                url: `https://digiguvenlik.company${article.ogImage}`,
                width: 1200,
                height: 675,
                alt: article.ogImageAlt,
              },
            ],
          },
          twitter: {
            card: "summary_large_image",
            title: `${cleanTitle} | Digi Güvenlik`,
            description,
            images: [`https://digiguvenlik.company${article.ogImage}`],
          },
        }
      : {}),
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

  const products = getProducts().map((p) => ({
    ...p,
    seoSections: [],
    faqs: [],
    reviews: [],
    specs: [],
    highlights: [],
    images: p.images?.slice(0, 1) || [p.image],
    imageAlts: p.imageAlts?.slice(0, 1) || [p.name],
  })); // slimProducts for fast RSC hydration
  const categories = getCategories();
  const article = getCategoryArticle(slug);

  const childSlugs = new Set(
    categories.filter((c) => c.parentSlug === slug).map((c) => c.slug)
  );
  let filteredCategoryProducts = products.filter(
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
  const categoryProducts = filteredCategoryProducts.slice(0, 20);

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

  return (
    <>
      <script
        type="application/ld+json"
        dangerouslySetInnerHTML={{ __html: JSON.stringify(categoryJsonLd).replace(/</g, "\\u003c") }}
      />
      <CatalogBrowser
        products={products}
        categories={categories}
        activeCategorySlug={slug}
        pageTitle={article?.h1 || category.name}
        pageDescription={category.description}
      />
      {article && <CategorySeoArticle article={article} products={products} />}
    </>
  );
}
