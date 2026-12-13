import React from "react";
import type { Metadata } from "next";
import { notFound } from "next/navigation";
import { getSettings } from "@/lib/db";

export function generateStaticParams() {
  return Object.keys(LEGAL_PAGES).map((slug) => ({ slug }));
}

const LEGAL_PAGES: Record<
  string,
  { title: string; description: string; draft?: boolean; content: string[] }
> = {
  "mesafeli-satis": {
    title: "Mesafeli Satış Sözleşmesi ve Alıcı Hakları",
    description: "Novassistek 6502 sayılı kanun kapsamında Mesafeli Satış Sözleşmesi, teslimat, garanti ve 14 gün cayma hakkı şartlarını inceleyin.",
    draft: true,
    content: [
      "İşbu Mesafeli Satış Sözleşmesi, 6502 sayılı Tüketicinin Korunması Hakkında Kanun ve Mesafeli Sözleşmeler Yönetmeliği uyarınca alıcı ile satıcı arasında elektronik ortamda kurulmuştur.",
      "Sipariş verilen tüm ürünler 2 yıl resmi garanti kapsamında, faturalı ve orijinal kutusunda alıcının belirttiği teslimat adresine ücretsiz kargo ile sevk edilir.",
      "Alıcı, ürünü teslim aldığı tarihten itibaren 14 (on dört) gün içerisinde herhangi bir gerekçe göstermeksizin cayma, iade ve değişim hakkına sahiptir.",
      "Kapıda nakit ödeme, kapıda kredi kartı ile ödeme ve havale/EFT seçeneklerinde alıcının tüketici hakları eksiksiz olarak korunmaktadır.",
    ],
  },
  "on-bilgilendirme": {
    title: "Ön Bilgilendirme Formu ve Sipariş Koşulları",
    description: "Novassistek sipariş öncesi tüketici ön bilgilendirme formu; vergiler dahil fiyat, ücretsiz kargo ve 14 gün cayma hakkı detayları.",
    draft: true,
    content: [
      "Bu form, 6502 sayılı Tüketicinin Korunması Hakkında Kanun gereğince sipariş öncesinde alıcının ürün özellikleri, vergiler dâhil toplam satış fiyatı, kargo ve cayma hakkı konularında bilgilendirilmesi amacıyla düzenlenmiştir.",
      "Tüm ürün fiyatlarına KDV dâhildir ve Türkiye genelinde kargo tamamen ücretsizdir.",
      "Alıcı teslim tarihinden itibaren 14 gün içinde cayma hakkını kullanabilir. Cayma bildirimi destek hattımız veya e-posta adresimiz üzerinden iletilebilir.",
      "Şirket Resmi Bilgileri [DOĞRULANACAK]: Vergi Dairesi, Vergi Kimlik No, MERSİS No ve KEP adresi hukuki onay sonrası güncellenecektir.",
    ],
  },
  "kvkk-veri-koruma": {
    title: "KVKK ve Kişisel Veri Koruma Aydınlatma Metni",
    description: "Novassistek 6698 sayılı KVKK kapsamında müşteri verilerinin işlenme amaçları, saklama güvenliği ve veri sahibi başvuru hakları.",
    draft: true,
    content: [
      "6698 sayılı Kişisel Verilerin Korunması Kanunu (KVKK) kapsamında müşteri bilgilerinizin güvenliğine en üst düzeyde önem veriyoruz.",
      "Sipariş formunda paylaştığınız ad, soyad, telefon ve adres bilgileriniz yalnızca siparişinizin hazırlanması, kargo teslimatı, faturalandırma ve müşteri destek süreçleri amacıyla işlenir; yasal zorunluluklar ve kargo teslimatı dışında üçüncü kişilerle paylaşılmaz.",
      "KVKK'nın 11. maddesi uyarınca kişisel verilerinizin işlenip işlenmediğini öğrenme, düzeltme, silme veya itiraz etme haklarınızı iletişim kanallarımız üzerinden kullanabilirsiniz.",
    ],
  },
  "cerez-politikasi": {
    title: "Çerez Politikası ve Tercih Yönetimi Rehberi",
    description: "Novassistek web sitesinde kullanılan zorunlu ve tercih çerezleri, rıza yönetimi ve tarayıcı ayarlarıyla çerez kontrolü hakkında bilgi alın.",
    draft: true,
    content: [
      "Web sitemizde alışveriş sepetinin korunması, oturum güvenliği ve temel site işlevlerinin çalışması amacıyla zorunlu çerezler kullanılmaktadır.",
      "Analitik veya pazarlama amaçlı çerezler, yalnızca çerez onay çubuğundan açık rıza verdiğiniz takdirde etkinleştirilir; 'Reddet (Yalnızca Zorunlu)' seçeneğiyle dilediğiniz zaman yalnızca zorunlu çerezlerle devam edebilirsiniz.",
      "Tarayıcı ayarlarınızdan çerezleri dilediğiniz zaman silebilir veya engelleyebilirsiniz.",
    ],
  },
  "kullanim-sartlari": {
    title: "Kullanım, İade ve 24 Ay Garanti Şartları",
    description: "Novassistek ürün kullanım sorumlulukları, aynı gün ücretsiz kargo, 24 ay garanti ve 14 gün iade/değişim koşulları hakkında detaylı bilgi.",
    draft: true,
    content: [
      "Sitemizde satışa sunulan akıllı güvenlik kameraları, dijital ses kayıt cihazları ve GPS konum sistemleri; ev ve ofis güvenliği, bebek ve bakıcı takibi, toplantı ve ders kaydı ile araç/filo güvenliği için tasarlanmıştır.",
      "Tüm elektronik ürünlerin yürürlükteki 5237 sayılı Türk Ceza Kanunu ve 6698 sayılı KVKK hükümlerine uygun biçimde kullanılması esastır; yasal kullanım sorumluluğu alıcıya aittir.",
      "Teslimatlar saat 16:00'ya kadar verilen siparişlerde aynı gün ücretsiz kargo ile yapılmaktadır. İade ve değişim talepleriniz için 0 216 825 10 57 destek hattımızdan yardım alabilirsiniz.",
    ],
  },
  "gizlilik-politikasi": {
    title: "Gizlilik Politikası ve Müşteri Veri Güvenliği",
    description: "Novassistek gizlilik ilkeleri, sipariş ve iletişim verilerinin korunması, SSL şifreleme ve güvenli teslimat standartlarını inceleyin.",
    draft: true,
    content: [
      "Novassistek olarak müşterilerimizin kişisel bilgilerini ve sipariş verilerini en üst düzey güvenlik önlemleriyle korumaktayız.",
      "Sipariş sırasında paylaşılan iletişim ve teslimat bilgileri yalnızca siparişin teslimi, faturalandırma ve garanti/destek hizmetleri için kullanılır; açık rıza olmaksızın üçüncü taraflarla paylaşılmaz.",
      "Tüm bağlantılar SSL şifreleme ile korunur ve kargo gönderileri darbelere dayanıklı koruyucu ambalaj ile sevk edilir.",
    ],
  },
  "teslimat-kosullari": {
    title: "Kargo, Teslimat ve Kapıda Ödeme Koşulları",
    description: "Novassistek 81 ile ücretsiz kargo, saat 16:00'ya kadar aynı gün çıkış, özenli paketleme ve kapıda nakit/kartla ödeme detayları.",
    draft: true,
    content: [
      "Saat 16:00'ya kadar onaylanan siparişler aynı iş günü içinde kargoya teslim edilir.",
      "Türkiye'nin 81 iline kargo ücretsizdir. Tüm cihazlar darbelere karşı korunaklı ambalajında ve faturasıyla gönderilir.",
      "Kargonuzu teslim alırken kapıda nakit veya kredi kartı ile ödeme yapabilir; dilerseniz %10 indirimli Havale/EFT seçeneğini tercih edebilirsiniz.",
    ],
  },
  hakkimizda: {
    title: "Novassistek Hakkında — Güvenlik ve GPS Çözümleri",
    description: "Novassistek; ev ve ofis güvenlik kameraları, dijital ses kayıt cihazları ve GPS takip sistemlerini Türkiye geneline ücretsiz kargo ile sunar.",
    draft: false,
    content: [
      "Novassistek, bireysel kullanıcıların ve işletmelerin günlük güvenlik, kayıt ve konum takibi ihtiyaçlarına pratik donanım çözümleri sunmak amacıyla faaliyet göstermektedir.",
      "Ürün yelpazemiz; kablosuz Wi-Fi iç mekan kameraları, ders ve toplantılara uygun uzun pil ömürlü dijital ses kayıt cihazları, araç/motosiklet GPS sistemleri ve çocuk, yaşlı ya da evcil hayvan güvenliğine yönelik taşınabilir takip cihazlarından oluşur.",
      "Gebze / Kocaeli merkezimizden Türkiye'nin 81 iline ücretsiz kargo ile gönderim yapıyor; kapıda nakit/kredi kartı ödeme, 24 ay garanti, 14 gün iade hakkı ve Türkçe kurulum desteği sağlıyoruz.",
    ],
  },
};

