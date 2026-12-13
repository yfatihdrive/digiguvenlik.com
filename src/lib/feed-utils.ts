import { getProducts } from "@/lib/db";
import { Product } from "@/lib/types";
import { SITE_CONFIG } from "@/config/site";

export function escapeXml(unsafe: string | number | undefined | null): string {
  const str = String(unsafe ?? "");
  return str
    .replace(/&/g, "&amp;")
    .replace(/</g, "&lt;")
    .replace(/>/g, "&gt;")
    .replace(/"/g, "&quot;")
    .replace(/'/g, "&apos;");
}

export function stripHtml(html: string | undefined | null): string {
  return String(html ?? "")
    .replace(/<[^>]*>/g, " ")
    .replace(/\s+/g, " ")
    .trim();
}

export function sanitizeFeedText(
  text: string,
  mode: "organic" | "merchant-safe" = "organic"
): string {
  const out = stripHtml(text)
    .replace(/orijinal\s+uyumlu/gi, "birebir uyumlu")
    .replace(/orijinal\s+kalite/gi, "yüksek kalite");
  void mode;
  return out;
}

export function getInStockFeedProducts(): Product[] {
  return getProducts().filter((p) => Number(p.stock ?? 0) > 0 && Number(p.price ?? 0) > 0);
}

export function getAbsoluteImageUrl(imgPath: string): string {
  if (!imgPath) return `${SITE_CONFIG.url}/novasis-logo.png`;
  if (imgPath.startsWith("http://") || imgPath.startsWith("https://")) return imgPath;
  const clean = imgPath.startsWith("/") ? imgPath : `/${imgPath}`;
  return `${SITE_CONFIG.url}${clean}`;
}

export function getGoogleProductCategory(categorySlug: string): string {
  if (categorySlug.includes("ses") || categorySlug.includes("akilli-ses")) {
    return "Electronics > Audio > Audio Components > Voice Recorders";
  }
  if (categorySlug.includes("gps") || categorySlug.includes("motosiklet")) {
    return "Electronics > GPS Tracking Devices";
  }
  return "Cameras & Optics > Cameras > Surveillance Cameras";
}
