import fs from "fs";
import path from "path";
import crypto from "crypto";
import { execSync } from "child_process";

const ROOT = process.cwd();
const errors = [];

function toPosix(p) {
  return p.split(path.sep).join("/");
}

function walkFiles(dirRel, extensions) {
  const dirAbs = path.join(ROOT, dirRel);
  if (!fs.existsSync(dirAbs)) return [];
  const results = [];
  const stack = [dirAbs];
  while (stack.length > 0) {
    const current = stack.pop();
    const entries = fs.readdirSync(current, { withFileTypes: true });
    for (const entry of entries) {
      if (
        entry.name === "node_modules" ||
        entry.name === ".next" ||
        entry.name === ".git" ||
        entry.name === "__pycache__"
      ) {
        continue;
      }
      const full = path.join(current, entry.name);
      if (entry.isDirectory()) {
        stack.push(full);
      } else if (
        !extensions ||
        extensions.some((ext) => entry.name.endsWith(ext))
      ) {
        results.push(toPosix(path.relative(ROOT, full)));
      }
    }
  }
  return results.sort();
}

// 1. data/db.json secret check
function checkDbSecrets() {
  const dbPath = path.join(ROOT, "data", "db.json");
  if (!fs.existsSync(dbPath)) {
    errors.push("[db.json] data/db.json dosyası bulunamadı.");
    return;
  }
  const db = JSON.parse(fs.readFileSync(dbPath, "utf8"));
  const smtp = db.settings?.smtp || {};
  if (String(smtp.user || "").trim()) {
    errors.push("[db.json] settings.smtp.user boş olmalıdır (gizli bilgi repoda tutulmamalı).");
  }
  if (String(smtp.pass || "").trim()) {
    errors.push("[db.json] settings.smtp.pass boş olmalıdır (gizli bilgi repoda tutulmamalı).");
  }

  const wa = db.settings?.whatsappApi;
  if (wa) {
    if (wa.enabled === true) {
      errors.push("[db.json] settings.whatsappApi.enabled repoda false olmalıdır.");
    }
    for (const field of ["apiUrl", "idInstance", "apiTokenInstance", "adminPhone"]) {
      if (String(wa[field] || "").trim()) {
        errors.push(`[db.json] settings.whatsappApi.${field} boş olmalıdır.`);
      }
    }
  }
}

// 2. data/db.json weak password hash check
function checkWeakPasswordHashes() {
  const dbPath = path.join(ROOT, "data", "db.json");
  if (!fs.existsSync(dbPath)) return;
  const db = JSON.parse(fs.readFileSync(dbPath, "utf8"));
  const weakPasswords = ["admin123", "123456", "password", "admin"];
  const weakHashes = new Set(
    weakPasswords.map((pw) =>
      crypto.createHash("sha256").update(pw).digest("hex")
    )
  );

  for (const user of db.users || []) {
    const hash = String(user.passwordHash || "").trim();
    if (hash && weakHashes.has(hash)) {
      errors.push(
        `[db.json] '${user.email || user.role || "kullanıcı"}' için zayıf/varsayılan şifre hash'i tespit edildi.`
      );
    }
  }
}

