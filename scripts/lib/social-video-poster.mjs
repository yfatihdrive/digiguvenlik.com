import fs from "node:fs";
import path from "node:path";

const YOUTUBE_TOKEN_URL = "https://oauth2.googleapis.com/token";
const YOUTUBE_UPLOAD_URL = "https://www.googleapis.com/upload/youtube/v3/videos?uploadType=resumable&part=snippet,status";
const YOUTUBE_THUMB_URL = "https://www.googleapis.com/upload/youtube/v3/thumbnails/set?videoId=";
const GRAPH_BASE = "https://graph.facebook.com/v21.0";
const TIKTOK_API_BASE = "https://open.tiktokapis.com/v2";

function trUpper(text = "") {
  return String(text).toLocaleUpperCase("tr-TR");
}

function buildHashtags(spec) {
  const base = ["#DigiGüvenlik", "#GüvenlikSistemleri", "#Teknoloji"];
  const catLower = `${spec.categoryName || ""} ${spec.title || ""}`.toLowerCase();
  if (catLower.includes("gps") || catLower.includes("takip") || catLower.includes("araç")) {
    base.push("#GPSTakip", "#AraçTakip");
  } else if (catLower.includes("ses") || catLower.includes("dinleme")) {
    base.push("#SesKayıt", "#AkıllıCihazlar");
  } else {
    base.push("#GüvenlikKamerası", "#AkıllıEv");
  }
  return Array.from(new Set(base));
}

