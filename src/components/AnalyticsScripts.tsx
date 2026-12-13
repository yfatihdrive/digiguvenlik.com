"use client";

import { useEffect } from "react";

const CONSENT_KEY = "novasis_cookie_consent_v1";
const FIRED_TX_KEY = "novassistek_fired_tx_v1";

const ECOMMERCE_EVENTS = new Set([
  "view_item_list",
  "view_item",
  "add_to_cart",
  "remove_from_cart",
  "view_cart",
  "begin_checkout",
  "add_shipping_info",
  "add_payment_info",
  "purchase",
]);

const PII_KEYS = new Set([
  "email",
  "customerEmail",
  "phone",
  "customerPhone",
  "firstName",
  "lastName",
  "customerFirstName",
  "customerLastName",
  "address",
  "customerAddress",
  "name",
]);

declare global {
  interface Window {
    dataLayer?: Record<string, unknown>[];
    gtag?: (...args: unknown[]) => void;
  }
}

function scrubPii(obj: Record<string, unknown>): Record<string, unknown> {
  const clean: Record<string, unknown> = {};
  for (const [k, v] of Object.entries(obj)) {
    if (PII_KEYS.has(k)) continue;
    if (v && typeof v === "object" && !Array.isArray(v)) {
      clean[k] = scrubPii(v as Record<string, unknown>);
    } else {
      clean[k] = v;
    }
  }
  return clean;
}

function isDuplicateTransaction(txId: string): boolean {
  if (!txId || typeof window === "undefined") return false;
  try {
    const raw = sessionStorage.getItem(FIRED_TX_KEY);
    const list: string[] = raw ? JSON.parse(raw) : [];
    if (list.includes(txId)) return true;
    list.push(txId);
    sessionStorage.setItem(FIRED_TX_KEY, JSON.stringify(list.slice(-30)));
    return false;
  } catch {
    return false;
  }
}

export function pushAnalyticsEvent(
  eventName: string,
  params: Record<string, unknown> = {}
) {
  if (typeof window === "undefined") return;
  const safeParams = scrubPii(params);

  // Prevent duplicate purchase counting on page reload or double trigger
  if (eventName === "purchase") {
    const ecom = (safeParams.ecommerce as Record<string, unknown> | undefined) || safeParams;
    const txId = String(ecom.transaction_id || "");
    if (txId && isDuplicateTransaction(txId)) {
      return;
    }
  }

  window.dataLayer = window.dataLayer || [];
  if (ECOMMERCE_EVENTS.has(eventName)) {
    // GA4 best practice: clear previous ecommerce object before pushing new ecommerce event
    window.dataLayer.push({ ecommerce: null });
    const ecommercePayload =
      safeParams.ecommerce && typeof safeParams.ecommerce === "object"
        ? (safeParams.ecommerce as Record<string, unknown>)
        : safeParams;
    const topMeta: Record<string, unknown> = {};
    if (typeof safeParams.google_ads_eligible === "boolean") {
      topMeta.google_ads_eligible = safeParams.google_ads_eligible;
    }
    window.dataLayer.push({
      event: eventName,
      ...topMeta,
      ecommerce: ecommercePayload,
    });
  } else {
    window.dataLayer.push({ event: eventName, ...safeParams });
  }
}

export default function AnalyticsScripts() {
  useEffect(() => {
    window.dataLayer = window.dataLayer || [];
    function gtag(...args: unknown[]) {
      window.dataLayer?.push(args as unknown as Record<string, unknown>);
    }
    window.gtag = window.gtag || gtag;

    const applyConsentState = (status: string) => {
      if (status === "accepted") {
        window.gtag?.("consent", "update", {
          ad_storage: "granted",
          analytics_storage: "granted",
          ad_user_data: "granted",
          ad_personalization: "granted",
        });
        window.dataLayer?.push({ event: "consent_updated", consent_status: "granted" });
      } else {
        window.gtag?.("consent", "update", {
          ad_storage: "denied",
          analytics_storage: "denied",
          ad_user_data: "denied",
          ad_personalization: "denied",
        });
        window.dataLayer?.push({ event: "consent_updated", consent_status: "denied" });
      }
    };

    try {
      const saved = localStorage.getItem(CONSENT_KEY);
      if (saved) {
        const parsed = JSON.parse(saved);
        if (parsed?.status) applyConsentState(parsed.status);
      }
    } catch {
      // ignore
    }

    const onConsentChange = (e: Event) => {
      const choice = (e as CustomEvent<string>).detail;
      applyConsentState(choice);
    };

    const onCustomAnalytics = (e: Event) => {
      const detail = (e as CustomEvent<Record<string, unknown>>).detail || {};
      const evtName = (detail.eventName || detail.event) as string | undefined;
      const params = (detail.params as Record<string, unknown>) || detail;
      if (typeof evtName === "string") {
        pushAnalyticsEvent(evtName, params);
      }
    };

    // Global delegate for business tel: and wa.me clicks (no user PII)
    const onDocClick = (e: MouseEvent) => {
      const anchor = (e.target as HTMLElement | null)?.closest?.("a");
      if (!anchor) return;
      const href = anchor.getAttribute("href") || "";
      if (href.startsWith("tel:")) {
        pushAnalyticsEvent("contact_phone_click", {
          contact_channel: "phone",
          page_path: window.location.pathname,
        });
      } else if (href.includes("wa.me")) {
        pushAnalyticsEvent("contact_whatsapp_click", {
          contact_channel: "whatsapp",
          page_path: window.location.pathname,
        });
      }
    };

    window.addEventListener("novasis-cookie-consent", onConsentChange);
    window.addEventListener("novasis-analytics-event", onCustomAnalytics);
    window.addEventListener("novasis-track-event", onCustomAnalytics);
    document.addEventListener("click", onDocClick);

    return () => {
      window.removeEventListener("novasis-cookie-consent", onConsentChange);
      window.removeEventListener("novasis-analytics-event", onCustomAnalytics);
      window.removeEventListener("novasis-track-event", onCustomAnalytics);
      document.removeEventListener("click", onDocClick);
    };
  }, []);

  // GTM-M6S9W9KK is loaded once in <head> (src/app/layout.tsx) with Consent Mode v2 default denied.
  return null;
}
