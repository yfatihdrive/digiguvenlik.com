import React from "react";
import Link from "next/link";
import {
  Phone,
  MessageCircle,
  MapPin,
  ShieldCheck,
  Truck,
  Award,
  PackageCheck,
} from "lucide-react";
import { Category, PublicSiteSettings } from "@/lib/types";
import CookieSettingsButton from "./CookieSettingsButton";

interface FooterProps {
  settings: PublicSiteSettings;
  categories: Category[];
}

export default function Footer({ settings, categories }: FooterProps) {
  return (
    <footer className="mt-16 border-t border-[#E5E5E5] bg-white text-[#484848]">
      {/* Top Trust Strip (Hepsiburada style) */}
      <div className="border-b border-gray-100 bg-[#FAFAFA] py-6">
        <div className="hb-container grid grid-cols-2 gap-4 md:grid-cols-4">
          <div className="flex items-center gap-3 rounded-xl border border-[#E5E5E5] bg-white p-3.5 shadow-2xs">
            <div className="flex h-11 w-11 shrink-0 items-center justify-center rounded-xl bg-[#FF6000]/10 text-[#FF6000]">
              <Truck className="h-5 w-5" />
            </div>
            <div>
              <h4 className="text-[16px] font-bold text-[#212121]">
                Yarın Kapında &amp; Ücretsiz Kargo
              </h4>
              <p className="text-[14px] font-normal text-[#7B7B7B]">
                Tüm Türkiye&apos;ye aynı gün kargo
              </p>
            </div>
          </div>

          <div className="flex items-center gap-3 rounded-xl border border-[#E5E5E5] bg-white p-3.5 shadow-2xs">
            <div className="flex h-11 w-11 shrink-0 items-center justify-center rounded-xl bg-emerald-500/10 text-emerald-600">
              <ShieldCheck className="h-5 w-5" />
            </div>
            <div>
              <h4 className="text-[16px] font-bold text-[#212121]">
                Kapıda Ödeme Güvencesi
              </h4>
              <p className="text-[14px] font-normal text-[#7B7B7B]">
                Önce teslim al, kapıda nakit/kartla öde
              </p>
            </div>
          </div>

          <div className="flex items-center gap-3 rounded-xl border border-[#E5E5E5] bg-white p-3.5 shadow-2xs">
            <div className="flex h-11 w-11 shrink-0 items-center justify-center rounded-xl bg-blue-500/10 text-blue-600">
              <Award className="h-5 w-5" />
            </div>
            <div>
              <h4 className="text-[16px] font-bold text-[#212121]">
                2 Yıl Resmi Garanti
              </h4>
              <p className="text-[14px] font-normal text-[#7B7B7B]">
                Adınıza faturalı &amp; garanti belgeli
              </p>
            </div>
          </div>

          <div className="flex items-center gap-3 rounded-xl border border-[#E5E5E5] bg-white p-3.5 shadow-2xs">
            <div className="flex h-11 w-11 shrink-0 items-center justify-center rounded-xl bg-purple-500/10 text-purple-600">
              <PackageCheck className="h-5 w-5" />
            </div>
            <div>
              <h4 className="text-[16px] font-bold text-[#212121]">
                %100 Gizli Paketleme
              </h4>
              <p className="text-[14px] font-normal text-[#7B7B7B]">
                Paket içeriği dışarıdan belli olmaz
              </p>
            </div>
          </div>
        </div>
      </div>

      {/* Main Footer Columns */}
      <div className="hb-container py-12">
        <div className="grid grid-cols-1 gap-8 md:grid-cols-2 lg:grid-cols-4">
          {/* Column 1: Brand & Contact */}
          <div className="space-y-3">
            <Link href="/" className="flex items-center gap-2.5">
              <img
                src="/digi-guvenlik-icon.svg"
                alt="Digi Güvenlik Logo"
                width={40}
                height={40}
                className="h-10 w-10 shrink-0"
              />
              <div className="flex flex-col">
                <div className="flex items-center gap-1.5">
                  <span className="text-[22px] leading-none font-extrabold tracking-[-0.03em]">
                    <span className="text-[#FF6000]">Digi</span>
                    <span className="text-[#212121]"> Güvenlik</span>
                  </span>
                  <span className="rounded bg-[#FF6000] px-1.5 py-0.5 text-[11px] font-bold text-white">
                    TÜRKİYE
                  </span>
                </div>
                <span className="text-[12px] font-semibold text-[#7B7B7B]">
                  digiguvenlik.company
                </span>
              </div>
            </Link>
            <p className="text-[15px] leading-[1.6] font-normal text-[#7B7B7B]">
              {settings.companyName} güvencesiyle profesyonel gizli kameralar,
              uzaktan ses dinleme sistemleri ve dijital ses kayıt teknolojileri.
            </p>
            <div className="space-y-2 pt-2 text-[15px]">
              <a
                href={`tel:${settings.phone.replace(/\s+/g, "")}`}
                className="flex items-center gap-2 font-semibold text-[#212121] hover:text-[#FF6000]"
              >
                <Phone className="h-4 w-4 text-[#FF6000]" />
                <span>Çağrı Merkezi: {settings.phone}</span>
              </a>
              <a
                href={`https://wa.me/${settings.whatsapp}`}
                target="_blank"
                rel="noopener noreferrer"
                className="flex items-center gap-2 font-semibold text-[#2E7D32] hover:underline"
              >
                <MessageCircle className="h-4 w-4 text-[#25D366]" />
                <span>WhatsApp Sipariş: {settings.whatsappDisplay}</span>
              </a>
              <p className="flex items-start gap-2 font-normal text-[#7B7B7B]">
                <MapPin className="h-4 w-4 shrink-0 text-[#FF6000]" />
                <span>{settings.address}</span>
              </p>
            </div>
            <div className="pt-2">
              <p className="mb-2 text-[13px] font-bold tracking-wide text-[#212121] uppercase">
                Bizi Takip Edin
              </p>
              <div className="flex items-center gap-2.5">
                <a
                  href="https://www.instagram.com/digiguvenlik"
                  target="_blank"
                  rel="noopener noreferrer"
                  aria-label="Digi Güvenlik Instagram"
                  title="Instagram (@digiguvenlik)"
                  className="flex h-9 w-9 items-center justify-center rounded-lg border border-[#E5E5E5] bg-[#FAFAFA] text-[#484848] transition hover:border-[#E1306C] hover:bg-[#E1306C]/10 hover:text-[#E1306C]"
                >
                  <svg viewBox="0 0 24 24" className="h-4.5 w-4.5 fill-current" aria-hidden="true">
                    <path d="M7.75 2h8.5A5.75 5.75 0 0 1 22 7.75v8.5A5.75 5.75 0 0 1 16.25 22h-8.5A5.75 5.75 0 0 1 2 16.25v-8.5A5.75 5.75 0 0 1 7.75 2Zm0 1.8A3.95 3.95 0 0 0 3.8 7.75v8.5a3.95 3.95 0 0 0 3.95 3.95h8.5a3.95 3.95 0 0 0 3.95-3.95v-8.5a3.95 3.95 0 0 0-3.95-3.95h-8.5Zm9.1 1.45a1.15 1.15 0 1 1 0 2.3 1.15 1.15 0 0 1 0-2.3ZM12 7a5 5 0 1 1 0 10 5 5 0 0 1 0-10Zm0 1.8a3.2 3.2 0 1 0 0 6.4 3.2 3.2 0 0 0 0-6.4Z" />
                  </svg>
                </a>
                <a
                  href="https://www.facebook.com/digiguvenlik/"
                  target="_blank"
                  rel="noopener noreferrer"
                  aria-label="Digi Güvenlik Facebook"
                  title="Facebook (digiguvenlik)"
                  className="flex h-9 w-9 items-center justify-center rounded-lg border border-[#E5E5E5] bg-[#FAFAFA] text-[#484848] transition hover:border-[#1877F2] hover:bg-[#1877F2]/10 hover:text-[#1877F2]"
                >
                  <svg viewBox="0 0 24 24" className="h-4.5 w-4.5 fill-current" aria-hidden="true">
                    <path d="M13.5 22v-8.2h2.75l.41-3.2H13.5V8.55c0-.93.26-1.56 1.59-1.56h1.7V4.13A22.7 22.7 0 0 0 14.31 4c-2.45 0-4.13 1.5-4.13 4.25v2.35H7.4v3.2h2.78V22h3.32Z" />
                  </svg>
                </a>
                <a
                  href="https://www.tiktok.com/@digiguvenlik"
                  target="_blank"
                  rel="noopener noreferrer"
                  aria-label="Digi Güvenlik TikTok"
                  title="TikTok (@digiguvenlik)"
                  className="flex h-9 w-9 items-center justify-center rounded-lg border border-[#E5E5E5] bg-[#FAFAFA] text-[#484848] transition hover:border-[#000000] hover:bg-black/5 hover:text-black"
                >
                  <svg viewBox="0 0 24 24" className="h-4.5 w-4.5 fill-current" aria-hidden="true">
                    <path d="M19.59 6.69a4.83 4.83 0 0 1-3.77-4.25V2h-3.45v13.67a2.89 2.89 0 0 1-5.2 1.74 2.89 2.89 0 0 1 2.31-4.64c.29 0 .58.04.86.12V9.4a6.33 6.33 0 0 0-.86-.06A6.34 6.34 0 0 0 3.14 15.6a6.34 6.34 0 0 0 10.82 4.48 6.29 6.29 0 0 0 1.86-4.48V8.69a8.18 8.18 0 0 0 4.77 1.53V6.78c-.34 0-.67-.03-1-.09Z" />
                  </svg>
                </a>
                <a
                  href="https://www.youtube.com/channel/UC1gllxZhl-nhveP3txDMHJg"
                  target="_blank"
                  rel="noopener noreferrer"
                  aria-label="Digi Güvenlik YouTube"
                  title="YouTube (Digi Güvenlik)"
                  className="flex h-9 w-9 items-center justify-center rounded-lg border border-[#E5E5E5] bg-[#FAFAFA] text-[#484848] transition hover:border-[#FF0000] hover:bg-[#FF0000]/10 hover:text-[#FF0000]"
                >
                  <svg viewBox="0 0 24 24" className="h-4.5 w-4.5 fill-current" aria-hidden="true">
                    <path d="M21.58 7.19a2.75 2.75 0 0 0-1.94-1.95C17.93 4.75 12 4.75 12 4.75s-5.93 0-7.64.49A2.75 2.75 0 0 0 2.42 7.2 28.7 28.7 0 0 0 2 12a28.7 28.7 0 0 0 .42 4.81 2.75 2.75 0 0 0 1.94 1.95c1.71.49 7.64.49 7.64.49s5.93 0 7.64-.49a2.75 2.75 0 0 0 1.94-1.95A28.7 28.7 0 0 0 22 12a28.7 28.7 0 0 0-.42-4.81ZM10 15.25V8.75L15.5 12 10 15.25Z" />
                  </svg>
                </a>
              </div>
            </div>
          </div>

          {/* Column 2: Popular Categories */}
          <div>
            <h3 className="mb-3 text-[16px] font-bold text-[#212121]">
              Popüler Kategoriler
            </h3>
            <ul className="space-y-2 text-[15px] font-normal text-[#484848]">
              {categories.slice(0, 7).map((cat) => (
                <li key={cat.slug}>
                  <Link
                    href={`/kategori/${cat.slug}`}
                    className="hover:text-[#FF6000] hover:underline"
                  >
                    {cat.name}
                  </Link>
                </li>
              ))}
            </ul>
          </div>

          {/* Column 3: More Categories */}
          <div>
            <h3 className="mb-3 text-[16px] font-bold text-[#212121]">
              Özel Koleksiyonlar
            </h3>
            <ul className="space-y-2 text-[15px] font-normal text-[#484848]">
              {categories.slice(7).map((cat) => (
                <li key={cat.slug}>
                  <Link
                    href={`/kategori/${cat.slug}`}
                    className="hover:text-[#FF6000] hover:underline"
                  >
                    {cat.name}
                  </Link>
                </li>
              ))}
              <li>
                <Link
                  href="/urunler?filter=bestseller"
                  className="font-semibold text-[#FF6000] hover:underline"
                >
                  En Çok Satan Ürünler
                </Link>
              </li>
            </ul>
          </div>

          {/* Column 4: Customer Care & Membership */}
          <div>
            <h3 className="mb-3 text-[16px] font-bold text-[#212121]">
              Müşteri Rehberi &amp; Kurumsal
            </h3>
            <ul className="space-y-2 text-[15px] font-normal text-[#484848]">
              <li>
                <Link href="/siparis-takip" className="hover:text-[#FF6000]">
                  Sipariş Takibi ve Sorgulama
                </Link>
              </li>
              <li>
                <Link href="/giris" className="hover:text-[#FF6000]">
                  Üye Girişi / Yeni Üyelik
                </Link>
              </li>
              <li>
                <Link href="/hesabim" prefetch={false} className="hover:text-[#FF6000]">
                  Hesabım ve Siparişlerim
                </Link>
              </li>
              <li>
                <Link href="/sss" className="hover:text-[#FF6000]">
                  Sıkça Sorulan Sorular (SSS)
                </Link>
              </li>
              <li>
                <Link href="/kampanyalar" className="font-semibold text-[#FF6000] hover:underline">
                  Kampanyalar &amp; Fırsatlar
                </Link>
              </li>
              <li>
                <Link href="/blog" className="font-semibold text-[#212121] hover:text-[#FF6000]">
                  Blog &amp; Teknik Rehberler
                </Link>
              </li>
              <li>
                <Link href="/kurumsal/hakkimizda" className="hover:text-[#FF6000]">
                  Hakkımızda
                </Link>
              </li>
              <li>
                <Link href="/kurumsal/on-bilgilendirme" className="hover:text-[#FF6000]">
                  Ön Bilgilendirme Formu
                </Link>
              </li>
              <li>
                <Link href="/kurumsal/mesafeli-satis" className="hover:text-[#FF6000]">
                  Mesafeli Satış Sözleşmesi
                </Link>
              </li>
              <li>
                <Link href="/kurumsal/gizlilik-politikasi" className="hover:text-[#FF6000]">
                  Gizlilik Politikası
                </Link>
              </li>
              <li>
                <Link href="/kurumsal/teslimat-kosullari" className="hover:text-[#FF6000]">
                  Teslimat Koşulları
                </Link>
              </li>
              <li>
                <Link href="/kurumsal/cerez-politikasi" className="hover:text-[#FF6000]">
                  Çerez Politikası
                </Link>
              </li>
              <li>
                <CookieSettingsButton />
              </li>
              <li>
                <Link href="/kurumsal/kvkk-veri-koruma" className="hover:text-[#FF6000]">
                  KVKK ve Veri Koruma Politikası
                </Link>
              </li>
              <li>
                <Link href="/kurumsal/kullanim-sartlari" className="hover:text-[#FF6000]">
                  Kullanım ve İade Şartları
                </Link>
              </li>
              <li>
                <Link href="/iletisim" className="hover:text-[#FF6000]">
                  İletişim &amp; Destek Merkezi
                </Link>
              </li>
            </ul>
          </div>
        </div>
      </div>

      {/* Rainbow Strip + Copyright */}
      <div className="grid h-1 w-full grid-cols-5">
        <div className="bg-[#FF6000]" />
        <div className="bg-[#49C7ED]" />
        <div className="bg-[#7723DB]" />
        <div className="bg-[#57B900]" />
        <div className="bg-[#F59F28]" />
      </div>
      <div className="bg-gray-900 py-4 text-center text-xs text-gray-400">
        <div className="hb-container flex flex-col items-center justify-between gap-2 sm:flex-row">
          <p>© 2026 {settings.companyName}. Tüm hakları saklıdır.</p>
          <p className="text-[14px] text-gray-500">
            Güvenli Alışveriş • Kapıda Nakit &amp; Kredi Kartı • Ücretsiz Kargo
          </p>
        </div>
      </div>
    </footer>
  );
}