export async function generateMetadata({
  params,
}: {
  params: Promise<{ slug: string }>;
}): Promise<Metadata> {
  const { slug } = await params;
  const page = LEGAL_PAGES[slug];
  if (!page) {
    return { title: "Sayfa Bulunamadı", robots: { index: false, follow: false } };
  }
  return {
    title: page.title,
    description: page.description,
    alternates: { canonical: `https://novassistek.com.tr/kurumsal/${slug}` },
  };
}

export default async function KurumsalPage({
  params,
}: {
  params: Promise<{ slug: string }>;
}) {
  const { slug } = await params;
  const page = LEGAL_PAGES[slug];
  if (!page) {
    notFound();
  }
  const settings = getSettings();

  return (
    <div className="hb-container py-10">
      <article className="mx-auto max-w-4xl rounded-3xl border border-gray-200 bg-white p-6 shadow-xs sm:p-10">
        <span className="text-[13px] font-extrabold text-[#FF6000] uppercase">
          {settings.companyName} • Kurumsal Bilgilendirme
        </span>
        <h1 className="mt-1 text-[26px] font-extrabold text-[#212121]">
          {page.title}
        </h1>

        {page.draft && (
          <div className="mt-4 rounded-xl border border-amber-300 bg-amber-50 px-4 py-2.5 text-[14px] font-semibold text-amber-900">
            TASLAK — Hukuki inceleme gerektirir (Canlıya çıkış öncesi avukat / mali müşavir onayı ile şirket VKN, MERSİS ve KEP bilgileri eklenmelidir).
          </div>
        )}

        <div className="mt-6 space-y-4 text-[16px] leading-relaxed text-[#484848]">
          {page.content.map((p, i) => (
            <p key={i}>{p}</p>
          ))}
        </div>

        <div className="mt-8 border-t border-gray-100 pt-5 text-[14px] text-[#666666]">
          <p>
            <strong>Ünvan:</strong> {settings.companyName}
          </p>
          <p>
            <strong>Adres:</strong> {settings.address}
          </p>
          <p>
            <strong>Telefon:</strong> {settings.phone} • <strong>E-posta:</strong>{" "}
            {settings.email}
          </p>
        </div>
      </article>
    </div>
  );
}
