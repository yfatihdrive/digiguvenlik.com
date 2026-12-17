"use client";

import React, { useState, useRef, useEffect } from "react";
import Link from "next/link";
import { usePathname } from "next/navigation";
import {
  MessageCircle,
  X,
  Send,
  Phone,
  CheckCheck,
  Sparkles,
  ExternalLink,
  Headphones,
} from "lucide-react";

interface ChatProductCard {
  id: number;
  slug: string;
  name: string;
  category: string;
  price: number;
  oldPrice: number;
  image: string;
}

interface ChatMessage {
  id: string;
  sender: "bot" | "user";
  text: string;
  time: string;
  cards?: ChatProductCard[];
  waLink?: string;
  showWhatsAppCta?: boolean;
}

const BOT_WA_INTL = "902168251057";
const BOT_WA_DISPLAY = "0 216 825 10 57";

const QUICK_REPLIES = [
  "🔥 En çok satanlar",
  "🎙️ Uzaktan ses dinleme cihazı",
  "💳 Kapıda ödeme & kargo",
  "🎁 200 TL indirim kuponu",
  "🛒 Sipariş vermek istiyorum",
  "👨‍💼 Temsilciye bağlan",
];

function nowTime() {
  return new Date().toLocaleTimeString("tr-TR", {
    hour: "2-digit",
    minute: "2-digit",
  });
}

function formatTL(n: number) {
  return new Intl.NumberFormat("tr-TR", { maximumFractionDigits: 0 }).format(
    Math.round(n)
  );
}

