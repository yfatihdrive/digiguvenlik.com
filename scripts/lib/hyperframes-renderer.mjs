import fs from "node:fs";
import path from "node:path";
import { spawnSync } from "node:child_process";

const REPO_ROOT = process.cwd();
const DEFAULT_WIN_FFMPEG =
  "C:\\Users\\Monster\\AppData\\Local\\ffmpeg\\ffmpeg-9.0.2-essentials_build\\bin\\ffmpeg.exe";
const DEFAULT_WIN_FFPROBE =
  "C:\\Users\\Monster\\AppData\\Local\\ffmpeg\\ffmpeg-9.0.2-essentials_build\\bin\\ffprobe.exe";

function resolveBinary(envKey, cmdName, winFallback) {
  const fromEnv = (process.env[envKey] || "").trim();
  if (fromEnv && fs.existsSync(fromEnv)) return fromEnv;
  if (process.platform === "win32" && winFallback && fs.existsSync(winFallback)) {
    return winFallback;
  }
  return cmdName;
}

export const FFMPEG_BIN = resolveBinary("FFMPEG_PATH", "ffmpeg", DEFAULT_WIN_FFMPEG);
export const FFPROBE_BIN = resolveBinary("FFPROBE_PATH", "ffprobe", DEFAULT_WIN_FFPROBE);
export const EDGE_TTS_BIN = resolveBinary("EDGE_TTS_PATH", "edge-tts", null);
export const HYPERFRAMES_BIN = resolveBinary("HYPERFRAMES_PATH", "hyperframes", null);

const TARGET_TOTAL_SEC = 60.0;
const MAX_SPEECH_SEC = 54.0;
const GSAP_CDN_URL = "https://cdn.jsdelivr.net/npm/gsap@3.15.0/dist/gsap.min.js";
const GSAP_CACHE_PATH = path.join(REPO_ROOT, ".cache", "gsap-3.15.0.min.js");

function runCmd(bin, args, opts = {}) {
  const isWin = process.platform === "win32";
  const base = path.basename(bin).toLowerCase();
  const needsShell = isWin && (base === "hyperframes" || base.endsWith(".cmd") || base.endsWith(".bat"));
  const res = spawnSync(bin, args, {
    encoding: "utf8",
    stdio: opts.capture ? ["ignore", "pipe", "pipe"] : "inherit",
    shell: needsShell,
    cwd: opts.cwd || REPO_ROOT,
    env: { ...process.env, ...(opts.env || {}) },
  });
  if (res.error) {
    throw res.error;
  }
  if (res.status !== 0) {
    const errOut = (res.stderr || res.stdout || "").trim();
    throw new Error(`Command failed (${bin} ${args.join(" ")}): ${errOut || `exit ${res.status}`}`);
  }
  return res;
}

