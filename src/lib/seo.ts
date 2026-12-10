import type { Product } from "@/lib/types";

/**
 * Utilities for clamping SEO titles and meta descriptions cleanly at word boundaries.
 */

const TRAILING_PUNCT_RE = /[\s|—–\-,:;]+$/;

export function clampText(text: string, maxLen: number): string {
  const normalized = text.replace(/\s+/g, " ").trim();
  if (normalized.length <= maxLen) return normalized;

  const sliced = normalized.slice(0, maxLen + 1);
  const lastSpace = sliced.lastIndexOf(" ");
  const cut =
    lastSpace > Math.floor(maxLen * 0.5)
      ? sliced.slice(0, lastSpace)
      : normalized.slice(0, maxLen);

  return cut
    .replace(/\s*\([^)]*$/, "")
    .replace(TRAILING_PUNCT_RE, "")
    .trim();
}

export function formatPageTitle(
  rawTitle: string,
  brandSuffix = " | Digi Güvenlik",
  maxLen = 60
): string | { absolute: string } {
  const clean = rawTitle
    .replace(/\s*[|—–-]\s*Digi Güvenlik\s*$/i, "")
    .replace(/\s+/g, " ")
    .trim();

  if (clean.length + brandSuffix.length <= maxLen) {
    return clean;
  }

  return { absolute: clampText(clean, maxLen) };
}

export function formatMetaDescription(rawDesc: string, maxLen = 160): string {
  return clampText(rawDesc, maxLen);
}

/**
 * Strips heavy detail fields from Product before passing to client card/list components.
 */
export function slimProductForCard(p: Product): Product {
  return {
    ...p,
    shortDescription: p.shortDescription ? clampText(p.shortDescription, 120) : "",
    seoTitle: "",
    seoDescription: "",
    seoKeywords: "",
    seoSections: [],
    faqs: [],
    reviews: [],
    specs: [],
    highlights: [],
    videoUrl: undefined,
    variants: undefined,
    images: p.images?.slice(0, 1) || [p.image],
    imageAlts: p.imageAlts?.slice(0, 1) || [p.name],
  };
}
