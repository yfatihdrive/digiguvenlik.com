import fs from "fs";
import path from "path";
import os from "os";
import { execFile } from "child_process";
import { promisify } from "util";
import { createRequire } from "module";

const execFileAsync = promisify(execFile);
const require = createRequire(path.join(process.cwd(), "package.json"));
const { chromium } = require("@playwright/test");

const ROOT = process.cwd();
const DB_PATH = path.join(ROOT, "data", "db.json");
const OUT_DIR = path.join(ROOT, "output", "product-videos");
const MANIFEST_PATH = path.join(OUT_DIR, "manifest.json");
const TTS_SCRIPT = path.join(ROOT, "scripts", "tts-helper.py");
const FFMPEG = "C:\\Users\\Monster\\AppData\\Local\\ffmpeg\\ffmpeg-9.0.2-essentials_build\\bin\\ffmpeg.exe";

const PRIORITY_CATEGORIES = [
  "akilli-ses-sistemleri",
  "ses-kayit-cihazlari",
  "gps-konum-cihazlari",
  "guvenlik-kameralari",
];

function parseArgs(argv) {
  const opts = { limit: Infinity, category: null, all: false };
  for (let i = 0; i < argv.length; i++) {
    const a = argv[i];
    if (a === "--limit" && argv[i + 1]) {
      opts.limit = Math.max(1, Number(argv[++i]) || 1);
    } else if (a === "--category" && argv[i + 1]) {
      opts.category = argv[++i];
    } else if (a === "--all") {
      opts.all = true;
    }
  }
  return opts;
}

function escapeHtml(str) {
  return String(str || "")
    .replace(/&/g, "&amp;")
    .replace(/</g, "&lt;")
    .replace(/>/g, "&gt;")
    .replace(/"/g, "&quot;");
}

function truncateText(str, maxLen) {
  const s = String(str || "").replace(/\s+/g, " ").trim();
  if (s.length <= maxLen) return s;
  return s.slice(0, maxLen).replace(/\s+\S*$/, "") + "...";
}

function cleanSpeechText(str) {
  return String(str || "")
    .replace(/\([^)]*\)/g, " ")
    .replace(/[•|—–]/g, ", ")
    .replace(/\s+/g, " ")
    .trim();
}

function toDataUri(relImg) {
  const cleanRel = String(relImg || "").replace(/^\/+/, "");
  const abs = path.join(ROOT, "public", cleanRel);
  if (!fs.existsSync(abs)) return null;
  const ext = path.extname(abs).toLowerCase();
  const mime =
    ext === ".png" ? "image/png" : ext === ".webp" ? "image/webp" : "image/jpeg";
  return `data:${mime};base64,${fs.readFileSync(abs).toString("base64")}`;
}

function buildNarration(product) {
  const nameClean = cleanSpeechText(product.name);
  const priceText = `${Number(product.price).toLocaleString("tr-TR")} lira`;
  const h1 = product.highlights?.[0]
    ? cleanSpeechText(product.highlights[0].replace(/^[^:—–-]+[:—–-]\s*/, ""))
    : "";
  const h2 = product.highlights?.[1]
    ? cleanSpeechText(product.highlights[1].replace(/^[^:—–-]+[:—–-]\s*/, ""))
    : "";
  const spec1 = product.specs?.[1]
    ? `${cleanSpeechText(product.specs[1].label)}: ${cleanSpeechText(product.specs[1].value)}`
    : "";

  const part1 = `${nameClean} ile tanışın!`;
  const part2 = truncateText(h1 || product.shortDescription || product.category, 145);
  const part3 = truncateText(h2 || spec1 || "Yüksek dayanıklılık ve Türkçe kurulum kılavuzuyla dakikalar içinde kullanıma hazır.", 135);
  const part4 = `Sadece ${priceText} fiyat, yirmi dört ay resmi garanti, aynı gün ücretsiz kargo ve kapıda ödeme fırsatıyla hemen sipariş verin: novassistek nokta com nokta tr!`;

  return `${part1} ${part2}. ${part3}. ${part4}`;
}

