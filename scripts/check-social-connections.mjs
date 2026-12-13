import fs from "node:fs";
import path from "node:path";
import { buildOAuth1Header, getPinterestAccessToken } from "./lib/social-video-poster.mjs";

const REPO_ROOT = process.cwd();
const GRAPH_BASE = "https://graph.facebook.com/v21.0";
const PINTEREST_API_BASE = "https://api.pinterest.com/v5";
const X_ME_URL = "https://api.twitter.com/2/users/me";
const LINKEDIN_VERSION = (process.env.LINKEDIN_API_VERSION || "202501").trim();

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

function presentKeys(keys) {
  return keys.map((k) => `${k}=${Boolean((process.env[k] || "").trim()) ? "SET" : "MISSING"}`).join(", ");
}

async function checkYoutube() {
  const keys = ["YOUTUBE_CLIENT_ID", "YOUTUBE_CLIENT_SECRET", "YOUTUBE_REFRESH_TOKEN"];
  const clientId = (process.env.YOUTUBE_CLIENT_ID || "").trim();
  const clientSecret = (process.env.YOUTUBE_CLIENT_SECRET || "").trim();
  const refreshToken = (process.env.YOUTUBE_REFRESH_TOKEN || "").trim();
  if (!clientId || !clientSecret || !refreshToken) {
    return { platform: "YouTube", status: "NOT_CONFIGURED", keys: presentKeys(keys) };
  }
  try {
    const res = await fetch("https://oauth2.googleapis.com/token", {
      method: "POST",
      headers: { "Content-Type": "application/x-www-form-urlencoded" },
      body: new URLSearchParams({
        client_id: clientId,
        client_secret: clientSecret,
        refresh_token: refreshToken,
        grant_type: "refresh_token",
      }).toString(),
    });
    const data = await res.json();
    if (!res.ok || !data.access_token) {
      return {
        platform: "YouTube",
        status: "ERROR",
        detail: `${res.status}: ${data.error_description || data.error || "token refresh failed"}`,
        keys: presentKeys(keys),
      };
    }
    return { platform: "YouTube", status: "OK", detail: "OAuth refresh token valid", keys: presentKeys(keys) };
  } catch (err) {
    return { platform: "YouTube", status: "ERROR", detail: err.message, keys: presentKeys(keys) };
  }
}

async function checkFacebook() {
  const keys = ["FACEBOOK_PAGE_ID", "FACEBOOK_PAGE_ACCESS_TOKEN"];
  const pageId = (process.env.FACEBOOK_PAGE_ID || "").trim();
  const token = (process.env.FACEBOOK_PAGE_ACCESS_TOKEN || "").trim();
  if (!pageId || !token) {
    return { platform: "Facebook", status: "NOT_CONFIGURED", keys: presentKeys(keys) };
  }
  try {
    const res = await fetch(
      `${GRAPH_BASE}/${encodeURIComponent(pageId)}?fields=id,name&access_token=${encodeURIComponent(token)}`
    );
    const data = await res.json();
    if (!res.ok || data.error) {
      return {
        platform: "Facebook",
        status: "ERROR",
        detail: `${res.status}: ${data?.error?.message || "Graph API error"}`,
        keys: presentKeys(keys),
      };
    }
    return { platform: "Facebook", status: "OK", detail: `Page: ${data.name || data.id}`, keys: presentKeys(keys) };
  } catch (err) {
    return { platform: "Facebook", status: "ERROR", detail: err.message, keys: presentKeys(keys) };
  }
}

