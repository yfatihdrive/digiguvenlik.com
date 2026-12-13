import React from "react";
import { Metadata } from "next";
import { getCategories, getProducts } from "@/lib/db";
import CatalogBrowser from "@/components/CatalogBrowser";

export const metadata: Metadata = {
  title: "Güvenlik Elektroniği Ürünleri ve Modelleri",
  description:
    "Novassistek kataloğundaki tüm mini güvenlik kameraları, dijital ses kayıt cihazları ve GPS takip sistemlerini karşılaştırın. Ücretsiz kargo ve kapıda ödeme.",
  alternates: {
    canonical: "https://novassistek.com.tr/urunler",
  },
};

export default function UrunlerPage() {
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

  const catalogJsonLd = {
    "@context": "https://schema.org",
    "@graph": [
      {
        "@type": "BreadcrumbList",
        itemListElement: [
          { "@type": "ListItem", position: 1, name: "Ana Sayfa", item: "https://novassistek.com.tr/" },
          { "@type": "ListItem", position: 2, name: "Tüm Ürünler", item: "https://novassistek.com.tr/urunler" },
        ],
      },
      {
        "@type": "CollectionPage",
        name: "Tüm Ürünler — Akıllı Güvenlik Kameraları, Dijital Ses Kayıt ve GPS Cihazları",
        url: "https://novassistek.com.tr/urunler",
        mainEntity: {
          "@type": "ItemList",
          numberOfItems: Math.min(20, products.length),
          itemListElement: products.slice(0, 20).map((p, idx) => ({
            "@type": "ListItem",
            position: idx + 1,
            url: `https://novassistek.com.tr/urun/${p.slug}`,
            name: p.name,
          })),
        },
      },
    ],
  };

  return (
    <>
      <script
        type="application/ld+json"
        dangerouslySetInnerHTML={{ __html: JSON.stringify(catalogJsonLd).replace(/</g, "\\u003c") }}
      />
      <CatalogBrowser
      products={products}
      categories={categories}
      activeCategorySlug="all"
      initialQuery=""
      initialFilter=""
      pageTitle="Tüm Ürünler"
      pageDescription="İhtiyacınız olan modeli seçin; sepete ekleyin veya Hızlı Sipariş formu ile kapıda ödemeli olarak anında sipariş oluşturun."
      />
    </>
  );
}