function buildSlideHtml({ imgUri, step, headline, sub, cta, badgeTop }) {
  return `<!DOCTYPE html>
<html lang="tr">
<head>
<meta charset="utf-8" />
<style>
  * { box-sizing: border-box; margin: 0; padding: 0; }
  body {
    width: 1080px; height: 1920px;
    background: radial-gradient(circle at 50% 38%, #ffffff 0%, #f1f5f9 65%, #e2e8f0 100%);
    font-family: "Segoe UI", -apple-system, BlinkMacSystemFont, "Roboto", Arial, sans-serif;
    display: flex; flex-direction: column; justify-content: space-between;
    overflow: hidden;
  }
  .top-bar {
    background: #0F172A; padding: 42px 56px 34px; border-bottom: 6px solid #FF6000;
    display: flex; align-items: center; justify-content: space-between; gap: 18px;
  }
  .brand { color: #ffffff; font-size: 38px; font-weight: 900; letter-spacing: 0.8px; white-space: nowrap; }
  .brand span { color: #FF6000; }
  .badge-top {
    background: #FF6000; color: #ffffff; font-size: 24px; font-weight: 900;
    padding: 12px 26px; border-radius: 999px; white-space: nowrap; overflow: hidden; text-overflow: ellipsis; max-width: 580px;
  }
  .stage {
    flex: 1; display: flex; align-items: center; justify-content: center; padding: 34px;
  }
  .card-frame {
    background: #ffffff; border-radius: 40px; padding: 34px;
    box-shadow: 0 28px 70px rgba(15, 23, 42, 0.14);
    border: 3px solid #e2e8f0;
    display: flex; align-items: center; justify-content: center;
    width: 960px; height: 960px;
  }
  .card-frame img { max-width: 880px; max-height: 880px; width: auto; height: auto; object-fit: contain; border-radius: 24px; }
  .bottom-panel {
    background: #0F172A; border-top: 8px solid #FF6000;
    padding: 44px 52px 58px; text-align: center;
  }
  .step-pill {
    display: inline-block; background: rgba(255,96,0,0.18); border: 2px solid #FF6000;
    color: #FF8A40; font-size: 24px; font-weight: 900;
    padding: 10px 26px; border-radius: 999px; margin-bottom: 22px; letter-spacing: 0.5px;
  }
  .headline {
    color: #ffffff; font-size: 46px; font-weight: 900; line-height: 1.18;
    margin-bottom: 18px; letter-spacing: -0.5px;
  }
  .sub { color: #CBD5E1; font-size: 28px; font-weight: 700; line-height: 1.32; margin-bottom: 28px; }
  .cta-bar {
    display: inline-block; background: linear-gradient(135deg, #FF6000, #EA580C);
    color: #ffffff; font-size: 27px; font-weight: 900;
    padding: 16px 38px; border-radius: 18px; box-shadow: 0 10px 30px rgba(255,96,0,0.4);
    max-width: 960px; overflow: hidden; text-overflow: ellipsis; white-space: nowrap;
  }
</style>
</head>
<body>
  <div class="top-bar">
    <div class="brand">NOVASİS<span>TEK</span></div>
    <div class="badge-top">${escapeHtml(badgeTop)}</div>
  </div>
  <div class="stage">
    <div class="card-frame">
      <img src="${imgUri}" alt="" />
    </div>
  </div>
  <div class="bottom-panel">
    <div class="step-pill">${escapeHtml(step)}</div>
    <div class="headline">${escapeHtml(headline)}</div>
    <div class="sub">${escapeHtml(sub)}</div>
    <div class="cta-bar">${escapeHtml(cta)}</div>
  </div>
</body>
</html>`;
}

function buildYoutubeMeta(product) {
  const priceTL = Number(product.price).toLocaleString("tr-TR");
  const title = truncateText(`${product.name} | 24 Ay Garanti & Kapıda Ödeme`, 98);
  const bullets = (product.highlights || []).map((h) => `✅ ${h}`).join("\n");
  const description = [
    `${product.name} (${product.sku}) — Güncel Fiyat: ${priceTL} TL`,
    "",
    product.shortDescription,
    "",
    "Öne Çıkan Özellikler:",
    bullets,
    "",
    `🛒 Hemen İncele ve Sipariş Ver: https://novassistek.com.tr/urun/${product.slug}`,
    "🚚 Saat 16:00'ya kadar siparişlerde Aynı Gün Ücretsiz Kargo",
    "💳 Kapıda Nakit veya Kredi Kartı ile Ödeme • Havale/EFT'de %10 İndirim",
    "🛡️ 24 Ay Resmi Novassistek Garantisi • 14 Gün Yasal İade Hakkı",
    "📞 Canlı Destek: 0 216 825 10 57",
    "",
    "#novassistek #güvenlik #teknoloji #shorts",
  ].join("\n");

  const tags = [
    "novassistek",
    product.category,
    product.name.slice(0, 40),
    "24 ay garanti",
    "kapıda ödeme",
    "ücretsiz kargo",
  ];

  return { title, description, tags };
}

function loadManifest() {
  if (!fs.existsSync(MANIFEST_PATH)) return { updatedAt: null, items: {} };
  try {
    return JSON.parse(fs.readFileSync(MANIFEST_PATH, "utf8"));
  } catch {
    return { updatedAt: null, items: {} };
  }
}

