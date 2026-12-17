import crypto from "crypto";
import { cookies } from "next/headers";
import { readDb } from "./db";
import { User } from "./types";

const DEV_FALLBACK_SECRET = "novasis-teknoloji-local-dev-session-secret-change-in-prod";

function getAuthSecret(): string {
  const envSecret = process.env.AUTH_SECRET?.trim();
  if (envSecret && envSecret.length >= 32) {
    return envSecret;
  }
  if (process.env.NODE_ENV === "production") {
    throw new Error("AUTH_SECRET must be set (at least 32 characters) in production.");
  }
  return DEV_FALLBACK_SECRET;
}

export const COOKIE_NAME = "novasis_session";

/**
 * Yeni şifreleri rastgele salt + PBKDF2-HMAC-SHA256 (Node & PHP ortak format) ile hash'ler.
 */
export function hashPassword(password: string): string {
  const salt = crypto.randomBytes(16).toString("hex");
  const derived = crypto.pbkdf2Sync(password, salt, 210000, 32, "sha256").toString("hex");
  return `pbkdf2_sha256:210000:${salt}:${derived}`;
}

/**
 * PBKDF2-HMAC-SHA256, scrypt ve mevcut seed SHA-256 hash'lerini
 * zamanlama saldırısına (timing attack) dayanıklı biçimde doğrular.
 */
export function verifyPassword(password: string, storedHash: string): boolean {
  if (!password || !storedHash) return false;
  if (storedHash.startsWith("pbkdf2_sha256:")) {
    const parts = storedHash.split(":");
    if (parts.length !== 4) return false;
    const [, iterStr, salt, hexHash] = parts;
    const iter = Number.parseInt(iterStr, 10);
    if (!Number.isInteger(iter) || iter < 100000 || iter > 2000000 || !salt || !hexHash) {
      return false;
    }
    if (!/^[0-9a-f]+$/i.test(hexHash) || hexHash.length % 2 !== 0) {
      return false;
    }
    const expected = Buffer.from(hexHash, "hex");
    const derived = crypto.pbkdf2Sync(password, salt, iter, expected.length, "sha256");
    if (derived.length !== expected.length) return false;
    return crypto.timingSafeEqual(derived, expected);
  }
  if (storedHash.startsWith("scrypt:")) {
    const parts = storedHash.split(":");
    if (parts.length !== 3) return false;
    const [, salt, hexHash] = parts;
    const derived = crypto.scryptSync(password, salt, 32);
    const expected = Buffer.from(hexHash, "hex");
    if (derived.length !== expected.length) return false;
    return crypto.timingSafeEqual(derived, expected);
  }
  // Legacy SHA-256 fallback (for existing seed accounts)
  const legacy = crypto.createHash("sha256").update(password).digest("hex");
  const a = Buffer.from(legacy, "utf-8");
  const b = Buffer.from(storedHash, "utf-8");
  if (a.length !== b.length) return false;
  return crypto.timingSafeEqual(a, b);
}

export function createSessionToken(user: User): string {
  const payload = JSON.stringify({
    id: user.id,
    email: user.email,
    role: user.role,
    firstName: user.firstName,
    lastName: user.lastName,
    exp: Date.now() + 1000 * 60 * 60 * 24 * 14, // 14 gün
  });
  const base64 = Buffer.from(payload, "utf-8").toString("base64url");
  const sig = crypto
    .createHmac("sha256", getAuthSecret())
    .update(base64)
    .digest("base64url");
  return `${base64}.${sig}`;
}

export function verifySessionToken(token: string): {
  id: string;
  email: string;
  role: "admin" | "member";
  firstName: string;
  lastName: string;
} | null {
  try {
    const parts = token.split(".");
    if (parts.length !== 2) return null;
    const [base64, sig] = parts;
    if (!base64 || !sig) return null;
    const expectedSig = crypto
      .createHmac("sha256", getAuthSecret())
      .update(base64)
      .digest("base64url");
    const sigBuf = Buffer.from(sig, "utf-8");
    const expBuf = Buffer.from(expectedSig, "utf-8");
    if (sigBuf.length !== expBuf.length) return null;
    if (!crypto.timingSafeEqual(sigBuf, expBuf)) return null;
    const data = JSON.parse(Buffer.from(base64, "base64url").toString("utf-8"));
    if (data.exp && Date.now() > data.exp) return null;
    return data;
  } catch {
    return null;
  }
}

export async function getCurrentUser(): Promise<User | null> {
  try {
    const cookieStore = await cookies();
    const token = cookieStore.get(COOKIE_NAME)?.value;
    if (!token) return null;
    const decoded = verifySessionToken(token);
    if (!decoded) return null;
    const db = readDb();
    const user = db.users.find((u) => u.id === decoded.id);
    return user || null;
  } catch {
    return null;
  }
}
