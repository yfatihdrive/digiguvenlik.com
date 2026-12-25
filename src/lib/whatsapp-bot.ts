import { SITE_CONFIG } from "@/config/site";
import { formatPrice } from "./db";
import { sendOrderEmail } from "./mailer";
import { calculateSecondItemDiscount } from "./promo";
import {
  deductProductStockAsync,
  getProductsAsync,
  getSettingsAsync,
  getWhatsappSessionAsync,
  insertOrderAsync,
  saveWhatsappSessionAsync,
} from "./store";
import { normalizeTurkish } from "./text";
import type {
  Order,
  OrderItem,
  Product,
  SiteSettings,
  WhatsappBotSession,
} from "./types";
import {
  buildAdminOrderWhatsAppText,
  buildCustomerOrderWhatsAppText,
  parseAdminPhones,
  sendGreenApiMessage,
} from "./whatsapp";

const SESSION_TTL_MS = 6 * 60 * 60 * 1000;
const HANDOFF_TTL_MS = 2 * 60 * 60 * 1000;

const STOP_WORDS = new Set([
  "ve",
  "ile",
  "icin",
  "bir",
  "bu",
  "su",
  "var",
  "mi",
  "mu",
  "ne",
  "kadar",
  "fiyat",
  "fiyati",
  "nedir",
  "nasil",
  "istiyorum",
  "almak",
  "siparis",
  "vermek",
  "merhaba",
  "selam",
  "slm",
  "iyi",
  "gunler",
  "aksamlar",
  "urun",
  "cihaz",
  "cihazi",
  "bilgi",
  "hakkinda",
  "adet",
  "tane",
  "lutfen",
  "bana",
  "oner",
  "tavsiye",
]);

function createEmptySession(chatId: string): WhatsappBotSession {
  return {
    chatId,
    stage: "idle",
    lastSuggestedProductIds: [],
    draftItems: [],
    history: [],
    processedMessageIds: [],
    updatedAt: new Date().toISOString(),
  };
}

function appendHistory(
  session: WhatsappBotSession,
  role: "user" | "assistant",
  text: string
): void {
  session.history.push({ role, text: text.slice(0, 600) });
  if (session.history.length > 16) {
    session.history = session.history.slice(-16);
  }
}

export function searchCatalogProducts(
  products: Product[],
  query: string,
  limit = 5
): Product[] {
  const norm = normalizeTurkish(query);
  const tokens = norm
    .split(/[^a-z0-9]+/)
    .filter((t) => t.length >= 2 && !STOP_WORDS.has(t));

  if (tokens.length === 0) return [];

  const scored = products
    .filter((p) => p.stock > 0)
    .map((p) => {
      const normName = normalizeTurkish(p.name);
      const normCat = normalizeTurkish(p.category);
      const normExtra = normalizeTurkish(`${p.sku} ${p.shortDescription}`);
      let score = 0;
      for (const tk of tokens) {
        if (normName.includes(tk)) score += 5;
        else if (normCat.includes(tk)) score += 3;
        else if (normExtra.includes(tk)) score += 1;
      }
      if (p.isBestseller && score > 0) score += 1;
      return { p, score };
    })
    .filter((x) => x.score > 0)
    .sort((a, b) => b.score - a.score);

  return scored.slice(0, limit).map((x) => x.p);
}

export function getAiProviderInfo(): {
  hasAiKey: boolean;
  provider: "openrouter" | "gemini" | "fallback";
} {
  if ((process.env.OPENROUTER_API_KEY || "").trim()) {
    return { hasAiKey: true, provider: "openrouter" };
  }
  if ((process.env.GEMINI_API_KEY || "").trim()) {
    return { hasAiKey: true, provider: "gemini" };
  }
  return { hasAiKey: false, provider: "fallback" };
}

