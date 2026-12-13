import { NextRequest, NextResponse } from "next/server";
import { getCategories } from "@/lib/db";
import {
  deleteCouponAsync,
  deleteOrderAsync,
  deleteProductAsync,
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
import { sendOrderEmail } from "@/lib/mailer";
import { parseAdminPhones, sendGreenApiMessage } from "@/lib/whatsapp";
import { SITE_CONFIG } from "@/config/site";
import { Order, OrderStatus, Product } from "@/lib/types";

export async function GET() {
  const user = await getCurrentUser();
  if (!user || user.role !== "admin") {
    return NextResponse.json({ error: "Yetkisiz erişim." }, { status: 403 });
  }
  const [settings, orders, products, coupons, users] = await Promise.all([
    getSettingsAsync(),
    getOrdersAsync(),
    getProductsAsync(),
    getCouponsAsync(),
    getUsersAsync(),
  ]);
  const categories = getCategories();
  const storage = getStorageStatus();
  const safeUsers = users.map(({ passwordHash: _, ...u }) => {
    void _;
    return u;
  });
  return NextResponse.json({
    settings,
    orders,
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
        sku: `DGV-${1000 + newId}`,
        slug,
        name: prod.name,
        category: prod.category || "Gizli Kameralar",
        categorySlug: prod.categorySlug || "gizli-kameralar",
        price,
        oldPrice,
        discountPercent,
        stock: Number(prod.stock ?? 25),
        rating: 4.9,
        reviewCount: 12,
        image: prod.image || "/uploads/products/uzaktan-ses-dinleme-cihazi/uzaktan-ses-dinleme-cihazi-1-ana-gorsel-v2.webp",
        images: [prod.image || "/uploads/products/uzaktan-ses-dinleme-cihazi/uzaktan-ses-dinleme-cihazi-1-ana-gorsel-v2.webp"],
        isBestseller: Boolean(prod.isBestseller),
        isFeatured: true,
        isSuperDeal: Boolean(prod.isSuperDeal),
        shortDescription:
          prod.shortDescription ||
          `${prod.name}, yüksek performanslı ve kullanımı kolay profesyonel güvenlik çözümüdür.`,
        highlights: [
          "Yüksek çözünürlüklü sensör ve net ses/görüntü kalitesi",
          "Kolay kurulum ve Türkçe kullanım kılavuzu",
          "2 Yıl Digi Güvenlik Garantisi ve Ücretsiz Kargo",
          "Kapıda Nakit veya Kredi Kartı ile Ödeme Kolaylığı",
        ],
        specs: [
          { label: "Ürün Kodu", value: `DGV-${1000 + newId}` },
          { label: "Kategori", value: prod.category || "Gizli Kameralar" },
          { label: "Garanti Süresi", value: "24 Ay Digi Güvenlik Garantili" },
        ],
        seoTitle: `${prod.name} Fiyatı ve Özellikleri`,
        seoDescription: `${prod.name} ücretsiz kargo ve kapıda ödeme imkanıyla Digi Güvenlik'te.`,
        seoKeywords: `${prod.name.toLowerCase()}, digi güvenlik`,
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
      const mergedSettings = await saveSettingsAsync({
        ...currentSettings,
        ...body.settings,
        smtp: {
          ...currentSettings.smtp,
          ...(body.settings?.smtp || {}),
        },
        whatsappApi: {
          ...(currentSettings.whatsappApi || {
            enabled: false,
            apiUrl: "",
            idInstance: "",
            apiTokenInstance: "",
            notifyCustomer: true,
            notifyAdmin: true,
            adminPhone: "",
          }),
          ...(body.settings?.whatsappApi || {}),
        },
      });
      return NextResponse.json({ success: true, settings: mergedSettings });
    }

    if (action === "test_whatsapp") {
      const settings = await getSettingsAsync();
      const wa = settings.whatsappApi;
      if (!wa || !wa.apiUrl || !wa.idInstance || !wa.apiTokenInstance) {
        return NextResponse.json(
          { success: false, message: "Green-API bilgileri eksik." },
          { status: 400 }
        );
      }
      const targetPhones = parseAdminPhones(
        String(body.phone || wa.adminPhone || settings.whatsapp || "")
      );
      if (targetPhones.length === 0) {
        return NextResponse.json(
          { success: false, message: "Geçerli bir yönetici telefon numarası girilmedi." },
          { status: 400 }
        );
      }

      const siteName = settings.siteName || SITE_CONFIG.name;
      const nowStr = new Date().toLocaleString("tr-TR", { timeZone: "Europe/Istanbul" });
      const testText = `✅ *${siteName} (${SITE_CONFIG.domain}) Test Mesajı*\n\nOtomatik WhatsApp sipariş bildirim sistemi başarıyla bağlandı! (${nowStr})`;

      const results = await Promise.all(
        targetPhones.map(async (phone) => ({
          phone,
          ...(await sendGreenApiMessage(
            wa.apiUrl.trim(),
            wa.idInstance.trim(),
            wa.apiTokenInstance.trim(),
            phone,
            testText
          )),
        }))
      );

      const sentPhones = results.filter((r) => r.sent).map((r) => r.phone);
      const firstError = results.find((r) => !r.sent)?.error;

      return NextResponse.json({
        success: sentPhones.length > 0,
        message:
          sentPhones.length > 0
            ? `Test WhatsApp mesajı gönderildi: ${sentPhones.join(", ")}`
            : firstError || "WhatsApp mesajı gönderilemedi (QR kod bağlantısını kontrol edin).",
      });
    }

    if (action === "test_smtp") {
      const [orders, settings] = await Promise.all([
        getOrdersAsync(),
        getSettingsAsync(),
      ]);
      const sampleOrder: Order = orders[0] || {
        id: "DGV-TEST-001",
        orderType: "quick_order",
        userId: null,
        customerFirstName: "Test",
        customerLastName: "Müşteri",
        customerPhone: "0500 000 00 00",
        customerEmail: settings.notificationEmail,
        customerCity: "İstanbul",
        customerDistrict: "Kadıköy",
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
          ? `Test e-postası ${settings.notificationEmail} adresine başarıyla gönderildi!`
          : res.error || "E-posta gönderilemedi.",
      });
    }

    return NextResponse.json({ error: "Geçersiz işlem." }, { status: 400 });
  } catch (err) {
    console.error("Admin API error:", err);
    return NextResponse.json({ error: "İşlem sırasında hata oluştu." }, { status: 500 });
  }
}