export default function WhatsAppAiBot() {
  const pathname = usePathname();
  const [open, setOpen] = useState(false);
  const [input, setInput] = useState("");
  const [typing, setTyping] = useState(false);
  const [unread, setUnread] = useState(1);
  const [messages, setMessages] = useState<ChatMessage[]>([
    {
      id: "welcome-1",
      sender: "bot",
      text: `Merhaba! 👋 Ben Digi Güvenlik WhatsApp Yapay Zeka Asistanı.\n\nÜrünlerimiz, fiyatlar, kurulum, kapıda ödeme veya kargo hakkında her şeyi buradan sorabilirsiniz.\n\nSipariş vermek veya canlı temsilcimize bağlanmak isterseniz sizi hemen **${BOT_WA_DISPLAY}** WhatsApp hattımıza aktarabilirim.`,
      time: nowTime(),
    },
  ]);

  const scrollRef = useRef<HTMLDivElement>(null);

  useEffect(() => {
    if (scrollRef.current) {
      scrollRef.current.scrollTop = scrollRef.current.scrollHeight;
    }
  }, [messages, typing, open]);

  const currentSlug = pathname?.startsWith("/urun/")
    ? pathname.replace("/urun/", "").split("/")[0]
    : "";

  const sendMessage = async (textToSend?: string) => {
    const msg = (textToSend ?? input).trim();
    if (!msg || typing) return;

    setInput("");
    const userMsg: ChatMessage = {
      id: `u-${Date.now()}`,
      sender: "user",
      text: msg,
      time: nowTime(),
    };
    setMessages((prev) => [...prev, userMsg]);
    setTyping(true);

    try {
      const res = await fetch("/api/ai-chat", {
        method: "POST",
        headers: { "Content-Type": "application/json" },
        body: JSON.stringify({
          message: msg,
          currentSlug,
        }),
      });
      const data = await res.json();

      // Short natural typing delay for authentic WhatsApp feel
      await new Promise((r) => setTimeout(r, 420));

      const botMsg: ChatMessage = {
        id: `b-${Date.now()}`,
        sender: "bot",
        text:
          data.reply ||
          `Size yardımcı olmak için buradayım! Dilerseniz ${BOT_WA_DISPLAY} WhatsApp hattımızdan canlı temsilcimize bağlanabilirsiniz.`,
        time: nowTime(),
        cards: data.cards || [],
        waLink: data.waLink,
        showWhatsAppCta: data.showWhatsAppCta,
      };
      setMessages((prev) => [...prev, botMsg]);
    } catch {
      setMessages((prev) => [
        ...prev,
        {
          id: `err-${Date.now()}`,
          sender: "bot",
          text: `Bağlantıda kısa bir sorun oluştu. Doğrudan ${BOT_WA_DISPLAY} WhatsApp hattımızdan temsilcimize ulaşabilirsiniz.`,
          time: nowTime(),
          showWhatsAppCta: true,
          waLink: `https://wa.me/${BOT_WA_INTL}?text=${encodeURIComponent(msg)}`,
        },
      ]);
    } finally {
      setTyping(false);
    }
  };

  const renderFormattedText = (text: string) => {
    // Simple bold (**...**) and newline rendering
    return text.split("\n").map((line, i) => {
      const parts = line.split(/(\*\*[^*]+\*\*|`[^`]+`)/g);
      return (
        <p key={i} className={i > 0 ? "mt-1.5" : ""}>
          {parts.map((part, idx) => {
            if (part.startsWith("**") && part.endsWith("**")) {
              return (
                <strong key={idx} className="font-bold text-gray-900">
                  {part.slice(2, -2)}
                </strong>
              );
            }
            if (part.startsWith("`") && part.endsWith("`")) {
              return (
                <code
                  key={idx}
                  className="rounded bg-orange-100 px-1.5 py-0.5 font-mono font-bold text-[#FF6000]"
                >
                  {part.slice(1, -1)}
                </code>
              );
            }
            return <span key={idx}>{part}</span>;
          })}
        </p>
      );
    });
  };

  const directWaUrl = `https://wa.me/${BOT_WA_INTL}?text=${encodeURIComponent(
    currentSlug
      ? `Merhaba, sitenizdeki "${currentSlug}" ürünü hakkında bilgi almak ve sipariş vermek istiyorum.`
      : "Merhaba, sitenizden ulaşıyorum. Ürünler hakkında bilgi almak ve sipariş vermek istiyorum."
  )}`;

  return (
    <div className="pointer-events-none fixed inset-x-3 bottom-[max(0.75rem,env(safe-area-inset-bottom))] z-50 flex flex-col items-end sm:left-auto sm:right-5 sm:bottom-5">
      {/* Authentic WhatsApp AI Chat Window */}
      {open && (
        <div className="pointer-events-auto mb-3 flex h-[min(78dvh,640px)] max-h-[calc(100dvh-5.5rem)] w-full max-w-full flex-col overflow-hidden rounded-2xl border border-gray-200 bg-[#EFEAE2] shadow-2xl sm:w-[400px]">
          {/* WhatsApp Header (#075E54) */}
          <div className="flex items-center justify-between gap-2 bg-[#075E54] px-3 py-3 text-white sm:px-4">
            <div className="flex min-w-0 flex-1 items-center gap-2.5 sm:gap-3">
              <div className="relative flex h-10 w-10 shrink-0 items-center justify-center rounded-full bg-[#25D366] text-white shadow-sm">
                <MessageCircle className="h-6 w-6 fill-white text-[#25D366]" />
                <span className="absolute right-0 bottom-0 h-3 w-3 rounded-full border-2 border-[#075E54] bg-emerald-400" />
              </div>
              <div className="min-w-0 flex-1 leading-tight">
                <div className="flex items-center gap-1.5">
                  <span className="truncate text-[14px] font-bold sm:text-[15px]">
                    Digi Güvenlik WhatsApp AI
                  </span>
                  <Sparkles className="h-3.5 w-3.5 shrink-0 text-amber-300" />
                </div>
                <p className="truncate text-[12px] text-emerald-100">
                  {typing
                    ? "yazıyor..."
                    : `Çevrimiçi • ${BOT_WA_DISPLAY}`}
                </p>
              </div>
            </div>

            <div className="flex shrink-0 items-center gap-1.5">
              <a
                href={directWaUrl}
                target="_blank"
                rel="noopener noreferrer"
                title="Canlı WhatsApp Temsilcisine Bağlan"
                className="flex h-9 w-9 items-center justify-center rounded-full bg-white/15 text-white transition hover:bg-[#25D366]"
              >
                <Phone className="h-4 w-4" />
              </a>
              <button
                type="button"
                onClick={() => setOpen(false)}
                aria-label="Sohbeti kapat"
                className="flex h-9 w-9 cursor-pointer items-center justify-center rounded-full bg-white/15 text-white transition hover:bg-white/25"
              >
                <X className="h-5 w-5" />
              </button>
            </div>
          </div>

          {/* Direct Live Representative Top Strip */}
          <a
            href={directWaUrl}
            target="_blank"
            rel="noopener noreferrer"
            className="flex items-center justify-between gap-2 bg-[#128C7E] px-3 py-2 text-[12px] font-bold text-white transition hover:bg-[#0e7468] sm:px-4 sm:text-[13px]"
          >
            <span className="flex min-w-0 items-center gap-1.5 truncate">
              <Headphones className="h-4 w-4 shrink-0" />
              Canlı Temsilci / WhatsApp Sipariş: {BOT_WA_DISPLAY}
            </span>
            <ExternalLink className="h-3.5 w-3.5 shrink-0" />
          </a>

          {/* Messages Scroll Area */}
          <div
            ref={scrollRef}
            className="flex-1 space-y-3 overflow-y-auto px-3.5 py-3"
          >
            {messages.map((m) => (
              <div
                key={m.id}
                className={`flex flex-col ${
                  m.sender === "user" ? "items-end" : "items-start"
                }`}
              >
                <div
                  className={`max-w-[88%] rounded-2xl px-3.5 py-2.5 text-[14px] leading-snug shadow-xs ${
                    m.sender === "user"
                      ? "rounded-tr-none bg-[#D9FDD3] text-gray-900"
                      : "rounded-tl-none bg-white text-gray-800"
                  }`}
                >
                  <div>{renderFormattedText(m.text)}</div>

                  {/* Product Recommendation Cards inside WhatsApp Bubble */}
                  {m.cards && m.cards.length > 0 && (
                    <div className="mt-2.5 space-y-2">
                      {m.cards.map((c) => (
                        <Link
                          key={c.id}
                          href={`/urun/${c.slug}`}
                          onClick={() => setOpen(false)}
                          className="flex items-center gap-2.5 rounded-xl border border-gray-200 bg-gray-50 p-2 transition hover:border-[#FF6000] hover:bg-orange-50/40"
                        >
                          <img
                            src={c.image}
                            alt={c.name}
                            className="h-16 w-11 shrink-0 rounded-lg border border-gray-200 bg-white object-contain"
                          />
                          <div className="min-w-0 flex-1">
                            <p className="line-clamp-2 text-[13px] font-bold text-gray-900">
                              {c.name}
                            </p>
                            <div className="mt-0.5 flex items-baseline gap-1.5">
                              <span className="text-[12px] text-gray-400 line-through">
                                {formatTL(c.oldPrice)} ₺
                              </span>
                              <span className="text-[14px] font-black text-[#FF6000]">
                                {formatTL(c.price)} TL
                              </span>
                            </div>
                          </div>
                        </Link>
                      ))}
                    </div>
                  )}

                  {/* Handoff Button to 0 216 825 10 57 WhatsApp */}
                  {m.showWhatsAppCta && (
                    <a
                      href={m.waLink || directWaUrl}
                      target="_blank"
                      rel="noopener noreferrer"
                      className="mt-2.5 flex w-full items-center justify-center gap-2 rounded-xl bg-[#25D366] px-3 py-2.5 text-[13px] font-extrabold text-white shadow-xs transition hover:bg-[#1ebe5d]"
                    >
                      <MessageCircle className="h-4 w-4 fill-white text-[#25D366]" />
                      <span>WhatsApp Temsilcisine Bağlan ({BOT_WA_DISPLAY})</span>
                    </a>
                  )}

                  <div className="mt-1 flex items-center justify-end gap-1 text-[11px] text-gray-400">
                    <span>{m.time}</span>
                    {m.sender === "user" && (
                      <CheckCheck className="h-3.5 w-3.5 text-[#53BDEB]" />
                    )}
                  </div>
                </div>
              </div>
            ))}

            {typing && (
              <div className="flex items-start">
                <div className="rounded-2xl rounded-tl-none bg-white px-4 py-2.5 text-[13px] font-semibold text-gray-500 shadow-xs">
                  Asistan yazıyor...
                </div>
              </div>
            )}
          </div>

          {/* Quick Reply Chips */}
          <div className="flex gap-1.5 overflow-x-auto bg-[#F0F2F5] px-3 py-2 no-scrollbar border-t border-gray-200">
            {QUICK_REPLIES.map((qr) => (
              <button
                key={qr}
                type="button"
                onClick={() => sendMessage(qr)}
                className="shrink-0 cursor-pointer rounded-full border border-[#128C7E]/30 bg-white px-3 py-1 text-[12px] font-bold text-[#075E54] shadow-2xs transition hover:bg-[#25D366] hover:text-white"
              >
                {qr}
              </button>
            ))}
          </div>

          {/* WhatsApp Message Input Bar */}
          <form
            onSubmit={(e) => {
              e.preventDefault();
              sendMessage();
            }}
            className="flex items-center gap-2 bg-[#F0F2F5] px-2.5 py-2.5 sm:px-3"
          >
            <input
              type="text"
              value={input}
              onChange={(e) => setInput(e.target.value)}
              placeholder="Ürün veya sipariş sorunuzu yazın..."
              className="min-w-0 flex-1 rounded-full border border-gray-300 bg-white px-3.5 py-2.5 text-[16px] text-gray-900 placeholder:text-gray-400 focus:border-[#25D366] focus:outline-none sm:px-4"
            />
            <button
              type="submit"
              disabled={typing || !input.trim()}
              aria-label="Gönder"
              className="flex h-11 w-11 shrink-0 cursor-pointer items-center justify-center rounded-full bg-[#25D366] text-white shadow-sm transition hover:bg-[#1ebe5d] disabled:opacity-50"
            >
              <Send className="h-5 w-5" />
            </button>
          </form>
        </div>
      )}

      {/* Compact 3D Luminous & Animated Floating WhatsApp AI Icon */}
      <div className="pointer-events-auto relative inline-flex items-center justify-center">
        {/* Expanding Luminous Neon Emerald Pulse Waves */}
        <span
          aria-hidden="true"
          className="wa-pulse-ring pointer-events-none absolute inset-0 rounded-full border-2 border-[#4dff91] bg-[#25D366]/35"
        />
        <span
          aria-hidden="true"
          className="wa-pulse-ring-delay pointer-events-none absolute inset-0 rounded-full border-2 border-[#80ffb0] bg-[#25D366]/20"
        />

        <button
          type="button"
          aria-label="WhatsApp Canlı Asistan"
          title={`WhatsApp Canlı Asistan (${BOT_WA_DISPLAY})`}
          onClick={() => {
            setOpen((prev) => !prev);
            setUnread(0);
          }}
          className="wa-3d-btn group relative flex h-12 w-12 cursor-pointer items-center justify-center rounded-full border border-white/50 text-white transition-all duration-200 sm:h-[52px] sm:w-[52px]"
        >
          {/* Upper Glossy 3D Glass Highlight + Diagonal Sweeping Light Beam */}
          <span
            aria-hidden="true"
            className="pointer-events-none absolute inset-0 overflow-hidden rounded-full"
          >
            <span className="absolute inset-x-2 top-0.5 h-[44%] rounded-full bg-gradient-to-b from-white/45 via-white/15 to-transparent" />
            <span className="wa-shimmer-beam absolute inset-y-0 left-0 w-10 bg-gradient-to-r from-transparent via-white/75 to-transparent blur-[1px]" />
          </span>

          {/* Unread Notification Badge */}
          {unread > 0 && !open && (
            <span className="absolute -top-1 -right-1 z-20 flex h-4.5 w-4.5 animate-bounce items-center justify-center rounded-full border-[1.5px] border-white bg-[#FF6000] text-[10px] font-extrabold text-white shadow-md">
              {unread}
            </span>
          )}

          {/* Animated Authentic WhatsApp SVG Icon */}
          <svg
            viewBox="0 0 32 32"
            aria-hidden="true"
            className="wa-icon-wiggle relative z-10 h-6 w-6 fill-white drop-shadow-[0_1px_2px_rgba(0,0,0,0.3)] sm:h-7 sm:w-7"
          >
            <path d="M16.002 3.2c-7.058 0-12.8 5.742-12.8 12.8 0 2.256.59 4.458 1.71 6.396L3.1 28.8l6.564-1.722a12.74 12.74 0 0 0 6.338 1.682h.006c7.056 0 12.796-5.742 12.796-12.8 0-3.418-1.33-6.632-3.748-9.048A12.716 12.716 0 0 0 16.002 3.2Zm0 23.384h-.004a10.56 10.56 0 0 1-5.388-1.474l-.386-.23-3.896 1.022 1.04-3.798-.252-.4a10.556 10.556 0 0 1-1.622-5.64c0-5.834 4.748-10.58 10.586-10.58 2.826 0 5.482 1.102 7.478 3.1a10.514 10.514 0 0 1 3.1 7.482c0 5.834-4.748 10.58-10.584 10.58l-.072-.062Zm5.804-7.926c-.318-.16-1.882-.928-2.174-1.034-.292-.106-.504-.16-.716.16-.212.318-.822 1.034-1.008 1.246-.186.212-.372.238-.69.08-.318-.16-1.344-.496-2.56-1.58-.946-.844-1.584-1.886-1.77-2.204-.186-.318-.02-.49.14-.648.144-.142.318-.372.478-.558.16-.186.212-.318.318-.53.106-.212.054-.398-.026-.558-.08-.16-.716-1.726-.982-2.362-.258-.62-.52-.536-.716-.546-.186-.01-.398-.012-.61-.012-.212 0-.558.08-.85.398-.292.318-1.114 1.088-1.114 2.654s1.14 3.078 1.3 3.29c.16.212 2.244 3.428 5.438 4.806.76.328 1.354.524 1.816.672.762.242 1.456.208 2.004.126.612-.092 1.882-.77 2.148-1.514.264-.742.264-1.38.186-1.514-.08-.132-.292-.212-.61-.372Z" />
          </svg>
        </button>
      </div>
    </div>
  );
}
