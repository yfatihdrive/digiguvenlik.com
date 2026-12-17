import { NextRequest, NextResponse } from "next/server";
import { getCategories } from "@/lib/db";
import {
  deleteContactMessageAsync,
  deleteCouponAsync,
  deleteOrderAsync,
  deleteProductAsync,
  getContactMessagesAsync,
  getCouponsAsync,
  getOrdersAsync,
  getProductsAsync,
  getSettingsAsync,
  getStorageStatus,
  getUsersAsync,
  saveSettingsAsync,
  updateOrderAsync,
  upsertCouponAsync,
  upsertProductAsync,
} from "@/lib/store";
import { getCurrentUser } from "@/lib/auth";
import { buildOrderEmailHtml, sendOrderEmail } from "@/lib/mailer";
import { sendGreenApiMessage, resolveWhatsAppConfig } from "@/lib/whatsapp";
import { Order, OrderStatus, Product, SiteSettings } from "@/lib/types";

function maskAdminSettings(settings: SiteSettings): SiteSettings {
  return {
    ...settings,
    smtp: {
      ...settings.smtp,
      pass: "",
    },
    ...(settings.whatsappApi
      ? {
          whatsappApi: {
            ...settings.whatsappApi,
            apiTokenInstance: "",
          },
        }
      : {}),
  };
}

export async function GET() {
  const user = await getCurrentUser();
  if (!user || user.role !== "admin") {
    return NextResponse.json({ error: "Yetkisiz erişim." }, { status: 403 });
  }
  const [settings, orders, products, coupons, users, contactMessages] = await Promise.all([
    getSettingsAsync(),
    getOrdersAsync(),
    getProductsAsync(),
    getCouponsAsync(),
    getUsersAsync(),
    getContactMessagesAsync(),
  ]);
  const categories = getCategories();
  const storage = getStorageStatus();
  const safeUsers = users.map(({ passwordHash: _, ...u }) => {
    void _;
    return u;
  });
  const ordersWithPreview = orders.map((o) => ({
    ...o,
    mailTo: o.mailTo || settings.notificationEmail || settings.email,
    mailPreviewHtml: o.mailPreviewHtml || buildOrderEmailHtml(o, settings),
  }));
  return NextResponse.json({
    settings: maskAdminSettings(settings),
    orders: ordersWithPreview,
    contactMessages,
    products,
    categories,
    coupons,
    users: safeUsers,
    storageMode: storage.mode,
    storageWarning: storage.warning,
  });
}

