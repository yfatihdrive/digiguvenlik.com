import fs from "node:fs";
import os from "node:os";
import path from "node:path";
import { selectQueueItems, loadYoutubeVideosStore, saveYoutubeVideosStore } from "./lib/content-queue.mjs";
import { resolveStockMedia } from "./lib/stock-media.mjs";
import { renderDualFormatVideo } from "./lib/hyperframes-renderer.mjs";
import { buildPlatformMetadata, publishToAllPlatforms } from "./lib/social-video-poster.mjs";

const REPO_ROOT = process.cwd();
const DRY_RUN_OUT_DIR = path.join(REPO_ROOT, "public", "videos", "automation");
const SITE_DB_PATH = path.join(REPO_ROOT, "data", "db.json");
const BLOG_POSTS_PATH = path.join(REPO_ROOT, "data", "blog-posts.json");

function loadEnvFile(filePath) {
  if (!fs.existsSync(filePath)) return;
  const lines = fs.readFileSync(filePath, "utf8").split(/\r?\n/);
  for (const raw of lines) {
    const line = raw.trim();
    if (!line || line.startsWith("#") || !line.includes("=")) continue;
    const eqIdx = line.indexOf("=");
    const key = line.slice(0, eqIdx).trim();
    let val = line.slice(eqIdx + 1).trim();
    if ((val.startsWith('"') && val.endsWith('"')) || (val.startsWith("'") && val.endsWith("'"))) {
      val = val.slice(1, -1);
    }
    if (key && !(key in process.env)) {
      process.env[key] = val;
    }
  }
}

function parseArgs(argv) {
  const opts = {
    dryRun: false,
    type: "auto",
    slug: null,
    limit: 1,
    workers: process.env.HYPERFRAMES_WORKERS ? Number(process.env.HYPERFRAMES_WORKERS) : null,
  };
  for (const arg of argv) {
    if (arg === "--dry-run") opts.dryRun = true;
    else if (arg.startsWith("--type=")) opts.type = arg.slice(7).trim() || "auto";
    else if (arg.startsWith("--slug=")) opts.slug = arg.slice(7).trim() || null;
    else if (arg.startsWith("--limit=")) opts.limit = Math.max(1, parseInt(arg.slice(8), 10) || 1);
    else if (arg.startsWith("--workers=")) opts.workers = parseInt(arg.slice(10), 10) || null;
  }
  return opts;
}

function syncLegacyJsonRecord(spec, yt16Id, yt9Id) {
  const watch16 = yt16Id ? `https://www.youtube.com/watch?v=${yt16Id}` : null;
  const watch9 = yt9Id ? `https://www.youtube.com/watch?v=${yt9Id}` : null;

  if (spec.type === "product" && fs.existsSync(SITE_DB_PATH) && watch16) {
    const dbData = JSON.parse(fs.readFileSync(SITE_DB_PATH, "utf8"));
    const prod = (dbData.products || []).find((p) => p.slug === spec.slug);
    if (prod) {
      prod.videoUrl = watch16;
      fs.writeFileSync(SITE_DB_PATH, JSON.stringify(dbData, null, 2), "utf8");
    }
  } else if (spec.type === "blog" && fs.existsSync(BLOG_POSTS_PATH) && (watch16 || watch9)) {
    const blogs = JSON.parse(fs.readFileSync(BLOG_POSTS_PATH, "utf8"));
    const post = blogs.find((b) => b.slug === spec.slug);
    if (post) {
      if (watch16) post.youtube16x9Url = watch16;
      if (watch9 || watch16) post.youtubeVideoUrl = watch9 || watch16;
      fs.writeFileSync(BLOG_POSTS_PATH, JSON.stringify(blogs, null, 2), "utf8");
    }
  }
}

