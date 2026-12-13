import fs from "node:fs";
import path from "node:path";
import crypto from "node:crypto";

const REPO_ROOT = process.cwd();
const PUBLIC_DIR = path.join(REPO_ROOT, "public");

const BANNED_STOCK_TAGS = [
  "cartoon",
  "illustration",
  "vector",
  "drawing",
  "sketch",
  "clipart",
  "anime",
  "manga",
  "flower",
  "pet",
  "dog",
  "cat",
  "food",
  "cake",
  "fruit",
  "bikini",
  "lingerie",
  "fashion",
  "wedding",
  "baby",
  "christmas",
  "halloween",
  "easter",
  "meme",
  "emoji",
  "ai generated",
];

function hasBannedTag(text = "") {
  const lower = String(text).toLowerCase();
  return BANNED_STOCK_TAGS.some((tag) => lower.includes(tag));
}

function resolvePublicImage(relUrl) {
  if (!relUrl || typeof relUrl !== "string") return null;
  if (/^https?:\/\//i.test(relUrl)) return null;
  const cleaned = relUrl.split("?")[0].replace(/^\/+/, "");
  const full = path.join(PUBLIC_DIR, cleaned);
  if (fs.existsSync(full) && fs.statSync(full).isFile()) {
    return full;
  }
  return null;
}

function getExtFromUrlOrType(url, contentType = "") {
  const ct = contentType.toLowerCase();
  if (ct.includes("webp")) return ".webp";
  if (ct.includes("png")) return ".png";
  if (ct.includes("jpeg") || ct.includes("jpg")) return ".jpg";
  const m = String(url).split("?")[0].match(/\.(webp|png|jpe?g)$/i);
  if (m) return `.${m[1].toLowerCase().replace("jpeg", "jpg")}`;
  return ".jpg";
}

async function downloadToFile(url, destBase, headers = {}) {
  const controller = new AbortController();
  const timer = setTimeout(() => controller.abort(), 15000);
  try {
    const res = await fetch(url, {
      signal: controller.signal,
      headers: {
        "User-Agent": "DigiGuvenlikVideoBot/1.0 (+https://digiguvenlik.company)",
        ...headers,
      },
    });
    if (!res.ok) return null;
    const ct = res.headers.get("content-type") || "";
    if (!ct.startsWith("image/") || ct.includes("svg")) return null;
    const buf = Buffer.from(await res.arrayBuffer());
    if (buf.length < 8000) return null;
    const ext = getExtFromUrlOrType(url, ct);
    const outPath = `${destBase}${ext}`;
    fs.writeFileSync(outPath, buf);
    return outPath;
  } catch {
    return null;
  } finally {
    clearTimeout(timer);
  }
}

async function fetchFromPixabay(queries, countNeeded, orientation = "horizontal") {
  const apiKey = (process.env.PIXABAY_API_KEY || "").trim();
  if (!apiKey) return [];
  const results = [];
  const seen = new Set();
  for (const q of queries) {
    if (results.length >= countNeeded) break;
    try {
      const params = new URLSearchParams({
        key: apiKey,
        q,
        image_type: "photo",
        orientation: orientation === "vertical" ? "vertical" : "horizontal",
        min_width: orientation === "vertical" ? "720" : "1280",
        safesearch: "true",
        per_page: "15",
      });
      const res = await fetch(`https://pixabay.com/api/?${params.toString()}`, {
        signal: AbortSignal.timeout(10000),
      });
      if (!res.ok) continue;
      const data = await res.json();
      for (const hit of data.hits || []) {
        const url = hit.largeImageURL || hit.fullHDURL || hit.webformatURL;
        if (!url || seen.has(url)) continue;
        if (hasBannedTag(hit.tags || "")) continue;
        seen.add(url);
        results.push({
          source: "pixabay",
          query: q,
          url,
          tags: hit.tags || "",
          width: hit.imageWidth || 1280,
          height: hit.imageHeight || 720,
        });
        if (results.length >= countNeeded) break;
      }
    } catch {
      // ignore network error and fall through
    }
  }
  return results;
}

async function fetchFromPexels(queries, countNeeded, orientation = "landscape") {
  const apiKey = (process.env.PEXELS_API_KEY || "").trim();
  if (!apiKey) return [];
  const results = [];
  const seen = new Set();
  for (const q of queries) {
    if (results.length >= countNeeded) break;
    try {
      const params = new URLSearchParams({
        query: q,
        orientation: orientation === "vertical" ? "portrait" : "landscape",
        size: "large",
        per_page: "10",
      });
      const res = await fetch(`https://api.pexels.com/v1/search?${params.toString()}`, {
        headers: { Authorization: apiKey },
        signal: AbortSignal.timeout(10000),
      });
      if (!res.ok) continue;
      const data = await res.json();
      for (const photo of data.photos || []) {
        const url = photo.src?.large2x || photo.src?.original || photo.src?.large;
        if (!url || seen.has(url)) continue;
        if (hasBannedTag(photo.alt || "")) continue;
        seen.add(url);
        results.push({
          source: "pexels",
          query: q,
          url,
          tags: photo.alt || "",
          width: photo.width || 1280,
          height: photo.height || 720,
        });
        if (results.length >= countNeeded) break;
      }
    } catch {
      // ignore and fall through
    }
  }
  return results;
}

async function fetchFromWikimedia(queries, countNeeded) {
  const results = [];
  const seen = new Set();
  for (const q of queries) {
    if (results.length >= countNeeded) break;
    try {
      const params = new URLSearchParams({
        action: "query",
        format: "json",
        generator: "search",
        gsrnamespace: "6",
        gsrsearch: `${q} filetype:bitmap`,
        gsrlimit: "10",
        prop: "imageinfo",
        iiprop: "url|size|mime",
        iiurlwidth: "1600",
      });
      const res = await fetch(`https://commons.wikimedia.org/w/api.php?${params.toString()}`, {
        headers: {
          "User-Agent": "DigiGuvenlikVideoBot/1.0 (https://digiguvenlik.company; info@digiguvenlik.company)",
        },
        signal: AbortSignal.timeout(10000),
      });
      if (!res.ok) continue;
      const data = await res.json();
      const pages = Object.values(data?.query?.pages || {});
      for (const page of pages) {
        const info = page?.imageinfo?.[0];
        if (!info) continue;
        const mime = (info.mime || "").toLowerCase();
        if (!["image/jpeg", "image/png", "image/webp"].includes(mime)) continue;
        if ((info.width || 0) < 900 || (info.height || 0) < 500) continue;
        if (hasBannedTag(page.title || "")) continue;
        const url = info.thumburl || info.url;
        if (!url || seen.has(url)) continue;
        seen.add(url);
        results.push({
          source: "wikimedia",
          query: q,
          url,
          tags: page.title || "",
          width: info.thumbwidth || info.width,
          height: info.thumbheight || info.height,
        });
        if (results.length >= countNeeded) break;
      }
    } catch {
      // ignore network failure
    }
  }
  return results;
}

function scanLocalImagePool(keywords = []) {
  const dirs = [
    path.join(PUBLIC_DIR, "uploads", "products"),
    path.join(PUBLIC_DIR, "uploads", "blog"),
    path.join(PUBLIC_DIR, "uploads"),
  ];
  const allFiles = [];
  const walk = (dir, depth = 0) => {
    if (!fs.existsSync(dir) || depth > 3) return;
    for (const entry of fs.readdirSync(dir, { withFileTypes: true })) {
      const full = path.join(dir, entry.name);
      if (entry.isDirectory()) {
        walk(full, depth + 1);
      } else if (/\.(webp|jpe?g|png)$/i.test(entry.name)) {
        const stat = fs.statSync(full);
        if (stat.size >= 10000) {
          allFiles.push(full);
        }
      }
    }
  };
  for (const d of dirs) walk(d);

  const kwLower = keywords.map((k) => k.toLowerCase()).filter(Boolean);
  const scored = allFiles.map((filePath) => {
    const rel = filePath.toLowerCase();
    let score = 0;
    for (const k of kwLower) {
      if (rel.includes(k)) score += 3;
    }
    if (rel.includes("1-ana") || rel.includes("featured")) score += 2;
    return { filePath, score };
  });
  scored.sort((a, b) => b.score - a.score);
  return scored.map((s) => s.filePath);
}

/**
 * Resolves up to `targetCount` local images inside `assetsDir` following the strict priority chain:
 * 1) Site's own images
 * 2) PIXABAY_API_KEY
 * 3) PEXELS_API_KEY
 * 4) Wikimedia Commons free API
 * 5) Local image pool
 */
export async function resolveStockMedia({
  siteImages = [],
  stockQueries = ["security camera technology", "smart home surveillance", "gps tracker car"],
  keywords = [],
  assetsDir,
  targetCount = 4,
  orientation = "horizontal",
}) {
  fs.mkdirSync(assetsDir, { recursive: true });
  const resolved = [];
  const usedFingerprints = new Set();

  const addLocalFile = (srcPath, source, label = "") => {
    if (!srcPath || !fs.existsSync(srcPath)) return false;
    const buf = fs.readFileSync(srcPath);
    const hash = crypto.createHash("sha1").update(buf).digest("hex");
    if (usedFingerprints.has(hash)) return false;
    usedFingerprints.add(hash);
    const ext = path.extname(srcPath) || ".jpg";
    const filename = `media-${resolved.length + 1}${ext}`;
    const dest = path.join(assetsDir, filename);
    fs.copyFileSync(srcPath, dest);
    resolved.push({
      index: resolved.length + 1,
      source,
      label,
      filename,
      localPath: dest,
    });
    return true;
  };

  // 1) Site's own images
  for (const rel of siteImages) {
    if (resolved.length >= targetCount) break;
    const local = resolvePublicImage(rel);
    if (local) addLocalFile(local, "site-own", rel);
  }

  // 2) Pixabay API
  if (resolved.length < targetCount) {
    const pixHits = await fetchFromPixabay(stockQueries, targetCount - resolved.length, orientation);
    for (const hit of pixHits) {
      if (resolved.length >= targetCount) break;
      const dl = await downloadToFile(
        hit.url,
        path.join(assetsDir, `dl-pix-${resolved.length + 1}`)
      );
      if (dl) {
        const hash = crypto.createHash("sha1").update(fs.readFileSync(dl)).digest("hex");
        if (!usedFingerprints.has(hash)) {
          usedFingerprints.add(hash);
          const finalName = `media-${resolved.length + 1}${path.extname(dl)}`;
          const finalPath = path.join(assetsDir, finalName);
          fs.renameSync(dl, finalPath);
          resolved.push({
            index: resolved.length + 1,
            source: "pixabay",
            label: hit.query,
            filename: finalName,
            localPath: finalPath,
          });
        } else {
          fs.unlinkSync(dl);
        }
      }
    }
  }

  // 3) Pexels API
  if (resolved.length < targetCount) {
    const pexHits = await fetchFromPexels(stockQueries, targetCount - resolved.length, orientation);
    for (const hit of pexHits) {
      if (resolved.length >= targetCount) break;
      const dl = await downloadToFile(
        hit.url,
        path.join(assetsDir, `dl-pex-${resolved.length + 1}`)
      );
      if (dl) {
        const hash = crypto.createHash("sha1").update(fs.readFileSync(dl)).digest("hex");
        if (!usedFingerprints.has(hash)) {
          usedFingerprints.add(hash);
          const finalName = `media-${resolved.length + 1}${path.extname(dl)}`;
          const finalPath = path.join(assetsDir, finalName);
          fs.renameSync(dl, finalPath);
          resolved.push({
            index: resolved.length + 1,
            source: "pexels",
            label: hit.query,
            filename: finalName,
            localPath: finalPath,
          });
        } else {
          fs.unlinkSync(dl);
        }
      }
    }
  }

  // 4) Wikimedia Commons API (skip external if we already have >= 2 strong site images unless needed)
  if (resolved.length < targetCount) {
    const wikiHits = await fetchFromWikimedia(stockQueries, targetCount - resolved.length);
    for (const hit of wikiHits) {
      if (resolved.length >= targetCount) break;
      const dl = await downloadToFile(
        hit.url,
        path.join(assetsDir, `dl-wiki-${resolved.length + 1}`)
      );
      if (dl) {
        const hash = crypto.createHash("sha1").update(fs.readFileSync(dl)).digest("hex");
        if (!usedFingerprints.has(hash)) {
          usedFingerprints.add(hash);
          const finalName = `media-${resolved.length + 1}${path.extname(dl)}`;
          const finalPath = path.join(assetsDir, finalName);
          fs.renameSync(dl, finalPath);
          resolved.push({
            index: resolved.length + 1,
            source: "wikimedia",
            label: hit.query,
            filename: finalName,
            localPath: finalPath,
          });
        } else {
          fs.unlinkSync(dl);
        }
      }
    }
  }

  // 5) Local image pool fallback
  if (resolved.length < targetCount) {
    const pool = scanLocalImagePool(keywords);
    for (const filePath of pool) {
      if (resolved.length >= targetCount) break;
      addLocalFile(filePath, "local-pool", path.relative(PUBLIC_DIR, filePath));
    }
  }

  // Guarantee at least 1 asset by duplicating first if needed
  while (resolved.length > 0 && resolved.length < targetCount) {
    const src = resolved[resolved.length % resolved.length];
    const ext = path.extname(src.localPath);
    const finalName = `media-${resolved.length + 1}${ext}`;
    const finalPath = path.join(assetsDir, finalName);
    fs.copyFileSync(src.localPath, finalPath);
    resolved.push({
      index: resolved.length + 1,
      source: `${src.source}-reuse`,
      label: src.label,
      filename: finalName,
      localPath: finalPath,
    });
  }

  // Copy brand icon & logo into assetsDir for reliable local rendering
  const iconSrc = path.join(PUBLIC_DIR, "digi-guvenlik-icon.svg");
  if (fs.existsSync(iconSrc)) {
    fs.copyFileSync(iconSrc, path.join(assetsDir, "brand-icon.svg"));
  }
  const logoSrc = path.join(PUBLIC_DIR, "digi-guvenlik-logo.svg");
  if (fs.existsSync(logoSrc)) {
    fs.copyFileSync(logoSrc, path.join(assetsDir, "brand-logo.svg"));
  }

  return resolved;
}
