"use client";

import React, { useState, useEffect, useRef } from "react";
import {
  CheckCircle2,
  Truck,
  ShieldCheck,
  Banknote,
  CreditCard,
  Landmark,
  Tag,
  Copy,
  Check,
  MessageCircle,
  Sparkles,
  AlertCircle,
  X,
} from "lucide-react";
import { OrderItem, SiteSettings, Order } from "@/lib/types";
import { useShop } from "@/context/ShopContext";
import { calculateSecondItemDiscount } from "@/lib/promo";

interface QuickOrderFormProps {
  items: OrderItem[];
  settings: SiteSettings;
  orderType?: "quick_order" | "cart_order";
  allowQuantityChange?: boolean;
  onSuccessOrder?: (order: Order) => void;
  title?: string;
}

export default function QuickOrderForm({
  items: initialItems,
  settings,
  orderType = "quick_order",
  allowQuantityChange = true,
  onSuccessOrder,
  title = "HIZLI SİPARİŞ FORMU — KAPIDA ÖDEME KOLAYLIĞI",
}: QuickOrderFormProps) {
  const { user, clearCart, activeCoupon } = useShop();

  const [quantity, setQuantity] = useState<number>(initialItems[0]?.quantity || 1);
  const [firstName, setFirstName] = useState("");
  const [lastName, setLastName] = useState("");
  const [phone, setPhone] = useState("");
  const [city, setCity] = useState("");
  const [district, setDistrict] = useState("");
  const [address, setAddress] = useState("");
  const [paymentMethod, setPaymentMethod] = useState<
    "Kapıda Nakit" | "Kapıda Kredi Kartı" | "Havale - EFT"
  >("Kapıda Nakit");
  const [notes, setNotes] = useState("");
  const [legalAccepted, setLegalAccepted] = useState(true);

  // Coupon state
  const [couponInput, setCouponInput] = useState("");
  const [appliedCoupon, setAppliedCoupon] = useState<{
    code: string;
    discount: number;
    description: string;
  } | null>(null);
  const [couponMsg, setCouponMsg] = useState<{ text: string; ok: boolean } | null>(null);

  // Province / District data
  const [ilIlceMap, setIlIlceMap] = useState<Record<string, string[]>>({});
  const [copiedIban, setCopiedIban] = useState(false);

  // Submission state
  const [submitting, setSubmitting] = useState(false);
  const [errorMsg, setErrorMsg] = useState("");
  const [completedOrder, setCompletedOrder] = useState<Order | null>(null);
  const [showSuccessModal, setShowSuccessModal] = useState(false);
  const successBoxRef = useRef<HTMLDivElement | null>(null);

  useEffect(() => {
    if (!completedOrder) return;
    setShowSuccessModal(true);
    const timer = window.setTimeout(() => {
      if (successBoxRef.current) {
        successBoxRef.current.scrollIntoView({ behavior: "smooth", block: "center" });
      }
    }, 60);
    return () => window.clearTimeout(timer);
  }, [completedOrder]);

  useEffect(() => {
    fetch("/data/turkiye-il-ilce.json")
      .then((r) => r.json())
      .then((data) => {
        if (data && typeof data === "object") {
          setIlIlceMap(data);
        }
      })
      .catch(() => {});
  }, []);

  useEffect(() => {
    if (activeCoupon) {
      setAppliedCoupon({
        code: activeCoupon.code,
        discount: activeCoupon.discount,
        description: `Çark Hediyesi ${activeCoupon.discount} TL İndirim`,
      });
    }
  }, [activeCoupon]);

  useEffect(() => {
    if (user) {
      if (!firstName) setFirstName(user.firstName || "");
      if (!lastName) setLastName(user.lastName || "");
      if (!phone) setPhone(user.phone || "");
      if (!city && user.city) setCity(user.city);
      if (!district && user.district) setDistrict(user.district);
      if (!address && user.address) setAddress(user.address);
    }
    // eslint-disable-next-line react-hooks/exhaustive-deps
  }, [user]);

  const effectiveItems: OrderItem[] =
    orderType === "quick_order" && initialItems.length === 1
      ? [{ ...initialItems[0], quantity }]
      : initialItems;

  const subtotal = effectiveItems.reduce(
    (sum, item) => sum + item.price * item.quantity,
    0
  );

  const secondItemDiscount = calculateSecondItemDiscount(effectiveItems);
  const couponDiscount = appliedCoupon ? appliedCoupon.discount : 0;
  const afterCoupon = Math.max(0, subtotal - secondItemDiscount - couponDiscount);
  const havaleRate = Number(settings.havaleDiscountRate || 10);
  const havaleDiscount =
    paymentMethod === "Havale - EFT"
      ? Math.round((afterCoupon * havaleRate) / 100)
      : 0;
  const totalPayable = Math.max(0, afterCoupon - havaleDiscount);

  const formatTL = (n: number) =>
    new Intl.NumberFormat("tr-TR", { maximumFractionDigits: 0 }).format(Math.round(n));

  const handleApplyCoupon = async (codeToUse?: string) => {
    const code = (codeToUse ?? couponInput).trim().toUpperCase();
    if (!code) return;
    setCouponInput(code);
    try {
      const res = await fetch("/api/coupons/validate", {
        method: "POST",
        headers: { "Content-Type": "application/json" },
        body: JSON.stringify({ code, subtotal }),
      });
      const data = await res.json();
      if (data.valid) {
        setAppliedCoupon({
          code: data.code,
          discount: data.discount,
          description: data.description,
        });
        setCouponMsg({ text: data.message, ok: true });
      } else {
        setAppliedCoupon(null);
        setCouponMsg({ text: data.message || "Geçersiz kupon kodu.", ok: false });
      }
    } catch {
      setCouponMsg({ text: "Kupon kontrol edilemedi.", ok: false });
    }
  };

  const handleCopyIban = () => {
    navigator.clipboard.writeText(settings.bankIban);
    setCopiedIban(true);
    setTimeout(() => setCopiedIban(false), 2000);
  };

  const handleSubmit = async (e: React.FormEvent) => {
    e.preventDefault();
    setErrorMsg("");
    setSubmitting(true);

    try {
      const res = await fetch("/api/orders", {
        method: "POST",
        headers: { "Content-Type": "application/json" },
        body: JSON.stringify({
          orderType,
          customerFirstName: firstName,
          customerLastName: lastName,
          customerPhone: phone,
          customerEmail: user?.email || "",
          customerCity: city,
          customerDistrict: district,
          customerAddress: address,
          paymentMethod,
          couponCode: appliedCoupon?.code || "",
          notes,
          items: effectiveItems,
        }),
      });
      const data = await res.json();
      if (!res.ok || !data.success) {
        setErrorMsg(data.error || "Sipariş gönderilirken bir hata oluştu.");
        setSubmitting(false);
        return;
      }

      setCompletedOrder(data.order);
      if (typeof window !== "undefined" && data.order) {
        const mappedItems = (data.order.items || []).map(
          (it: { productId: number; name: string; price: number; quantity: number }) => ({
            item_id: String(it.productId),
            item_name: it.name,
            item_brand: "Novassistek",
            price: it.price,
            quantity: it.quantity,
          })
        );
        window.dispatchEvent(
          new CustomEvent("novasis-track-event", {
            detail: {
              eventName: "add_shipping_info",
              params: {
                currency: "TRY",
                value: data.order.totalAmount,
                shipping_tier: "Ücretsiz Kargo",
                items: mappedItems,
              },
            },
          })
        );
        window.dispatchEvent(
          new CustomEvent("novasis-track-event", {
            detail: {
              eventName: "add_payment_info",
              params: {
                currency: "TRY",
                value: data.order.totalAmount,
                payment_type: data.order.paymentMethod,
                items: mappedItems,
              },
            },
          })
        );
        window.dispatchEvent(
          new CustomEvent("novasis-track-event", {
            detail: {
              eventName: "purchase",
              params: {
                transaction_id: String(data.order.id),
                value: data.order.totalAmount,
                currency: "TRY",
                shipping: 0,
                coupon: data.order.couponCode || undefined,
                payment_type: data.order.paymentMethod,
                items: mappedItems,
              },
            },
          })
        );
      }
      if (orderType === "cart_order") {
        clearCart();
      }
      if (onSuccessOrder) {
        onSuccessOrder(data.order);
      }
    } catch {
      setErrorMsg("Bağlantı hatası oluştu, lütfen tekrar deneyin.");
    } finally {
      setSubmitting(false);
    }
  };

  const provinces = Object.keys(ilIlceMap).sort((a, b) => a.localeCompare(b, "tr"));
  const districts = city && ilIlceMap[city] ? ilIlceMap[city] : [];

  useEffect(() => {
    if (typeof window === "undefined" || effectiveItems.length === 0) return;
    window.dispatchEvent(
      new CustomEvent("novasis-track-event", {
        detail: {
          eventName: "begin_checkout",
          params: {
            currency: "TRY",
            value: subtotal,
            items: effectiveItems.map((it) => ({
              item_id: String(it.productId),
              item_name: it.name,
              item_brand: "Novassistek",
              price: it.price,
              quantity: it.quantity,
            })),
          },
        },
      })
    );
    // eslint-disable-next-line react-hooks/exhaustive-deps
  }, []);

  if (completedOrder) {
    const waText = encodeURIComponent(
      `Merhaba ${settings.siteName}, #${completedOrder.id} numaralı siparişimi oluşturdum.\n` +
        `Ad Soyad: ${completedOrder.customerFirstName} ${completedOrder.customerLastName}\n` +
        `Ürün: ${completedOrder.items.map((i) => `${i.name} (${i.quantity} Adet)`).join(", ")}\n` +
        `Tutar: ${formatTL(completedOrder.totalAmount)} TL (${completedOrder.paymentMethod})\n` +
        `Adres: ${completedOrder.customerCity} / ${completedOrder.customerDistrict}`
    );

    const renderConfirmationContent = (inModal: boolean) => (
      <div
        className={`relative rounded-2xl border-2 border-emerald-500 bg-emerald-50/95 p-6 text-center shadow-xl ${
          inModal ? "w-full max-w-xl bg-white" : ""
        }`}
      >
        {inModal && (
          <button
            type="button"
            onClick={() => setShowSuccessModal(false)}
            aria-label="Kapat"
            className="absolute top-3.5 right-3.5 flex h-9 w-9 cursor-pointer items-center justify-center rounded-full bg-gray-100 text-gray-600 transition hover:bg-gray-200 hover:text-gray-900"
          >
            <X className="h-5 w-5" />
          </button>
        )}
        <div className="mx-auto mb-3 flex h-16 w-16 items-center justify-center rounded-full bg-emerald-600 text-white shadow-md">
          <CheckCircle2 className="h-9 w-9" />
        </div>
        <span className="inline-block rounded-full bg-emerald-100 px-3.5 py-1 text-xs font-extrabold uppercase tracking-wider text-emerald-800">
          {completedOrder.mailSent
            ? "Siparişiniz Başarıyla Alındı ve Maile İletildi"
            : "Siparişiniz Başarıyla Alındı"}
        </span>
        <h3 className="mt-2 text-2xl font-extrabold text-gray-900">
          Teşekkürler, {completedOrder.customerFirstName}!
        </h3>
        <p className="mt-1 text-sm text-gray-600">
          Sipariş numaranız:{" "}
          <strong className="rounded bg-emerald-50 px-2.5 py-0.5 font-mono text-base font-extrabold text-[#FF6000] border border-emerald-200">
            #{completedOrder.id}
          </strong>
        </p>
        <p className="mt-1.5 text-xs font-semibold text-emerald-800">
          Siparişiniz sistemimize kaydedildi. Ekibimiz en kısa sürede kargoya hazırlayacaktır.
        </p>

        <div className="mt-4 rounded-xl border border-emerald-200 bg-white p-4 text-left text-sm shadow-xs">
          <div className="flex justify-between gap-2 border-b border-gray-100 py-1.5">
            <span className="text-gray-500">Alıcı:</span>
            <span className="text-right font-bold text-gray-900">
              {completedOrder.customerFirstName} {completedOrder.customerLastName} (
              {completedOrder.customerPhone})
            </span>
          </div>
          <div className="flex justify-between gap-2 border-b border-gray-100 py-1.5">
            <span className="text-gray-500">Teslimat Bölgesi:</span>
            <span className="text-right font-bold text-gray-900">
              {completedOrder.customerCity} / {completedOrder.customerDistrict}
            </span>
          </div>
          <div className="flex justify-between gap-2 border-b border-gray-100 py-1.5">
            <span className="text-gray-500">Ödeme Yöntemi:</span>
            <span className="font-bold text-[#FF6000]">{completedOrder.paymentMethod}</span>
          </div>
          <div className="flex justify-between gap-2 pt-2 text-base">
            <span className="font-bold text-gray-800">Ödenecek Tutar:</span>
            <span className="font-extrabold text-emerald-700">
              {formatTL(completedOrder.totalAmount)} ₺
            </span>
          </div>
        </div>

        <div className="mt-5 flex flex-col gap-2.5 sm:flex-row">
          <a
            href={`https://wa.me/${settings.whatsapp}?text=${waText}`}
            target="_blank"
            rel="noopener noreferrer"
            className="flex flex-1 items-center justify-center gap-2 rounded-xl bg-[#25D366] px-5 py-3.5 text-sm font-extrabold text-white shadow-md transition hover:bg-[#1ebe5d]"
          >
            <MessageCircle className="h-5 w-5" />
            WhatsApp ile Hemen Onayla ({settings.whatsappDisplay})
          </a>
          <button
            type="button"
            onClick={() => {
              setShowSuccessModal(false);
              setCompletedOrder(null);
            }}
            className="cursor-pointer rounded-xl border border-gray-300 bg-white px-4 py-3 text-sm font-bold text-gray-700 hover:bg-gray-50"
          >
            Yeni Sipariş
          </button>
        </div>
      </div>
    );

    return (
      <>
        <div ref={successBoxRef} id="siparis-onay" className="scroll-mt-28">
          {renderConfirmationContent(false)}
        </div>

        {showSuccessModal && (
          <div
            className="fixed inset-0 z-[100] flex items-center justify-center bg-black/65 p-4 backdrop-blur-xs"
            role="dialog"
            aria-modal="true"
            aria-label="Siparişiniz Başarıyla Alındı"
            onClick={(e) => {
              if (e.target === e.currentTarget) setShowSuccessModal(false);
            }}
          >
            {renderConfirmationContent(true)}
          </div>
        )}
      </>
    );
  }

  return (
    <div
      id="hizli-siparis"
      className="overflow-hidden rounded-2xl border-2 border-[#FF6000] bg-white shadow-lg"
    >
      {/* Top Header Banner */}
      <div className="bg-gradient-to-r from-[#FF6000] to-[#ff7a29] px-5 py-3.5 text-white">
        <div className="flex items-center justify-between gap-2">
          <div className="flex items-center gap-2">
            <Truck className="h-5 w-5 shrink-0" />
            <h2 className="text-[16px] font-bold tracking-tight uppercase sm:text-[17px]">
              {title}
            </h2>
          </div>
          <span className="hidden rounded-full bg-white/20 px-2.5 py-0.5 text-[14px] font-bold sm:inline-block">
            Ücretsiz Kargo
          </span>
        </div>
        <p className="mt-0.5 text-[15px] font-normal text-orange-50">
          Bilgilerinizi doldurun, siparişiniz anında sistemimize ve e-postamıza düşsün. Kapıda nakit veya kartla güvenle ödeyin!
        </p>
      </div>

      <form onSubmit={handleSubmit} className="space-y-4 p-4 sm:p-6">
        {errorMsg && (
          <div className="flex items-center gap-2 rounded-xl border border-red-200 bg-red-50 p-3 text-[16px] font-semibold text-red-700">
            <AlertCircle className="h-5 w-5 shrink-0" />
            <span>{errorMsg}</span>
          </div>
        )}

        {/* Quantity selector if single product quick order */}
        {allowQuantityChange && orderType === "quick_order" && initialItems.length === 1 && (
          <div className="flex items-center justify-between rounded-xl border border-orange-200 bg-orange-50/60 px-4 py-2.5">
            <div>
              <p className="text-[14px] font-semibold text-[#7B7B7B] uppercase">Seçilen Ürün</p>
              <p className="line-clamp-1 text-[16px] font-bold text-[#212121]">
                {initialItems[0].name}
              </p>
            </div>
            <div className="flex items-center gap-2">
              <span className="text-[15px] font-semibold text-[#484848]">Adet:</span>
              <div className="flex items-center rounded-lg border border-gray-300 bg-white">
                <button
                  type="button"
                  onClick={() => setQuantity((q) => Math.max(1, q - 1))}
                  className="px-2.5 py-1 text-[17px] font-bold text-[#484848] hover:bg-gray-100"
                >
                  −
                </button>
                <span className="min-w-8 text-center text-[16px] font-bold text-[#212121]">
                  {quantity}
                </span>
                <button
                  type="button"
                  onClick={() => setQuantity((q) => q + 1)}
                  className="px-2.5 py-1 text-[17px] font-bold text-[#484848] hover:bg-gray-100"
                >
                  +
                </button>
              </div>
            </div>
          </div>
        )}

        {/* Customer Name & Surname */}
        <div>
          <label className="mb-1.5 block text-[15px] font-bold text-[#212121]">
            Adınız Soyadınız <span className="text-[#FF6000]">*</span>
          </label>
          <div className="grid grid-cols-1 gap-3 sm:grid-cols-2">
            <input
              type="text"
              required
              value={firstName}
              onChange={(e) => setFirstName(e.target.value)}
              placeholder="Adınız"
              className="w-full rounded-lg border border-gray-300 bg-[#FAFAFA] px-3.5 py-2.5 text-[16px] font-normal text-[#212121] transition focus:border-[#FF6000] focus:bg-white focus:outline-none"
            />
            <input
              type="text"
              required
              value={lastName}
              onChange={(e) => setLastName(e.target.value)}
              placeholder="Soyadınız"
              className="w-full rounded-lg border border-gray-300 bg-[#FAFAFA] px-3.5 py-2.5 text-[16px] font-normal text-[#212121] transition focus:border-[#FF6000] focus:bg-white focus:outline-none"
            />
          </div>
        </div>

        {/* Phone Number */}
        <div>
          <label className="mb-1.5 block text-[15px] font-bold text-[#212121]">
            Telefon Numaranız <span className="text-[#FF6000]">*</span>
          </label>
          <input
            type="tel"
            required
            value={phone}
            onChange={(e) => setPhone(e.target.value)}
            placeholder="05xx xxx xx xx"
            className="w-full rounded-lg border border-gray-300 bg-[#FAFAFA] px-3.5 py-2.5 text-[16px] font-normal text-[#212121] transition focus:border-[#FF6000] focus:bg-white focus:outline-none"
          />
        </div>

        {/* Province & District & Street Address */}
        <div className="space-y-3 rounded-xl border border-[#E5E5E5] bg-[#FAFAFA] p-3.5">
          <div className="text-[15px] font-bold text-[#212121]">
            Sipariş Teslimat Adresiniz <span className="text-[#FF6000]">*</span>
          </div>
          <div className="grid grid-cols-1 gap-3 sm:grid-cols-2">
            <div>
              <label className="mb-1 block text-[15px] font-medium text-[#484848]">İl</label>
              <select
                aria-label="İl Seçin"
                required
                value={city}
                onChange={(e) => {
                  setCity(e.target.value);
                  setDistrict("");
                }}
                className="w-full rounded-lg border border-gray-300 bg-white px-3 py-2.5 text-[16px] font-normal text-[#212121] focus:border-[#FF6000] focus:outline-none"
              >
                <option value="">İl Seçin</option>
                {provinces.map((prov) => (
                  <option key={prov} value={prov}>
                    {prov}
                  </option>
                ))}
              </select>
            </div>
            <div>
              <label className="mb-1 block text-[15px] font-medium text-[#484848]">İlçe</label>
              <select
                aria-label="İlçe Seçin"
                required
                disabled={!city}
                value={district}
                onChange={(e) => setDistrict(e.target.value)}
                className="w-full rounded-lg border border-gray-300 bg-white px-3 py-2.5 text-[16px] font-normal text-[#212121] disabled:bg-gray-100 disabled:text-[#9B9B9B] focus:border-[#FF6000] focus:outline-none"
              >
                <option value="">{city ? "İlçe Seçin" : "Önce İl Seçin"}</option>
                {districts.map((dist) => (
                  <option key={dist} value={dist}>
                    {dist}
                  </option>
                ))}
              </select>
            </div>
          </div>
          <div>
            <label className="mb-1 block text-[15px] font-medium text-[#484848]">
              Mahalle, Sokak, Bina ve Kapı No
            </label>
            <textarea
              rows={2}
              required
              value={address}
              onChange={(e) => setAddress(e.target.value)}
              placeholder="Mahalle, cadde/sokak, bina no, daire no veya teslim alacak kargo şubesi..."
              className="w-full rounded-lg border border-gray-300 bg-white px-3.5 py-2 text-[16px] font-normal text-[#212121] focus:border-[#FF6000] focus:outline-none"
            />
          </div>
        </div>

        {/* 2. Üründe %20 İndirim Upsell / Applied Strip inside Order Form */}
        {allowQuantityChange && effectiveItems.length === 1 && quantity === 1 ? (
          <div className="promo-glow-wrap">
            <span aria-hidden="true" className="promo-glow-beam" />
            <svg aria-hidden="true" className="promo-dash-svg">
              <rect x="2" y="2" width="calc(100% - 4px)" height="calc(100% - 4px)" rx="14" ry="14" className="promo-dash-rect" />
            </svg>
            <button
              type="button"
              onClick={() => setQuantity(2)}
              className="relative z-10 flex w-full cursor-pointer items-center justify-between gap-2 rounded-[13px] bg-gradient-to-r from-orange-50 via-amber-50 to-orange-50 px-3.5 py-2.5 text-left transition hover:brightness-98"
            >
              <div>
                <p className="text-[14px] font-extrabold text-[#FF6000]">
                  🔥 2. Üründe %20 İndirim Fırsatı!
                </p>
                <p className="text-[13px] font-medium text-[#484848]">
                  2 adet almak için tıklayın, 2. üründe{" "}
                  <strong className="text-[#2E7D32]">
                    {formatTL(Math.round(effectiveItems[0].price * 0.2))} TL
                  </strong>{" "}
                  anında indirim kazanın!
                </p>
              </div>
              <span className="shrink-0 rounded-lg bg-[#FF6000] px-3 py-1.5 text-[13px] font-extrabold text-white shadow-sm">
                +1 Ekle
              </span>
            </button>
          </div>
        ) : secondItemDiscount > 0 ? (
          <div className="flex items-center justify-between rounded-xl border border-emerald-300 bg-emerald-50 px-3.5 py-2.5 text-[14px] font-bold text-emerald-800">
            <span>🎉 2. Üründe %20 İndirim Uygulandı!</span>
            <span className="rounded-lg bg-emerald-600 px-2.5 py-0.5 text-white">
              −{formatTL(secondItemDiscount)} TL
            </span>
          </div>
        ) : null}

        {/* Discount / Coupon Code Section */}
        <div className="rounded-xl border border-gray-200 bg-[#FAFAFA] p-3.5">
          <label
            htmlFor="quick-order-coupon"
            className="mb-2 flex items-center gap-1.5 text-[15px] font-bold text-[#212121]"
          >
            <Tag className="h-4 w-4 text-[#FF6000]" />
            <span>İndirim / Kupon Kodu</span>
            <span className="font-normal text-[#9B9B9B]">(Varsa)</span>
          </label>

          {appliedCoupon ? (
            <div className="flex flex-wrap items-center justify-between gap-2 rounded-xl border border-emerald-300 bg-emerald-50 px-3.5 py-2.5 text-[14px] font-bold text-emerald-800">
              <span>
                🎉 Kupon Uygulandı:{" "}
                <strong className="font-mono">{appliedCoupon.code}</strong>
              </span>
              <div className="flex items-center gap-2">
                <span className="rounded-lg bg-emerald-600 px-2.5 py-0.5 text-white">
                  −{formatTL(appliedCoupon.discount)} TL
                </span>
                <button
                  type="button"
                  onClick={() => {
                    setAppliedCoupon(null);
                    setCouponInput("");
                    setCouponMsg(null);
                  }}
                  className="cursor-pointer rounded-lg border border-emerald-300 bg-white px-2.5 py-0.5 text-xs font-bold text-emerald-800 hover:bg-emerald-100"
                >
                  Kaldır
                </button>
              </div>
            </div>
          ) : (
            <div className="flex gap-2">
              <input
                id="quick-order-coupon"
                type="text"
                value={couponInput}
                onChange={(e) => setCouponInput(e.target.value.toUpperCase())}
                onKeyDown={(e) => {
                  if (e.key === "Enter") {
                    e.preventDefault();
                    handleApplyCoupon();
                  }
                }}
                placeholder="İndirim kodunuzu girin (Örn: NOVASIS200)"
                className="flex-1 rounded-lg border border-gray-300 bg-white px-3.5 py-2 font-mono text-[15px] font-bold uppercase text-[#212121] focus:border-[#FF6000] focus:outline-none"
              />
              <button
                type="button"
                onClick={() => handleApplyCoupon()}
                className="shrink-0 cursor-pointer rounded-lg bg-[#212121] px-4 py-2 text-[14px] font-bold text-white transition hover:bg-[#FF6000]"
              >
                Uygula
              </button>
            </div>
          )}

          {couponMsg && (
            <p
              className={`mt-1.5 text-[13px] font-bold ${
                couponMsg.ok ? "text-emerald-700" : "text-rose-600"
              }`}
            >
              {couponMsg.text}
            </p>
          )}
        </div>

        {/* Payment Method Selection */}
        <div>
          <label className="mb-2 block text-[15px] font-bold text-[#212121]">
            Ödeme Yöntemi Seçin <span className="text-[#FF6000]">*</span>
          </label>
          <div className="grid grid-cols-1 gap-2.5 sm:grid-cols-3">
            {/* Kapıda Nakit */}
            <label
              className={`flex cursor-pointer flex-col justify-between rounded-xl border-2 p-3 transition ${
                paymentMethod === "Kapıda Nakit"
                  ? "border-[#FF6000] bg-orange-50/70 shadow-2xs"
                  : "border-gray-200 bg-white hover:border-gray-300"
              }`}
            >
              <div className="flex items-center gap-2">
                <input
                  type="radio"
                  name="payment_method"
                  value="Kapıda Nakit"
                  checked={paymentMethod === "Kapıda Nakit"}
                  onChange={() => setPaymentMethod("Kapıda Nakit")}
                  className="accent-[#FF6000]"
                />
                <Banknote className="h-5 w-5 text-[#FF6000]" />
                <span className="text-[15px] font-bold text-[#212121]">
                  Kapıda Nakit Ödeme
                </span>
              </div>
              <span className="mt-1.5 pl-6 text-[14px] font-normal text-[#7B7B7B]">
                Paketi teslim alırken nakit ödeyin
              </span>
            </label>

            {/* Kapıda Kredi Kartı */}
            <label
              className={`flex cursor-pointer flex-col justify-between rounded-xl border-2 p-3 transition ${
                paymentMethod === "Kapıda Kredi Kartı"
                  ? "border-[#FF6000] bg-orange-50/70 shadow-2xs"
                  : "border-gray-200 bg-white hover:border-gray-300"
              }`}
            >
              <div className="flex items-center gap-2">
                <input
                  type="radio"
                  name="payment_method"
                  value="Kapıda Kredi Kartı"
                  checked={paymentMethod === "Kapıda Kredi Kartı"}
                  onChange={() => setPaymentMethod("Kapıda Kredi Kartı")}
                  className="accent-[#FF6000]"
                />
                <CreditCard className="h-5 w-5 text-[#FF6000]" />
                <span className="text-[15px] font-bold text-[#212121]">
                  Kapıda Kredi Kartı
                </span>
              </div>
              <span className="mt-1.5 pl-6 text-[14px] font-normal text-[#7B7B7B]">
                Kuryede POS cihazı ile tek çekim
              </span>
            </label>

            {/* Havale / EFT */}
            <label
              className={`relative flex cursor-pointer flex-col justify-between rounded-xl border-2 p-3 transition ${
                paymentMethod === "Havale - EFT"
                  ? "border-[#2E7D32] bg-[#EBF7E5] shadow-2xs"
                  : "border-gray-200 bg-white hover:border-gray-300"
              }`}
            >
              <div className="flex items-center gap-2">
                <input
                  type="radio"
                  name="payment_method"
                  value="Havale - EFT"
                  checked={paymentMethod === "Havale - EFT"}
                  onChange={() => setPaymentMethod("Havale - EFT")}
                  className="accent-[#2E7D32]"
                />
                <Landmark className="h-5 w-5 text-[#2E7D32]" />
                <span className="text-[15px] font-bold text-[#212121]">
                  Havale / EFT
                </span>
              </div>
              <div className="mt-1.5 pl-6">
                <span className="inline-block rounded bg-[#2E7D32] px-1.5 py-0.5 text-[13px] font-bold text-white">
                  %{havaleRate} ANINDA İNDİRİM
                </span>
              </div>
            </label>
          </div>
        </div>

        {/* Bank / IBAN Panel when Havale - EFT is selected */}
        {paymentMethod === "Havale - EFT" && (
          <div className="rounded-xl border border-emerald-300 bg-[#EBF7E5] p-3.5 text-[15px] text-emerald-950">
            <p className="font-bold text-[#2E7D32] uppercase">
              Havale / EFT Banka Hesap Bilgilerimiz (%{havaleRate} İndirimli)
            </p>
            <p className="mt-1">
              <strong>ALICI:</strong> {settings.bankAccountHolder}
            </p>
            <div className="mt-1.5 flex flex-wrap items-center justify-between gap-2 rounded-lg border border-emerald-200 bg-white p-2">
              <span className="font-mono text-[15px] font-bold text-[#212121]">
                {settings.bankIban}
              </span>
              <button
                type="button"
                onClick={handleCopyIban}
                className="inline-flex items-center gap-1 rounded bg-[#2E7D32] px-2.5 py-1 text-[14px] font-bold text-white hover:bg-[#1b5e20]"
              >
                {copiedIban ? (
                  <>
                    <Check className="h-3.5 w-3.5" /> Kopyalandı
                  </>
                ) : (
                  <>
                    <Copy className="h-3.5 w-3.5" /> IBAN Kopyala
                  </>
                )}
              </button>
            </div>
            <p className="mt-1.5 text-[14px] text-[#2E7D32]">
              * Lütfen havale/EFT açıklama kısmına sipariş verdiğiniz <strong>telefon numaranızı</strong> yazınız.
            </p>
          </div>
        )}

        {/* Live Order Totals Box */}
        <div className="space-y-1.5 rounded-xl bg-[#212121] p-4 text-[16px] text-white">
          <div className="flex justify-between text-gray-300">
            <span>Ürünler Toplamı:</span>
            <span className="font-semibold text-white">{formatTL(subtotal)} TL</span>
          </div>
          {secondItemDiscount > 0 && (
            <div className="flex justify-between text-emerald-400">
              <span>2. Üründe %20 İndirim:</span>
              <span className="font-bold">−{formatTL(secondItemDiscount)} TL</span>
            </div>
          )}
          {couponDiscount > 0 && (
            <div className="flex justify-between text-emerald-400">
              <span>Kupon İndirimi ({appliedCoupon?.code}):</span>
              <span className="font-bold">−{formatTL(couponDiscount)} TL</span>
            </div>
          )}
          {havaleDiscount > 0 && (
            <div className="flex justify-between text-emerald-400">
              <span>Havale / EFT İndirimi (%{havaleRate}):</span>
              <span className="font-bold">−{formatTL(havaleDiscount)} TL</span>
            </div>
          )}
          <div className="flex justify-between text-[15px] font-bold text-amber-400">
            <span>Kargo:</span>
            <span>ÜCRETSİZ KARGO (0 TL)</span>
          </div>
          <div className="flex items-center justify-between border-t border-gray-700 pt-2.5 text-[17px]">
            <span className="font-semibold">Ödenecek Tutar:</span>
            <span className="text-[22px] font-bold text-[#FF6000]">
              {formatTL(totalPayable)} TL
            </span>
          </div>
        </div>

        {/* Optional Order Notes */}
        <div>
          <label className="mb-1 block text-[15px] font-semibold text-[#484848]">
            Sipariş Notunuz <span className="font-normal text-[#9B9B9B]">(İsteğe Bağlı)</span>
          </label>
          <input
            type="text"
            value={notes}
            onChange={(e) => setNotes(e.target.value)}
            placeholder="Varsa kargo veya teslimat notunuzu yazabilirsiniz..."
            className="w-full rounded-lg border border-gray-300 bg-[#FAFAFA] px-3.5 py-2 text-[16px] text-[#212121] focus:border-[#FF6000] focus:bg-white focus:outline-none"
          />
        </div>

        {/* Mandatory Turkish Legal Consent Checkbox */}
        <label className="flex cursor-pointer items-start gap-2.5 rounded-xl border border-gray-200 bg-[#FAFAFA] p-3 text-[13.5px] leading-snug text-[#484848]">
          <input
            type="checkbox"
            required
            checked={legalAccepted}
            onChange={(e) => setLegalAccepted(e.target.checked)}
            className="mt-0.5 h-5 w-5 shrink-0 cursor-pointer accent-[#FF6000]"
          />
          <span>
            <a
              href="/kurumsal/on-bilgilendirme"
              target="_blank"
              rel="noopener noreferrer"
              className="font-bold text-[#FF6000] underline"
            >
              Ön Bilgilendirme Formu
            </a>
            &apos;nu,{" "}
            <a
              href="/kurumsal/mesafeli-satis"
              target="_blank"
              rel="noopener noreferrer"
              className="font-bold text-[#FF6000] underline"
            >
              Mesafeli Satış Sözleşmesi
            </a>
            &apos;ni ve{" "}
            <a
              href="/kurumsal/kvkk-veri-koruma"
              target="_blank"
              rel="noopener noreferrer"
              className="font-bold text-[#FF6000] underline"
            >
              KVKK Aydınlatma Metni
            </a>
            &apos;ni okudum, onaylıyorum. <span className="text-[#FF6000]">*</span>
          </span>
        </label>

        {/* Submit Button */}
        <button
          type="submit"
          disabled={submitting}
          className="flex w-full cursor-pointer items-center justify-center gap-2 rounded-lg bg-[#FF6000] px-6 py-3.5 text-[17px] font-bold text-white shadow-md transition hover:bg-[#e55500] disabled:opacity-60"
        >
          <ShieldCheck className="h-5 w-5" />
          {submitting
            ? "Siparişiniz Oluşturuluyor..."
            : `Siparişi Tamamla (${formatTL(totalPayable)} TL)`}
        </button>
      </form>
    </div>
  );
}
