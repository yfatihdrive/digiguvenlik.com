import React from "react";
import type { Metadata } from "next";
import Link from "next/link";
import { HelpCircle, Phone, MessageCircle, ShieldCheck } from "lucide-react";
import { SITE_CONFIG } from "@/config/site";

export const metadata: Metadata = {
  title: "Güvenlik Kamerası ve GPS Sıkça Sorulan Sorular",
  description:
    "Novassistek güvenlik kameraları, dijital ses kayıt cihazları, GPS takip sistemleri, kapıda ödeme, ücretsiz kargo ve 24 ay garanti hakkında net yanıtlar.",
  alternates: { canonical: `${SITE_CONFIG.url}/sss` },
};

const FAQ_ITEMS = [
  {
    q: "Siparişlerde kapıda nakit veya kredi kartı ile ödeme yapabilir miyim?",
    a: "Evet. Novassistek üzerinden vereceğiniz tüm güvenlik kamerası, dijital ses kayıt cihazı ve GPS takip cihazı siparişlerinde kargonuzu teslim alırken kapıda nakit ya da kredi kartıyla ödeme yapabilirsiniz. Havale/EFT seçeneğinde ise sepette ayrıca %10 indirim uygulanır.",
  },
  {
    q: "Kargo paketlemesi nasıl yapılıyor ve ürün güvenliği nasıl korunuyor?",
    a: "Tüm siparişler taşıma sırasında oluşabilecek darbelere karşı koruyucu iç ambalajla hazırlanır. Cihazlar orijinal kutusunda, kullanım kılavuzu ve adınıza kesilmiş faturasıyla eksiksiz sevk edilir.",
  },
  {
    q: "GSM destekli akıllı ses takip sistemleri nasıl çalışır?",
    a: "GSM tabanlı cihazlar içine takılan standart bir SIM kart (Turkcell, Vodafone veya Türk Telekom) üzerinden çalışır. Wi-Fi altyapısı bulunmayan yazlık, ofis veya araç gibi alanlarda bebek, çocuk ve yaşlı yakınlarınızın ortam güvenliğini uzaktan kontrol etmeye yardımcı olur.",
  },
  {
    q: "Dijital ses kayıt cihazındaki kayıtları telefon veya bilgisayarda nasıl dinlerim?",
    a: "Toplantı ve ders kayıt cihazları USB veya Type-C bağlantısı üzerinden Windows, Mac ve OTG destekli akıllı telefonlarda harici program kurmadan doğrudan WAV/MP3 formatında açılıp dinlenebilir.",
  },
  {
    q: "Wi-Fi iç mekan güvenlik kameraları uzaktan canlı izlenebilir mi?",
    a: "Evet. Kamerayı bulunduğunuz ortamdaki kablosuz internete bağladıktan sonra iOS ve Android uygulaması üzerinden canlı görüntü izleyebilir, hareket algılama bildirimleri alabilir ve hafıza kartındaki geçmiş kayıtlara ulaşabilirsiniz.",
  },
  {
    q: "Kargo ücreti ne kadar ve teslimat kaç gün sürer?",
    a: "Türkiye'nin 81 iline kargo tamamen ücretsizdir. Hafta içi ve cumartesi saat 16:00'ya kadar onaylanan siparişler aynı gün kargoya verilir; bulunduğunuz ile göre genellikle 1–2 iş günü içinde teslim edilir.",
  },
  {
    q: "Ürünlerin garanti süresi ve iade koşulları nelerdir?",
    a: "Novassistek'te satılan tüm cihazlar 24 ay garanti kapsamındadır ve faturalı gönderilir. Ürünü teslim aldığınız tarihten itibaren 14 gün içinde yasal cayma, iade ve değişim hakkınızı kullanabilirsiniz.",
  },
  {
    q: "2. üründe %20 indirim ve kupon çarkı nasıl kullanılır?",
    a: "Sepete aynı üründen 2 adet veya farklı 2 ürün eklediğinizde 2. ürüne %20 indirim otomatik yansıtılır. Ek olarak ekranın sol altındaki kupon çarkından kazandığınız indirim kodunu sepet veya hızlı sipariş formunda tek tıkla uygulayabilirsiniz.",
  },
];