async function checkInstagram() {
  const keys = ["INSTAGRAM_USER_ID", "INSTAGRAM_ACCESS_TOKEN"];
  const igUserId = (process.env.INSTAGRAM_USER_ID || "").trim();
  const token = (process.env.INSTAGRAM_ACCESS_TOKEN || "").trim();
  if (!igUserId || !token) {
    return { platform: "Instagram", status: "NOT_CONFIGURED", keys: presentKeys(keys) };
  }
  try {
    const res = await fetch(
      `${GRAPH_BASE}/${encodeURIComponent(igUserId)}?fields=id,username&access_token=${encodeURIComponent(token)}`
    );
    const data = await res.json();
    if (!res.ok || data.error) {
      return {
        platform: "Instagram",
        status: "ERROR",
        detail: `${res.status}: ${data?.error?.message || "Graph API error"}`,
        keys: presentKeys(keys),
      };
    }
    return {
      platform: "Instagram",
      status: "OK",
      detail: `Account: @${data.username || data.id}`,
      keys: presentKeys(keys),
    };
  } catch (err) {
    return { platform: "Instagram", status: "ERROR", detail: err.message, keys: presentKeys(keys) };
  }
}

async function checkPinterest() {
  const keys = [
    "PINTEREST_APP_ID",
    "PINTEREST_APP_SECRET",
    "PINTEREST_ACCESS_TOKEN",
    "PINTEREST_REFRESH_TOKEN",
    "PINTEREST_BOARD_ID",
  ];
  const boardId = (process.env.PINTEREST_BOARD_ID || "").trim();
  const hasToken = Boolean(
    (process.env.PINTEREST_ACCESS_TOKEN || "").trim() ||
      ((process.env.PINTEREST_REFRESH_TOKEN || "").trim() &&
        (process.env.PINTEREST_APP_ID || "").trim() &&
        (process.env.PINTEREST_APP_SECRET || "").trim())
  );
  if (!boardId || !hasToken) {
    return { platform: "Pinterest", status: "NOT_CONFIGURED", keys: presentKeys(keys) };
  }
  try {
    const token = await getPinterestAccessToken();
    if (!token) return { platform: "Pinterest", status: "NOT_CONFIGURED", keys: presentKeys(keys) };
    const res = await fetch(`${PINTEREST_API_BASE}/user_account`, {
      headers: { Authorization: `Bearer ${token}` },
    });
    const data = await res.json();
    if (!res.ok) {
      return {
        platform: "Pinterest",
        status: "ERROR",
        detail: `${res.status}: ${data?.message || "Pinterest API error"}`,
        keys: presentKeys(keys),
      };
    }
    return {
      platform: "Pinterest",
      status: "OK",
      detail: `Account: ${data.username || "connected"} (board=${boardId})`,
      keys: presentKeys(keys),
    };
  } catch (err) {
    return { platform: "Pinterest", status: "ERROR", detail: err.message, keys: presentKeys(keys) };
  }
}

async function checkX() {
  const keys = ["X_API_KEY", "X_API_SECRET", "X_ACCESS_TOKEN", "X_ACCESS_TOKEN_SECRET"];
  const consumerKey = (process.env.X_API_KEY || "").trim();
  const consumerSecret = (process.env.X_API_SECRET || "").trim();
  const token = (process.env.X_ACCESS_TOKEN || "").trim();
  const tokenSecret = (process.env.X_ACCESS_TOKEN_SECRET || "").trim();
  if (!consumerKey || !consumerSecret || !token || !tokenSecret) {
    return { platform: "X (Twitter)", status: "NOT_CONFIGURED", keys: presentKeys(keys) };
  }
  try {
    const authHeader = buildOAuth1Header({
      method: "GET",
      url: X_ME_URL,
      consumerKey,
      consumerSecret,
      token,
      tokenSecret,
    });
    const res = await fetch(X_ME_URL, { headers: { Authorization: authHeader } });
    const data = await res.json();
    if (!res.ok || !data?.data?.id) {
      return {
        platform: "X (Twitter)",
        status: "ERROR",
        detail: `${res.status}: ${data?.detail || data?.errors?.[0]?.message || "X API error"}`,
        keys: presentKeys(keys),
      };
    }
    return {
      platform: "X (Twitter)",
      status: "OK",
      detail: `Account: @${data.data.username || data.data.id}`,
      keys: presentKeys(keys),
    };
  } catch (err) {
    return { platform: "X (Twitter)", status: "ERROR", detail: err.message, keys: presentKeys(keys) };
  }
}

