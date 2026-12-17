import crypto from "crypto";
import { NextRequest, NextResponse } from "next/server";
import { getSettingsAsync } from "@/lib/store";
import { sendGreenApiMessage } from "@/lib/whatsapp";
import {
  getAiProviderInfo,
  processIncomingWhatsappMessage,
} from "@/lib/whatsapp-bot";

export const maxDuration = 30;
export const dynamic = "force-dynamic";

function safeCompareSecret(provided: string, expected: string): boolean {
  const a = Buffer.from(provided, "utf8");
  const b = Buffer.from(expected, "utf8");
  if (a.length !== b.length) return false;
  return crypto.timingSafeEqual(a, b);
}

function isBotEnabled(): boolean {
  const v = (process.env.WHATSAPP_AI_ENABLED || "").trim().toLowerCase();
  return v === "true" || v === "1";
}

export async function GET() {
  const ai = getAiProviderInfo();
  return NextResponse.json({
    ok: true,
    enabled: isBotEnabled(),
    hasAiKey: ai.hasAiKey,
    aiProvider: ai.provider,
    webhookSecretConfigured: Boolean(
      (process.env.WHATSAPP_WEBHOOK_SECRET || "").trim()
    ),
  });
}

export async function POST(req: NextRequest) {
  if (!isBotEnabled()) {
    return NextResponse.json({ ok: true, ignored: "disabled" });
  }

  const expectedSecret = (process.env.WHATSAPP_WEBHOOK_SECRET || "").trim();
  if (process.env.NODE_ENV === "production" && !expectedSecret) {
    return NextResponse.json(
      { error: "WHATSAPP_WEBHOOK_SECRET tanımlı değil." },
      { status: 503 }
    );
  }

  if (expectedSecret) {
    const authHeader = req.headers.get("authorization") || "";
    const bearer = authHeader.toLowerCase().startsWith("bearer ")
      ? authHeader.slice(7).trim()
      : "";
    const headerSecret = (req.headers.get("x-webhook-secret") || "").trim();
    const querySecret = (
      new URL(req.url).searchParams.get("secret") || ""
    ).trim();
    const provided = headerSecret || bearer || querySecret;

    if (!provided || !safeCompareSecret(provided, expectedSecret)) {
      return NextResponse.json({ error: "Yetkisiz webhook isteği." }, { status: 401 });
    }
  }

  try {
    const body = (await req.json().catch(() => null)) as Record<
      string,
      unknown
    > | null;
    if (!body) {
      return NextResponse.json({ ok: true, ignored: "invalid_json" });
    }

    const typeWebhook = String(body.typeWebhook || "");
    if (typeWebhook !== "incomingMessageReceived") {
      return NextResponse.json({
        ok: true,
        ignored: typeWebhook || "unknown",
      });
    }

    const senderData = (body.senderData || {}) as Record<string, unknown>;
    const messageData = (body.messageData || {}) as Record<string, unknown>;
    const textMessageData = (messageData.textMessageData || {}) as Record<
      string,
      unknown
    >;
    const extendedTextMessageData = (messageData.extendedTextMessageData ||
      {}) as Record<string, unknown>;

    const chatId = String(senderData.chatId || "");
    const senderRaw = String(senderData.sender || chatId);
    const senderPhone = senderRaw.replace(/@.+$/, "");
    const senderName = String(senderData.senderName || "");
    const messageId = String(body.idMessage || "");
    const text = String(
      textMessageData.textMessage || extendedTextMessageData.text || ""
    );

    const result = await processIncomingWhatsappMessage({
      chatId,
      senderPhone,
      senderName,
      messageId,
      text,
    });

    if (result.replyText) {
      const settings = await getSettingsAsync();
      const wa = settings.whatsappApi;
      if (wa?.apiUrl && wa.idInstance && wa.apiTokenInstance) {
        await sendGreenApiMessage(
          wa.apiUrl,
          wa.idInstance,
          wa.apiTokenInstance,
          chatId.replace(/@c\.us$/, ""),
          result.replyText
        );
      }
    }

    return NextResponse.json({
      ok: true,
      replied: Boolean(result.replyText),
      ignored: result.ignored,
    });
  } catch (err) {
    console.error("WhatsApp webhook error:", err);
    return NextResponse.json(
      { error: "Webhook işlenirken hata oluştu." },
      { status: 500 }
    );
  }
}