// 3. Public RSC & client component leak check
function checkPublicLeaks() {
  const appFiles = walkFiles("src/app", [".ts", ".tsx"]);
  const allowedServerPrefixes = [
    "src/app/api/admin/",
    "src/app/api/orders/",
    "src/app/api/contact/",
    "src/app/api/whatsapp-webhook/",
  ];

  for (const rel of appFiles) {
    if (allowedServerPrefixes.some((prefix) => rel.startsWith(prefix))) {
      continue;
    }
    const content = fs.readFileSync(path.join(ROOT, rel), "utf8");
    if (/\bgetSettings(?:Async)?\s*\(/.test(content)) {
      errors.push(
        `[RSC Sızıntısı] ${rel} dosyasında getPublicSettings() yerine getSettings/getSettingsAsync kullanılıyor.`
      );
    }
  }

  const srcFiles = walkFiles("src", [".ts", ".tsx"]);
  for (const rel of srcFiles) {
    if (rel === "src/components/AdminDashboardClient.tsx") continue;
    const content = fs.readFileSync(path.join(ROOT, rel), "utf8");
    const trimmed = content.trimStart();
    if (
      trimmed.startsWith('"use client"') ||
      trimmed.startsWith("'use client'")
    ) {
      if (/\bSiteSettings\b/.test(content)) {
        errors.push(
          `[Client Sızıntısı] ${rel} client bileşeninde PublicSiteSettings yerine SiteSettings kullanılıyor.`
        );
      }
      if (/\.whatsappApi\b/.test(content)) {
        errors.push(
          `[Client Sızıntısı] ${rel} client bileşeninde .whatsappApi alanına erişiliyor.`
        );
      }
      if (/\.smtp\b/.test(content)) {
        errors.push(
          `[Client Sızıntısı] ${rel} client bileşeninde .smtp alanına erişiliyor.`
        );
      }
    }
  }
}

// 4. Hardcoded secret / IP / weak credential check
function checkHardcodedSecrets() {
  const scanDirs = ["src", "scripts", "tests", ".github"];
  const scanExts = [".ts", ".tsx", ".js", ".mjs", ".cjs", ".py", ".yml", ".yaml", ".json"];
  const rules = [
    { label: "Sabit dahili IP (192.9.172.199)", regex: /192\.9\.172\.199/ },
    { label: "Varsayılan admin123 şifresi", regex: /admin123/ },
    { label: "OpenRouter API anahtarı", regex: /sk-or-v1-[A-Za-z0-9]{20,}/ },
    { label: "Google/Gemini API anahtarı", regex: /AIzaSy[A-Za-z0-9_-]{20,}/ },
    { label: "GitHub token", regex: /ghp_[A-Za-z0-9]{20,}/ },
    {
      label: "Özel anahtar bloğu (PRIVATE KEY)",
      regex: /-----BEGIN (?:RSA |EC |)PRIVATE KEY-----/,
    },
  ];

  for (const dir of scanDirs) {
    for (const rel of walkFiles(dir, scanExts)) {
      if (rel === "scripts/security-check.mjs") continue;
      const content = fs.readFileSync(path.join(ROOT, rel), "utf8");
      for (const rule of rules) {
        if (rule.regex.test(content)) {
          errors.push(`[Kod Tarama] ${rel}: ${rule.label} tespit edildi.`);
        }
      }
    }
  }

  const authPath = path.join(ROOT, "src", "lib", "auth.ts");
  if (fs.existsSync(authPath)) {
    const authContent = fs.readFileSync(authPath, "utf8");
    if (authContent.includes("process.env.AUTH_SECRET || DEV_FALLBACK_SECRET")) {
      errors.push(
        "[Auth] src/lib/auth.ts içinde güvensiz doğrudan 'process.env.AUTH_SECRET || DEV_FALLBACK_SECRET' kullanımı tespit edildi."
      );
    }
  }
}

// 5. Tracked secret file check
function checkTrackedSecretFiles() {
  if (!fs.existsSync(path.join(ROOT, ".git"))) return;
  let tracked = "";
  try {
    tracked = execSync("git ls-files", { cwd: ROOT, encoding: "utf8" });
  } catch {
    errors.push("[Git] git ls-files çalıştırılamadı.");
    return;
  }

  const lines = tracked
    .split(/\r?\n/)
    .map((l) => l.trim())
    .filter(Boolean);

  for (const file of lines) {
    const base = path.posix.basename(file);
    if (
      (base === ".env" || base.startsWith(".env.")) &&
      base !== ".env.example"
    ) {
      errors.push(`[Git Takip] Gizli ortam dosyası takip ediliyor: ${file}`);
    }
    if (base === "client_secret.json") {
      errors.push(`[Git Takip] OAuth gizli dosyası takip ediliyor: ${file}`);
    }
  }
}

checkDbSecrets();
checkWeakPasswordHashes();
checkPublicLeaks();
checkHardcodedSecrets();
checkTrackedSecretFiles();

if (errors.length > 0) {
  console.error("❌ Güvenlik kontrolü başarısız oldu:\n");
  for (const err of errors) {
    console.error(`  - ${err}`);
  }
  process.exit(1);
}

console.log("✅ Güvenlik kontrolü başarılı (5/5 denetim temiz):");
console.log("  1. data/db.json içinde SMTP / Green-API gizli bilgisi yok");
console.log("  2. data/db.json içinde zayıf/varsayılan şifre hash'i yok");
console.log("  3. Public sayfa/API ve Client Component'lerde settings sızıntısı yok");
console.log("  4. Kod tabanında sabit IP, varsayılan şifre veya gömülü API anahtarı yok");
console.log("  5. Git tarafından takip edilen .env / client_secret.json dosyası yok");
