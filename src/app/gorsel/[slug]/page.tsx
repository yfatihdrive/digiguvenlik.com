import React from "react";
import { Metadata } from "next";
import { notFound } from "next/navigation";
import { getProductBySlug, getProducts } from "@/lib/db";
import StandaloneViewerClient from "@/components/StandaloneViewerClient";

export function generateStaticParams() {
  return getProducts().map((p) => ({ slug: p.slug }));
}

export async function generateMetadata({
  params,
}: {
  params: Promise<{ slug: string }>;
}): Promise<Metadata> {
  const { slug } = await params;
  const product = getProductBySlug(slug);
  if (!product) return { title: "Görsel Bulunamadı" };
  return {
    title: `${product.name} Görsel Galerisi`,
    description: product.seoDescription,
    robots: { index: false, follow: true },
    alternates: {
      canonical: `https://novassistek.com.tr/urun/${product.slug}`,
    },
  };
}

export default async function GorselViewerPage({
  params,
}: {
  params: Promise<{ slug: string }>;
}) {
  const { slug } = await params;
  const product = getProductBySlug(slug);
  if (!product) {
    notFound();
  }

  return (
    <StandaloneViewerClient
      product={product}
      initialIndex={0}
    />
  );
}
