import React from "react";
import Link from "next/link";
import {
  Sparkles,
  Flame,
  Truck,
  ShieldCheck,
  Award,
  PackageCheck,
  ArrowRight,
  Phone,
  MessageCircle,
  CheckCircle2,
  Mic,
  Radio,
  Wifi,
  Shield,
  Clock,
  PenTool,
  Key,
  Briefcase,
  Navigation,
  Plug,
  Magnet,
  UserCheck,
  PawPrint,
  Bike,
  Speaker,
  Glasses,
  Star,
} from "lucide-react";
import { getCategories, getProducts, getSettings, formatPrice } from "@/lib/db";
import ProductCard from "@/components/ProductCard";
import JetDeliveryBanner from "@/components/JetDeliveryBanner";


export default function HomePage() {
  const settings = getSettings();
  const categories = getCategories();
  const allProducts = getProducts();

  const bestsellers = allProducts.filter((p) => p.isBestseller).slice(0, 12);
  const superDeals = allProducts.slice(0, 12);
  const audioProducts = allProducts
    .filter(
      (p) =>
        p.categorySlug === "ses-kayit-cihazlari" ||
        p.categorySlug === "akilli-ses-sistemleri"
    )
    .slice(0, 12);
  const wifiProducts = allProducts
    .filter(
      (p) =>
        p.categorySlug === "wifi-guvenlik-kameralari" ||
        p.categorySlug === "guvenlik-kameralari"
    )
    .slice(0, 12);

  const heroDeal =
    allProducts.find(
      (p) => p.slug === "sim-kartli-uzaktan-ortam-akilli-ses-sistemi-pro"
    ) || allProducts[0];

  const getCategoryIcon = (slug: string) => {
    if (slug.includes("ses-kayit")) return <Mic className="h-6 w-6" />;
    if (slug.includes("akilli-ses")) return <Radio className="h-6 w-6" />;
    if (slug.includes("wifi")) return <Wifi className="h-6 w-6" />;
    if (slug.includes("masaustu") || slug.includes("duvar") || slug.includes("giyilebilir")) return <Clock className="h-6 w-6" />;
    if (slug.includes("ofis")) return <PenTool className="h-6 w-6" />;
    if (slug.includes("tasinabilir")) return <Key className="h-6 w-6" />;
    if (slug.includes("akilli-ev")) return <Briefcase className="h-6 w-6" />;
    if (slug.includes("motosiklet")) return <Bike className="h-6 w-6" />;
    if (slug.includes("gps-konum")) return <Navigation className="h-6 w-6" />;
    if (slug.includes("kablolu-arac-gps")) return <Navigation className="h-6 w-6" />;
    if (slug.includes("obd-arac")) return <Plug className="h-6 w-6" />;
    if (slug.includes("kablosuz-varlik")) return <Magnet className="h-6 w-6" />;
    if (slug.includes("cocuk-ve-yasli")) return <UserCheck className="h-6 w-6" />;
    if (slug.includes("evcil-hayvan")) return <PawPrint className="h-6 w-6" />;
    if (slug.includes("hoparlor")) return <Speaker className="h-6 w-6" />;
    if (slug.includes("gozluk")) return <Glasses className="h-6 w-6" />;
    return <Shield className="h-6 w-6" />;
  };

  return (
    <div className="space-y-7 pb-12">
      {/* Hero Section (Hepsiburada Campaign Style) */}
      <section className="bg-gradient-to-b from-orange-100/70 via-orange-50/30 to-transparent pt-3.5">
        <div className="hb-container">
          <div className="grid grid-cols-1 gap-4 lg:grid-cols-12">
            {/* Main Campaign Banner */}
            <div className="relative flex flex-col justify-between gap-4 overflow-hidden rounded-2xl bg-gradient-to-br from-[#FF6000] via-[#f25600] to-[#c93b00] p-5 text-white shadow-lg sm:p-6 lg:col-span-8 xl:col-span-9">
              <div className="relative z-10 space-y-2.5">
                <div className="inline-flex flex-wrap items-center gap-2">
                  <span className="rounded-full bg-white px-3 py-1 text-[12.5px] font-extrabold tracking-wide text-[#FF6000] uppercase shadow-2xs sm:text-[13.5px]">
                    KAPIDA NAKİT VEYA KARTLA GÜVENLİ ÖDEME
                  </span>
                  <span className="rounded-full bg-black/25 px-3 py-1 text-[12.5px] font-semibold text-white backdrop-blur-xs sm:text-[13.5px]">
                    Türkiye Geneli Ücretsiz Kargo
                  </span>
                </div>

                <h1 className="max-w-3xl text-[23px] font-bold leading-[1.18] tracking-[-0.02em] text-white sm:text-[32px] lg:text-[36px]">
                  Novassistek Akıllı Güvenlik Kameraları, Ses Kayıt ve GPS Sistemleri
                </h1>

                <p className="max-w-3xl text-[15px] leading-[1.5] font-normal text-orange-50">
                  Eviniz, iş yeriniz, aracınız ve sevdikleriniz için kablosuz Wi-Fi kameralar, uzun pil ömürlü dijital ses kayıt cihazları ve 4G konum takip çözümleri.{" "}
                  <strong className="font-semibold underline decoration-amber-300 decoration-2">
                    Ürününüzü teslim alırken kapıda nakit veya kartla ödeyebilirsiniz.
                  </strong>
                </p>

                {/* Desktop & Tablet Trust Feature Strip inside Hero */}
                <div className="hidden grid-cols-2 gap-2.5 pt-1 sm:grid lg:grid-cols-4">
                  <div className="flex items-center gap-2.5 rounded-xl border border-white/20 bg-white/12 px-3 py-2 backdrop-blur-xs">
                    <ShieldCheck className="h-5 w-5 shrink-0 text-amber-300" />
                    <div className="leading-tight">
                      <p className="text-[13.5px] font-bold text-white">Kapıda Ödeme</p>
                      <p className="text-[11.5px] text-orange-100">Nakit veya Kart</p>
                    </div>
                  </div>
                  <div className="flex items-center gap-2.5 rounded-xl border border-white/20 bg-white/12 px-3 py-2 backdrop-blur-xs">
                    <Truck className="h-5 w-5 shrink-0 text-amber-300" />
                    <div className="leading-tight">
                      <p className="text-[13.5px] font-bold text-white">Aynı Gün Kargo</p>
                      <p className="text-[11.5px] text-orange-100">81 İle Ücretsiz</p>
                    </div>
                  </div>
                  <div className="flex items-center gap-2.5 rounded-xl border border-white/20 bg-white/12 px-3 py-2 backdrop-blur-xs">
                    <Award className="h-5 w-5 shrink-0 text-amber-300" />
                    <div className="leading-tight">
                      <p className="text-[13.5px] font-bold text-white">24 Ay Garanti</p>
                      <p className="text-[11.5px] text-orange-100">Resmi Faturalı</p>
                    </div>
                  </div>
                  <div className="flex items-center gap-2.5 rounded-xl border border-white/20 bg-white/12 px-3 py-2 backdrop-blur-xs">
                    <PackageCheck className="h-5 w-5 shrink-0 text-amber-300" />
                    <div className="leading-tight">
                      <p className="text-[13.5px] font-bold text-white">Özenli Paket</p>
                      <p className="text-[11.5px] text-orange-100">Darbe Korumalı</p>
                    </div>
                  </div>
                </div>
              </div>

              {/* Desktop Featured Top-3 Showcase Cards */}
              <div className="relative z-10 hidden grid-cols-3 gap-3 lg:grid">
                {bestsellers.slice(0, 3).map((item) => (
                  <Link
                    key={item.id}
                    href={`/urun/${item.slug}`}
                    className="group flex items-center gap-2.5 rounded-xl border border-white/25 bg-white p-2.5 text-[#212121] shadow-md transition hover:-translate-y-0.5 hover:shadow-xl"
                  >
                    <div className="h-20 w-14 shrink-0 overflow-hidden rounded-lg bg-white p-0.5">
                      <img
                        src={item.image}
                        alt={item.name}
                        className="h-full w-full object-contain transition-transform duration-300 group-hover:scale-105"
                      />
                    </div>
                    <div className="min-w-0 flex-1">
                      <span className="inline-block rounded bg-orange-100 px-1.5 py-0.5 text-[11px] font-extrabold text-[#FF6000]">
                        %{item.discountPercent} İndirim
                      </span>
                      <p className="mt-0.5 line-clamp-2 text-[13.5px] leading-snug font-bold text-[#212121] group-hover:text-[#FF6000]">
                        {item.name}
                      </p>
                      <p className="mt-0.5 text-[15px] font-black text-[#FF6000]">
                        {formatPrice(item.price)} TL
                      </p>
                    </div>
                  </Link>
                ))}
              </div>
            </div>

            {/* Right Spotlight Card: Günün Süper Teklifi */}
            {heroDeal && (
              <div className="flex flex-col justify-between rounded-2xl border border-orange-200/90 bg-white p-4 shadow-md ring-1 ring-orange-100/70 lg:col-span-4 xl:col-span-3">
                <div>
                  <div className="flex items-center justify-between gap-2">
                    <span className="inline-flex items-center gap-1 rounded-md bg-[#FF6000] px-2.5 py-0.5 text-[12.5px] font-bold text-white shadow-2xs">
                      <Sparkles className="h-3.5 w-3.5" /> Süper Fiyat, Süper Teklif
                    </span>
                    <span className="rounded-md bg-[#FA0000]/10 px-2 py-0.5 text-[12.5px] font-extrabold text-[#FA0000]">
                      %{heroDeal.discountPercent} İndirim
                    </span>
                  </div>

                  <Link
                    href={`/urun/${heroDeal.slug}`}
                    className="group relative my-2 flex h-[145px] w-full items-center justify-center overflow-hidden rounded-xl border border-gray-100 bg-gradient-to-b from-white via-[#FAFAFA] to-orange-50/35 p-2 sm:h-[155px]"
                  >
                    <img
                      src={
                        heroDeal.slug ===
                        "sim-kartli-uzaktan-ortam-akilli-ses-sistemi-pro"
                          ? "/uploads/products/sim-kartli-uzaktan-ortam-akilli-ses-sistemi-pro/hero-spotlight-sim-v6.webp"
                          : heroDeal.image
                      }
                      alt={heroDeal.name}
                      className="h-full w-full object-contain drop-shadow-xs transition-transform duration-300 group-hover:scale-105"
                    />
                    <span className="pointer-events-none absolute bottom-1.5 left-2 inline-flex items-center gap-1.5 rounded-full border border-emerald-200/80 bg-white/95 px-2 py-0.5 text-[10.5px] font-bold text-emerald-700 shadow-2xs backdrop-blur-xs">
                      <span className="h-1.5 w-1.5 rounded-full bg-emerald-500" />
                      Stokta • Aynı Gün Kargo
                    </span>
                  </Link>

                  <Link href={`/urun/${heroDeal.slug}`}>
                    <h2 className="line-clamp-1 text-[16px] leading-snug font-bold text-[#212121] transition hover:text-[#FF6000]">
                      {heroDeal.name}
                    </h2>
                  </Link>

                  {/* Social Proof Row */}
                  <div className="mt-1 flex flex-wrap items-center gap-1.5 text-[11.5px]">
                    <div className="flex items-center text-[#F59F28]">
                      {[...Array(5)].map((_, i) => (
                        <Star key={i} className="h-3 w-3 fill-[#F59F28] text-[#F59F28]" />
                      ))}
                    </div>
                    <span className="font-bold text-[#212121]">{heroDeal.rating.toFixed(1)}</span>
                    <span className="text-[#7B7B7B]">({heroDeal.reviewCount})</span>
                    <span className="rounded bg-orange-100 px-1.5 py-0.5 text-[10.5px] font-bold text-[#FF6000]">
                      En Çok Satan
                    </span>
                  </div>

                  <p className="mt-1 line-clamp-1 text-[13px] leading-snug text-[#666666]">
                    {heroDeal.shortDescription}
                  </p>
                </div>

                <div className="mt-2.5 space-y-2">
                  {/* Compact 3-Item Trust Strip */}
                  <div className="flex items-center justify-between gap-1 rounded-lg border border-gray-100 bg-[#FAFAFA] px-2 py-1 text-[11px] font-semibold text-[#484848]">
                    <span className="inline-flex items-center gap-1">
                      <CheckCircle2 className="h-3 w-3 shrink-0 text-emerald-600" /> Kapıda Ödeme
                    </span>
                    <span className="inline-flex items-center gap-1">
                      <CheckCircle2 className="h-3 w-3 shrink-0 text-emerald-600" /> 24 Ay Garanti
                    </span>
                    <span className="inline-flex items-center gap-1">
                      <CheckCircle2 className="h-3 w-3 shrink-0 text-emerald-600" /> Korunaklı Paket
                    </span>
                  </div>

                  <div className="flex items-center justify-between rounded-xl border border-orange-100 bg-orange-50/40 px-3 py-2">
                    <div>
                      <span className="block text-[13px] text-[#9B9B9B] line-through">
                        {formatPrice(heroDeal.oldPrice)} TL
                      </span>
                      <span className="text-[22px] leading-tight font-extrabold text-[#212121]">
                        {formatPrice(heroDeal.price)}{" "}
                        <span className="text-[14px] font-bold">TL</span>
                      </span>
                    </div>
                    <div className="flex flex-col items-end gap-0.5">
                      <span className="rounded bg-[#EBF7E5] px-2 py-0.5 text-[11.5px] font-bold text-[#2E7D32]">
                        Ücretsiz Kargo
                      </span>
                      <span className="rounded bg-orange-100 px-2 py-0.5 text-[11px] font-bold text-[#e55500]">
                        {formatPrice(heroDeal.oldPrice - heroDeal.price)} TL Kazanç
                      </span>
                    </div>
                  </div>

                  <Link
                    href={`/urun/${heroDeal.slug}#hizli-siparis`}
                    className="flex w-full items-center justify-center gap-2 rounded-xl bg-[#FF6000] py-2 text-[15px] font-bold text-white shadow-md shadow-orange-500/25 transition hover:bg-[#e55500]"
                  >
                    <span>Hemen Sipariş Ver</span>
                    <ArrowRight className="h-4 w-4" />
                  </Link>

                  <p className="text-center text-[11px] font-medium text-[#7B7B7B]">
                    Önce teslim al, kapıda nakit veya kartla öde
                  </p>
                </div>
              </div>
            )}
          </div>
        </div>
      </section>

      {/* Animated & Turkish-Voiced Jet Delivery Banner */}
      <JetDeliveryBanner variant="home" />

      {/* 4 Trust Badges Strip */}
      <section className="hb-container">
        <div className="grid grid-cols-2 gap-3 lg:grid-cols-4">
          <div className="flex items-center gap-3 rounded-xl border border-[#E5E5E5] bg-white p-3.5 shadow-2xs">
            <div className="flex h-11 w-11 shrink-0 items-center justify-center rounded-xl bg-orange-100 text-[#FF6000]">
              <Truck className="h-5 w-5" />
            </div>
            <div>
              <h3 className="text-[16px] font-bold text-[#212121]">
                Aynı Gün Ücretsiz Kargo
              </h3>
              <p className="text-[14px] font-normal text-[#7B7B7B]">
                81 İle Hızlı &amp; Güvenli Gönderim
              </p>
            </div>
          </div>

          <div className="flex items-center gap-3 rounded-xl border border-[#E5E5E5] bg-white p-3.5 shadow-2xs">
            <div className="flex h-11 w-11 shrink-0 items-center justify-center rounded-xl bg-emerald-100 text-emerald-600">
              <ShieldCheck className="h-5 w-5" />
            </div>
            <div>
              <h3 className="text-[16px] font-bold text-[#212121]">
                Kapıda Ödeme İmkanı
              </h3>
              <p className="text-[14px] font-normal text-[#7B7B7B]">
                Kapıda Nakit veya Kredi Kartı
              </p>
            </div>
          </div>

          <div className="flex items-center gap-3 rounded-xl border border-[#E5E5E5] bg-white p-3.5 shadow-2xs">
            <div className="flex h-11 w-11 shrink-0 items-center justify-center rounded-xl bg-blue-100 text-blue-600">
              <PackageCheck className="h-5 w-5" />
            </div>
            <div>
              <h3 className="text-[16px] font-bold text-[#212121]">
                Özenli &amp; Korunaklı Paket
              </h3>
              <p className="text-[14px] font-normal text-[#7B7B7B]">
                Darbelere karşı güvenli ambalaj
              </p>
            </div>
          </div>

          <div className="flex items-center gap-3 rounded-xl border border-[#E5E5E5] bg-white p-3.5 shadow-2xs">
            <div className="flex h-11 w-11 shrink-0 items-center justify-center rounded-xl bg-purple-100 text-purple-600">
              <Award className="h-5 w-5" />
            </div>
            <div>
              <h3 className="text-[16px] font-bold text-[#212121]">
                2 Yıl Resmi Garanti
              </h3>
              <p className="text-[14px] font-normal text-[#7B7B7B]">
                Türkçe Kılavuz &amp; Canlı Destek
              </p>
            </div>
          </div>
        </div>
      </section>

      {/* Quick Category Grid (Hepsiburada Visual Bubbles) */}
      <section className="hb-container">
        <div className="mb-4 flex items-center justify-between">
          <div>
            <h2 className="text-[22px] font-bold tracking-[-0.02em] text-[#212121] sm:text-[24px]">
              Kategorileri Keşfet
            </h2>
            <p className="text-[15px] font-normal text-[#7B7B7B]">
              İhtiyacınız olan güvenlik veya kayıt çözümünü tek tıkla filtreleyin
            </p>
          </div>
          <Link
            href="/urunler"
            className="text-[16px] font-bold text-[#FF6000] hover:underline"
          >
            Tümünü Gör →
          </Link>
        </div>

        <div className="grid grid-cols-2 gap-3 sm:grid-cols-3 lg:grid-cols-5">
          {categories
            .filter((c) => !c.parentSlug && c.count > 0)
            .map((cat) => (
              <Link
                key={cat.slug}
                href={`/kategori/${cat.slug}`}
                className="group flex flex-col items-center justify-center rounded-xl border border-[#E5E5E5] bg-white p-4 text-center shadow-2xs transition hover:border-[#FF6000] hover:shadow-sm"
              >
                <div className="mb-2 flex h-12 w-12 items-center justify-center rounded-full bg-orange-50 text-[#FF6000] transition group-hover:bg-[#FF6000] group-hover:text-white">
                  {getCategoryIcon(cat.slug)}
                </div>
                <span className="line-clamp-1 text-[16px] font-semibold text-[#212121] group-hover:text-[#FF6000]">
                  {cat.name}
                </span>
                <span className="mt-0.5 text-[14px] font-normal text-[#9B9B9B]">
                  {cat.count} Ürün
                </span>
              </Link>
            ))}
        </div>
      </section>

      {/* EN ÇOK SATAN ÜRÜNLER */}
      <section className="hb-container">
        <div className="mb-4 flex flex-wrap items-center justify-between gap-2">
          <div className="flex items-center gap-2">
            <span className="flex h-8 w-8 items-center justify-center rounded-lg bg-[#FF6000] text-white">
              <Flame className="h-4 w-4 fill-white" />
            </span>
            <div>
              <h2 className="text-[22px] font-bold tracking-[-0.02em] text-[#212121] sm:text-[24px]">
                En Çok Satan Ürünler
              </h2>
              <p className="text-[15px] font-normal text-[#7B7B7B]">
                Müşterilerimizin en çok tercih ettiği, kapıda ödemeli popüler modeller
              </p>
            </div>
          </div>
          <Link
            href="/urunler"
            className="text-[16px] font-bold text-[#FF6000] hover:underline"
          >
            Tümünü Gör ({allProducts.length}) →
          </Link>
        </div>

        <div className="grid grid-cols-2 gap-3.5 sm:grid-cols-3 md:grid-cols-4 xl:grid-cols-5 2xl:grid-cols-6">
          {bestsellers.map((product) => (
            <ProductCard key={product.id} product={product} />
          ))}
        </div>
      </section>

      {/* SÜPER FİYAT, SÜPER TEKLİF (Audio & Listening Showcase) */}
      <section className="hb-container">
        <div className="rounded-2xl border border-[#E5E5E5] bg-white p-5 shadow-2xs sm:p-6">
          <div className="mb-4 flex flex-wrap items-center justify-between gap-2 border-b border-gray-100 pb-3.5">
            <div className="flex items-center gap-2.5">
              <span className="flex h-9 w-9 items-center justify-center rounded-lg bg-[#FF6000] text-white">
                <Sparkles className="h-4 w-4" />
              </span>
              <div>
                <h2 className="text-[22px] font-bold tracking-[-0.02em] text-[#212121] sm:text-[24px]">
                  Süper Fiyat, Süper Teklif — Dijital Ses Kayıt &amp; Akıllı Ses Sistemleri
                </h2>
                <p className="text-[15px] font-normal text-[#7B7B7B]">
                  Toplantı, ders, bebek ve yaşlı bakım süreçleri için uzun pil ömürlü dijital ses kayıt çözümleri
                </p>
              </div>
            </div>
            <Link
              href="/kategori/ses-kayit-cihazlari"
              className="inline-flex items-center gap-1 text-[16px] font-bold text-[#FF6000] hover:underline"
            >
              <span>Tümü</span>
              <ArrowRight className="h-4 w-4" />
            </Link>
          </div>

          <div className="grid grid-cols-2 gap-3.5 sm:grid-cols-3 md:grid-cols-4 xl:grid-cols-5 2xl:grid-cols-6">
            {audioProducts.map((product) => (
              <ProductCard key={product.id} product={product} />
            ))}
          </div>
        </div>
      </section>

      {/* WIFI KAMERALAR & GÜVENLİK KAMERALARI SHOWCASE */}
      <section className="hb-container">
        <div className="mb-4 flex flex-wrap items-center justify-between gap-2">
          <div>
            <h2 className="text-[22px] font-bold tracking-[-0.02em] text-[#212121] sm:text-[24px]">
              Kablosuz Wi-Fi &amp; Akıllı Ev Güvenlik Kameraları
            </h2>
            <p className="text-[15px] font-normal text-[#7B7B7B]">
              Cep telefonundan 7/24 canlı izlenebilen Full HD &amp; 4K iç mekan güvenlik kameraları
            </p>
          </div>
          <Link
            href="/kategori/wifi-guvenlik-kameralari"
            className="text-[16px] font-bold text-[#FF6000] hover:underline"
          >
            Tüm Wi-Fi Güvenlik Kameralarını Gör →
          </Link>
        </div>

        <div className="grid grid-cols-2 gap-3.5 sm:grid-cols-3 md:grid-cols-4 xl:grid-cols-5 2xl:grid-cols-6">
          {wifiProducts.map((product) => (
            <ProductCard key={product.id} product={product} />
          ))}
        </div>

        <div className="mt-8 text-center">
          <Link
            href="/urunler"
            className="inline-flex items-center gap-2 rounded-lg bg-[#FF6000] px-7 py-3.5 text-[16px] font-bold text-white shadow-md transition hover:bg-[#e55500]"
          >
            <span>Tüm {allProducts.length} Ürünü Listele ve Karşılaştır</span>
            <ArrowRight className="h-4 w-4" />
          </Link>
        </div>
      </section>

      {/* Customer Support Banner (0 216 825 10 87) */}
      <section className="hb-container">
        <div className="flex flex-col items-center justify-between gap-6 rounded-2xl bg-[#212121] p-6 text-white shadow-lg sm:flex-row sm:p-8">
          <div className="space-y-1.5 text-center sm:text-left">
            <span className="inline-flex items-center gap-1.5 rounded-full bg-emerald-500/20 px-3 py-1 text-[14px] font-bold text-emerald-400">
              <CheckCircle2 className="h-3.5 w-3.5" /> TÜRKÇE TEKNİK DESTEK &amp; TELEFONLA SİPARİŞ
            </span>
            <h2 className="text-[22px] font-bold text-white sm:text-[24px]">
              Karar Veremediniz mi? Uzman Ekibimiz Yardımcı Olsun!
            </h2>
            <p className="max-w-2xl text-[16px] font-normal text-gray-300">
              İhtiyacınıza en uygun modeli seçmek, kapıda ödeme ile hemen sipariş oluşturmak veya kurulum desteği almak için bize ulaşın.
            </p>
          </div>

          <div className="flex flex-col gap-3 sm:flex-row">
            <a
              href={`https://wa.me/${settings.whatsapp}?text=${encodeURIComponent(
                "Merhaba, ürünleriniz hakkında bilgi almak ve sipariş vermek istiyorum."
              )}`}
              target="_blank"
              rel="noopener noreferrer"
              className="flex items-center justify-center gap-2 rounded-lg bg-[#25D366] px-5 py-3 text-[16px] font-bold text-white shadow-md transition hover:bg-[#1ebe5d]"
            >
              <MessageCircle className="h-4 w-4 fill-white text-[#25D366]" />
              <span>WhatsApp: {settings.whatsappDisplay}</span>
            </a>

            <a
              href={`tel:${settings.phone.replace(/\s+/g, "")}`}
              className="flex items-center justify-center gap-2 rounded-lg border border-gray-700 bg-gray-800 px-5 py-3 text-[16px] font-bold text-white transition hover:bg-gray-700"
            >
              <Phone className="h-4 w-4 text-[#FF6000]" />
              <span>Hemen Ara: {settings.phone}</span>
            </a>
          </div>
        </div>
      </section>

      {/* Novassistek Original Buying Guide */}
      <section className="hb-container">
        <div className="rounded-2xl border border-[#E5E5E5] bg-white p-6 sm:p-8">
          <span className="text-[14px] font-bold tracking-wider text-[#FF6000] uppercase">
            Novassistek Seçim Rehberi
          </span>
          <h2 className="mt-1 text-[20px] font-bold text-[#212121] sm:text-[22px]">
            İhtiyacınıza Uygun Güvenlik Kamerası, Ses Kayıt veya GPS Cihazını Nasıl Belirlersiniz?
          </h2>
          <p className="mt-1.5 text-[16px] leading-[1.6] text-[#484848]">
            Kullanım alanına göre doğru donanımı seçmek hem kurulum kolaylığı hem de uzun pil ve bağlantı kararlılığı kazandırır. Aşağıdaki temel kriterleri inceleyerek doğrudan ilgili ürün kategorisine geçebilirsiniz.
          </p>

          <div className="mt-5 grid grid-cols-1 gap-3.5 md:grid-cols-2">
            <details
              open
              className="group rounded-xl border border-[#E5E5E5] bg-[#FAFAFA] p-4"
            >
              <summary className="cursor-pointer list-none text-[16px] font-bold text-[#212121]">
                1. Ev ve Ofis İçin Kablosuz Wi-Fi Kamera Seçimi
              </summary>
              <p className="mt-2 text-[15px] leading-[1.6] text-[#484848]">
                İnternet bulunan iç mekanlarda{" "}
                <Link href="/kategori/wifi-guvenlik-kameralari" className="font-semibold text-[#FF6000] hover:underline">
                  Wi-Fi güvenlik kameraları
                </Link>{" "}
                mobil uygulama üzerinden anlık canlı izleme ve hareket bildirimi sağlar. Dekorasyonla uyumlu bir görünüm arayanlar{" "}
                <Link href="/kategori/akilli-ev-guvenlik-kameralari" className="font-semibold text-[#FF6000] hover:underline">
                  akıllı ev güvenlik kamerası
                </Link>{" "}
                ve masa/duvar tipi modellere yönelir.
              </p>
            </details>

            <details
              open
              className="group rounded-xl border border-[#E5E5E5] bg-[#FAFAFA] p-4"
            >
              <summary className="cursor-pointer list-none text-[16px] font-bold text-[#212121]">
                2. Ders, Toplantı ve Saha İçin Dijital Ses Kayıt Cihazları
              </summary>
              <p className="mt-2 text-[15px] leading-[1.6] text-[#484848]">
                Uzun toplantılarda ve akademik derslerde{" "}
                <Link href="/kategori/ses-kayit-cihazlari" className="font-semibold text-[#FF6000] hover:underline">
                  dijital ses kayıt cihazları
                </Link>{" "}
                ses algılama (VOX) özelliği sayesinde yalnızca konuşma anında kayıt alarak hem bataryayı hem hafızayı verimli kullanır. Bilgisayar ve telefona ekstra yazılım kurmadan aktarılabilir.
              </p>
            </details>

            <details className="group rounded-xl border border-[#E5E5E5] bg-[#FAFAFA] p-4">
              <summary className="cursor-pointer list-none text-[16px] font-bold text-[#212121]">
                3. Araç, Motosiklet ve Kişisel GPS Konum Takibi
              </summary>
              <p className="mt-2 text-[15px] leading-[1.6] text-[#484848]">
                Sürekli akü beslemesi isteyen araç ve motosikletlerde kablolu veya OBD bağlantılı{" "}
                <Link href="/kategori/gps-konum-cihazlari" className="font-semibold text-[#FF6000] hover:underline">
                  GPS takip cihazları
                </Link>{" "}
                tercih edilirken, kablosuz taşınabilirlik gereken durumlarda mıknatıslı bataryalı modeller veya{" "}
                <Link href="/kategori/evcil-hayvan-gps-cihazlari" className="font-semibold text-[#FF6000] hover:underline">
                  evcil hayvan GPS tasmaları
                </Link>{" "}
                pratik çözüm sunar.
              </p>
            </details>

            <details className="group rounded-xl border border-[#E5E5E5] bg-[#FAFAFA] p-4">
              <summary className="cursor-pointer list-none text-[16px] font-bold text-[#212121]">
                4. Novassistek Sipariş, Teslimat ve Garanti Koşulları
              </summary>
              <p className="mt-2 text-[15px] leading-[1.6] text-[#484848]">
                Saat 16:00&apos;ya kadar onaylanan siparişler aynı iş günü Türkiye&apos;nin 81 iline ücretsiz kargoya verilir. Kapıda nakit, kapıda kredi kartı veya %10 indirimli Havale/EFT seçenekleriyle ödeme yapabilir; 24 ay garanti ve 14 gün iade hakkından yararlanabilirsiniz.
              </p>
            </details>
          </div>
        </div>
      </section>
    </div>
  );
}