async function checkLinkedIn() {
  const keys = ["LINKEDIN_ACCESS_TOKEN", "LINKEDIN_AUTHOR_URN"];
  const token = (process.env.LINKEDIN_ACCESS_TOKEN || "").trim();
  const authorUrn = (process.env.LINKEDIN_AUTHOR_URN || "").trim();
  if (!token || !authorUrn) {
    return { platform: "LinkedIn", status: "NOT_CONFIGURED", keys: presentKeys(keys) };
  }
  try {
    const orgPrefix = "urn:li:organization:";
    if (authorUrn.startsWith(orgPrefix)) {
      const orgId = authorUrn.slice(orgPrefix.length);
      const res = await fetch(`https://api.linkedin.com/rest/organizations/${encodeURIComponent(orgId)}`, {
        headers: {
          Authorization: `Bearer ${token}`,
          "X-Restli-Protocol-Version": "2.0.0",
          "LinkedIn-Version": LINKEDIN_VERSION,
        },
      });
      const data = await res.json();
      if (!res.ok) {
        return {
          platform: "LinkedIn",
          status: "ERROR",
          detail: `${res.status}: ${data?.message || "LinkedIn org API error"}`,
          keys: presentKeys(keys),
        };
      }
      return {
        platform: "LinkedIn",
        status: "OK",
        detail: `Organization: ${data.localizedName || authorUrn}`,
        keys: presentKeys(keys),
      };
    }

    const res = await fetch("https://api.linkedin.com/v2/userinfo", {
      headers: { Authorization: `Bearer ${token}` },
    });
    const data = await res.json();
    if (!res.ok) {
      return {
        platform: "LinkedIn",
        status: "ERROR",
        detail: `${res.status}: ${data?.message || "LinkedIn userinfo error"}`,
        keys: presentKeys(keys),
      };
    }
    return {
      platform: "LinkedIn",
      status: "OK",
      detail: `Member: ${data.name || authorUrn}`,
      keys: presentKeys(keys),
    };
  } catch (err) {
    return { platform: "LinkedIn", status: "ERROR", detail: err.message, keys: presentKeys(keys) };
  }
}

async function checkTikTok() {
  const keys = ["TIKTOK_CLIENT_KEY", "TIKTOK_CLIENT_SECRET", "TIKTOK_ACCESS_TOKEN", "TIKTOK_REFRESH_TOKEN"];
  const token = (process.env.TIKTOK_ACCESS_TOKEN || "").trim();
  if (!token) {
    return { platform: "TikTok", status: "NOT_CONFIGURED", keys: presentKeys(keys) };
  }
  try {
    const res = await fetch("https://open.tiktokapis.com/v2/user/info/?fields=open_id,display_name", {
      headers: { Authorization: `Bearer ${token}` },
    });
    const data = await res.json();
    if (!res.ok || data?.error?.code !== "ok") {
      return {
        platform: "TikTok",
        status: "ERROR",
        detail: `${res.status}: ${data?.error?.message || "TikTok API error"}`,
        keys: presentKeys(keys),
      };
    }
    return {
      platform: "TikTok",
      status: "OK",
      detail: `Account: ${data?.data?.user?.display_name || "connected"}`,
      keys: presentKeys(keys),
    };
  } catch (err) {
    return { platform: "TikTok", status: "ERROR", detail: err.message, keys: presentKeys(keys) };
  }
}

async function main() {
  loadEnvFile(path.join(REPO_ROOT, ".env.local"));
  loadEnvFile(path.join(REPO_ROOT, ".env"));

  const checks = await Promise.all([
    checkYoutube(),
    checkFacebook(),
    checkInstagram(),
    checkPinterest(),
    checkX(),
    checkLinkedIn(),
    checkTikTok(),
  ]);

  console.log("=== Digi Guvenlik Sosyal Medya Baglanti Durumu ===");
  for (const c of checks) {
    console.log(`[${c.status}] ${c.platform}${c.detail ? ` — ${c.detail}` : ""}`);
    console.log(`    Env: ${c.keys}`);
  }
}

main().catch((err) => {
  console.error("[HATA]", err);
  process.exit(1);
});
