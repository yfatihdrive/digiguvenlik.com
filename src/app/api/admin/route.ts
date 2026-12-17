import { NextRequest, NextResponse } from "next/server";
import fs from "fs";
import path from "path";
import { readDb, writeDb } from "@/lib/db";
import { getCurrentUser } from "@/lib/auth";
import { buildOrderEmailHtml, sendOrderEmail } from "@/lib/mailer";
import { sendGreenApiMessage, resolveWhatsAppConfig } from "@/lib/whatsapp";
import { ContactMessage, OrderStatus, Product, SiteSettings } from "@/lib/types";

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

function readContactMessages(): ContactMessage[] {
  try {
    const dir = path.join(process.cwd(), "data", "contact-logs");
    if (!fs.existsSync(dir)) return [];
    const files = fs.readdirSync(dir).filter((f) => f.endsWith(".json"));
    const items: ContactMessage[] = [];
    for (const file of files) {
      try {
        const raw = fs.readFileSync(path.join(dir, file), "utf-8");
        const parsed = JSON.parse(raw) as ContactMessage;
        if (parsed && parsed.id) {
          items.push(parsed);
        }
      } catch {
        // skip corrupted file
      }
    }
    return items.sort(
      (a, b) => new Date(b.createdAt).getTime() - new Date(a.createdAt).getTime()
    );
  } catch {
    return [];
  }
}

