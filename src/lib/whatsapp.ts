import { Order, SiteSettings } from "./types";
import { formatPrice } from "./db";

export function formatWhatsAppChatId(phone: string): string | null {
  const digits = (phone || "").replace(/\D/g, "");
  if (digits.length < 10) return null;
  let normalized = digits;
  if (normalized.startsWith("0")) {
    normalized = "9" + normalized;
  } else if (!normalized.startsWith("90") && normalized.length === 10) {
    normalized = "90" + normalized;
  }
  return `${normalized}@c.us`;
}

export async function sendGreenApiMessage(
  apiUrl: string,
  idInstance: string,
  apiTokenInstance: string,
  phone: string,
  message: string
): Promise<{ sent: boolean; error?: string }> {
  const chatId = formatWhatsAppChatId(phone);
  if (!chatId) {
    return { sent: false, error: "Geçersiz telefon numarası." };
  }
  const baseUrl = apiUrl.replace(/\/+$/, "");
  const endpoint = `${baseUrl}/waInstance${idInstance}/sendMessage/${apiTokenInstance}`;

  try {
    const controller = new AbortController();
    const timer = setTimeout(() => controller.abort(), 8000);
    const res = await fetch(endpoint, {
      method: "POST",
      headers: { "Content-Type": "application/json" },
      body: JSON.stringify({ chatId, message }),
      signal: controller.signal,
    });
    clearTimeout(timer);

    if (!res.ok) {
      const txt = await res.text().catch(() => "");
      return {
        sent: false,
        error: `Green-API hata (${res.status}): ${txt.slice(0, 160)}`,
      };
    }
    return { sent: true };
  } catch (err: unknown) {
    return {
      sent: false,
      error: err instanceof Error ? err.message : String(err),
    };
  }
}

export function buildCustomerOrderWhatsAppText(order: Order, settings: SiteSettings): string {
  const itemsText = order.items
    .map(
      (i) =>
        `• ${i.name} (${i.quantity} Adet) - ${formatPrice(i.price * i.quantity)} TL`
    )
    .join("\n");

  return (
    `✅ *Siparişiniz Başarıyla Alındı!*\n\n` +
    `Sayın *${order.customerFirstName} ${order.customerLastName}*,\n` +
    `*${settings.siteName}* üzerinden verdiğiniz *#${order.id}* numaralı siparişiniz sistemimize ulaşmıştır.\n\n` +
    `📦 *Sipariş Özeti:*\n${itemsText}\n\n` +
    `💳 *Ödeme Yöntemi:* ${order.paymentMethod}\n` +
    `💰 *Toplam Tutar:* ${formatPrice(order.totalAmount)} TL (Ücretsiz Kargo)\n` +
    `📍 *Teslimat:* ${order.customerCity} / ${order.customerDistrict}\n\n` +
    `Siparişiniz en kısa sürede hazırlanıp kargoya verilecektir. Bizi tercih ettiğiniz için teşekkür ederiz! 🙏`
  );
}

export function buildAdminOrderWhatsAppText(order: Order): string {
  const itemsText = order.items
    .map((i) => `• ${i.name} x ${i.quantity} (${formatPrice(i.price * i.quantity)} TL)`)
    .join("\n");

  return (
    `🔔 *YENİ SİPARİŞ #${order.id}*\n\n` +
    `👤 *Müşteri:* ${order.customerFirstName} ${order.customerLastName}\n` +
    `📞 *Telefon:* ${order.customerPhone}\n` +
    `📍 *İl / İlçe:* ${order.customerCity} / ${order.customerDistrict}\n` +
    `🏠 *Adres:* ${order.customerAddress}\n\n` +
    `📦 *Ürünler:*\n${itemsText}\n\n` +
    `💳 *Ödeme:* ${order.paymentMethod}\n` +
    `💰 *Toplam:* ${formatPrice(order.totalAmount)} TL` +
    (order.notes ? `\n📝 *Not:* ${order.notes}` : "")
  );
}

export function resolveWhatsAppConfig(settings: SiteSettings) {
  const wa = settings.whatsappApi;
  return {
    enabled: Boolean(wa?.enabled),
    apiUrl: process.env.WHATSAPP_API_URL?.trim() || wa?.apiUrl?.trim() || "",
    idInstance: process.env.WHATSAPP_API_ID_INSTANCE?.trim() || wa?.idInstance?.trim() || "",
    apiTokenInstance:
      process.env.WHATSAPP_API_TOKEN_INSTANCE?.trim() || wa?.apiTokenInstance?.trim() || "",
    notifyCustomer: wa?.notifyCustomer !== false,
    notifyAdmin: wa?.notifyAdmin !== false,
    adminPhone: (wa?.adminPhone || settings.whatsapp || "").trim(),
  };
}

export async function sendOrderWhatsApp(
  order: Order,
  settings: SiteSettings
): Promise<{ sent: boolean; error?: string }> {
  const wa = resolveWhatsAppConfig(settings);
  if (!wa.enabled) {
    return { sent: false, error: "Otomatik WhatsApp gönderimi pasif." };
  }
  const { apiUrl, idInstance, apiTokenInstance } = wa;

  if (!apiUrl || !idInstance || !apiTokenInstance) {
    return { sent: false, error: "Green-API bilgileri eksik." };
  }

  let customerSent = false;
  let lastError: string | undefined;

  if (wa.notifyCustomer && order.customerPhone) {
    const res = await sendGreenApiMessage(
      apiUrl,
      idInstance,
      apiTokenInstance,
      order.customerPhone,
      buildCustomerOrderWhatsAppText(order, settings)
    );
    customerSent = res.sent;
    if (!res.sent) lastError = res.error;
  }

  if (wa.notifyAdmin && wa.adminPhone) {
    await sendGreenApiMessage(
      apiUrl,
      idInstance,
      apiTokenInstance,
      wa.adminPhone,
      buildAdminOrderWhatsAppText(order)
    );
  }

  return { sent: customerSent, error: lastError };
}