export function buildPlatformMetadata(spec) {
  const tags = buildHashtags(spec);
  const tagLine = tags.join(" ");
  const shortTitle = spec.title.length > 78 ? `${spec.title.slice(0, 75).trim()}…` : spec.title;

  const baseBody = [
    `${spec.scenes[0]?.subtitle || spec.title}`,
    "",
    `Öne Çıkan Özellikler:`,
    ...(spec.scenes[3]?.items || []).map((item, i) => `0${i + 1}. ${item}`),
    "",
    `Web: ${spec.url}`,
    `Telefon & WhatsApp: 0 216 825 10 57 (https://wa.me/902168251057)`,
    `24 Ay Resmi Garanti • Gizli & Kapalı Kargo • Kapıda Ödeme`,
  ].join("\n");

  const ytTags = tags.map((t) => t.replace(/^#/, ""));

  return {
    youtube16x9: {
      title: `${shortTitle} | Digi Güvenlik`.slice(0, 100),
      description: `${baseBody}\n\n${tagLine}`.slice(0, 4900),
      tags: [...ytTags, "Digi Güvenlik", spec.categoryName].filter(Boolean).slice(0, 15),
    },
    youtubeShorts: {
      title: `${shortTitle} #Shorts`.slice(0, 100),
      description: `${baseBody}\n\n#Shorts ${tagLine}`.slice(0, 4900),
      tags: [...ytTags, "Shorts", "Digi Güvenlik"].filter(Boolean).slice(0, 15),
    },
    facebook: {
      title: `${trUpper(shortTitle)} — Digi Güvenlik`,
      description: `${trUpper(shortTitle)}\n\n${baseBody}\n\n${tagLine}`.slice(0, 4500),
      hashtags: tags,
    },
    instagram: {
      caption: `${trUpper(shortTitle)}\n\n${baseBody}\n\n#Reels #Keşfet ${tagLine}`.slice(0, 2150),
      hashtags: ["#Reels", "#Keşfet", ...tags],
    },
    tiktok: {
      caption: `${shortTitle} — ${spec.url} | WhatsApp: 0 216 825 10 57 #TikTokTürkiye #Keşfet ${tagLine}`.slice(0, 2000),
      hashtags: ["#TikTokTürkiye", "#Keşfet", ...tags],
    },
  };
}

async function getYoutubeAccessToken() {
  const clientId = (process.env.YOUTUBE_CLIENT_ID || "").trim();
  const clientSecret = (process.env.YOUTUBE_CLIENT_SECRET || "").trim();
  const refreshToken = (process.env.YOUTUBE_REFRESH_TOKEN || "").trim();
  if (!clientId || !clientSecret || !refreshToken) return null;

  const body = new URLSearchParams({
    client_id: clientId,
    client_secret: clientSecret,
    refresh_token: refreshToken,
    grant_type: "refresh_token",
  });
  const res = await fetch(YOUTUBE_TOKEN_URL, {
    method: "POST",
    headers: { "Content-Type": "application/x-www-form-urlencoded" },
    body: body.toString(),
  });
  if (!res.ok) {
    throw new Error(`YouTube token refresh failed: ${res.status}`);
  }
  const data = await res.json();
  return data.access_token;
}

async function uploadYoutubeVideo({ accessToken, videoPath, title, description, tags, privacyStatus = "public" }) {
  const fileBuffer = fs.readFileSync(videoPath);
  const metadata = {
    snippet: {
      title,
      description,
      tags,
      categoryId: "28",
      defaultLanguage: "tr",
    },
    status: {
      privacyStatus,
      selfDeclaredMadeForKids: false,
    },
  };

  const initRes = await fetch(YOUTUBE_UPLOAD_URL, {
    method: "POST",
    headers: {
      Authorization: `Bearer ${accessToken}`,
      "Content-Type": "application/json; charset=UTF-8",
      "X-Upload-Content-Length": String(fileBuffer.length),
      "X-Upload-Content-Type": "video/mp4",
    },
    body: JSON.stringify(metadata),
  });
  if (!initRes.ok) {
    throw new Error(`YouTube upload init failed (${initRes.status}): ${await initRes.text()}`);
  }
  const uploadUrl = initRes.headers.get("location");
  if (!uploadUrl) throw new Error("YouTube upload did not return Location header");

  const putRes = await fetch(uploadUrl, {
    method: "PUT",
    headers: {
      "Content-Type": "video/mp4",
      "Content-Length": String(fileBuffer.length),
    },
    body: fileBuffer,
  });
  if (!putRes.ok) {
    throw new Error(`YouTube upload binary failed (${putRes.status}): ${await putRes.text()}`);
  }
  return await putRes.json();
}

async function setYoutubeThumbnail(accessToken, videoId, thumbPath) {
  if (!thumbPath || !fs.existsSync(thumbPath)) return false;
  const buf = fs.readFileSync(thumbPath);
  const res = await fetch(`${YOUTUBE_THUMB_URL}${encodeURIComponent(videoId)}`, {
    method: "POST",
    headers: {
      Authorization: `Bearer ${accessToken}`,
      "Content-Type": "image/jpeg",
      "Content-Length": String(buf.length),
    },
    body: buf,
  });
  return res.ok;
}

async function postFacebookVideo({ videoPath, title, description }) {
  const pageId = (process.env.FACEBOOK_PAGE_ID || "").trim();
  const token = (process.env.FACEBOOK_PAGE_ACCESS_TOKEN || "").trim();
  if (!pageId || !token) {
    return { status: "skipped", reason: "missing_credentials" };
  }
  try {
    const form = new FormData();
    const blob = new Blob([fs.readFileSync(videoPath)], { type: "video/mp4" });
    form.append("access_token", token);
    form.append("title", title);
    form.append("description", description);
    form.append("source", blob, path.basename(videoPath));
    const res = await fetch(`${GRAPH_BASE}/${encodeURIComponent(pageId)}/videos`, {
      method: "POST",
      body: form,
    });
    const data = await res.json();
    if (!res.ok) return { status: "failed", error: data?.error?.message || res.status };
    return { status: "uploaded", id: data.id };
  } catch (err) {
    return { status: "failed", error: err.message };
  }
}

async function postInstagramReels({ videoPublicUrl, caption }) {
  const igUserId = (process.env.INSTAGRAM_USER_ID || "").trim();
  const token = (process.env.INSTAGRAM_ACCESS_TOKEN || "").trim();
  if (!igUserId || !token) {
    return { status: "skipped", reason: "missing_credentials" };
  }
  if (!videoPublicUrl) {
    return { status: "skipped", reason: "requires_public_video_url" };
  }
  try {
    const createParams = new URLSearchParams({
      media_type: "REELS",
      video_url: videoPublicUrl,
      caption,
      share_to_feed: "true",
      access_token: token,
    });
    const createRes = await fetch(`${GRAPH_BASE}/${encodeURIComponent(igUserId)}/media`, {
      method: "POST",
      body: createParams,
    });
    const createData = await createRes.json();
    if (!createRes.ok || !createData.id) {
      return { status: "failed", error: createData?.error?.message || createRes.status };
    }
    // Wait briefly for IG media container processing
    for (let i = 0; i < 12; i++) {
      await new Promise((r) => setTimeout(r, 5000));
      const statusRes = await fetch(
        `${GRAPH_BASE}/${encodeURIComponent(createData.id)}?fields=status_code&access_token=${encodeURIComponent(token)}`
      );
      const statusData = await statusRes.json();
      if (statusData.status_code === "FINISHED") break;
      if (statusData.status_code === "ERROR") {
        return { status: "failed", error: "Instagram container processing error" };
      }
    }
    const pubParams = new URLSearchParams({
      creation_id: createData.id,
      access_token: token,
    });
    const pubRes = await fetch(`${GRAPH_BASE}/${encodeURIComponent(igUserId)}/media_publish`, {
      method: "POST",
      body: pubParams,
    });
    const pubData = await pubRes.json();
    if (!pubRes.ok) return { status: "failed", error: pubData?.error?.message || pubRes.status };
    return { status: "uploaded", id: pubData.id };
  } catch (err) {
    return { status: "failed", error: err.message };
  }
}

async function postTikTokVideo({ videoPath, caption }) {
  const token = (process.env.TIKTOK_ACCESS_TOKEN || "").trim();
  if (!token) {
    return { status: "skipped", reason: "missing_credentials" };
  }
  try {
    const fileBuf = fs.readFileSync(videoPath);
    const initRes = await fetch(`${TIKTOK_API_BASE}/post/publish/inbox/video/init/`, {
      method: "POST",
      headers: {
        Authorization: `Bearer ${token}`,
        "Content-Type": "application/json; charset=UTF-8",
      },
      body: JSON.stringify({
        post_info: {
          title: caption.slice(0, 150),
          privacy_level: "PUBLIC_TO_EVERYONE",
        },
        source_info: {
          source: "FILE_UPLOAD",
          video_size: fileBuf.length,
          chunk_size: fileBuf.length,
          total_chunk_count: 1,
        },
      }),
    });
    const initData = await initRes.json();
    const uploadUrl = initData?.data?.upload_url;
    if (!initRes.ok || !uploadUrl) {
      return { status: "failed", error: initData?.error?.message || initRes.status };
    }
    const putRes = await fetch(uploadUrl, {
      method: "PUT",
      headers: {
        "Content-Type": "video/mp4",
        "Content-Range": `bytes 0-${fileBuf.length - 1}/${fileBuf.length}`,
      },
      body: fileBuf,
    });
    if (!putRes.ok) return { status: "failed", error: `TikTok upload ${putRes.status}` };
    return { status: "uploaded", publishId: initData?.data?.publish_id };
  } catch (err) {
    return { status: "failed", error: err.message };
  }
}

/**
 * Publishes rendered 16:9 and 9:16 videos to YouTube, Facebook, Instagram Reels, and TikTok.
 * Platforms without credentials are cleanly skipped without throwing errors.
 */
export async function publishToAllPlatforms({ spec, meta, video16x9Path, video9x16Path, thumbPath, public9x16Url = null }) {
  const results = {
    youtube16x9: { status: "skipped", reason: "missing_credentials" },
    youtubeShorts: { status: "skipped", reason: "missing_credentials" },
    facebook: { status: "skipped", reason: "missing_credentials" },
    instagram: { status: "skipped", reason: "missing_credentials" },
    tiktok: { status: "skipped", reason: "missing_credentials" },
  };

  // 1) YouTube (16:9 + thumbnail + 9:16 Shorts)
  try {
    const ytToken = await getYoutubeAccessToken();
    if (ytToken) {
      const privacyStatus = (process.env.YOUTUBE_PRIVACY_STATUS || "public").trim() || "public";
      const up16 = await uploadYoutubeVideo({
        accessToken: ytToken,
        videoPath: video16x9Path,
        title: meta.youtube16x9.title,
        description: meta.youtube16x9.description,
        tags: meta.youtube16x9.tags,
        privacyStatus,
      });
      await setYoutubeThumbnail(ytToken, up16.id, thumbPath);
      results.youtube16x9 = {
        status: "uploaded",
        id: up16.id,
        url: `https://www.youtube.com/watch?v=${up16.id}`,
      };

      const up9 = await uploadYoutubeVideo({
        accessToken: ytToken,
        videoPath: video9x16Path,
        title: meta.youtubeShorts.title,
        description: meta.youtubeShorts.description,
        tags: meta.youtubeShorts.tags,
        privacyStatus,
      });
      results.youtubeShorts = {
        status: "uploaded",
        id: up9.id,
        url: `https://www.youtube.com/shorts/${up9.id}`,
      };
    }
  } catch (err) {
    results.youtube16x9 = { status: "failed", error: err.message };
  }

  // 2) Facebook Page Video (16:9)
  results.facebook = await postFacebookVideo({
    videoPath: video16x9Path,
    title: meta.facebook.title,
    description: meta.facebook.description,
  });

  // 3) Instagram Reels (9:16)
  results.instagram = await postInstagramReels({
    videoPublicUrl: public9x16Url,
    caption: meta.instagram.caption,
  });

  // 4) TikTok (9:16)
  results.tiktok = await postTikTokVideo({
    videoPath: video9x16Path,
    caption: meta.tiktok.caption,
  });

  return results;
}
