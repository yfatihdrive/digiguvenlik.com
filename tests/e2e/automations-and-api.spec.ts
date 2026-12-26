import { test, expect } from "@playwright/test";

test.describe("Otomasyon, RSS, LLMs ve WhatsApp Webhook API Testleri", () => {
  test("1. GET /api/whatsapp-webhook durum yanıtı", async ({ request }) => {
    const res = await request.get("/api/whatsapp-webhook");
    expect(res.status()).toBe(200);
    const data = await res.json();
    expect(data).toHaveProperty("ok", true);
    expect(typeof data.enabled).toBe("boolean");
    expect(typeof data.hasAiKey).toBe("boolean");
    expect(data).toHaveProperty("aiProvider");
    expect(typeof data.webhookSecretConfigured).toBe("boolean");
  });

  test("2. POST /api/whatsapp-webhook güvenli hata / yetkisiz / kapalı yanıtı", async ({ request }) => {
    const res = await request.post("/api/whatsapp-webhook", {
      data: "not-valid-json",
      headers: { "Content-Type": "text/plain" },
    });
    // Bot kapalıysa 200 { ok: true, ignored: "disabled" },
    // açıksa ve secret varsa 401 veya production'da secret yoksa 503 beklenir.
    expect([200, 401, 503]).toContain(res.status());
    const body = await res.json();
    if (res.status() === 200) {
      expect(body).toHaveProperty("ok", true);
      expect(body).toHaveProperty("ignored");
    } else {
      expect(body).toHaveProperty("error");
    }
  });

  test("3. GET /videos/rss.xml geçerli RSS beslemesi döndürür", async ({ request }) => {
    const res = await request.get("/videos/rss.xml");
    expect(res.status()).toBe(200);
    const contentType = res.headers()["content-type"] || "";
    expect(contentType).toMatch(/xml/i);
    const text = await res.text();
    expect(text).toContain("<rss");
    expect(text).toContain("<channel>");
    expect(text).toContain("<item>");
  });

  test("4. GET /blog/rss.xml geçerli RSS beslemesi döndürür", async ({ request }) => {
    const res = await request.get("/blog/rss.xml");
    expect(res.status()).toBe(200);
    const contentType = res.headers()["content-type"] || "";
    expect(contentType).toMatch(/xml/i);
    const text = await res.text();
    expect(text).toContain("<rss");
    expect(text).toContain("<channel>");
  });

  test("5. GET /llms.txt ve /llms-full.txt boş olmayan içerik döndürür", async ({ request }) => {
    const llms = await request.get("/llms.txt");
    expect(llms.status()).toBe(200);
    const llmsText = await llms.text();
    expect(llmsText.length).toBeGreaterThan(100);
    expect(llmsText).toMatch(/Digi Güvenlik/i);

    const llmsFull = await request.get("/llms-full.txt");
    expect(llmsFull.status()).toBe(200);
    const llmsFullText = await llmsFull.text();
    expect(llmsFullText.length).toBeGreaterThan(500);
    expect(llmsFullText).toMatch(/Digi Güvenlik/i);
  });
});