export default function SssPage() {
  const faqJsonLd = {
    "@context": "https://schema.org",
    "@type": "FAQPage",
    mainEntity: FAQ_ITEMS.map((item) => ({
      "@type": "Question",
      name: item.q,
      acceptedAnswer: {
        "@type": "Answer",
        text: item.a,
      },
    })),
  };

  const safeJson = JSON.stringify(faqJsonLd).replace(/</g, "\\u003c");

  return (
    <div className="hb-container py-10">
      <script
        type="application/ld+json"
        dangerouslySetInnerHTML={{ __html: safeJson }}
      />

      <div className="mx-auto max-w-4xl space-y-6">
        <div className="rounded-3xl border border-[#E5E5E5] bg-white p-6 shadow-xs sm:p-10">
          <div className="flex items-center gap-3">
            <span className="flex h-11 w-11 items-center justify-center rounded-2xl bg-orange-50 text-[#FF6000]">
              <HelpCircle className="h-6 w-6" />
            </span>
            <div>
              <p className="text-[13px] font-extrabold tracking-wide text-[#FF6000] uppercase">
                {SITE_CONFIG.name} • Destek Merkezi
              </p>
              <h1 className="text-[26px] font-extrabold text-[#212121] sm:text-[30px]">
                Sıkça Sorulan Sorular (SSS)
              </h1>
            </div>
          </div>

          <p className="mt-3 text-[16px] text-[#555555]">
            Akıllı güvenlik kameraları, dijital ses kayıt cihazları, GPS konum sistemleri, kapıda ödeme, özenli paketleme ve garanti süreçleri hakkında merak edilen tüm soruların net yanıtları.
          </p>

          <div className="mt-6 space-y-3">
            {FAQ_ITEMS.map((item, idx) => (
              <details
                key={idx}
                open={idx < 3}
                className="group overflow-hidden rounded-2xl border border-[#E5E5E5] bg-[#FAFAFA]"
              >
                <summary className="flex cursor-pointer items-center justify-between gap-3 px-5 py-4 text-[16px] font-bold text-[#212121] hover:text-[#FF6000]">
                  <span>{item.q}</span>
                  <span className="shrink-0 text-[14px] font-bold text-[#FF6000]">
                    Yanıt ▾
                  </span>
                </summary>
                <div className="border-t border-[#E5E5E5] bg-white px-5 py-4 text-[16px] leading-relaxed text-[#484848]">
                  {item.a}
                </div>
              </details>
            ))}
          </div>

          <div className="mt-8 flex flex-wrap items-center justify-between gap-4 rounded-2xl border border-orange-200 bg-orange-50/70 p-5">
            <div className="flex items-center gap-3">
              <ShieldCheck className="h-7 w-7 shrink-0 text-[#FF6000]" />
              <div>
                <p className="text-[16px] font-bold text-[#212121]">
                  Başka bir sorunuz mu var?
                </p>
                <p className="text-[14px] text-[#555555]">
                  7/24 teknik destek ve sipariş danışmanlığı için bize hemen ulaşın.
                </p>
              </div>
            </div>
            <div className="flex flex-wrap gap-2.5">
              <a
                href={`tel:${SITE_CONFIG.phoneHref}`}
                className="inline-flex items-center gap-2 rounded-xl bg-[#212121] px-4 py-2.5 text-[14px] font-bold text-white hover:bg-black"
              >
                <Phone className="h-4 w-4" />
                <span>{SITE_CONFIG.phone}</span>
              </a>
              <a
                href={`https://wa.me/${SITE_CONFIG.whatsapp}`}
                target="_blank"
                rel="noopener noreferrer"
                className="inline-flex items-center gap-2 rounded-xl bg-[#25D366] px-4 py-2.5 text-[14px] font-bold text-white hover:bg-[#1ebe5d]"
              >
                <MessageCircle className="h-4 w-4" />
                <span>WhatsApp Destek</span>
              </a>
              <Link
                href="/urunler"
                className="inline-flex items-center rounded-xl bg-[#FF6000] px-4 py-2.5 text-[14px] font-bold text-white hover:bg-[#e55500]"
              >
                Ürünleri İncele
              </Link>
            </div>
          </div>
        </div>
      </div>
    </div>
  );
}
