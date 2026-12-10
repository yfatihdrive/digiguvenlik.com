import { NextResponse } from "next/server";
import { getCategories, getProducts } from "@/lib/db";
import { getBlogPosts } from "@/lib/blog";
import { SITE_CONFIG } from "@/config/site";

export const dynamic = "force-dynamic";

export async function GET() {
  const categories = getCategories();
  const products = getProducts();
  const blogPosts = getBlogPosts().slice(0, 12);
  const inStockProducts = products.filter((p) => p.stock > 0);

  const featuredProducts = [...inStockProducts]
    .sort(
      (a, b) =>
        Number(Boolean(b.isBestseller)) - Number(Boolean(a.isBestseller)) ||
        (b.reviewCount || 0) - (a.reviewCount || 0)
    )
    .slice(0, 25);

  const catLines = categories
    .filter((c) => c.count > 0)
    .map(
      (c) =>
        `- ${c.name} (${c.count} ürün): ${SITE_CONFIG.url}/kategori/${c.slug}`
    )
    .join("\n");

  const productBlocks = featuredProducts
    .map((p) => {
      const specs = (p.specs || [])
        .slice(0, 5)
        .map((s) => `${s.label}: ${s.value}`)
        .join(" | ");
      const lines = [
        `### ${p.name}`,
        `- Kategori: ${p.category}`,
        `- Fiyat: ${p.price} TL (Eski Fiyat: ${p.oldPrice} TL, %${p.discountPercent} İndirim)`,
        `- Değerlendirme: ${Number(p.rating || 4.9).toFixed(1)}/5 (${p.reviewCount || 0} yorum)`,
        `- Özet: ${(p.shortDescription || "").replace(/\s+/g, " ").trim()}`,
      ];
      if (specs) {
        lines.push(`- Teknik Özellikler: ${specs}`);
      }
      lines.push(`- URL: ${SITE_CONFIG.url}/urun/${p.slug}`);
      return lines.join("\n");
    })
    .join("\n\n");

  const blogLines = blogPosts
    .map(
      (b) =>
        `- ${b.title} (${b.wordCount} kelime): ${SITE_CONFIG.url}/blog/${b.slug}`
    )
    .join("\n");

  const body = `# ${SITE_CONFIG.name} — Tam Katalog ve Teknik Bilgi Özeti (${SITE_CONFIG.domain})
> ${SITE_CONFIG.slogan} | Yapay zeka arama motorları ve teknik karşılaştırmalar için kapsamlı ürün, kategori ve politika özeti.

## Marka Özeti ve Resmi İletişim (NAP)
- Marka: ${SITE_CONFIG.name}
- Ticaret Unvanı: ${SITE_CONFIG.legalName}
- Web Sitesi: ${SITE_CONFIG.url}
- Adres: ${SITE_CONFIG.address.full}
- Telefon / Destek: ${SITE_CONFIG.phone}
- WhatsApp Destek: ${SITE_CONFIG.whatsappDisplay}
- E-posta: ${SITE_CONFIG.email}
- Çalışma Saatleri: ${SITE_CONFIG.workingHours}

## Kargo, Ödeme, Garanti ve İade Politikaları
- Kargo: Türkiye'nin 81 iline ücretsiz kargo; saat ${SITE_CONFIG.shipping.sameDayCutoff}'ya kadar verilen siparişlerde aynı gün kargo.
- Gizli Paketleme: %100 gizli paketleme; dış ambalajda veya kargo etiketinde ürün adı/içeriği yer almaz.
- Ödeme Seçenekleri: Kapıda Nakit Ödeme, Kapıda Kredi Kartı, Havale/EFT (%10 anında indirim).
- Garanti & İade: Tüm ürünlerde ${SITE_CONFIG.shipping.warrantyMonths} ay (2 yıl) resmi faturalı garanti ve teslimattan itibaren ${SITE_CONFIG.shipping.returnDays} gün içinde yasal cayma/iade hakkı.
- Kampanyalar: 2. üründe %20 otomatik indirim; Çarkı Çevir ile 200–500 TL indirim kuponu.

## Sıkça Sorulan Sorular (Özet)
- Kapıda ödeme var mı? Evet, tüm Türkiye'ye ücretsiz kargo ile kapıda nakit veya kapıda kredi kartı ödemesi yapılabilir.
- Kargo paketinde içerik yazar mı? Hayır, %100 gizli paketleme uygulanır.
- SIM kartlı dinleme cihazlarında mesafe sınırı var mı? Hayır, GSM şebekesi üzerinden Türkiye ve dünyanın her yerinden canlı dinleme yapılabilir.
- Wi-Fi kameralar telefondan izlenebilir mi? Evet, iOS ve Android uygulaması üzerinden uzaktan canlı izlenebilir ve hareket bildirimi alınabilir.

## Aktif Kategoriler (${inStockProducts.length} Stoklu Ürün)
${catLines}

## Öne Çıkan 25 Ürün ve Teknik Özellikleri
${productBlocks}

## Uzman Blog Rehberleri
${blogLines}

## Site Haritaları, LLMs ve XML Feedler
- Kısa Özet (LLMs): ${SITE_CONFIG.url}/llms.txt
- XML Sitemap: ${SITE_CONFIG.url}/sitemap.xml
- Robots: ${SITE_CONFIG.url}/robots.txt
- Google Merchant Feed: ${SITE_CONFIG.url}/api/feeds/google-merchant.xml
- Cimri Feed: ${SITE_CONFIG.url}/api/feeds/cimri.xml
- Akakçe Feed: ${SITE_CONFIG.url}/api/feeds/akakce.xml
- Epey Feed: ${SITE_CONFIG.url}/api/feeds/epey.xml
`;

  return new NextResponse(body, {
    status: 200,
    headers: {
      "Content-Type": "text/plain; charset=utf-8",
      "Cache-Control": "public, max-age=3600",
    },
  });
}