export async function POST(req: NextRequest) {
  const user = await getCurrentUser();
  if (!user || user.role !== "admin") {
    return NextResponse.json({ error: "Yetkisiz erişim." }, { status: 403 });
  }

  try {
    const body = await req.json();
    const action = body.action;

    if (action === "update_order_status") {
      const { orderId, status, trackingNumber } = body;
      const updatedOrder = await updateOrderAsync(orderId, {
        status: status ? (status as OrderStatus) : undefined,
        trackingNumber,
      });
      if (!updatedOrder) {
        return NextResponse.json({ error: "Sipariş bulunamadı." }, { status: 404 });
      }
      return NextResponse.json({ success: true, order: updatedOrder });
    }

    if (action === "delete_order") {
      const { orderId } = body;
      await deleteOrderAsync(orderId);
      return NextResponse.json({ success: true });
    }

    if (action === "save_product") {
      const prod: Partial<Product> = body.product;
      if (!prod || !prod.name) {
        return NextResponse.json({ error: "Ürün adı zorunludur." }, { status: 400 });
      }
      const products = await getProductsAsync();
      const price = Number(prod.price) || 0;
      const oldPrice = Number(prod.oldPrice) || price + 1500;
      const discountPercent = Math.max(
        5,
        Math.min(80, Math.round(((oldPrice - price) / oldPrice) * 100))
      );

      if (prod.id) {
        const existing = products.find((p) => p.id === Number(prod.id));
        if (existing) {
          const updatedProduct: Product = {
            ...existing,
            name: prod.name,
            price,
            oldPrice,
            discountPercent,
            stock: Number(prod.stock ?? existing.stock),
            category: prod.category || existing.category,
            categorySlug: prod.categorySlug || existing.categorySlug,
            image: prod.image || existing.image,
            shortDescription: prod.shortDescription || existing.shortDescription,
            isBestseller: Boolean(prod.isBestseller),
            isSuperDeal: Boolean(prod.isSuperDeal),
          };
          await upsertProductAsync(updatedProduct);
          return NextResponse.json({ success: true, product: updatedProduct });
        }
      }

      const maxId = products.reduce((m, p) => Math.max(m, p.id), 0);
      const newId = maxId + 1;
      const slug =
        prod.slug ||
        prod.name
          .toLowerCase()
          .replace(/ğ/g, "g")
          .replace(/ü/g, "u")
          .replace(/ş/g, "s")
          .replace(/ı/g, "i")
          .replace(/ö/g, "o")
          .replace(/ç/g, "c")
          .replace(/[^a-z0-9]+/g, "-")
          .replace(/^-|-$/g, "") +
          `-${newId}`;

      const newProduct: Product = {
        id: newId,
        sku: `NVS-${1000 + newId}`,
        slug,
        name: prod.name,
        category: prod.category || "Mini Güvenlik Kameraları",
        categorySlug: prod.categorySlug || "guvenlik-kameralari",
        price,
        oldPrice,
        discountPercent,
        stock: Number(prod.stock ?? 25),
        rating: 4.9,
        reviewCount: 12,
        image: prod.image || "/novasis-logo.png",
        images: [prod.image || "/novasis-logo.png"],
        isBestseller: Boolean(prod.isBestseller),
        isFeatured: true,
        isSuperDeal: Boolean(prod.isSuperDeal),
        shortDescription:
          prod.shortDescription ||
          `${prod.name}, yüksek performanslı ve kullanımı kolay akıllı güvenlik çözümüdür.`,
        highlights: [
          "Yüksek çözünürlüklü sensör ve net ses/görüntü kalitesi",
          "Kolay kurulum ve Türkçe kullanım kılavuzu",
          "2 Yıl Novassistek Garantisi ve Ücretsiz Kargo",
          "Kapıda Nakit veya Kredi Kartı ile Ödeme Kolaylığı",
        ],
        specs: [
          { label: "Ürün Kodu", value: `NVS-${1000 + newId}` },
          { label: "Kategori", value: prod.category || "Mini Güvenlik Kameraları" },
          { label: "Garanti Süresi", value: "24 Ay Novassistek Garantili" },
        ],
        seoTitle: `${prod.name} Fiyatı ve Özellikleri`,
        seoDescription: `${prod.name} ücretsiz kargo ve kapıda ödeme imkanıyla Novassistek'te.`,
        seoKeywords: `${prod.name.toLowerCase()}, novassistek`,
        seoSections: [
          {
            title: `${prod.name} Nedir?`,
            content:
              prod.shortDescription ||
              `${prod.name}, bireysel ve kurumsal güvenlik ihtiyaçları için geliştirilmiş yeni nesil bir cihazdır.`,
          },
        ],
        faqs: [
          {
            question: "Kargo ücretsiz mi, kapıda ödeme var mı?",
            answer: "Evet, tüm Türkiye'ye ücretsiz kargo ve kapıda ödeme imkanı mevcuttur.",
          },
        ],
        reviews: [],
      };

      await upsertProductAsync(newProduct);
      return NextResponse.json({ success: true, product: newProduct });
    }

    if (action === "delete_product") {
      const { productId } = body;
      await deleteProductAsync(Number(productId));
      return NextResponse.json({ success: true });
    }

    if (action === "save_coupon") {
      const { code, type, value, minOrder, description } = body.coupon;
      const cleanCode = (code || "").trim().toUpperCase();
      if (!cleanCode) {
        return NextResponse.json({ error: "Kupon kodu gerekli." }, { status: 400 });
      }
      const coupons = await upsertCouponAsync({
        code: cleanCode,
        type: type === "percent" ? "percent" : "fixed",
        value: Number(value) || 100,
        minOrder: Number(minOrder) || 0,
        active: true,
        description: description || `${value} İndirim Kuponu`,
      });
      return NextResponse.json({ success: true, coupons });
    }

    if (action === "delete_coupon") {
      const { code } = body;
      const coupons = await deleteCouponAsync(code);
      return NextResponse.json({ success: true, coupons });
    }

    if (action === "save_settings") {
      const currentSettings = await getSettingsAsync();
      const incomingSmtp = body.settings?.smtp || {};
      const incomingWa = body.settings?.whatsappApi || {};
      const nextSmtpPass =
        typeof incomingSmtp.pass === "string" && incomingSmtp.pass.trim() !== ""
          ? incomingSmtp.pass
          : currentSettings.smtp?.pass ?? "";
      const nextWaToken =
        typeof incomingWa.apiTokenInstance === "string" && incomingWa.apiTokenInstance.trim() !== ""
          ? incomingWa.apiTokenInstance
          : currentSettings.whatsappApi?.apiTokenInstance ?? "";

      const mergedSettings = await saveSettingsAsync({
        ...currentSettings,
        ...body.settings,
        smtp: {
          ...currentSettings.smtp,
          ...incomingSmtp,
          pass: nextSmtpPass,
        },
        whatsappApi: {
          enabled: false,
          apiUrl: "https://7107.api.greenapi.com",
          idInstance: "",
          notifyCustomer: true,
          notifyAdmin: true,
          adminPhone: currentSettings.whatsapp || "902168251087",
          ...(currentSettings.whatsappApi || {}),
          ...incomingWa,
          apiTokenInstance: nextWaToken,
        },
      });
      return NextResponse.json({ success: true, settings: maskAdminSettings(mergedSettings) });
    }

    if (action === "test_whatsapp") {
      const currentSettings = await getSettingsAsync();
      const wa = resolveWhatsAppConfig(currentSettings);
      const targetPhone = String(
        body.phone || wa.adminPhone || currentSettings.whatsapp || ""
      ).trim();
      if (!wa.apiUrl || !wa.idInstance || !wa.apiTokenInstance) {
        return NextResponse.json(
          { success: false, message: "Green-API bilgileri eksik." },
          { status: 400 }
        );
      }
      const res = await sendGreenApiMessage(
        wa.apiUrl,
        wa.idInstance,
        wa.apiTokenInstance,
        targetPhone,
        `✅ *Novassistek Test Mesajı*\n\nOtomatik WhatsApp sipariş bildirim sistemi başarıyla bağlandı! (${new Date().toLocaleString("tr-TR")})`
      );
      return NextResponse.json({
        success: res.sent,
        message: res.sent
          ? `Test WhatsApp mesajı ${targetPhone} numarasına gönderildi!`
          : res.error || "WhatsApp mesajı gönderilemedi (QR kod bağlantısını kontrol edin).",
      });
    }

    if (action === "resend_order_email") {
      const { orderId } = body;
      const [orders, currentSettings] = await Promise.all([
        getOrdersAsync(),
        getSettingsAsync(),
      ]);
      const order = orders.find((o) => o.id === orderId);
      if (!order) {
        return NextResponse.json({ error: "Sipariş bulunamadı." }, { status: 404 });
      }
      const res = await sendOrderEmail(order, currentSettings);
      order.mailSent = res.sent;
      order.mailTo = res.to;
      order.mailError = res.error || "";
      order.mailPreviewHtml = res.html;
      // Persist updated mail status
      const { insertOrderAsync } = await import("@/lib/store");
      await insertOrderAsync(order);
      return NextResponse.json({
        success: res.sent,
        order,
        message: res.sent
          ? `Sipariş #${orderId} maili ${res.to} adresine gönderildi!`
          : res.error || "E-posta gönderilemedi.",
      });
    }

    if (action === "delete_contact_message") {
      const id = String(body.messageId || "").trim();
      if (!/^MSG-\d+$/.test(id)) {
        return NextResponse.json({ error: "Geçersiz mesaj ID." }, { status: 400 });
      }
      await deleteContactMessageAsync(id);
      return NextResponse.json({ success: true });
    }

    if (action === "test_smtp") {
      const [orders, settings] = await Promise.all([
        getOrdersAsync(),
        getSettingsAsync(),
      ]);
      const sampleOrder: Order = orders[0] || {
        id: "NVS-TEST-001",
        orderType: "quick_order",
        userId: null,
        customerFirstName: "Test",
        customerLastName: "Müşteri",
        customerPhone: "0500 000 00 00",
        customerEmail: settings.notificationEmail,
        customerCity: "Kocaeli",
        customerDistrict: "Gebze",
        customerAddress: "SMTP Bağlantı Test Adresi",
        items: [
          {
            productId: 1,
            name: "SMTP Test Ürünü",
            slug: "smtp-test",
            price: 1000,
            quantity: 1,
            image: "",
          },
        ],
        subtotal: 1000,
        couponCode: "",
        couponDiscount: 0,
        havaleDiscount: 0,
        totalAmount: 1000,
        paymentMethod: "Kapıda Nakit",
        notes: "Admin panelinden gönderilen SMTP test e-postasıdır.",
        status: "Yeni Sipariş",
        trackingNumber: "",
        mailSent: false,
        createdAt: new Date().toISOString(),
      };
      const res = await sendOrderEmail(sampleOrder, settings);
      return NextResponse.json({
        success: res.sent,
        message: res.sent
          ? `Test e-postası ${res.to} adresine başarıyla gönderildi!`
          : res.error || "E-posta gönderilemedi.",
      });
    }

    return NextResponse.json({ error: "Geçersiz işlem." }, { status: 400 });
  } catch (err) {
    console.error("Admin API error:", err);
    return NextResponse.json({ error: "İşlem sırasında hata oluştu." }, { status: 500 });
  }
}