function escapeHtml(str = "") {
  return String(str)
    .replace(/&/g, "&amp;")
    .replace(/</g, "&lt;")
    .replace(/>/g, "&gt;")
    .replace(/"/g, "&quot;")
    .replace(/'/g, "&#39;");
}

function clampText(str = "", maxLen = 80) {
  const clean = String(str || "").replace(/\s+/g, " ").trim();
  if (clean.length <= maxLen) return clean;
  const cut = clean.slice(0, maxLen - 1);
  const lastSpace = cut.lastIndexOf(" ");
  return (lastSpace > maxLen * 0.5 ? cut.slice(0, lastSpace) : cut).trim() + "…";
}

export function probeDuration(mediaPath) {
  const res = runCmd(
    FFPROBE_BIN,
    [
      "-v",
      "error",
      "-show_entries",
      "format=duration",
      "-of",
      "default=noprint_wrappers=1:nokey=1",
      mediaPath,
    ],
    { capture: true }
  );
  const val = parseFloat((res.stdout || "").trim());
  if (!Number.isFinite(val) || val <= 0) {
    throw new Error(`Could not probe duration for ${mediaPath}`);
  }
  return val;
}

function buildAtempoChain(factor) {
  const filters = [];
  let rem = factor;
  while (rem > 2.0) {
    filters.push("atempo=2.0");
    rem /= 2.0;
  }
  while (rem < 0.5) {
    filters.push("atempo=0.5");
    rem /= 0.5;
  }
  filters.push(`atempo=${rem.toFixed(4)}`);
  return filters.join(",");
}

async function ensureGsapLocal(targetDir) {
  const dest = path.join(targetDir, "gsap.min.js");
  if (fs.existsSync(GSAP_CACHE_PATH)) {
    fs.copyFileSync(GSAP_CACHE_PATH, dest);
    return "./gsap.min.js";
  }
  try {
    const res = await fetch(GSAP_CDN_URL, { signal: AbortSignal.timeout(10000) });
    if (res.ok) {
      const text = await res.text();
      if (text.includes("gsap")) {
        fs.mkdirSync(path.dirname(GSAP_CACHE_PATH), { recursive: true });
        fs.writeFileSync(GSAP_CACHE_PATH, text, "utf8");
        fs.writeFileSync(dest, text, "utf8");
        return "./gsap.min.js";
      }
    }
  } catch {
    // fallback to CDN URL in HTML
  }
  return GSAP_CDN_URL;
}

/**
 * Synthesizes 6 Turkish edge-tts clips, fits total speech <= 54s via FFmpeg atempo if needed,
 * computes exact 60.00s scene timings, and produces loudnorm + ambient mixed AAC 192k 48kHz stereo audio.
 */
export function buildVoiceAndMixedAudio(scenes, audioWorkDir) {
  fs.mkdirSync(audioWorkDir, { recursive: true });
  const voice = (process.env.TTS_VOICE || "tr-TR-AhmetNeural").trim();
  const rate = (process.env.TTS_RATE || "+8%").trim();

  const rawClips = [];
  for (let i = 0; i < scenes.length; i++) {
    const idx = i + 1;
    const text = String(scenes[i].narration || "").replace(/\s+/g, " ").trim();
    const txtPath = path.join(audioWorkDir, `scene-${idx}.txt`);
    const rawMp3 = path.join(audioWorkDir, `scene-${idx}-raw.mp3`);
    fs.writeFileSync(txtPath, text, "utf8");
    runCmd(
      EDGE_TTS_BIN,
      ["--voice", voice, `--rate=${rate}`, "--file", txtPath, "--write-media", rawMp3],
      { capture: true }
    );
    const dur = probeDuration(rawMp3);
    rawClips.push({ idx, rawMp3, dur });
  }

  let totalSpeech = rawClips.reduce((acc, c) => acc + c.dur, 0);
  let tempoApplied = 1.0;

  if (totalSpeech > MAX_SPEECH_SEC) {
    tempoApplied = totalSpeech / 51.5;
    const filterChain = buildAtempoChain(tempoApplied);
    for (const clip of rawClips) {
      const fitted = path.join(audioWorkDir, `scene-${clip.idx}-fit.mp3`);
      runCmd(
        FFMPEG_BIN,
        ["-y", "-i", clip.rawMp3, "-filter:a", filterChain, "-c:a", "libmp3lame", "-q:a", "2", fitted],
        { capture: true }
      );
      clip.path = fitted;
      clip.dur = probeDuration(fitted);
    }
    totalSpeech = rawClips.reduce((acc, c) => acc + c.dur, 0);
  } else {
    for (const clip of rawClips) {
      clip.path = clip.rawMp3;
    }
  }

  // Compute exact 60.00s scene timing slots (guaranteed positive >= 4.0s per scene)
  const rawWeights = rawClips.map((c, idx) => Math.max(4.0, c.dur + (idx === 5 ? 1.2 : 0.7)));
  const totalWeight = rawWeights.reduce((a, b) => a + b, 0);
  const durations = rawWeights.map((w) => Math.round(((w / totalWeight) * TARGET_TOTAL_SEC) * 100) / 100);
  const sumExceptLast = durations.slice(0, 5).reduce((a, b) => a + b, 0);
  durations[5] = Math.round((TARGET_TOTAL_SEC - sumExceptLast) * 100) / 100;

  const sceneTimings = [];
  let cursor = 0;
  for (let i = 0; i < 6; i++) {
    const start = Math.round(cursor * 100) / 100;
    const duration = durations[i];
    const speechStart = Math.round((start + 0.25) * 100) / 100;
    sceneTimings.push({
      index: i + 1,
      start,
      duration,
      speechStart,
      speechDuration: Math.round(rawClips[i].dur * 100) / 100,
    });
    cursor += duration;
  }

  // Step A: Assemble & loudnorm speech track to exact 60.00s
  const speechArgs = ["-y"];
  for (const clip of rawClips) {
    speechArgs.push("-i", clip.path);
  }
  const delayParts = sceneTimings.map((t, idx) => {
    const delayMs = Math.max(0, Math.round(t.speechStart * 1000));
    return `[${idx}:a]aresample=48000,aformat=sample_fmts=fltp:channel_layouts=stereo,adelay=${delayMs}|${delayMs}[v${idx}]`;
  });
  const mixInputs = sceneTimings.map((_, idx) => `[v${idx}]`).join("");
  const speechFilter = `${delayParts.join(";")};${mixInputs}amix=inputs=6:duration=longest:normalize=0,apad=whole_dur=60,atrim=0:60,loudnorm=I=-16:TP=-1.5:LRA=11[speech]`;
  const speechWav = path.join(audioWorkDir, "speech_norm.wav");
  runCmd(
    FFMPEG_BIN,
    [...speechArgs, "-filter_complex", speechFilter, "-map", "[speech]", "-ar", "48000", "-ac", "2", speechWav],
    { capture: true }
  );

  // Step B: Synthesize warm ambient bed (aevalsrc + lowpass + aecho), mix with speech + alimiter=limit=0.95 -> AAC 192k 48kHz stereo
  const mixedM4a = path.join(audioWorkDir, "mixed_audio.m4a");
  const ambientExpr =
    "0.22*sin(2*PI*130.81*t)+0.16*sin(2*PI*196.00*t)+0.14*sin(2*PI*246.94*t)+0.10*sin(2*PI*329.63*t)+0.08*sin(2*PI*65.41*t)";
  const mixFilter = [
    `aevalsrc='${ambientExpr}':s=48000:d=60[amb_raw]`,
    `[amb_raw]aformat=channel_layouts=stereo,lowpass=f=420,aecho=0.8:0.88:60:0.4,afade=t=in:st=0:d=1.5,afade=t=out:st=57.2:d=2.8,volume=0.14[amb]`,
    `[0:a]volume=1.0[sp]`,
    `[sp][amb]amix=inputs=2:duration=first:normalize=0,alimiter=limit=0.95,atrim=0:60[outa]`,
  ].join(";");

  runCmd(
    FFMPEG_BIN,
    [
      "-y",
      "-i",
      speechWav,
      "-filter_complex",
      mixFilter,
      "-map",
      "[outa]",
      "-c:a",
      "aac",
      "-b:a",
      "192k",
      "-ar",
      "48000",
      "-ac",
      "2",
      "-t",
      "60.0",
      mixedM4a,
    ],
    { capture: true }
  );

  return {
    voice,
    rate,
    tempoApplied: Math.round(tempoApplied * 1000) / 1000,
    totalSpeechSec: Math.round(totalSpeech * 100) / 100,
    sceneTimings,
    mixedAudioPath: mixedM4a,
  };
}

function buildCompositionHtml({ format, spec, timings, mediaAssets, gsapSrc }) {
  const isVertical = format === "9:16";
  const width = isVertical ? 1080 : 1920;
  const height = isVertical ? 1920 : 1080;

  const img1 = `./assets/${mediaAssets[0]?.filename || "media-1.jpg"}`;
  const img2 = `./assets/${mediaAssets[1]?.filename || mediaAssets[0]?.filename || "media-1.jpg"}`;
  const img3 = `./assets/${mediaAssets[2]?.filename || mediaAssets[0]?.filename || "media-1.jpg"}`;
  const img4 = `./assets/${mediaAssets[3]?.filename || mediaAssets[1]?.filename || "media-1.jpg"}`;
  const hasBrandIcon = fs.existsSync(path.join(path.dirname(mediaAssets[0]?.localPath || ""), "brand-icon.svg"));

  const [s1, s2, s3, s4, s5, s6] = spec.scenes;
  const [t1, t2, t3, t4, t5, t6] = timings;

  const safeTop = isVertical ? 220 : 28;
  const safeBottom = isVertical ? 340 : 24;
  const safeRight = isVertical ? 120 : 56;
  const safeLeft = isVertical ? 56 : 56;

  // Content area sits comfortably inside HUD top bar and HUD progress bar
  const contentTop = isVertical ? safeTop + 88 : 112;
  const contentBottom = isVertical ? safeBottom + 44 : 84;

  const trustBadges = (s5.badges || [
    "24 Ay Resmi Garanti",
    "Gizli & Kapalı Kargo",
    "Kapıda Ödeme Seçeneği",
    "14 Gün Kolay İade",
    "Aynı Gün Hızlı Kargo",
    "7/24 Teknik Destek",
  ]).slice(0, 6);

  const listItems = (s4.items || []).slice(0, 4);
  const advantageCards = (s3.cards || []).slice(0, 2);
  const statTags = (s2.tags || ["Güvenli Kurulum", "7/24 Destek"]).slice(0, 2);

  return `<!DOCTYPE html>
<html lang="tr">
<head>
  <meta charset="UTF-8" />
  <meta name="viewport" content="width=${width}, initial-scale=1.0" />
  <title>${escapeHtml(spec.title)} — Digi Güvenlik</title>
  <style>
    * { box-sizing: border-box; margin: 0; padding: 0; }
    html, body {
      width: ${width}px;
      height: ${height}px;
      overflow: hidden;
      background: #080E1A;
      color: #F8FAFC;
      font-family: "Inter", "Segoe UI", "DejaVu Sans", Arial, sans-serif;
      -webkit-font-smoothing: antialiased;
    }
    #main {
      position: relative;
      width: ${width}px;
      height: ${height}px;
      overflow: hidden;
      background: #080E1A;
    }
    .clip {
      position: absolute;
      inset: 0;
      width: 100%;
      height: 100%;
      overflow: hidden;
    }
    .scene {
      z-index: 10;
    }
    .bg-media-crop {
      position: absolute;
      inset: 0;
      overflow: hidden;
      z-index: 1;
    }
    .bg-media-crop img {
      width: 100%;
      height: 100%;
      object-fit: cover;
      transform: scale(1.14);
      transform-origin: center center;
      display: block;
      filter: brightness(0.46) contrast(1.06);
    }
    .scrim {
      position: absolute;
      inset: 0;
      z-index: 2;
      background: linear-gradient(
        180deg,
        rgba(8, 14, 26, 0.82) 0%,
        rgba(8, 14, 26, 0.56) 45%,
        rgba(8, 14, 26, 0.90) 100%
      );
    }
    .accent-glow {
      position: absolute;
      width: ${isVertical ? "680px" : "860px"};
      height: ${isVertical ? "680px" : "860px"};
      border-radius: 50%;
      background: radial-gradient(circle, rgba(255, 96, 0, 0.24) 0%, rgba(255, 96, 0, 0) 70%);
      top: ${isVertical ? "18%" : "10%"};
      right: -12%;
      z-index: 2;
      pointer-events: none;
    }
    .scene-inner {
      position: absolute;
      top: ${contentTop}px;
      bottom: ${contentBottom}px;
      left: ${safeLeft}px;
      right: ${safeRight}px;
      z-index: 5;
      display: flex;
      flex-direction: column;
      justify-content: center;
    }

    /* Single HUD Overlay */
    #hud-overlay {
      z-index: 50;
      pointer-events: none;
    }
    .hud-top {
      position: absolute;
      top: ${safeTop}px;
      left: ${safeLeft}px;
      right: ${safeRight}px;
      height: ${isVertical ? "64px" : "60px"};
      display: flex;
      align-items: center;
      justify-content: space-between;
      gap: 16px;
      padding: 0 20px;
      border-radius: 16px;
      background: rgba(11, 17, 32, 0.82);
      border: 1px solid rgba(255, 255, 255, 0.14);
    }
    .hud-brand {
      display: flex;
      align-items: center;
      gap: 12px;
      min-width: 0;
    }
    .hud-logo-dot {
      width: 36px;
      height: 36px;
      border-radius: 10px;
      background: #FF6000;
      display: flex;
      align-items: center;
      justify-content: center;
      flex-shrink: 0;
      font-weight: 900;
      font-size: 18px;
      color: #FFFFFF;
    }
    .hud-logo-dot img {
      width: 24px;
      height: 24px;
      display: block;
    }
    .hud-brand-name {
      font-size: ${isVertical ? "22px" : "22px"};
      font-weight: 800;
      letter-spacing: -0.02em;
      color: #FFFFFF;
      white-space: nowrap;
    }
    .hud-cat-pill {
      padding: 6px 14px;
      border-radius: 999px;
      background: rgba(255, 96, 0, 0.20);
      border: 1px solid rgba(255, 96, 0, 0.55);
      color: #FFB07A;
      font-size: ${isVertical ? "17px" : "16px"};
      font-weight: 700;
      white-space: nowrap;
      overflow: hidden;
      text-overflow: ellipsis;
      max-width: ${isVertical ? "360px" : "480px"};
    }
    .hud-bottom {
      position: absolute;
      bottom: ${safeBottom}px;
      left: ${safeLeft}px;
      right: ${safeRight}px;
      display: flex;
      flex-direction: column;
      gap: 8px;
    }
    .hud-progress-track {
      width: 100%;
      height: 8px;
      border-radius: 999px;
      background: rgba(255, 255, 255, 0.18);
      overflow: hidden;
    }
    .hud-progress-fill {
      width: 100%;
      height: 100%;
      background: linear-gradient(90deg, #FF6000 0%, #FF9F43 100%);
      transform-origin: left center;
      transform: scaleX(0);
    }

    /* Typography & Cards */
    .hook-badge {
      display: inline-flex;
      align-items: center;
      align-self: flex-start;
      padding: ${isVertical ? "12px 22px" : "10px 20px"};
      border-radius: 999px;
      background: #FF6000;
      color: #FFFFFF;
      font-size: ${isVertical ? "22px" : "20px"};
      font-weight: 800;
      letter-spacing: 0.04em;
      text-transform: uppercase;
      margin-bottom: ${isVertical ? "28px" : "24px"};
      box-shadow: 0 10px 30px rgba(255, 96, 0, 0.35);
    }
    .hero-title {
      font-size: ${isVertical ? "60px" : "74px"};
      line-height: 1.1;
      font-weight: 900;
      letter-spacing: -0.03em;
      color: #FFFFFF;
      margin-bottom: ${isVertical ? "26px" : "22px"};
      text-shadow: 0 4px 24px rgba(0, 0, 0, 0.55);
    }
    .hero-sub {
      font-size: ${isVertical ? "30px" : "30px"};
      line-height: 1.38;
      font-weight: 500;
      color: #E2E8F0;
      max-width: ${isVertical ? "100%" : "82%"};
    }

    .scene-kicker {
      font-size: ${isVertical ? "21px" : "19px"};
      font-weight: 800;
      letter-spacing: 0.08em;
      text-transform: uppercase;
      color: #FF8A3D;
      margin-bottom: 14px;
    }
    .scene-heading {
      font-size: ${isVertical ? "44px" : "50px"};
      line-height: 1.14;
      font-weight: 900;
      letter-spacing: -0.02em;
      color: #FFFFFF;
      margin-bottom: ${isVertical ? "28px" : "28px"};
    }

    /* Scene 2: Stat + Framed Visual + 2 Tags */
    .s2-grid {
      display: grid;
      grid-template-columns: ${isVertical ? "1fr" : "1.05fr 0.95fr"};
      gap: ${isVertical ? "28px" : "42px"};
      align-items: center;
    }
    .stat-card {
      background: rgba(15, 23, 42, 0.88);
      border: 1px solid rgba(255, 255, 255, 0.14);
      border-left: 8px solid #FF6000;
      border-radius: 24px;
      padding: ${isVertical ? "30px 28px" : "38px 36px"};
    }
    .stat-value {
      font-size: ${isVertical ? "68px" : "78px"};
      line-height: 1.05;
      font-weight: 900;
      color: #FF8A3D;
      margin-bottom: 12px;
      letter-spacing: -0.03em;
    }
    .stat-label {
      font-size: ${isVertical ? "28px" : "28px"};
      line-height: 1.3;
      font-weight: 700;
      color: #FFFFFF;
      margin-bottom: 22px;
    }
    .tag-row {
      display: flex;
      flex-wrap: wrap;
      gap: 12px;
    }
    .stat-tag {
      padding: 10px 18px;
      border-radius: 12px;
      background: rgba(255, 96, 0, 0.18);
      border: 1px solid rgba(255, 96, 0, 0.5);
      color: #FFD2B3;
      font-size: ${isVertical ? "21px" : "20px"};
      font-weight: 700;
    }
    .framed-photo {
      width: 100%;
      height: ${isVertical ? "440px" : "520px"};
      border-radius: 26px;
      overflow: hidden;
      border: 2px solid rgba(255, 255, 255, 0.18);
      background: #FFFFFF;
      box-shadow: 0 24px 60px rgba(0, 0, 0, 0.5);
      display: flex;
      align-items: center;
      justify-content: center;
      padding: 12px;
    }
    .framed-photo img {
      width: 100%;
      height: 100%;
      object-fit: contain;
      display: block;
    }

    /* Scene 3: 2 Advantage Cards */
    .adv-grid {
      display: grid;
      grid-template-columns: ${isVertical ? "1fr" : "1fr 1fr"};
      gap: ${isVertical ? "26px" : "34px"};
    }
    .adv-card {
      background: rgba(15, 23, 42, 0.90);
      border: 1px solid rgba(255, 255, 255, 0.15);
      border-top: 6px solid #FF6000;
      border-radius: 24px;
      padding: ${isVertical ? "32px 28px" : "40px 36px"};
      display: flex;
      flex-direction: column;
      gap: 16px;
    }
    .adv-badge {
      display: inline-flex;
      align-self: flex-start;
      padding: 8px 16px;
      border-radius: 10px;
      background: rgba(255, 96, 0, 0.2);
      color: #FF8A3D;
      font-size: 18px;
      font-weight: 800;
      text-transform: uppercase;
    }
    .adv-title {
      font-size: ${isVertical ? "32px" : "34px"};
      line-height: 1.22;
      font-weight: 800;
      color: #FFFFFF;
    }
    .adv-desc {
      font-size: ${isVertical ? "24px" : "24px"};
      line-height: 1.42;
      color: #CBD5E1;
      font-weight: 400;
    }

    /* Scene 4: 4-Item Numbered List */
    .list-grid {
      display: grid;
      grid-template-columns: ${isVertical ? "1fr" : "1fr 1fr"};
      gap: ${isVertical ? "18px" : "24px"};
    }
    .list-card {
      display: flex;
      align-items: flex-start;
      gap: 20px;
      background: rgba(15, 23, 42, 0.90);
      border: 1px solid rgba(255, 255, 255, 0.14);
      border-radius: 20px;
      padding: ${isVertical ? "24px 22px" : "28px 28px"};
    }
    .list-num {
      width: ${isVertical ? "60px" : "64px"};
      height: ${isVertical ? "60px" : "64px"};
      border-radius: 16px;
      background: #FF6000;
      color: #FFFFFF;
      font-size: ${isVertical ? "26px" : "28px"};
      font-weight: 900;
      display: flex;
      align-items: center;
      justify-content: center;
      flex-shrink: 0;
    }
    .list-text {
      font-size: ${isVertical ? "25px" : "25px"};
      line-height: 1.35;
      font-weight: 600;
      color: #F1F5F9;
    }

    /* Scene 5: Trust & Reference Band */
    .trust-grid {
      display: grid;
      grid-template-columns: ${isVertical ? "1fr 1fr" : "repeat(3, 1fr)"};
      gap: ${isVertical ? "18px" : "22px"};
      margin-bottom: ${isVertical ? "26px" : "28px"};
    }
    .trust-card {
      background: rgba(15, 23, 42, 0.90);
      border: 1px solid rgba(34, 197, 94, 0.35);
      border-radius: 18px;
      padding: ${isVertical ? "22px 18px" : "24px 22px"};
      display: flex;
      align-items: center;
      gap: 14px;
    }
    .trust-check {
      width: 36px;
      height: 36px;
      border-radius: 999px;
      background: rgba(34, 197, 94, 0.2);
      color: #4ADE80;
      font-size: 20px;
      font-weight: 900;
      display: flex;
      align-items: center;
      justify-content: center;
      flex-shrink: 0;
    }
    .trust-label {
      font-size: ${isVertical ? "21px" : "22px"};
      font-weight: 700;
      line-height: 1.25;
      color: #FFFFFF;
    }
    .ref-banner {
      background: linear-gradient(90deg, rgba(255, 96, 0, 0.22) 0%, rgba(15, 23, 42, 0.92) 100%);
      border: 1px solid rgba(255, 96, 0, 0.45);
      border-radius: 20px;
      padding: ${isVertical ? "24px 24px" : "24px 30px"};
      display: flex;
      flex-direction: column;
      gap: 8px;
    }
    .ref-title {
      font-size: ${isVertical ? "24px" : "24px"};
      font-weight: 800;
      color: #FFB07A;
    }
    .ref-desc {
      font-size: ${isVertical ? "22px" : "22px"};
      color: #E2E8F0;
      line-height: 1.35;
    }

    /* Scene 6: Closing CTA */
    .cta-box {
      background: rgba(15, 23, 42, 0.92);
      border: 2px solid rgba(255, 96, 0, 0.65);
      border-radius: 28px;
      padding: ${isVertical ? "40px 32px" : "46px 48px"};
      display: flex;
      flex-direction: column;
      gap: ${isVertical ? "24px" : "24px"};
      box-shadow: 0 28px 70px rgba(0, 0, 0, 0.55);
    }
    .cta-title {
      font-size: ${isVertical ? "48px" : "56px"};
      line-height: 1.12;
      font-weight: 900;
      color: #FFFFFF;
    }
    .cta-sub {
      font-size: ${isVertical ? "25px" : "26px"};
      line-height: 1.35;
      color: #CBD5E1;
    }
    .cta-row {
      display: flex;
      flex-direction: ${isVertical ? "column" : "row"};
      gap: 18px;
    }
    .cta-pill-primary {
      flex: 1;
      background: #FF6000;
      color: #FFFFFF;
      border-radius: 18px;
      padding: ${isVertical ? "22px 24px" : "22px 28px"};
      display: flex;
      flex-direction: column;
      gap: 4px;
    }
    .cta-pill-secondary {
      flex: 1;
      background: rgba(255, 255, 255, 0.08);
      border: 1px solid rgba(255, 255, 255, 0.24);
      color: #FFFFFF;
      border-radius: 18px;
      padding: ${isVertical ? "22px 24px" : "22px 28px"};
      display: flex;
      flex-direction: column;
      gap: 4px;
    }
    .cta-pill-k {
      font-size: 16px;
      font-weight: 700;
      text-transform: uppercase;
      letter-spacing: 0.06em;
      opacity: 0.88;
    }
    .cta-pill-v {
      font-size: ${isVertical ? "30px" : "30px"};
      font-weight: 900;
      letter-spacing: -0.01em;
    }
  </style>
</head>
<body>
  <div id="main" data-composition-id="main" data-width="${width}" data-height="${height}" data-fps="30" data-duration="60">
    <!-- Single Fullscreen HUD Overlay (No .clip on children) -->
    <div id="hud-overlay" class="clip" data-start="0" data-duration="60">
      <div class="hud-top">
        <div class="hud-brand">
          <div class="hud-logo-dot">${hasBrandIcon ? `<img src="./assets/brand-icon.svg" alt="DG" />` : "DG"}</div>
          <span class="hud-brand-name">Digi Güvenlik</span>
        </div>
        <span class="hud-cat-pill">${escapeHtml(clampText(spec.categoryName || "Güvenlik Teknolojileri", 30))}</span>
      </div>
      <div class="hud-bottom">
        <div class="hud-progress-track">
          <div id="hud-progress-fill" class="hud-progress-fill"></div>
        </div>
      </div>
    </div>

    <!-- Scene 1: Hook & Main Title (Ken Burns) -->
    <section id="scene-1" class="clip scene" data-start="${t1.start}" data-duration="${t1.duration}">
      <div class="bg-media-crop"><img id="s1-bg" src="${img1}" alt="" /></div>
      <div class="scrim"></div>
      <div class="accent-glow"></div>
      <div class="scene-inner">
        <div id="s1-badge" class="hook-badge">${escapeHtml(clampText(s1.hook || "ÖNE ÇIKAN ÇÖZÜM", 32))}</div>
        <h1 id="s1-title" class="hero-title">${escapeHtml(clampText(s1.title, isVertical ? 54 : 68))}</h1>
        <p id="s1-sub" class="hero-sub">${escapeHtml(clampText(s1.subtitle, isVertical ? 96 : 115))}</p>
      </div>
    </section>

    <!-- Scene 2: Key Stat / Highlight + Framed Image + 2 Tags -->
    <section id="scene-2" class="clip scene" data-start="${t2.start}" data-duration="${t2.duration}">
      <div class="bg-media-crop"><img id="s2-bg" src="${img2}" alt="" /></div>
      <div class="scrim"></div>
      <div class="scene-inner">
        <div class="scene-kicker">ÖNE ÇIKAN TEKNİK GÜÇ</div>
        <div class="s2-grid">
          <div id="s2-stat" class="stat-card">
            <div class="stat-value">${escapeHtml(clampText(s2.statValue || "24 Ay", 18))}</div>
            <div class="stat-label">${escapeHtml(clampText(s2.statLabel || "Kesintisiz Güvenlik Performansı", 62))}</div>
            <div class="tag-row">
              ${statTags.map((tg) => `<span class="stat-tag">${escapeHtml(clampText(tg, 24))}</span>`).join("")}
            </div>
          </div>
          <div id="s2-frame" class="framed-photo">
            <img src="${img1}" alt="" />
          </div>
        </div>
      </div>
    </section>

    <!-- Scene 3: 2 Advantage / Feature Cards -->
    <section id="scene-3" class="clip scene" data-start="${t3.start}" data-duration="${t3.duration}">
      <div class="bg-media-crop"><img id="s3-bg" src="${img3}" alt="" /></div>
      <div class="scrim"></div>
      <div class="scene-inner">
        <div class="scene-kicker">NEDEN BU ÇÖZÜM?</div>
        <h2 class="scene-heading">${escapeHtml(clampText(s3.heading || "İki Temel Avantaj", 44))}</h2>
        <div class="adv-grid">
          ${advantageCards
            .map(
              (c, idx) => `
          <div id="s3-card-${idx}" class="adv-card">
            <span class="adv-badge">AVANTAJ 0${idx + 1}</span>
            <h3 class="adv-title">${escapeHtml(clampText(c.title, 44))}</h3>
            <p class="adv-desc">${escapeHtml(clampText(c.description, isVertical ? 110 : 120))}</p>
          </div>`
            )
            .join("")}
        </div>
      </div>
    </section>

    <!-- Scene 4: 4-Item Numbered List (01-04 Staggered) -->
    <section id="scene-4" class="clip scene" data-start="${t4.start}" data-duration="${t4.duration}">
      <div class="bg-media-crop"><img id="s4-bg" src="${img4}" alt="" /></div>
      <div class="scrim"></div>
      <div class="scene-inner">
        <div class="scene-kicker">ADIM ADIM ÖZELLİKLER</div>
        <h2 class="scene-heading">${escapeHtml(clampText(s4.heading || "4 Kritik Özellik", 44))}</h2>
        <div class="list-grid">
          ${listItems
            .map(
              (item, idx) => `
          <div id="s4-item-${idx}" class="list-card">
            <div class="list-num">0${idx + 1}</div>
            <div class="list-text">${escapeHtml(clampText(item, isVertical ? 76 : 86))}</div>
          </div>`
            )
            .join("")}
        </div>
      </div>
    </section>

    <!-- Scene 5: Trust & Official Badges / Reference Band -->
    <section id="scene-5" class="clip scene" data-start="${t5.start}" data-duration="${t5.duration}">
      <div class="bg-media-crop"><img id="s5-bg" src="${img2}" alt="" /></div>
      <div class="scrim"></div>
      <div class="scene-inner">
        <div class="scene-kicker">RESMİ GÜVENCE & HİZMET STANDARTLARI</div>
        <h2 class="scene-heading">${escapeHtml(clampText(s5.heading || "Digi Güvenlik Güvencesi", 42))}</h2>
        <div class="trust-grid">
          ${trustBadges
            .map(
              (b, idx) => `
          <div id="s5-badge-${idx}" class="trust-card">
            <div class="trust-check">✓</div>
            <div class="trust-label">${escapeHtml(clampText(b, 28))}</div>
          </div>`
            )
            .join("")}
        </div>
        <div id="s5-ref" class="ref-banner">
          <div class="ref-title">DİGİ GÜVENLİK TEKNOLOJİ A.Ş. • KURUMSAL STANDART</div>
          <div class="ref-desc">${escapeHtml(clampText(s5.referenceText || "Türkiye geneli gizli paketleme, teknik kurulum desteği ve faturalı 24 ay garanti.", 105))}</div>
        </div>
      </div>
    </section>

    <!-- Scene 6: Closing CTA -->
    <section id="scene-6" class="clip scene" data-start="${t6.start}" data-duration="${t6.duration}">
      <div class="bg-media-crop"><img id="s6-bg" src="${img1}" alt="" /></div>
      <div class="scrim"></div>
      <div class="accent-glow"></div>
      <div class="scene-inner">
        <div id="s6-cta" class="cta-box">
          <div class="scene-kicker" style="margin-bottom: 0;">HEMEN İNCELEYİN & TEKLİF ALIN</div>
          <h2 class="cta-title">${escapeHtml(clampText(s6.title || "Güvenliğinizi Şansa Bırakmayın", 44))}</h2>
          <p class="cta-sub">${escapeHtml(clampText(s6.subtitle || "Online sipariş, aynı gün gizli kargo ve ücretsiz teknik destek için bize ulaşın.", 100))}</p>
          <div class="cta-row">
            <div class="cta-pill-primary">
              <span class="cta-pill-k">WEB SİTESİ & ONLINE SİPARİŞ</span>
              <span class="cta-pill-v">digiguvenlik.company</span>
            </div>
            <div class="cta-pill-secondary">
              <span class="cta-pill-k">TELEFON & WHATSAPP DESTEK</span>
              <span class="cta-pill-v">0 216 825 10 57</span>
            </div>
          </div>
        </div>
      </div>
    </section>
  </div>

  <script src="${gsapSrc}"></script>
  <script>
    (function () {
      const tl = gsap.timeline({ paused: true });

      // Global HUD progress bar over full 60s
      tl.fromTo("#hud-progress-fill", { scaleX: 0 }, { scaleX: 1, duration: 60, ease: "none" }, 0);

      // Scene 1: Ken Burns + Hero reveal
      tl.fromTo("#s1-bg", { scale: 1.14, x: 0, y: 0 }, { scale: 1.24, x: -18, y: -12, duration: ${t1.duration}, ease: "none" }, ${t1.start});
      tl.fromTo("#s1-badge", { y: 20, opacity: 0 }, { y: 0, opacity: 1, duration: 0.45, ease: "power2.out" }, ${t1.start});
      tl.fromTo("#s1-title", { y: 28, opacity: 0 }, { y: 0, opacity: 1, duration: 0.55, ease: "power2.out" }, ${(t1.start + 0.12).toFixed(2)});
      tl.fromTo("#s1-sub", { y: 24, opacity: 0 }, { y: 0, opacity: 1, duration: 0.55, ease: "power2.out" }, ${(t1.start + 0.25).toFixed(2)});

      // Scene 2: Key Stat + Framed Image
      tl.fromTo("#s2-bg", { scale: 1.16 }, { scale: 1.24, duration: ${t2.duration}, ease: "none" }, ${t2.start});
      tl.fromTo("#s2-stat", { x: -32, opacity: 0 }, { x: 0, opacity: 1, duration: 0.55, ease: "power2.out" }, ${t2.start});
      tl.fromTo("#s2-frame", { x: 32, opacity: 0, scale: 0.96 }, { x: 0, opacity: 1, scale: 1, duration: 0.6, ease: "power2.out" }, ${(t2.start + 0.12).toFixed(2)});

      // Scene 3: 2 Advantage Cards
      tl.fromTo("#s3-bg", { scale: 1.14 }, { scale: 1.22, duration: ${t3.duration}, ease: "none" }, ${t3.start});
      tl.fromTo(["#s3-card-0", "#s3-card-1"], { y: 34, opacity: 0 }, { y: 0, opacity: 1, duration: 0.55, stagger: 0.28, ease: "power2.out" }, ${t3.start});

      // Scene 4: 4-Item Staggered List
      tl.fromTo("#s4-bg", { scale: 1.15 }, { scale: 1.23, duration: ${t4.duration}, ease: "none" }, ${t4.start});
      tl.fromTo(["#s4-item-0", "#s4-item-1", "#s4-item-2", "#s4-item-3"], { y: 28, opacity: 0 }, { y: 0, opacity: 1, duration: 0.45, stagger: 0.22, ease: "power2.out" }, ${t4.start});

      // Scene 5: Trust Badges + Reference Band
      tl.fromTo("#s5-bg", { scale: 1.14 }, { scale: 1.22, duration: ${t5.duration}, ease: "none" }, ${t5.start});
      tl.fromTo(".trust-card", { scale: 0.94, opacity: 0 }, { scale: 1, opacity: 1, duration: 0.4, stagger: 0.12, ease: "power2.out" }, ${t5.start});
      tl.fromTo("#s5-ref", { y: 24, opacity: 0 }, { y: 0, opacity: 1, duration: 0.5, ease: "power2.out" }, ${(t5.start + 0.45).toFixed(2)});

      // Scene 6: Closing CTA
      tl.fromTo("#s6-bg", { scale: 1.14 }, { scale: 1.22, duration: ${t6.duration}, ease: "none" }, ${t6.start});
      tl.fromTo("#s6-cta", { scale: 0.95, y: 24, opacity: 0 }, { scale: 1, y: 0, opacity: 1, duration: 0.55, ease: "power2.out" }, ${t6.start});

      window.__timelines = window.__timelines || {};
      window.__timelines["main"] = tl;
    })();
  </script>
</body>
</html>
`;
}

function renderCompositionFormat({ format, spec, timings, mediaAssets, workDir, outMp4Path, mixedAudioPath, workers }) {
  const fmtDir = path.join(workDir, format.replace(":", "x"));
  const assetsDir = path.join(fmtDir, "assets");
  fs.mkdirSync(assetsDir, { recursive: true });

  // Copy mediaAssets + brand SVGs into format's local assets directory
  for (const m of mediaAssets) {
    if (fs.existsSync(m.localPath)) {
      fs.copyFileSync(m.localPath, path.join(assetsDir, m.filename));
    }
  }
  const srcMediaDir = path.dirname(mediaAssets[0]?.localPath || "");
  for (const svgName of ["brand-icon.svg", "brand-logo.svg"]) {
    const svgPath = path.join(srcMediaDir, svgName);
    if (fs.existsSync(svgPath)) {
      fs.copyFileSync(svgPath, path.join(assetsDir, svgName));
    }
  }

  return ensureGsapLocal(fmtDir).then((gsapSrc) => {
    const html = buildCompositionHtml({ format, spec, timings, mediaAssets, gsapSrc });
    fs.writeFileSync(path.join(fmtDir, "index.html"), html, "utf8");

    const silentMp4 = path.join(fmtDir, "silent.mp4");
    const renderArgs = [
      "render",
      fmtDir,
      "--output",
      silentMp4,
      "--fps",
      "30",
      "--quality",
      "looks",
    ];
    if (workers && Number(workers) > 0) {
      renderArgs.push("--workers", String(workers));
    }

    runCmd(HYPERFRAMES_BIN, renderArgs, { cwd: fmtDir });

    fs.mkdirSync(path.dirname(outMp4Path), { recursive: true });
    runCmd(
      FFMPEG_BIN,
      [
        "-y",
        "-i",
        silentMp4,
        "-i",
        mixedAudioPath,
        "-map",
        "0:v:0",
        "-map",
        "1:a:0",
        "-c:v",
        "copy",
        "-c:a",
        "copy",
        "-t",
        "60.0",
        "-movflags",
        "+faststart",
        outMp4Path,
      ],
      { capture: true }
    );

    return { format, outMp4Path, fmtDir };
  });
}

export function extractThumbnailFromVideo(video16x9Path, outThumbPath, timestampSec = 2.5) {
  fs.mkdirSync(path.dirname(outThumbPath), { recursive: true });
  runCmd(
    FFMPEG_BIN,
    [
      "-y",
      "-ss",
      String(timestampSec),
      "-i",
      video16x9Path,
      "-frames:v",
      "1",
      "-vf",
      "scale=1280:720",
      "-q:v",
      "2",
      outThumbPath,
    ],
    { capture: true }
  );
  return outThumbPath;
}

/**
 * Full 60.00s Dual-Format (16:9 + 9:16) HyperFrames + edge-tts + FFmpeg render pipeline.
 */
export async function renderDualFormatVideo({
  spec,
  mediaAssets,
  workDir,
  out16x9Path,
  out9x16Path,
  outThumbPath,
  workers = null,
}) {
  fs.mkdirSync(workDir, { recursive: true });
  const audioDir = path.join(workDir, "audio");
  const audioResult = buildVoiceAndMixedAudio(spec.scenes, audioDir);

  await renderCompositionFormat({
    format: "16:9",
    spec,
    timings: audioResult.sceneTimings,
    mediaAssets,
    workDir,
    outMp4Path: out16x9Path,
    mixedAudioPath: audioResult.mixedAudioPath,
    workers,
  });

  await renderCompositionFormat({
    format: "9:16",
    spec,
    timings: audioResult.sceneTimings,
    mediaAssets,
    workDir,
    outMp4Path: out9x16Path,
    mixedAudioPath: audioResult.mixedAudioPath,
    workers,
  });

  if (outThumbPath) {
    extractThumbnailFromVideo(out16x9Path, outThumbPath, 2.5);
  }

  return {
    audio: audioResult,
    out16x9Path,
    out9x16Path,
    outThumbPath,
  };
}