export async function GET() {
  const user = await getCurrentUser();
  if (!user || user.role !== "admin") {
    return NextResponse.json({ error: "Yetkisiz erişim." }, { status: 403 });
  }
  const db = readDb();
  const safeUsers = db.users.map(({ passwordHash: _, ...u }) => {
    void _;
    return u;
  });
  const ordersWithPreview = db.orders.map((o) => ({
    ...o,
    mailTo: o.mailTo || db.settings.notificationEmail || db.settings.email,
    mailPreviewHtml: o.mailPreviewHtml || buildOrderEmailHtml(o, db.settings),
  }));
  const contactMessages = readContactMessages();
  return NextResponse.json({
    settings: maskAdminSettings(db.settings),
    orders: ordersWithPreview,
    contactMessages,
    products: db.products,
    categories: db.categories,
    coupons: db.coupons,
    users: safeUsers,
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
    const db = readDb();

    if (action === "update_order_status") {
      const { orderId, status, trackingNumber } = body;
      const idx = db.orders.findIndex((o) => o.id === orderId);
      if (idx === -1) {
        return NextResponse.json({ error: "Sipariş bulunamadı." }, { status: 404 });
      }
      if (status) db.orders[idx].status = status as OrderStatus;
      if (trackingNumber !== undefined) db.orders[idx].trackingNumber = trackingNumber;
      writeDb(db);
      return NextResponse.json({ success: true, order: db.orders[idx] });
    }

    if (action === "delete_order") {
      const { orderId } = body;
      db.orders = db.orders.filter((o) => o.id !== orderId);
      writeDb(db);
      return NextResponse.json({ success: true });
    }

    if (action === "save_product") {
      const prod: Partial<Product> = body.product;
      if (!prod || !prod.name) {
        return NextResponse.json({ error: "Ürün adı zorunludur." }, { status: 400 });
      }
      const price = Number(prod.price) || 0;
      const oldPrice = Number(prod.oldPrice) || price + 1500;
      const discountPercent = Math.max(
        5,
        Math.min(80, Math.round(((oldPrice - price) / oldPrice) * 100))
      );

      if (prod.id) {
        const idx = db.products.findIndex((p) => p.id === Number(prod.id));
        if (idx !== -1) {
          db.products[idx] = {
            ...db.products[idx],
            name: prod.name,
            price,
            oldPrice,
            discountPercent,
            stock: Number(prod.stock ?? db.products[idx].stock),
            category: prod.category || db.products[idx].category,
            categorySlug: prod.categorySlug || db.products[idx].categorySlug,
            image: prod.image || db.products[idx].image,
            shortDescription: prod.shortDescription || db.products[idx].shortDescription,
            isBestseller: Boolean(prod.isBestseller),
            isSuperDeal: Boolean(prod.isSuperDeal),
          };
          writeDb(db);
          return NextResponse.json({ success: true, product: db.products[idx] });
        }
      }

      const maxId = db.products.reduce((m, p) => Math.max(m, p.id), 0);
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

      db.products.unshift(newProduct);
      writeDb(db);
      return NextResponse.json({ success: true, product: newProduct });
    }

    if (action === "delete_product") {
      const { productId } = body;
      db.products = db.products.filter((p) => p.id !== Number(productId));
      writeDb(db);
      return NextResponse.json({ success: true });
    }

    if (action === "save_coupon") {
      const { code, type, value, minOrder, description } = body.coupon;
      const cleanCode = (code || "").trim().toUpperCase();
      if (!cleanCode) {
        return NextResponse.json({ error: "Kupon kodu gerekli." }, { status: 400 });
      }
      db.coupons = db.coupons.filter((c) => c.code.toUpperCase() !== cleanCode);
      db.coupons.unshift({
        code: cleanCode,
        type: type === "percent" ? "percent" : "fixed",
        value: Number(value) || 100,
        minOrder: Number(minOrder) || 0,
        active: true,
        description: description || `${value} İndirim Kuponu`,
      });
      writeDb(db);
      return NextResponse.json({ success: true, coupons: db.coupons });
    }

    if (action === "delete_coupon") {
      const { code } = body;
      db.coupons = db.coupons.filter((c) => c.code !== code);
      writeDb(db);
      return NextResponse.json({ success: true, coupons: db.coupons });
    }

    if (action === "save_settings") {
      const incomingSmtp = body.settings?.smtp || {};
      const incomingWa = body.settings?.whatsappApi || {};
      const nextSmtpPass =
        typeof incomingSmtp.pass === "string" && incomingSmtp.pass.trim() !== ""
          ? incomingSmtp.pass
          : db.settings.smtp?.pass ?? "";
      const nextWaToken =
        typeof incomingWa.apiTokenInstance === "string" && incomingWa.apiTokenInstance.trim() !== ""
          ? incomingWa.apiTokenInstance
          : db.settings.whatsappApi?.apiTokenInstance ?? "";

      db.settings = {
        ...db.settings,
        ...body.settings,
        smtp: {
          ...db.settings.smtp,
          ...incomingSmtp,
          pass: nextSmtpPass,
        },
        whatsappApi: {
          enabled: false,
          apiUrl: "https://7107.api.greenapi.com",
          idInstance: "",
          notifyCustomer: true,
          notifyAdmin: true,
          adminPhone: db.settings.whatsapp || "902168251087",
          ...(db.settings.whatsappApi || {}),
          ...incomingWa,
          apiTokenInstance: nextWaToken,
        },
      };
      writeDb(db);
      return NextResponse.json({ success: true, settings: maskAdminSettings(db.settings) });
    }

    if (action === "test_whatsapp") {
      const wa = resolveWhatsAppConfig(db.settings);
      const targetPhone = String(body.phone || wa.adminPhone || db.settings.whatsapp || "").trim();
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
      const idx = db.orders.findIndex((o) => o.id === orderId);
      if (idx === -1) {
        return NextResponse.json({ error: "Sipariş bulunamadı." }, { status: 404 });
      }
      const res = await sendOrderEmail(db.orders[idx], db.settings);
      db.orders[idx].mailSent = res.sent;
      db.orders[idx].mailTo = res.to;
      db.orders[idx].mailError = res.error || "";
      db.orders[idx].mailPreviewHtml = res.html;
      writeDb(db);
      return NextResponse.json({
        success: res.sent,
        order: db.orders[idx],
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
      const filePath = path.join(process.cwd(), "data", "contact-logs", `${id}.json`);
      if (fs.existsSync(filePath)) {
        fs.unlinkSync(filePath);
      }
      return NextResponse.json({ success: true });
    }

    if (action === "test_smtp") {
      const dummyOrder = db.orders[0];
      if (!dummyOrder) {
        return NextResponse.json({ error: "Örnek sipariş bulunamadı." }, { status: 400 });
      }
      const res = await sendOrderEmail(dummyOrder, db.settings);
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