function saveManifest(manifest) {
  manifest.updatedAt = new Date().toISOString();
  fs.writeFileSync(MANIFEST_PATH, JSON.stringify(manifest, null, 2), "utf8");
}

async function main() {
  const opts = parseArgs(process.argv.slice(2));
  fs.mkdirSync(OUT_DIR, { recursive: true });

  const db = JSON.parse(fs.readFileSync(DB_PATH, "utf8"));
  const manifest = loadManifest();

  let candidates = db.products.filter((p) => {
    if (opts.category && p.categorySlug !== opts.category && !(p.additionalCategorySlugs || []).includes(opts.category)) {
      return false;
    }
    if (!opts.all && p.videoUrl) return false;
    return true;
  });

  // Sort by priority categories first
  candidates.sort((a, b) => {
    const ia = PRIORITY_CATEGORIES.indexOf(a.categorySlug);
    const ib = PRIORITY_CATEGORIES.indexOf(b.categorySlug);
    const pa = ia === -1 ? 99 : ia;
    const pb = ib === -1 ? 99 : ib;
    return pa - pb;
  });

  // Skip already generated files (> 500 KB) for automatic resume
  const todo = candidates.filter((p) => {
    const mp4Path = path.join(OUT_DIR, `${p.slug}.mp4`);
    if (fs.existsSync(mp4Path) && fs.statSync(mp4Path).size > 500_000) {
      if (!manifest.items[p.slug]) {
        const yt = buildYoutubeMeta(p);
        manifest.items[p.slug] = {
          slug: p.slug,
          name: p.name,
          categorySlug: p.categorySlug,
          price: p.price,
          videoPath: `output/product-videos/${p.slug}.mp4`,
          durationSec: 30,
          youtubeTitle: yt.title,
          youtubeDescription: yt.description,
          youtubeTags: yt.tags,
          status: "ready_for_youtube",
          youtubeUrl: null,
        };
      }
      return false;
    }
    return true;
  });

  const batch = todo.slice(0, opts.limit);
  console.log(`Total matching: ${candidates.length} | Already done: ${candidates.length - todo.length} | To generate now: ${batch.length}`);
  if (batch.length === 0) {
    saveManifest(manifest);
    console.log("Nothing left to generate!");
    return;
  }

  let browser;
  try {
    browser = await chromium.launch({ channel: "chrome" });
  } catch {
    browser = await chromium.launch({ channel: "msedge" });
  }
  const page = await browser.newPage({ viewport: { width: 1080, height: 1920 } });
  const tmpBase = path.join(os.tmpdir(), "novasis_vid_tmp");
  fs.mkdirSync(tmpBase, { recursive: true });

  let okCount = 0;
  let errCount = 0;

  for (let idx = 0; idx < batch.length; idx++) {
    const p = batch[idx];
    const t0 = Date.now();
    const workDir = path.join(tmpBase, p.slug.slice(0, 40));
    fs.mkdirSync(workDir, { recursive: true });

    try {
      const imgs = (Array.isArray(p.images) && p.images.length > 0 ? p.images : [p.image]).filter(Boolean);
      const uris = imgs.map(toDataUri).filter(Boolean);
      if (uris.length === 0) throw new Error("No valid product images found");

      const pickImg = (i) => uris[i % uris.length];
      const priceTL = `${Number(p.price).toLocaleString("tr-TR")} TL`;

      const h0 = truncateText(p.highlights?.[0] || p.name, 95);
      const h1 = truncateText(p.highlights?.[1] || "Türkçe kılavuz ile dakikalar içinde kurulum", 95);
      const topSpecs = (p.specs || []).slice(0, 3).map((s) => `${s.label}: ${s.value}`).join(" • ");

      const slides = [
        {
          imgUri: pickImg(0),
          badgeTop: p.category,
          step: "01 • NOVASİSTEK ÜRÜN TANITIMI",
          headline: truncateText(p.name, 75),
          sub: truncateText(p.shortDescription, 115),
          cta: "novassistek.com.tr",
        },
        {
          imgUri: pickImg(1),
          badgeTop: `${priceTL} • 24 AY GARANTİ`,
          step: "02 • ÖNE ÇIKAN AVANTAJLAR",
          headline: h0,
          sub: h1,
          cta: "Aynı Gün Ücretsiz Kargo",
        },
        {
          imgUri: pickImg(2),
          badgeTop: p.sku || "ORİJİNAL DONANIM",
          step: "03 • TEKNİK ÖZELLİKLER",
          headline: truncateText(topSpecs || p.category, 85),
          sub: "Türkçe Kurulum Kılavuzu • Canlı WhatsApp & Telefon Desteği",
          cta: "Kapıda Nakit / Kartla Ödeme",
        },
        {
          imgUri: pickImg(0),
          badgeTop: "24 AY RESMİ GARANTİ",
          step: "04 • ÖZEL FİYAT & HEMEN SİPARİŞ",
          headline: `${priceTL} • ÜCRETSİZ KARGO • KAPIDA ÖDEME`,
          sub: "14 Gün Yasal İade • Havale/EFT'de Ek %10 İndirim",
          cta: `novassistek.com.tr/urun/${p.slug}`,
        },
      ];

      // 1) Render 4 slides
      for (let sIdx = 0; sIdx < slides.length; sIdx++) {
        await page.setContent(buildSlideHtml(slides[sIdx]), { waitUntil: "load" });
        await page.screenshot({ path: path.join(workDir, `s${sIdx + 1}.png`), type: "png" });
      }

      // 2) Synthesize voiceover via edge-tts
      const voiceMp3 = path.join(workDir, "voice.mp3");
      const narration = buildNarration(p);
      await execFileAsync("python", [TTS_SCRIPT, "--text", narration, "--out", voiceMp3, "--rate", "+10%"], {
        timeout: 45000,
      });

      // 3) Encode 30.0s 1080x1920 MP4 (4 slides * 7.875s with 0.5s xfade = 30.0s!)
      // Wait: 7.875s * 4 - 0.5 * 3 = 31.5 - 1.5 = 30.0s! 7.875s @ 30fps = 236.25 -> 237 frames
      const outMp4 = path.join(OUT_DIR, `${p.slug}.mp4`);
      const filter = [
        "[0:v]scale=1080:1920,zoompan=z='min(zoom+0.00045,1.08)':d=237:s=1080x1920:fps=30,format=yuv420p[v0];",
        "[1:v]scale=1080:1920,zoompan=z='min(zoom+0.00045,1.08)':d=237:s=1080x1920:fps=30,format=yuv420p[v1];",
        "[2:v]scale=1080:1920,zoompan=z='min(zoom+0.00045,1.08)':d=237:s=1080x1920:fps=30,format=yuv420p[v2];",
        "[3:v]scale=1080:1920,zoompan=z='min(zoom+0.00045,1.08)':d=237:s=1080x1920:fps=30,format=yuv420p[v3];",
        "[v0][v1]xfade=transition=fade:duration=0.5:offset=7.375[f01];",
        "[f01][v2]xfade=transition=fade:duration=0.5:offset=14.75[f012];",
        "[f012][v3]xfade=transition=fade:duration=0.5:offset=22.125[vout];",
        "[4:a]apad=whole_dur=30.0,afade=t=out:st=29.2:d=0.8[aout]",
      ].join("");

      await execFileAsync(
        FFMPEG,
        [
          "-y",
          "-loop", "1", "-t", "7.9", "-i", path.join(workDir, "s1.png"),
          "-loop", "1", "-t", "7.9", "-i", path.join(workDir, "s2.png"),
          "-loop", "1", "-t", "7.9", "-i", path.join(workDir, "s3.png"),
          "-loop", "1", "-t", "7.9", "-i", path.join(workDir, "s4.png"),
          "-i", voiceMp3,
          "-filter_complex", filter,
          "-map", "[vout]",
          "-map", "[aout]",
          "-t", "30.0",
          "-c:v", "libx264",
          "-preset", "fast",
          "-crf", "23",
          "-pix_fmt", "yuv420p",
          "-movflags", "+faststart",
          "-c:a", "aac",
          "-b:a", "192k",
          outMp4,
        ],
        { timeout: 120000 }
      );

      const yt = buildYoutubeMeta(p);
      manifest.items[p.slug] = {
        slug: p.slug,
        name: p.name,
        categorySlug: p.categorySlug,
        price: p.price,
        videoPath: `output/product-videos/${p.slug}.mp4`,
        durationSec: 30,
        youtubeTitle: yt.title,
        youtubeDescription: yt.description,
        youtubeTags: yt.tags,
        status: "ready_for_youtube",
        youtubeUrl: null,
      };
      saveManifest(manifest);
      okCount++;
      const sec = ((Date.now() - t0) / 1000).toFixed(1);
      console.log(`[${idx + 1}/${batch.length}] OK ${p.slug} (${sec}s)`);
    } catch (err) {
      errCount++;
      console.error(`[${idx + 1}/${batch.length}] ERR ${p.slug}:`, err?.message || err);
    } finally {
      try {
        fs.rmSync(workDir, { recursive: true, force: true });
      } catch {}
    }
  }

  await browser.close();
  console.log(`Batch finished! Success: ${okCount} | Errors: ${errCount}`);
}

main().catch((e) => {
  console.error(e);
  process.exit(1);
});
