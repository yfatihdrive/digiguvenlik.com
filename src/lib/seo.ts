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