async function generateAiAnswer(
  userText: string,
  history: { role: "user" | "assistant"; text: string }[],
  matchedProducts: Product[],
  settings: SiteSettings
): Promise<string | null> {
  const openRouterKey = (process.env.OPENROUTER_API_KEY || "").trim();
  const geminiKey = (process.env.GEMINI_API_KEY || "").trim();
  if (!openRouterKey && !geminiKey) return null;

  const siteUrl = SITE_CONFIG.url.replace(/\/+$/, "");
  const havaleRate = Number(settings.havaleDiscountRate || 10);
  const catalogContext =
    matchedProducts.length > 0
      ? matchedProducts
          .map(
            (p, idx) =>
              `${idx + 1}) ${p.name} | Fiyat: ${formatPrice(p.price)} TL | Stok: ${p.stock} adet | Açıklama: ${p.shortDescription} | Link: ${siteUrl}/urun/${p.slug}`
          )
          .join("\n")
      : "Doğrudan eşleşen ürün bulunamadı. Müşteriden aradığı ürün türünü (ör. ses kayıt cihazı, wifi gizli kamera, gps takip, akıllı saat kamera) netleştirmesini iste.";

  const systemPrompt = [
    `Sen ${settings.siteName || SITE_CONFIG.name} (${SITE_CONFIG.domain}) WhatsApp müşteri danışmanı ve sipariş asistanısın.`,
    "Kurallar:",
    "1) Sadece Türkçe, samimi, net ve WhatsApp uyumlu kısa yanıt ver (en fazla 4-5 cümle).",
    "2) Sadece aşağıda verilen gerçek katalog ürünlerini, fiyatlarını, stoklarını ve linklerini kullan. ASLA katalog dışı fiyat, özellik veya ürün uydurma.",
    `3) Kargo tüm Türkiye'ye ücretsizdir (gizli/kapalı paket). Kapıda Nakit, Kapıda Kredi Kartı ve %${havaleRate} indirimli Havale/EFT ödeme seçenekleri vardır.`,
    "4) Listelenen bir ürünü sipariş etmek isterse müşteriye ürün numarasını (1, 2, 3...) veya 'sipariş vermek istiyorum' yazabileceğini belirt.",
    "5) Canlı yetkili isterse 'temsilci' yazabileceğini söyle.",
    "",
    "Eşleşen Güncel Katalog Ürünleri:",
    catalogContext,
  ].join("\n");

  const recentHistory = history.slice(-6);
  const controller = new AbortController();
  const timer = setTimeout(() => controller.abort(), 12000);

  try {
    if (openRouterKey) {
      const configured = (process.env.WHATSAPP_AI_MODEL || "").trim();
      const candidates = Array.from(
        new Set(
          [
            configured,
            "google/gemini-3.5-flash-lite",
            "google/gemini-3.5-flash",
          ].filter(Boolean)
        )
      );
      const messages = [
        { role: "system", content: systemPrompt },
        ...recentHistory.map((h) => ({ role: h.role, content: h.text })),
        { role: "user", content: userText },
      ];
      for (const model of candidates) {
        const res = await fetch("https://openrouter.ai/api/v1/chat/completions", {
          method: "POST",
          headers: {
            "Content-Type": "application/json",
            Authorization: `Bearer ${openRouterKey}`,
            "HTTP-Referer": siteUrl,
            "X-Title": "Digi Guvenlik",
          },
          body: JSON.stringify({ model, messages, temperature: 0.3, max_tokens: 450 }),
          signal: controller.signal,
        });
        if (!res.ok) {
          console.error(`WhatsApp AI OpenRouter error (${model}): HTTP ${res.status}`);
          continue;
        }
        const data = (await res.json()) as {
          choices?: { message?: { content?: string } }[];
        };
        const text = data.choices?.[0]?.message?.content?.trim();
        if (text) return text;
      }
      return null;
    }

    const rawModel =
      (process.env.WHATSAPP_AI_MODEL || "").trim() || "gemini-3.5-flash-lite";
    const model = rawModel.replace(/^google\//, "");
    const contents = [
      ...recentHistory.map((h) => ({
        role: h.role === "assistant" ? "model" : "user",
        parts: [{ text: h.text }],
      })),
      { role: "user", parts: [{ text: userText }] },
    ];
    const res = await fetch(
      `https://generativelanguage.googleapis.com/v1beta/models/${encodeURIComponent(model)}:generateContent?key=${encodeURIComponent(geminiKey)}`,
      {
        method: "POST",
        headers: { "Content-Type": "application/json" },
        body: JSON.stringify({
          systemInstruction: { parts: [{ text: systemPrompt }] },
          contents,
          generationConfig: { temperature: 0.3, maxOutputTokens: 450 },
        }),
        signal: controller.signal,
      }
    );
    if (!res.ok) return null;
    const data = (await res.json()) as {
      candidates?: { content?: { parts?: { text?: string }[] } }[];
    };
    const text = data.candidates?.[0]?.content?.parts?.[0]?.text?.trim();
    return text || null;
  } catch {
    return null;
  } finally {
    clearTimeout(timer);
  }
}

function formatFallbackProductList(
  products: Product[],
  settings: SiteSettings
): string {
  const siteUrl = SITE_CONFIG.url.replace(/\/+$/, "");
  const havaleRate = Number(settings.havaleDiscountRate || 10);
  const lines = products.map(
    (p, idx) =>
      `${idx + 1}️⃣ *${p.name}*\n💰 *${formatPrice(p.price)} TL* (Ücretsiz Kargo • Stokta Var)\n🔗 ${siteUrl}/urun/${p.slug}`
  );
  return (
    `Talebinize uygun stoktaki ürünlerimiz:\n\n` +
    lines.join("\n\n") +
    `\n\n💳 *Ödeme:* Kapıda Nakit, Kapıda Kredi Kartı veya %${havaleRate} indirimli Havale/EFT.\n` +
    `🛒 Sipariş vermek için ürün numarasını (*1*, *2* veya *3*) yazabilirsiniz.`
  );
}

function parseQuantity(text: string): number {
  const m = normalizeTurkish(text).match(/\b(\d{1,2})\s*(?:adet|tane)\b/);
  if (!m) return 1;
  const n = Number(m[1]);
  if (!Number.isFinite(n) || n < 1) return 1;
  return Math.min(20, n);
}

function formatDisplayPhone(rawPhone: string): string {
  const digits = rawPhone.replace(/\D/g, "");
  if (digits.startsWith("90") && digits.length === 12) {
    return `0${digits.slice(2)}`;
  }
  return digits || rawPhone;
}

function computeDraftTotals(
  items: { product: Product; quantity: number }[],
  paymentMethod: Order["paymentMethod"],
  settings: SiteSettings
): {
  orderItems: OrderItem[];
  subtotal: number;
  secondItemDiscount: number;
  havaleDiscount: number;
  totalAmount: number;
} {
  let subtotal = 0;
  const orderItems: OrderItem[] = items.map(({ product, quantity }) => {
    subtotal += product.price * quantity;
    return {
      productId: product.id,
      name: product.name,
      slug: product.slug,
      price: product.price,
      quantity,
      image: product.image,
    };
  });

  const secondItemDiscount = calculateSecondItemDiscount(orderItems);
  const afterPromo = Math.max(0, subtotal - secondItemDiscount);
  const havaleRate = Number(settings.havaleDiscountRate || 10);
  const havaleDiscount =
    paymentMethod === "Havale - EFT"
      ? Math.round((afterPromo * havaleRate) / 100)
      : 0;
  const totalAmount = Math.max(0, afterPromo - havaleDiscount);

  return {
    orderItems,
    subtotal,
    secondItemDiscount,
    havaleDiscount,
    totalAmount,
  };
}

async function notifyAdminsHandoff(
  settings: SiteSettings,
  senderPhone: string,
  lastText: string
): Promise<void> {
  const wa = settings.whatsappApi;
  if (!wa?.apiUrl || !wa.idInstance || !wa.apiTokenInstance) return;
  const adminPhones = parseAdminPhones(wa.adminPhone || settings.whatsapp || "");
  if (adminPhones.length === 0) return;

  const msg =
    `🙋 *CANLI TEMSİLCİ TALEBİ*\n` +
    `📞 *Müşteri:* ${formatDisplayPhone(senderPhone)}\n` +
    `💬 *Son Mesaj:* ${lastText.slice(0, 300)}\n\n` +
    `Müşteri canlı temsilci ile görüşmek istiyor.`;

  await Promise.all(
    adminPhones.map((phone) =>
      sendGreenApiMessage(
        wa.apiUrl,
        wa.idInstance,
        wa.apiTokenInstance,
        phone,
        msg
      )
    )
  );
}

export async function processIncomingWhatsappMessage(input: {
  chatId: string;
  senderPhone: string;
  text: string;
  messageId?: string;
  senderName?: string;
}): Promise<{ replyText: string | null; ignored?: string }> {
  const chatId = (input.chatId || "").trim();
  const text = (input.text || "").trim();
  const messageId = (input.messageId || "").trim();

  if (
    !chatId ||
    chatId.endsWith("@g.us") ||
    chatId === "status@broadcast" ||
    !text
  ) {
    return { replyText: null, ignored: "non_private_or_empty" };
  }

  let session = await getWhatsappSessionAsync(chatId);
  const isExpired =
    session &&
    Date.now() - new Date(session.updatedAt).getTime() > SESSION_TTL_MS;
  if (!session || isExpired) {
    session = createEmptySession(chatId);
  }

  if (messageId) {
    if (session.processedMessageIds.includes(messageId)) {
      return { replyText: null, ignored: "duplicate_message" };
    }
    session.processedMessageIds.push(messageId);
    if (session.processedMessageIds.length > 30) {
      session.processedMessageIds = session.processedMessageIds.slice(-30);
    }
  }

  const norm = normalizeTurkish(text);
  const [settings, products] = await Promise.all([
    getSettingsAsync(),
    getProductsAsync(),
  ]);

  const saveAndReturn = async (replyText: string | null, ignored?: string) => {
    if (replyText) {
      appendHistory(session!, "user", text);
      appendHistory(session!, "assistant", replyText);
    }
    session!.updatedAt = new Date().toISOString();
    await saveWhatsappSessionAsync(chatId, session!);
    return { replyText, ignored };
  };

  // Handoff mode check
  if (
    session.stage === "handoff" &&
    session.handoffUntil &&
    session.handoffUntil > Date.now()
  ) {
    if (/\b(bot|asistan|devam|menu)\b/.test(norm)) {
      session = {
        ...createEmptySession(chatId),
        processedMessageIds: session.processedMessageIds,
      };
      return saveAndReturn(
        "Tekrar merhaba! 👋 Yapay zekâ asistanımız yeniden aktif. Size hangi ürün veya sipariş konusunda yardımcı olabilirim?"
      );
    }
    session.updatedAt = new Date().toISOString();
    await saveWhatsappSessionAsync(chatId, session);
    return { replyText: null, ignored: "handoff_active" };
  }

  // Request live representative handoff
  if (/\b(temsilci|yetkili|canli destek|insan|bagla)\b/.test(norm)) {
    session.stage = "handoff";
    session.handoffUntil = Date.now() + HANDOFF_TTL_MS;
    await notifyAdminsHandoff(settings, input.senderPhone || chatId, text);
    return saveAndReturn(
      "Talebinizi müşteri temsilcimize ilettim, en kısa sürede size bu sohbet üzerinden dönüş yapılacaktır. 🙏\n\n_(Tekrar otomatik asistana dönmek isterseniz *asistan* yazabilirsiniz.)_"
    );
  }

  // Cancel active order flow
  if (
    session.stage !== "idle" &&
    /^(iptal|vazgec|sifirla|basa don)\b/.test(norm)
  ) {
    session.stage = "idle";
    session.draftItems = [];
    session.customerFirstName = undefined;
    session.customerLastName = undefined;
    session.customerCity = undefined;
    session.customerDistrict = undefined;
    session.customerAddress = undefined;
    session.paymentMethod = undefined;
    return saveAndReturn(
      "Sipariş işleminiz iptal edildi. Başka bir ürün incelemek veya soru sormak isterseniz yazabilirsiniz. 😊"
    );
  }

  // ---------------- State Machine ----------------

  if (session.stage === "awaiting_name") {
    const cleanName = text.replace(/\s+/g, " ").trim();
    const parts = cleanName.split(" ").filter(Boolean);
    if (parts.length < 2 || cleanName.length < 4) {
      return saveAndReturn(
        "Lütfen teslim alacak kişinin *Ad ve Soyad* bilgisini birlikte yazın (Örn: *Ahmet Yılmaz*).\n_(İptal için *iptal* yazabilirsiniz.)_"
      );
    }
    session.customerFirstName = parts.slice(0, -1).join(" ").slice(0, 60);
    session.customerLastName = parts[parts.length - 1].slice(0, 60);
    session.stage = "awaiting_city_district";
    return saveAndReturn(
      `Teşekkürler *${session.customerFirstName} ${session.customerLastName}*.\n\nLütfen teslimat yapılacak *İl / İlçe* bilgisini yazın (Örn: *İstanbul / Kadıköy*).`
    );
  }

  if (session.stage === "awaiting_city_district") {
    let parts = text
      .split(/[/,\-]+/)
      .map((s) => s.trim())
      .filter(Boolean);
    if (parts.length < 2) {
      parts = text.split(/\s+/).filter(Boolean);
    }
    if (parts.length < 2) {
      return saveAndReturn(
        "Lütfen *İl ve İlçe* bilgisini birlikte yazın (Örn: *Ankara / Çankaya*)."
      );
    }
    session.customerCity = parts[0].slice(0, 60);
    session.customerDistrict = parts.slice(1).join(" ").slice(0, 60);
    session.stage = "awaiting_address";
    return saveAndReturn(
      `📍 *${session.customerCity} / ${session.customerDistrict}* kaydedildi.\n\nŞimdi lütfen *Açık Teslimat Adresinizi* yazın (Mahalle, sokak, bina ve daire no).`
    );
  }

  if (session.stage === "awaiting_address") {
    if (text.length < 10) {
      return saveAndReturn(
        "Lütfen kargonun sorunsuz ulaşması için mahalle, sokak ve bina/daire numarasını içeren *açık adresinizi* biraz daha detaylı yazın."
      );
    }
    session.customerAddress = text.slice(0, 400);
    session.stage = "awaiting_payment";
    const havaleRate = Number(settings.havaleDiscountRate || 10);
    return saveAndReturn(
      "Son adım olarak *Ödeme Yönteminizi* seçin (numarasını yazabilirsiniz):\n\n" +
        "1️⃣ Kapıda Nakit\n" +
        "2️⃣ Kapıda Kredi Kartı\n" +
        `3️⃣ Havale / EFT (*%${havaleRate} İndirimli*)`
    );
  }

  if (session.stage === "awaiting_payment") {
    let paymentMethod: Order["paymentMethod"] | null = null;
    if (norm === "1" || norm.includes("nakit")) {
      paymentMethod = "Kapıda Nakit";
    } else if (norm === "2" || norm.includes("kart")) {
      paymentMethod = "Kapıda Kredi Kartı";
    } else if (
      norm === "3" ||
      norm.includes("havale") ||
      norm.includes("eft")
    ) {
      paymentMethod = "Havale - EFT";
    }

    if (!paymentMethod) {
      return saveAndReturn(
        "Lütfen ödeme yöntemini *1* (Kapıda Nakit), *2* (Kapıda Kredi Kartı) veya *3* (Havale/EFT) şeklinde yazın."
      );
    }

    const liveItems: { product: Product; quantity: number }[] = [];
    for (const di of session.draftItems) {
      const p = products.find((item) => item.id === di.productId);
      if (!p || p.stock < di.quantity) {
        session.stage = "idle";
        session.draftItems = [];
        return saveAndReturn(
          `Üzgünüz, seçtiğiniz ürün (${di.name}) için yeterli stok kalmadı. Başka bir ürün için yazabilirsiniz.`
        );
      }
      liveItems.push({ product: p, quantity: di.quantity });
    }

    session.paymentMethod = paymentMethod;
    session.stage = "awaiting_confirm";

    const totals = computeDraftTotals(liveItems, paymentMethod, settings);
    const itemsList = totals.orderItems
      .map(
        (i) =>
          `• ${i.name} (${i.quantity} Adet) — ${formatPrice(i.price * i.quantity)} TL`
      )
      .join("\n");

    const discountLines: string[] = [];
    if (totals.secondItemDiscount > 0) {
      discountLines.push(
        `🏷️ *2. Ürün İndirimi:* -${formatPrice(totals.secondItemDiscount)} TL`
      );
    }
    if (totals.havaleDiscount > 0) {
      discountLines.push(
        `🏦 *Havale/EFT İndirimi:* -${formatPrice(totals.havaleDiscount)} TL`
      );
    }

    return saveAndReturn(
      `📋 *Sipariş Özeti (Onay Bekliyor)*\n\n` +
        `${itemsList}\n` +
        (discountLines.length > 0 ? `${discountLines.join("\n")}\n` : "") +
        `💰 *Toplam Tutar:* *${formatPrice(totals.totalAmount)} TL* (Ücretsiz Kargo)\n` +
        `💳 *Ödeme:* ${paymentMethod}\n\n` +
        `👤 *Alıcı:* ${session.customerFirstName} ${session.customerLastName}\n` +
        `📍 *İl / İlçe:* ${session.customerCity} / ${session.customerDistrict}\n` +
        `🏠 *Adres:* ${session.customerAddress}\n\n` +
        `Onaylıyorsanız *ONAY*, iptal etmek için *İPTAL* yazın.`
    );
  }

  if (session.stage === "awaiting_confirm") {
    if (!/^(onay|onayliyorum|evet|tamam|olur|ok)\b/.test(norm)) {
      return saveAndReturn(
        "Siparişinizi tamamlamak için lütfen *ONAY*, vazgeçmek için *İPTAL* yazın."
      );
    }

    const liveItems: { product: Product; quantity: number }[] = [];
    for (const di of session.draftItems) {
      const p = products.find((item) => item.id === di.productId);
      if (!p || p.stock < di.quantity) {
        session.stage = "idle";
        session.draftItems = [];
        return saveAndReturn(
          `Üzgünüz, *${di.name}* ürününün stoğu tükendiği için sipariş oluşturulamadı. Başka bir ürün önerebilirim.`
        );
      }
      liveItems.push({ product: p, quantity: di.quantity });
    }

    const paymentMethod = session.paymentMethod || "Kapıda Nakit";
    const totals = computeDraftTotals(liveItems, paymentMethod, settings);
    const randomNum = Math.floor(100000 + Math.random() * 900000);
    const orderId = `DGV-${randomNum}`;
    const customerPhone = formatDisplayPhone(input.senderPhone || chatId);

    const newOrder: Order = {
      id: orderId,
      orderType: "quick_order",
      userId: null,
      customerFirstName: session.customerFirstName || "Müşteri",
      customerLastName: session.customerLastName || "",
      customerPhone,
      customerEmail: "",
      customerCity: session.customerCity || "",
      customerDistrict: session.customerDistrict || "",
      customerAddress: session.customerAddress || "",
      items: totals.orderItems,
      subtotal: totals.subtotal,
      couponCode: totals.secondItemDiscount > 0 ? "2.URUN%20" : "",
      couponDiscount: totals.secondItemDiscount,
      havaleDiscount: totals.havaleDiscount,
      totalAmount: totals.totalAmount,
      paymentMethod,
      notes: "WhatsApp AI Bot siparişi",
      status: "Yeni Sipariş",
      trackingNumber: "",
      mailSent: false,
      whatsappSent: true,
      createdAt: new Date().toISOString(),
    };

    const mailRes = await sendOrderEmail(newOrder, settings);
    newOrder.mailSent = mailRes.sent;
    newOrder.mailPreviewHtml = mailRes.html;

    const stockDeductions = liveItems.map(({ product, quantity }) => ({
      productId: product.id,
      qty: quantity,
    }));

    await Promise.all([
      insertOrderAsync(newOrder),
      deductProductStockAsync(stockDeductions),
    ]);

    // Notify admin phones (replyText itself serves as customer confirmation)
    const wa = settings.whatsappApi;
    if (wa?.enabled && wa.notifyAdmin && wa.apiUrl && wa.idInstance && wa.apiTokenInstance) {
      const adminPhones = parseAdminPhones(wa.adminPhone || settings.whatsapp || "");
      if (adminPhones.length > 0) {
        const adminText = buildAdminOrderWhatsAppText(newOrder, settings);
        await Promise.all(
          adminPhones.map((phone) =>
            sendGreenApiMessage(
              wa.apiUrl,
              wa.idInstance,
              wa.apiTokenInstance,
              phone,
              adminText
            )
          )
        );
      }
    }

    session.stage = "idle";
    session.draftItems = [];
    session.customerFirstName = undefined;
    session.customerLastName = undefined;
    session.customerCity = undefined;
    session.customerDistrict = undefined;
    session.customerAddress = undefined;
    session.paymentMethod = undefined;

    return saveAndReturn(buildCustomerOrderWhatsAppText(newOrder, settings));
  }

  // ---------------- Idle Stage (Q&A + Order Start) ----------------

  // 1) Selecting a suggested product by number (1..5)
  const digitMatch = norm.match(/^([1-5])(?:\s*(?:adet|tane|numara)?)?$/);
  if (digitMatch && session.lastSuggestedProductIds.length > 0) {
    const idx = Number(digitMatch[1]) - 1;
    const prodId = session.lastSuggestedProductIds[idx];
    const selected = products.find((p) => p.id === prodId && p.stock > 0);
    if (selected) {
      const qty = parseQuantity(text);
      session.draftItems = [
        {
          productId: selected.id,
          name: selected.name,
          slug: selected.slug,
          price: selected.price,
          quantity: qty,
          image: selected.image,
        },
      ];
      session.stage = "awaiting_name";
      return saveAndReturn(
        `Harika seçim! 🛒\n*${selected.name}* (${qty} Adet — *${formatPrice(
          selected.price * qty
        )} TL*, Ücretsiz Kargo)\n\nSiparişinizi hemen oluşturalım. Lütfen teslim alacak kişinin *Ad ve Soyadını* yazın.\n_(Vazgeçmek için *iptal* yazabilirsiniz.)_`
      );
    }
  }

  // 2) Explicit order intent with or without product match
  const wantsOrder = /\b(siparis|almak ist|satin al|siparis ver|alacagim)\b/.test(
    norm
  );
  const matched = searchCatalogProducts(products, text, 3);

  if (wantsOrder) {
    const targetProduct =
      matched[0] ||
      (session.lastSuggestedProductIds.length === 1
        ? products.find(
            (p) => p.id === session.lastSuggestedProductIds[0] && p.stock > 0
          )
        : undefined);

    if (targetProduct) {
      const qty = parseQuantity(text);
      session.draftItems = [
        {
          productId: targetProduct.id,
          name: targetProduct.name,
          slug: targetProduct.slug,
          price: targetProduct.price,
          quantity: qty,
          image: targetProduct.image,
        },
      ];
      session.stage = "awaiting_name";
      return saveAndReturn(
        `Harika! 🛒 *${targetProduct.name}* (${qty} Adet — *${formatPrice(
          targetProduct.price * qty
        )} TL*, Ücretsiz Kargo) için sipariş başlatıyorum.\n\nLütfen teslim alacak kişinin *Ad ve Soyadını* yazın.\n_(İptal için *iptal* yazabilirsiniz.)_`
      );
    }

    const candidates =
      session.lastSuggestedProductIds.length > 0
        ? session.lastSuggestedProductIds
            .map((id) => products.find((p) => p.id === id && p.stock > 0))
            .filter((p): p is Product => Boolean(p))
            .slice(0, 3)
        : products.filter((p) => p.isBestseller && p.stock > 0).slice(0, 3);

    session.lastSuggestedProductIds = candidates.map((p) => p.id);
    return saveAndReturn(
      `Siparişiniz için hangi ürünü tercih edersiniz?\n\n` +
        candidates
          .map(
            (p, idx) =>
              `${idx + 1}️⃣ *${p.name}* — *${formatPrice(p.price)} TL*`
          )
          .join("\n") +
        `\n\nSeçmek için ürün numarasını (*1*, *2* veya *3*) ya da istediğiniz ürün adını yazabilirsiniz.`
    );
  }

  // 3) Greeting without product keywords
  if (
    /^(merhaba|selam|slm|iyi gunler|iyi aksamlar|gunaydin|hey|hi)\b/.test(
      norm
    ) &&
    matched.length === 0
  ) {
    const featured = products
      .filter((p) => p.isBestseller && p.stock > 0)
      .slice(0, 3);
    session.lastSuggestedProductIds = featured.map((p) => p.id);
    return saveAndReturn(
      `Merhaba! 👋 *${settings.siteName || SITE_CONFIG.name}* WhatsApp Asistanına hoş geldiniz.\n\n` +
        `Stoktaki ${products.filter((p) => p.stock > 0).length} ürünümüz hakkında fiyat sorabilir, teknik bilgi alabilir veya doğrudan buradan kapıda ödemeli sipariş verebilirsiniz.\n\n` +
        `Öne çıkan ürünlerimiz:\n` +
        featured
          .map(
            (p, i) => `${i + 1}️⃣ ${p.name} — *${formatPrice(p.price)} TL*`
          )
          .join("\n") +
        `\n\nAradığınız ürünü yazın veya sipariş için *1*, *2*, *3* yazın.`
    );
  }

  // 4) AI Q&A grounded in matched catalog products (with deterministic fallback)
  const fallbackPool =
    matched.length > 0
      ? matched
      : products.filter((p) => p.isBestseller && p.stock > 0).slice(0, 3);

  session.lastSuggestedProductIds = fallbackPool.map((p) => p.id);

  const aiReply = await generateAiAnswer(
    text,
    session.history,
    matched,
    settings
  );

  if (aiReply) {
    return saveAndReturn(aiReply);
  }

  if (matched.length > 0) {
    return saveAndReturn(formatFallbackProductList(matched, settings));
  }

  return saveAndReturn(
    `Aradığınız ürünü tam olarak eşleştiremedim. 😊 Hangi kategoriyle ilgileniyorsunuz?\n` +
      `• *Ses kayıt cihazı* / *Uzaktan dinleme*\n` +
      `• *WiFi gizli kamera* / *Saat kamera*\n` +
      `• *GPS araç takip cihazı*\n\n` +
      `Dilerseniz *temsilci* yazarak canlı ekibimize bağlanabilirsiniz.`
  );
}
