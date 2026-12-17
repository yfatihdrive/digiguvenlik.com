#!/usr/bin/env node
import fs from "fs";
import path from "path";
import crypto from "crypto";

const [, , emailArg, passwordArg] = process.argv;

if (!emailArg || !passwordArg) {
  console.error("Kullanım: node scripts/set-admin-password.mjs <email> <yeni-sifre>");
  process.exit(1);
}

const email = emailArg.trim().toLowerCase();
const newPassword = passwordArg;

if (newPassword.length < 12 || newPassword.length > 128) {
  console.error("Hata: Şifre 12 ile 128 karakter arasında olmalıdır.");
  process.exit(1);
}

const dbPath = path.join(process.cwd(), "data", "db.json");
if (!fs.existsSync(dbPath)) {
  console.error("Hata: data/db.json bulunamadı.");
  process.exit(1);
}

const db = JSON.parse(fs.readFileSync(dbPath, "utf-8"));
if (!Array.isArray(db.users)) {
  console.error("Hata: data/db.json içinde users dizisi yok.");
  process.exit(1);
}

const idx = db.users.findIndex((u) => String(u.email || "").trim().toLowerCase() === email);
if (idx === -1) {
  console.error(`Hata: Kullanıcı bulunamadı: ${email}`);
  process.exit(1);
}

const salt = crypto.randomBytes(16).toString("hex");
const derived = crypto.pbkdf2Sync(newPassword, salt, 210000, 32, "sha256").toString("hex");
db.users[idx].passwordHash = `pbkdf2_sha256:210000:${salt}:${derived}`;

fs.writeFileSync(dbPath, JSON.stringify(db, null, 2), "utf-8");
console.log(`Başarılı: ${email} kullanıcısının şifresi pbkdf2_sha256 ile güncellendi.`);