async function main() {
  loadEnvFile(path.join(REPO_ROOT, ".env.local"));
  loadEnvFile(path.join(REPO_ROOT, ".env"));

  const opts = parseArgs(process.argv.slice(2));
  console.log(
    `[Digi Guvenlik Video Otomasyonu] dryRun=${opts.dryRun} type=${opts.type} slug=${opts.slug || "-"} limit=${opts.limit} workers=${opts.workers || "auto"}`
  );

  const items = await selectQueueItems({
    type: opts.type,
    slug: opts.slug,
    limit: opts.limit,
    includePublished: opts.dryRun || Boolean(opts.slug),
  });

  if (items.length === 0) {
    console.log("İşlenecek konu bulunamadı.");
    return;
  }

  const outDir = opts.dryRun
    ? DRY_RUN_OUT_DIR
    : fs.mkdtempSync(path.join(os.tmpdir(), "dg-video-out-"));
  fs.mkdirSync(outDir, { recursive: true });

  const store = loadYoutubeVideosStore();
  let hasYoutubeFailure = false;
  let hasAnyUploadAcrossRun = false;

  for (const spec of items) {
    console.log(`\n>>> İşleniyor: [${spec.type}] ${spec.slug} — ${spec.title}`);
    const workDir = fs.mkdtempSync(path.join(os.tmpdir(), `dg-hf-${spec.slug.slice(0, 24)}-`));

    try {
      const assetsDir = path.join(workDir, "media-pool");
      const mediaAssets = await resolveStockMedia({
        siteImages: spec.siteImages,
        stockQueries: spec.stockQueries,
        keywords: spec.keywords,
        assetsDir,
        targetCount: 4,
        orientation: "horizontal",
      });

      const out16x9Path = path.join(outDir, `${spec.slug}-16x9.mp4`);
      const out9x16Path = path.join(outDir, `${spec.slug}-9x16.mp4`);
      const outThumbPath = path.join(outDir, `${spec.slug}-thumb.jpg`);
      const manifestPath = path.join(outDir, `${spec.slug}-manifest.json`);

      const renderRes = await renderDualFormatVideo({
        spec,
        mediaAssets,
        workDir,
        out16x9Path,
        out9x16Path,
        outThumbPath,
        workers: opts.workers,
      });

      const meta = buildPlatformMetadata(spec);

      let publishResults = {
        youtube16x9: { status: "dry-run" },
        youtubeShorts: { status: "dry-run" },
        facebook: { status: "dry-run" },
        instagram: { status: "dry-run" },
        tiktok: { status: "dry-run" },
        pinterest: { status: "dry-run" },
        x: { status: "dry-run" },
        linkedin: { status: "dry-run" },
      };

      if (!opts.dryRun) {
        publishResults = await publishToAllPlatforms({
          spec,
          meta,
          video16x9Path: out16x9Path,
          video9x16Path: out9x16Path,
          thumbPath: outThumbPath,
        });

        console.log("[PAYLAŞIM ÖZETİ]");
        for (const platform of [
          "youtube16x9",
          "youtubeShorts",
          "facebook",
          "instagram",
          "tiktok",
          "pinterest",
          "x",
          "linkedin",
        ]) {
          const res = publishResults[platform] || { status: "unknown" };
          const detail = res.id
            ? `id=${res.id}`
            : res.error
              ? `error=${res.error}`
              : res.reason
                ? `reason=${res.reason}`
                : "";
          console.log(`  - ${platform}: ${res.status}${detail ? ` (${detail})` : ""}`);
        }

        const yt16Id = publishResults.youtube16x9?.id || null;
        const yt9Id = publishResults.youtubeShorts?.id || null;
        const anySocialUploaded = [
          "facebook",
          "instagram",
          "tiktok",
          "pinterest",
          "x",
          "linkedin",
        ].some((p) => publishResults[p]?.status === "uploaded");
        const anyUploaded = Boolean(yt16Id || yt9Id || anySocialUploaded);
        const ytFailed =
          publishResults.youtube16x9?.status === "failed" ||
          publishResults.youtubeShorts?.status === "failed";

        if (anyUploaded) {
          hasAnyUploadAcrossRun = true;
          const existingIdx = store.items.findIndex((i) => i.key === spec.key);
          const record = {
            key: spec.key,
            type: spec.type,
            slug: spec.slug,
            title: spec.title,
            categorySlug: spec.categorySlug,
            videoId16x9: yt16Id,
            shortsId9x16: yt9Id,
            youtubeUrl: yt16Id ? `https://www.youtube.com/watch?v=${yt16Id}` : null,
            shortsUrl: yt9Id ? `https://www.youtube.com/shorts/${yt9Id}` : null,
            publishedAt: new Date().toISOString(),
            source: "hyperframes-automation",
            social: {
              facebook: publishResults.facebook,
              instagram: publishResults.instagram,
              tiktok: publishResults.tiktok,
              pinterest: publishResults.pinterest,
              x: publishResults.x,
              linkedin: publishResults.linkedin,
            },
          };
          if (existingIdx >= 0) {
            store.items[existingIdx] = record;
          } else {
            store.items.push(record);
          }
          saveYoutubeVideosStore(store);
          syncLegacyJsonRecord(spec, yt16Id, yt9Id);
        }

        if (ytFailed) {
          hasYoutubeFailure = true;
          console.error(
            `[YOUTUBE HATA] ${spec.slug} yüklemesi başarısız! ` +
              `16:9=${publishResults.youtube16x9?.status}${publishResults.youtube16x9?.error ? ` (${publishResults.youtube16x9.error})` : ""} | ` +
              `9:16=${publishResults.youtubeShorts?.status}${publishResults.youtubeShorts?.error ? ` (${publishResults.youtubeShorts.error})` : ""}`
          );
        }
      }

      const manifest = {
        generatedAt: new Date().toISOString(),
        dryRun: opts.dryRun,
        brand: {
          name: "Digi Güvenlik",
          url: "https://digiguvenlik.company",
          phone: "0 216 825 10 57",
        },
        item: {
          key: spec.key,
          type: spec.type,
          slug: spec.slug,
          categorySlug: spec.categorySlug,
          categoryName: spec.categoryName,
          title: spec.title,
          url: spec.url,
        },
        outputs: {
          video16x9: path.relative(REPO_ROOT, out16x9Path).replace(/\\/g, "/"),
          video9x16: path.relative(REPO_ROOT, out9x16Path).replace(/\\/g, "/"),
          thumbnail: path.relative(REPO_ROOT, outThumbPath).replace(/\\/g, "/"),
        },
        audio: {
          voice: renderRes.audio.voice,
          rate: renderRes.audio.rate,
          tempoApplied: renderRes.audio.tempoApplied,
          totalSpeechSec: renderRes.audio.totalSpeechSec,
          sceneTimings: renderRes.audio.sceneTimings,
        },
        mediaSources: mediaAssets.map((m) => ({
          index: m.index,
          source: m.source,
          label: m.label,
        })),
        platforms: meta,
        publishResults,
      };

      fs.writeFileSync(manifestPath, JSON.stringify(manifest, null, 2), "utf8");
      console.log(`[TAMAMLANDI] 16:9 -> ${out16x9Path}`);
      console.log(`[TAMAMLANDI] 9:16 -> ${out9x16Path}`);
      console.log(`[TAMAMLANDI] Manifest -> ${manifestPath}`);
    } finally {
      try {
        fs.rmSync(workDir, { recursive: true, force: true, maxRetries: 3, retryDelay: 500 });
      } catch {
        // Ignore transient Windows file lock on temp dir
      }
    }
  }

  if (!opts.dryRun) {
    try {
      fs.rmSync(outDir, { recursive: true, force: true, maxRetries: 3, retryDelay: 500 });
    } catch {
      // Ignore transient Windows file lock on temp dir
    }

    if (hasYoutubeFailure || !hasAnyUploadAcrossRun) {
      console.error(
        `[BAŞARISIZ ÖZET] Video otomasyonu tamamlanamadı (hasYoutubeFailure=${hasYoutubeFailure}, hasAnyUpload=${hasAnyUploadAcrossRun}). ` +
          `Paylaşım yapılan sosyal kayıtlar tekrar spamlanmaması için kaydedildi; YouTube kimlik bilgilerini/loglarını kontrol edin.`
      );
      process.exitCode = 1;
    }
  }
}

main().catch((err) => {
  console.error("[HATA]", err);
  process.exit(1);
});
