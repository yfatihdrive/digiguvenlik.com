import React from "react";
import { Metadata } from "next";
import { notFound } from "next/navigation";
import { getCategories, getCategoryBySlug, getProducts } from "@/lib/db";
import { getCategoryArticle } from "@/lib/category-articles";
import CatalogBrowser from "@/components/CatalogBrowser";
import JetDeliveryBanner from "@/components/JetDeliveryBanner";
import CategorySeoArticle from "@/components/CategorySeoArticle";
import CategoryKnowledgeGrid from "@/components/CategoryKnowledgeGrid";
import CategoryReviewsSection, {
  CategoryReviewItem,
} from "@/components/CategoryReviewsSection";

export function generateStaticParams() {
  return getCategories().map((c) => ({ slug: c.slug }));
}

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
  const cleanTitle = rawTitle.replace(/\s*[|—-]\s*Novassistek\s*$/i, "").trim();
  const description = article?.metaDescription || category.seoDescription;
  const isEmptyLegacyCat = category.slug === "canli-izleme-wifi-kameralari";
  const canonicalUrl = isEmptyLegacyCat
    ? "https://novassistek.com.tr/kategori/wifi-guvenlik-kameralari"
    : `https://novassistek.com.tr/kategori/${category.slug}`;

  return {
    title: cleanTitle,
    description,
    ...(isEmptyLegacyCat ? { robots: { index: false, follow: true } } : {}),
    alternates: {
      canonical: canonicalUrl,
    },
    ...(article?.ogImage
      ? {
          openGraph: {
            title: `${cleanTitle} | Novassistek`,
            description,
            url: canonicalUrl,
            type: "website",
            locale: "tr_TR",
            images: [
              {
                url: `https://novassistek.com.tr${article.ogImage}`,
                width: 1200,
                height: 675,
                alt: article.ogImageAlt,
              },
            ],
          },
          twitter: {
            card: "summary_large_image",
            title: `${cleanTitle} | Novassistek`,
            description,
            images: [`https://novassistek.com.tr${article.ogImage}`],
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

  const fullProducts = getProducts();
  const products = fullProducts.map((p) => ({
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
  const fullCategoryProducts = fullProducts.filter(
    (p) =>
      p.categorySlug === slug ||
      childSlugs.has(p.categorySlug) ||
      Boolean(p.additionalCategorySlugs?.includes(slug)) ||
      (slug === "guvenlik-kameralari" && p.categorySlug.includes("kamera"))
  );

  // Aggregate unique, high-signal customer reviews for this category
  const seenCommentKeys = new Set<string>();
  const categoryReviews: CategoryReviewItem[] = [];
  let ratingSum = 0;
  let ratedCount = 0;
  let totalReviewCount = 0;
  for (const p of fullCategoryProducts) {
    if (p.rating > 0) {
      ratingSum += p.rating;
      ratedCount += 1;
    }
    totalReviewCount += p.reviewCount || 0;
    for (const r of p.reviews || []) {
      const normalizedKey = r.comment.replace(p.name, "").trim().toLowerCase();
      if (seenCommentKeys.has(normalizedKey)) continue;
      seenCommentKeys.add(normalizedKey);
      categoryReviews.push({
        id: `${p.slug}-${r.id}`,
        author: r.author,
        city: r.city,
        rating: r.rating,
        date: r.date,
        comment: r.comment,
        verified: r.verified,
        productName: p.name,
        productSlug: p.slug,
      });
    }
  }
  const averageCategoryRating = ratedCount > 0 ? ratingSum / ratedCount : 4.9;
  const featuredReviews = categoryReviews.slice(0, 6);

  let filteredCategoryProducts = products.filter(
    (p) =>
      p.categorySlug === slug ||
      childSlugs.has(p.categorySlug) ||
      Boolean(p.additionalCategorySlugs?.includes(slug)) ||
      (slug === "guvenlik-kameralari" && p.categorySlug.includes("kamera"))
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
        { "@type": "ListItem", position: 1, name: "Ana Sayfa", item: "https://novassistek.com.tr/" },
        { "@type": "ListItem", position: 2, name: category.name, item: `https://novassistek.com.tr/kategori/${category.slug}` },
      ],
    },
    {
      "@type": "CollectionPage",
      name: article?.h1 || category.name,
      description: article?.metaDescription || category.seoDescription || category.description,
      url: `https://novassistek.com.tr/kategori/${category.slug}`,
      mainEntity: {
        "@type": "ItemList",
        numberOfItems: categoryProducts.length,
        itemListElement: categoryProducts.map((p, idx) => ({
          "@type": "ListItem",
          position: idx + 1,
          url: `https://novassistek.com.tr/urun/${p.slug}`,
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
      <div className="pt-5">
        <JetDeliveryBanner variant="category" categoryName={category.name} />
      </div>
      <CatalogBrowser
        products={products}
        categories={categories}
        activeCategorySlug={slug}
        pageTitle={article?.h1 || category.name}
        pageDescription={category.description}
      />
      {featuredReviews.length > 0 && (
        <CategoryReviewsSection
          categoryName={category.name}
          averageRating={averageCategoryRating}
          totalReviewCount={totalReviewCount}
          reviews={featuredReviews}
        />
      )}
      {article?.knowledgeCards && article.knowledgeCards.length > 0 && (
        <CategoryKnowledgeGrid
          heading={`${category.name} Bilgi Merkezi`}
          subheading={`${category.name} nedir, nasıl kullanılır, 2026 fiyatları, kurulum adımları, garanti, kargo ve yasal kullanım hakkında aradığınız tüm yanıtları tek tıkla inceleyin.`}
          cards={article.knowledgeCards}
        />
      )}
      {article && <CategorySeoArticle article={article} products={products} />}
    </>
  );
}
