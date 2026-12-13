"use client";

import React, { useEffect, useState } from "react";
import Link from "next/link";
import {
  ShoppingBag,
  Trash2,
  ArrowRight,
  Truck,
  ShieldCheck,
  CheckCircle2,
  MessageCircle,
  PackageCheck,
} from "lucide-react";
import { Order, SiteSettings } from "@/lib/types";
import { useShop } from "@/context/ShopContext";
import QuickOrderForm from "./QuickOrderForm";
import { calculateSecondItemDiscount } from "@/lib/promo";

export default function CartClient({ settings }: { settings: SiteSettings }) {
  const { cart, updateQuantity, removeFromCart, clearCart } = useShop();
  const [completedOrder, setCompletedOrder] = useState<Order | null>(null);

  const formatTL = (n: number) =>
    new Intl.NumberFormat("tr-TR", { maximumFractionDigits: 0 }).format(Math.round(n));

  const totalQty = cart.reduce((s, i) => s + i.quantity, 0);
  const secondItemDiscount = calculateSecondItemDiscount(cart);

  useEffect(() => {
    if (typeof window !== "undefined" && cart.length > 0) {
      const value = cart.reduce((s, i) => s + i.price * i.quantity, 0);
      window.dispatchEvent(
        new CustomEvent("novasis-track-event", {
          detail: {
            eventName: "begin_checkout",
            params: {
              currency: "TRY",
              value,
              items: cart.map((i) => ({
                item_id: String(i.productId),
                item_name: i.name,
                price: i.price,
                quantity: i.quantity,
              })),
            },
          },
        })
      );
    }
    // eslint-disable-next-line react-hooks/exhaustive-deps
  }, [cart.length]);

  if (completedOrder) {
    const waText = encodeURIComponent(
      `Merhaba ${settings.siteName}, #${completedOrder.id} numaralı siparişimi oluşturdum.\n` +
        `Ad Soyad: ${completedOrder.customerFirstName} ${completedOrder.customerLastName}\n` +
        `Ürün: ${completedOrder.items.map((i) => `${i.name} (${i.quantity} Adet)`).join(", ")}\n` +
        `Tutar: ${formatTL(completedOrder.totalAmount)} TL (${completedOrder.paymentMethod})\n` +
        `Adres: ${completedOrder.customerCity} / ${completedOrder.customerDistrict}`
    );

    return (
      <div className="mx-auto max-w-3xl px-4 py-10">
        <div className="rounded-2xl border-2 border-emerald-500 bg-emerald-50/70 p-6 text-center shadow-lg sm:p-10">
          <div className="mx-auto mb-4 flex h-16 w-16 items-center justify-center rounded-full bg-emerald-600 text-white shadow-md">
            <CheckCircle2 className="h-9 w-9" />
          </div>
          <h1 className="text-[24px] font-extrabold text-emerald-900 sm:text-[28px]">
            Siparişiniz Başarıyla Alındı!
          </h1>
          <p className="mt-1.5 text-[15px] font-medium text-emerald-800">
            Sipariş Numaranız:{" "}
            <strong className="rounded bg-white px-2.5 py-0.5 font-mono text-[17px] text-[#FF6000] shadow-2xs">
              #{completedOrder.id}
            </strong>
          </p>

          <div className="mt-6 rounded-xl border border-emerald-200 bg-white p-5 text-left text-[14px] text-[#484848] shadow-2xs space-y-2.5">
            <div className="flex flex-wrap justify-between gap-2 border-b border-gray-100 pb-2">
              <span className="text-[#7B7B7B]">Ad Soyad:</span>
              <strong className="text-[#212121]">
                {completedOrder.customerFirstName} {completedOrder.customerLastName}
              </strong>
            </div>
            <div className="flex flex-wrap justify-between gap-2 border-b border-gray-100 pb-2">
              <span className="text-[#7B7B7B]">Teslimat:</span>
              <strong className="text-[#212121]">
                {completedOrder.customerCity} / {completedOrder.customerDistrict}
              </strong>
            </div>
            <div className="flex flex-wrap justify-between gap-2 border-b border-gray-100 pb-2">
              <span className="text-[#7B7B7B]">Ödeme Yöntemi:</span>
              <strong className="text-[#212121]">{completedOrder.paymentMethod}</strong>
            </div>
            <div className="border-b border-gray-100 pb-2">
              <span className="block text-[#7B7B7B] mb-1">Sipariş Edilen Ürünler:</span>
              <ul className="space-y-1">
                {completedOrder.items.map((item, idx) => (
                  <li key={`${item.productId}-${idx}`} className="flex justify-between gap-2 font-medium text-[#212121]">
                    <span>
                      {item.name} × {item.quantity}
                    </span>
                    <span className="shrink-0 font-bold">
                      {formatTL(item.price * item.quantity)} TL
                    </span>
                  </li>
                ))}
              </ul>
            </div>
            <div className="flex flex-wrap justify-between gap-2 pt-1 text-[16px]">
              <strong className="text-[#212121]">Toplam Tutar:</strong>
              <strong className="text-[19px] font-extrabold text-[#FF6000]">
                {formatTL(completedOrder.totalAmount)} TL
              </strong>
            </div>
          </div>

          {completedOrder.paymentMethod === "Havale - EFT" && (
            <div className="mt-4 rounded-xl border border-blue-200 bg-blue-50 p-4 text-left text-[13px] text-blue-900">
              <p className="font-bold">Banka Havale / EFT Bilgileri:</p>
              <p className="mt-1">Banka: {settings.bankName}</p>
              <p>Alıcı: {settings.bankAccountHolder}</p>
              <p className="font-mono font-bold mt-0.5">IBAN: {settings.bankIban}</p>
              <p className="mt-1 text-blue-800">
                Açıklamaya <strong>#{completedOrder.id}</strong> yazmayı unutmayın.
              </p>
            </div>
          )}

          <div className="mt-6 flex flex-col items-center justify-center gap-3 sm:flex-row">
            <a
              href={`https://wa.me/${settings.whatsapp}?text=${waText}`}
              target="_blank"
              rel="noopener noreferrer"
              className="inline-flex w-full items-center justify-center gap-2 rounded-xl bg-[#25D366] px-5 py-3 text-[15px] font-bold text-white shadow-sm transition hover:bg-[#1ebe5d] sm:w-auto"
            >
              <MessageCircle className="h-5 w-5 fill-white text-[#25D366]" />
              <span>WhatsApp ile Siparişi Onayla</span>
            </a>
            <Link
              href="/siparis-takip"
              className="inline-flex w-full items-center justify-center gap-2 rounded-xl border border-emerald-600 bg-white px-5 py-3 text-[15px] font-bold text-emerald-700 transition hover:bg-emerald-50 sm:w-auto"
            >
              <PackageCheck className="h-5 w-5" />
              <span>Siparişimi Takip Et</span>
            </Link>
            <Link
              href="/urunler"
              className="inline-flex w-full items-center justify-center gap-2 rounded-xl bg-[#FF6000] px-5 py-3 text-[15px] font-bold text-white shadow-sm transition hover:bg-[#e55500] sm:w-auto"
            >
              <span>Alışverişe Devam Et</span>
              <ArrowRight className="h-4 w-4" />
            </Link>
          </div>
        </div>
      </div>
    );
  }

  if (cart.length === 0) {
    return (
      <div className="mx-auto max-w-4xl px-4 py-12">
        <div className="rounded-2xl border border-[#E5E5E5] bg-white p-10 text-center shadow-2xs">
          <div className="mx-auto mb-4 flex h-20 w-20 items-center justify-center rounded-full bg-orange-50 text-[#FF6000]">
            <ShoppingBag className="h-10 w-10" />
          </div>
          <h1 className="text-[24px] font-bold text-[#212121]">
            Sepetin şu an boş
          </h1>
          <p className="mt-2 text-[16px] font-normal text-[#7B7B7B]">
            İhtiyacınız olan güvenlik kameralarını, dijital ses kayıt cihazlarını veya GPS konum sistemlerini hemen sepetinize ekleyebilirsiniz.
          </p>
          <Link
            href="/urunler"
            className="mt-6 inline-flex items-center gap-2 rounded-lg bg-[#FF6000] px-7 py-3 text-[16px] font-bold text-white shadow-sm transition hover:bg-[#e55500]"
          >
            <span>Alışverişe Başla</span>
            <ArrowRight className="h-4 w-4" />
          </Link>
        </div>
      </div>
    );
  }

  return (
    <div className="hb-container py-8">
      <div className="mb-6 flex flex-wrap items-center justify-between gap-2">
        <div>
          <h1 className="text-[24px] font-bold tracking-[-0.02em] text-[#212121]">
            Sepetim ({cart.reduce((s, i) => s + i.quantity, 0)} ürün)
          </h1>
          <p className="text-[16px] font-normal text-[#7B7B7B]">
            Sepetinizdeki ürünler için teslimat bilgilerinizi girerek kapıda ödemeli siparişinizi tamamlayabilirsiniz.
          </p>
        </div>
        <button
          type="button"
          onClick={clearCart}
          className="inline-flex cursor-pointer items-center gap-1.5 rounded-lg border border-gray-200 bg-white px-3.5 py-2 text-[15px] font-semibold text-rose-600 hover:bg-rose-50"
        >
          <Trash2 className="h-4 w-4" />
          <span>Sepeti Boşalt</span>
        </button>
      </div>

      <div className="grid grid-cols-1 gap-8 lg:grid-cols-12">
        {/* Left: Cart Items */}
        <div className="space-y-4 lg:col-span-6">
          {/* 2. Üründe %20 İndirim Kampanya Bannerı */}
          {totalQty === 1 && cart[0] ? (
            <div className="promo-glow-wrap">
              <span aria-hidden="true" className="promo-glow-beam" />
              <svg aria-hidden="true" className="promo-dash-svg">
                <rect x="2" y="2" width="calc(100% - 4px)" height="calc(100% - 4px)" rx="14" ry="14" className="promo-dash-rect" />
              </svg>
              <div className="relative z-10 rounded-[13px] bg-gradient-to-r from-orange-50 via-amber-50 to-orange-50 p-4">
              <div className="flex flex-col gap-3 sm:flex-row sm:items-center sm:justify-between">
                <div>
                  <span className="inline-block rounded-full bg-[#FF6000] px-2.5 py-0.5 text-[12px] font-extrabold text-white uppercase">
                    🔥 2. ÜRÜNDE %20 İNDİRİM
                  </span>
                  <h2 className="mt-1 text-[17px] font-extrabold text-[#212121]">
                    1 Ürün Daha Ekle, 2. Üründe %20 İndirim Kazan!
                  </h2>
                  <p className="text-[14px] text-[#555555]">
                    Bu üründen 1 adet daha ekleyerek hemen{" "}
                    <strong className="text-[#2E7D32]">
                      {formatTL(Math.round(cart[0].price * 0.2))} TL
                    </strong>{" "}
                    tasarruf edebilir veya mağazadan farklı bir 2. ürün seçebilirsiniz.
                  </p>
                </div>
                <div className="flex shrink-0 flex-wrap gap-2">
                  <button
                    type="button"
                    onClick={() => updateQuantity(cart[0].productId, cart[0].quantity + 1)}
                    className="cursor-pointer rounded-xl bg-[#FF6000] px-4 py-2.5 text-[14px] font-extrabold text-white shadow-sm transition hover:bg-[#e55500]"
                  >
                    +1 Adet Daha Ekle (−{formatTL(Math.round(cart[0].price * 0.2))} TL)
                  </button>
                  <Link
                    href="/urunler"
                    className="inline-flex items-center gap-1 rounded-xl border border-gray-300 bg-white px-3.5 py-2.5 text-[14px] font-bold text-[#212121] hover:border-[#FF6000] hover:text-[#FF6000]"
                  >
                    <span>Başka Ürün Seç</span>
                    <ArrowRight className="h-4 w-4" />
                  </Link>
                </div>
              </div>
              </div>
            </div>
          ) : secondItemDiscount > 0 ? (
            <div className="flex flex-wrap items-center justify-between gap-2 rounded-2xl border-2 border-emerald-400 bg-emerald-50 px-4 py-3.5 text-emerald-900 shadow-2xs">
              <div>
                <p className="text-[16px] font-extrabold text-emerald-800">
                  🎉 2. Üründe %20 İndirim Uygulandı!
                </p>
                <p className="text-[14px] font-medium text-emerald-700">
                  Sepetinizde {totalQty} ürün bulunduğu için 2. üründe %20 indirim tutardan otomatik düşüldü.
                </p>
              </div>
              <span className="rounded-xl bg-emerald-600 px-3.5 py-1.5 text-[16px] font-black text-white shadow-xs">
                −{formatTL(secondItemDiscount)} TL
              </span>
            </div>
          ) : null}
          <div className="divide-y divide-gray-100 rounded-2xl border border-[#E5E5E5] bg-white p-4 shadow-2xs sm:p-6">
            {cart.map((item) => (
              <div
                key={item.productId}
                className="flex flex-col justify-between gap-4 py-4 first:pt-0 last:pb-0 sm:flex-row sm:items-center"
              >
                <div className="flex items-center gap-4">
                  <Link
                    href={`/urun/${item.slug}`}
                    className="flex h-20 w-20 shrink-0 items-center justify-center rounded-xl border border-gray-100 bg-white p-2"
                  >
                    <img
                      src={item.image}
                      alt={item.name}
                      className="h-full w-full object-contain"
                    />
                  </Link>
                  <div>
                    <span className="text-[14px] font-semibold text-[#7B7B7B]">
                      {item.category}
                    </span>
                    <Link href={`/urun/${item.slug}`}>
                      <h3 className="text-[16px] leading-[24px] font-medium text-[#212121] hover:text-[#FF6000]">
                        {item.name}
                      </h3>
                    </Link>
                    <div className="mt-1 flex items-center gap-2">
                      <span className="text-[15px] text-[#9B9B9B] line-through">
                        {formatTL(item.oldPrice)} TL
                      </span>
                      <span className="text-[18px] font-bold text-[#212121]">
                        {formatTL(item.price)} TL
                      </span>
                    </div>
                  </div>
                </div>

                <div className="flex items-center justify-between gap-3 sm:justify-end">
                  <div className="flex items-center rounded-lg border border-gray-300 bg-white">
                    <button
                      type="button"
                      onClick={() =>
                        updateQuantity(item.productId, item.quantity - 1)
                      }
                      className="px-3 py-1.5 text-[16px] font-bold text-[#484848] hover:bg-gray-100"
                    >
                      −
                    </button>
                    <span className="min-w-8 text-center text-[16px] font-bold text-[#212121]">
                      {item.quantity}
                    </span>
                    <button
                      type="button"
                      onClick={() =>
                        updateQuantity(item.productId, item.quantity + 1)
                      }
                      className="px-3 py-1.5 text-[16px] font-bold text-[#484848] hover:bg-gray-100"
                    >
                      +
                    </button>
                  </div>

                  <div className="min-w-20 text-right text-[17px] font-bold text-[#212121]">
                    {formatTL(item.price * item.quantity)} TL
                  </div>

                  <button
                    type="button"
                    onClick={() => removeFromCart(item.productId)}
                    aria-label="Ürünü sil"
                    className="rounded-lg p-1.5 text-[#9B9B9B] hover:bg-rose-50 hover:text-rose-600"
                  >
                    <Trash2 className="h-4 w-4" />
                  </button>
                </div>
              </div>
            ))}
          </div>

          <div className="grid grid-cols-1 gap-3 sm:grid-cols-2">
            <div className="flex items-center gap-3 rounded-xl border border-emerald-200 bg-[#EBF7E5] p-3.5 text-[15px] font-semibold text-[#2E7D32]">
              <Truck className="h-5 w-5 shrink-0 text-[#2E7D32]" />
              <span>Sepetinizdeki tüm ürünlerde kargo tamamen ücretsizdir!</span>
            </div>
            <div className="flex items-center gap-3 rounded-xl border border-orange-200 bg-orange-50 p-3.5 text-[15px] font-semibold text-orange-900">
              <ShieldCheck className="h-5 w-5 shrink-0 text-[#FF6000]" />
              <span>Önce teslim alın, ödemeyi kapıda nakit veya kartla yapın!</span>
            </div>
          </div>
        </div>

        {/* Right: Order Completion Form */}
        <div className="lg:col-span-6">
          <QuickOrderForm
            items={cart.map((c) => ({
              productId: c.productId,
              name: c.name,
              slug: c.slug,
              price: c.price,
              quantity: c.quantity,
              image: c.image,
            }))}
            settings={settings}
            orderType="cart_order"
            allowQuantityChange={false}
            title="SEPET SİPARİŞİNİ TAMAMLA — TESLİMAT BİLGİLERİ"
            onSuccessOrder={(order) => {
              setCompletedOrder(order);
              if (typeof window !== "undefined") {
                window.scrollTo({ top: 0, behavior: "smooth" });
              }
            }}
          />
        </div>
      </div>
    </div>
  );
}
