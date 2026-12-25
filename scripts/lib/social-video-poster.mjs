import crypto from "node:crypto";
import fs from "node:fs";
import path from "node:path";

const YOUTUBE_TOKEN_URL = "https://oauth2.googleapis.com/token";
const YOUTUBE_UPLOAD_URL = "https://www.googleapis.com/upload/youtube/v3/videos?uploadType=resumable&part=snippet,status";
const YOUTUBE_THUMB_URL = "https://www.googleapis.com/upload/youtube/v3/thumbnails/set?videoId=";
const GRAPH_BASE = "https://graph.facebook.com/v21.0";
const RUPLOAD_BASE = "https://rupload.facebook.com/ig-api-upload/v21.0";
const TIKTOK_API_BASE = "https://open.tiktokapis.com/v2";
const PINTEREST_API_BASE = "https://api.pinterest.com/v5";
const X_UPLOAD_URL = "https://upload.twitter.com/1.1/media/upload.json";
const X_TWEETS_URL = "https://api.twitter.com/2/tweets";
const LINKEDIN_API_BASE = "https://api.linkedin.com/rest";
const LINKEDIN_VERSION = (process.env.LINKEDIN_API_VERSION || "202501").trim();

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
  const xSuffix = `\n\n${spec.url}\n\n${tags.slice(0, 3).join(" ")}`;
  const xMaxPrefix = Math.max(20, 280 - xSuffix.length);
  const xLead = spec.title.length > xMaxPrefix ? `${spec.title.slice(0, xMaxPrefix - 1).trim()}…` : spec.title;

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
    pinterest: {
      title: shortTitle.slice(0, 100),
      description: `${baseBody}\n\n${tagLine}`.slice(0, 500),
      link: spec.url,
      altText: shortTitle.slice(0, 500),
    },
    x: {
      text: `${xLead}${xSuffix}`.slice(0, 280),
    },
    linkedin: {
      title: `${shortTitle} | Digi Güvenlik`.slice(0, 200),
      commentary: `${trUpper(shortTitle)}\n\n${baseBody}\n\n${tagLine}`.slice(0, 2900),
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
    const errBody = (await res.text().catch(() => "")).slice(0, 300);
    throw new Error(`YouTube token refresh failed (${res.status}): ${errBody}`);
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

async function postInstagramReels({ videoPath, videoPublicUrl, caption }) {
  const igUserId = (process.env.INSTAGRAM_USER_ID || "").trim();
  const token = (process.env.INSTAGRAM_ACCESS_TOKEN || "").trim();
  if (!igUserId || !token) {
    return { status: "skipped", reason: "missing_credentials" };
  }
  const hasLocalFile = Boolean(videoPath && fs.existsSync(videoPath));
  if (!videoPublicUrl && !hasLocalFile) {
    return { status: "skipped", reason: "missing_video_source" };
  }
  try {
    const createParams = new URLSearchParams({
      media_type: "REELS",
      caption,
      share_to_feed: "true",
      access_token: token,
    });
    if (videoPublicUrl) {
      createParams.set("video_url", videoPublicUrl);
    } else {
      createParams.set("upload_type", "resumable");
    }

    const createRes = await fetch(`${GRAPH_BASE}/${encodeURIComponent(igUserId)}/media`, {
      method: "POST",
      body: createParams,
    });
    const createData = await createRes.json();
    if (!createRes.ok || !createData.id) {
      return { status: "failed", error: createData?.error?.message || createRes.status };
    }

    if (!videoPublicUrl && hasLocalFile) {
      const fileBuf = fs.readFileSync(videoPath);
      const ruploadUrl = createData.uri || `${RUPLOAD_BASE}/${encodeURIComponent(createData.id)}`;
      let uploaded = false;
      let lastErr = null;
      for (let attempt = 0; attempt < 2; attempt++) {
        const upRes = await fetch(ruploadUrl, {
          method: "POST",
          headers: {
            Authorization: `OAuth ${token}`,
            offset: "0",
            file_size: String(fileBuf.length),
            "Content-Type": "application/octet-stream",
          },
          body: fileBuf,
        });
        if (upRes.ok) {
          uploaded = true;
          break;
        }
        lastErr = `Instagram rupload ${upRes.status}: ${(await upRes.text()).slice(0, 300)}`;
        if (attempt === 0) await new Promise((r) => setTimeout(r, 3000));
      }
      if (!uploaded) {
        return { status: "failed", error: lastErr || "Instagram rupload failed" };
      }
    }

    // Wait for IG media container processing
    let finished = false;
    for (let i = 0; i < 24; i++) {
      await new Promise((r) => setTimeout(r, 5000));
      const statusRes = await fetch(
        `${GRAPH_BASE}/${encodeURIComponent(createData.id)}?fields=status_code&access_token=${encodeURIComponent(token)}`
      );
      const statusData = await statusRes.json();
      if (statusData.status_code === "FINISHED") {
        finished = true;
        break;
      }
      if (statusData.status_code === "ERROR") {
        return { status: "failed", error: "Instagram container processing error" };
      }
    }
    if (!finished) {
      return { status: "failed", error: "Instagram container processing timeout" };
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

export async function getPinterestAccessToken() {
  const directToken = (process.env.PINTEREST_ACCESS_TOKEN || "").trim();
  const refreshToken = (process.env.PINTEREST_REFRESH_TOKEN || "").trim();
  const appId = (process.env.PINTEREST_APP_ID || "").trim();
  const appSecret = (process.env.PINTEREST_APP_SECRET || "").trim();

  if (refreshToken && appId && appSecret) {
    const basic = Buffer.from(`${appId}:${appSecret}`).toString("base64");
    const res = await fetch(`${PINTEREST_API_BASE}/oauth/token`, {
      method: "POST",
      headers: {
        Authorization: `Basic ${basic}`,
        "Content-Type": "application/x-www-form-urlencoded",
      },
      body: new URLSearchParams({
        grant_type: "refresh_token",
        refresh_token: refreshToken,
      }).toString(),
    });
    if (res.ok) {
      const data = await res.json();
      if (data?.access_token) return data.access_token;
    } else if (!directToken) {
      throw new Error(`Pinterest token refresh failed: ${res.status}`);
    }
  }
  return directToken || null;
}

async function postPinterestVideoPin({ videoPath, title, description, link, altText }) {
  const boardId = (process.env.PINTEREST_BOARD_ID || "").trim();
  const hasTokenSource = Boolean(
    (process.env.PINTEREST_ACCESS_TOKEN || "").trim() ||
      ((process.env.PINTEREST_REFRESH_TOKEN || "").trim() &&
        (process.env.PINTEREST_APP_ID || "").trim() &&
        (process.env.PINTEREST_APP_SECRET || "").trim())
  );
  if (!boardId || !hasTokenSource) {
    return { status: "skipped", reason: "missing_credentials" };
  }
  try {
    const token = await getPinterestAccessToken();
    if (!token) return { status: "skipped", reason: "missing_credentials" };

    const regRes = await fetch(`${PINTEREST_API_BASE}/media`, {
      method: "POST",
      headers: {
        Authorization: `Bearer ${token}`,
        "Content-Type": "application/json",
      },
      body: JSON.stringify({ media_type: "video" }),
    });
    const regData = await regRes.json();
    if (!regRes.ok || !regData.media_id || !regData.upload_url) {
      return { status: "failed", error: regData?.message || regRes.status };
    }

    const form = new FormData();
    const uploadParams = regData.upload_parameters || {};
    for (const [k, v] of Object.entries(uploadParams)) {
      form.append(k, String(v));
    }
    const fileBlob = new Blob([fs.readFileSync(videoPath)], { type: "video/mp4" });
    form.append("file", fileBlob, path.basename(videoPath));

    const upRes = await fetch(regData.upload_url, {
      method: "POST",
      body: form,
    });
    if (!upRes.ok) {
      return { status: "failed", error: `Pinterest upload ${upRes.status}: ${(await upRes.text()).slice(0, 200)}` };
    }

    let mediaReady = false;
    for (let i = 0; i < 24; i++) {
      await new Promise((r) => setTimeout(r, 5000));
      const statusRes = await fetch(`${PINTEREST_API_BASE}/media/${encodeURIComponent(regData.media_id)}`, {
        headers: { Authorization: `Bearer ${token}` },
      });
      const statusData = await statusRes.json();
      if (statusData.status === "succeeded") {
        mediaReady = true;
        break;
      }
      if (statusData.status === "failed") {
        return { status: "failed", error: "Pinterest video processing failed" };
      }
    }
    if (!mediaReady) {
      return { status: "failed", error: "Pinterest video processing timeout" };
    }

    const pinRes = await fetch(`${PINTEREST_API_BASE}/pins`, {
      method: "POST",
      headers: {
        Authorization: `Bearer ${token}`,
        "Content-Type": "application/json",
      },
      body: JSON.stringify({
        board_id: boardId,
        title,
        description,
        link,
        alt_text: altText,
        media_source: {
          source_type: "video_id",
          media_id: regData.media_id,
          cover_image_key_frame_time: 1,
        },
      }),
    });
    const pinData = await pinRes.json();
    if (!pinRes.ok || !pinData.id) {
      return { status: "failed", error: pinData?.message || pinRes.status };
    }
    return { status: "uploaded", id: pinData.id };
  } catch (err) {
    return { status: "failed", error: err.message };
  }
}

function rfc3986Encode(str) {
  return encodeURIComponent(String(str)).replace(/[!'()*]/g, (c) => `%${c.charCodeAt(0).toString(16).toUpperCase()}`);
}

/**
 * Builds an RFC 5849 OAuth 1.0a HMAC-SHA1 Authorization header for X API requests.
 */
export function buildOAuth1Header({ method, url, consumerKey, consumerSecret, token, tokenSecret, extraParams = {} }) {
  const parsed = new URL(url);
  const baseUrl = `${parsed.origin}${parsed.pathname}`;
  const oauthParams = {
    oauth_consumer_key: consumerKey,
    oauth_nonce: crypto.randomBytes(16).toString("hex"),
    oauth_signature_method: "HMAC-SHA1",
    oauth_timestamp: String(Math.floor(Date.now() / 1000)),
    oauth_token: token,
    oauth_version: "1.0",
  };

  const allParams = [];
  for (const [k, v] of parsed.searchParams.entries()) {
    allParams.push([rfc3986Encode(k), rfc3986Encode(v)]);
  }
  for (const [k, v] of Object.entries(extraParams)) {
    allParams.push([rfc3986Encode(k), rfc3986Encode(v)]);
  }
  for (const [k, v] of Object.entries(oauthParams)) {
    allParams.push([rfc3986Encode(k), rfc3986Encode(v)]);
  }
  allParams.sort((a, b) => (a[0] === b[0] ? a[1].localeCompare(b[1]) : a[0].localeCompare(b[0])));

  const paramString = allParams.map(([k, v]) => `${k}=${v}`).join("&");
  const baseString = [method.toUpperCase(), rfc3986Encode(baseUrl), rfc3986Encode(paramString)].join("&");
  const signingKey = `${rfc3986Encode(consumerSecret)}&${rfc3986Encode(tokenSecret)}`;
  const signature = crypto.createHmac("sha1", signingKey).update(baseString).digest("base64");

  const headerParams = { ...oauthParams, oauth_signature: signature };
  const headerStr = Object.keys(headerParams)
    .sort()
    .map((k) => `${rfc3986Encode(k)}="${rfc3986Encode(headerParams[k])}"`)
    .join(", ");
  return `OAuth ${headerStr}`;
}

async function postXVideo({ videoPath, text }) {
  const consumerKey = (process.env.X_API_KEY || "").trim();
  const consumerSecret = (process.env.X_API_SECRET || "").trim();
  const token = (process.env.X_ACCESS_TOKEN || "").trim();
  const tokenSecret = (process.env.X_ACCESS_TOKEN_SECRET || "").trim();
  if (!consumerKey || !consumerSecret || !token || !tokenSecret) {
    return { status: "skipped", reason: "missing_credentials" };
  }

  try {
    const fileBuf = fs.readFileSync(videoPath);
    const creds = { consumerKey, consumerSecret, token, tokenSecret };

    // 1) INIT
    const initParams = {
      command: "INIT",
      total_bytes: String(fileBuf.length),
      media_type: "video/mp4",
      media_category: "tweet_video",
    };
    const initRes = await fetch(X_UPLOAD_URL, {
      method: "POST",
      headers: {
        Authorization: buildOAuth1Header({ method: "POST", url: X_UPLOAD_URL, ...creds, extraParams: initParams }),
        "Content-Type": "application/x-www-form-urlencoded",
      },
      body: new URLSearchParams(initParams).toString(),
    });
    const initData = await initRes.json();
    const mediaId = initData?.media_id_string;
    if (!initRes.ok || !mediaId) {
      return { status: "failed", error: initData?.errors?.[0]?.message || initData?.error || initRes.status };
    }

    // 2) APPEND (4 MB chunks)
    const chunkSize = 4 * 1024 * 1024;
    let segmentIndex = 0;
    for (let offset = 0; offset < fileBuf.length; offset += chunkSize) {
      const chunk = fileBuf.subarray(offset, Math.min(offset + chunkSize, fileBuf.length));
      const form = new FormData();
      form.append("command", "APPEND");
      form.append("media_id", mediaId);
      form.append("segment_index", String(segmentIndex));
      form.append("media", new Blob([chunk], { type: "application/octet-stream" }), "chunk.mp4");

      const appendRes = await fetch(X_UPLOAD_URL, {
        method: "POST",
        headers: {
          Authorization: buildOAuth1Header({ method: "POST", url: X_UPLOAD_URL, ...creds }),
        },
        body: form,
      });
      if (!appendRes.ok) {
        return { status: "failed", error: `X APPEND ${appendRes.status}: ${(await appendRes.text()).slice(0, 200)}` };
      }
      segmentIndex++;
    }

    // 3) FINALIZE
    const finParams = { command: "FINALIZE", media_id: mediaId };
    const finRes = await fetch(X_UPLOAD_URL, {
      method: "POST",
      headers: {
        Authorization: buildOAuth1Header({ method: "POST", url: X_UPLOAD_URL, ...creds, extraParams: finParams }),
        "Content-Type": "application/x-www-form-urlencoded",
      },
      body: new URLSearchParams(finParams).toString(),
    });
    const finData = await finRes.json();
    if (!finRes.ok) {
      return { status: "failed", error: finData?.errors?.[0]?.message || finRes.status };
    }

    // 4) STATUS poll if async processing_info is present
    let proc = finData?.processing_info;
    for (let i = 0; i < 24 && proc && proc.state !== "succeeded"; i++) {
      if (proc.state === "failed") {
        return { status: "failed", error: proc?.error?.message || "X video processing failed" };
      }
      const waitMs = Math.max(2, Number(proc.check_after_secs || 5)) * 1000;
      await new Promise((r) => setTimeout(r, waitMs));
      const statusUrl = `${X_UPLOAD_URL}?command=STATUS&media_id=${encodeURIComponent(mediaId)}`;
      const statusRes = await fetch(statusUrl, {
        headers: {
          Authorization: buildOAuth1Header({ method: "GET", url: statusUrl, ...creds }),
        },
      });
      const statusData = await statusRes.json();
      proc = statusData?.processing_info;
      if (!proc) break;
    }
    if (proc && proc.state !== "succeeded") {
      return { status: "failed", error: "X video processing timeout" };
    }

    // 5) Create tweet with media
    const tweetRes = await fetch(X_TWEETS_URL, {
      method: "POST",
      headers: {
        Authorization: buildOAuth1Header({ method: "POST", url: X_TWEETS_URL, ...creds }),
        "Content-Type": "application/json",
      },
      body: JSON.stringify({
        text,
        media: { media_ids: [mediaId] },
      }),
    });
    const tweetData = await tweetRes.json();
    if (!tweetRes.ok || !tweetData?.data?.id) {
      return { status: "failed", error: tweetData?.detail || tweetData?.errors?.[0]?.message || tweetRes.status };
    }
    return { status: "uploaded", id: tweetData.data.id };
  } catch (err) {
    return { status: "failed", error: err.message };
  }
}

async function postLinkedInVideo({ videoPath, title, commentary }) {
  const token = (process.env.LINKEDIN_ACCESS_TOKEN || "").trim();
  const authorUrn = (process.env.LINKEDIN_AUTHOR_URN || "").trim();
  if (!token || !authorUrn) {
    return { status: "skipped", reason: "missing_credentials" };
  }

  const baseHeaders = {
    Authorization: `Bearer ${token}`,
    "X-Restli-Protocol-Version": "2.0.0",
    "LinkedIn-Version": LINKEDIN_VERSION,
  };

  try {
    const fileBuf = fs.readFileSync(videoPath);

    // 1) Initialize video upload
    const initRes = await fetch(`${LINKEDIN_API_BASE}/videos?action=initializeUpload`, {
      method: "POST",
      headers: {
        ...baseHeaders,
        "Content-Type": "application/json",
      },
      body: JSON.stringify({
        initializeUploadRequest: {
          owner: authorUrn,
          fileSizeBytes: fileBuf.length,
          uploadCaptions: false,
          uploadThumbnail: false,
        },
      }),
    });
    const initData = await initRes.json();
    const val = initData?.value;
    if (!initRes.ok || !val?.video || !Array.isArray(val.uploadInstructions)) {
      return { status: "failed", error: initData?.message || initRes.status };
    }

    // 2) Upload parts
    const etags = [];
    for (const part of val.uploadInstructions) {
      const slice = fileBuf.subarray(part.firstByte, part.lastByte + 1);
      const putRes = await fetch(part.uploadUrl, {
        method: "PUT",
        headers: { "Content-Type": "application/octet-stream" },
        body: slice,
      });
      if (!putRes.ok) {
        return { status: "failed", error: `LinkedIn part upload ${putRes.status}` };
      }
      const etag = putRes.headers.get("etag") || putRes.headers.get("ETag") || "";
      etags.push(etag.replaceAll('"', ""));
    }

    // 3) Finalize upload
    const finRes = await fetch(`${LINKEDIN_API_BASE}/videos?action=finalizeUpload`, {
      method: "POST",
      headers: {
        ...baseHeaders,
        "Content-Type": "application/json",
      },
      body: JSON.stringify({
        finalizeUploadRequest: {
          video: val.video,
          uploadToken: val.uploadToken || "",
          uploadedPartIds: etags,
        },
      }),
    });
    if (!finRes.ok) {
      const finErr = await finRes.text();
      return { status: "failed", error: `LinkedIn finalize ${finRes.status}: ${finErr.slice(0, 200)}` };
    }

    // 4) Poll video status until AVAILABLE
    let available = false;
    for (let i = 0; i < 24; i++) {
      await new Promise((r) => setTimeout(r, 5000));
      const statusRes = await fetch(`${LINKEDIN_API_BASE}/videos/${encodeURIComponent(val.video)}`, {
        headers: baseHeaders,
      });
      const statusData = await statusRes.json();
      if (statusData?.status === "AVAILABLE") {
        available = true;
        break;
      }
      if (statusData?.status === "PROCESSING_FAILED") {
        return { status: "failed", error: "LinkedIn video processing failed" };
      }
    }
    if (!available) {
      return { status: "failed", error: "LinkedIn video processing timeout" };
    }

    // 5) Publish post
    const postRes = await fetch(`${LINKEDIN_API_BASE}/posts`, {
      method: "POST",
      headers: {
        ...baseHeaders,
        "Content-Type": "application/json",
      },
      body: JSON.stringify({
        author: authorUrn,
        commentary,
        visibility: "PUBLIC",
        distribution: {
          feedDistribution: "MAIN_FEED",
          targetEntities: [],
          thirdPartyDistributionChannels: [],
        },
        content: {
          media: {
            title,
            id: val.video,
          },
        },
        lifecycleState: "PUBLISHED",
        isReshareDisabledByAuthor: false,
      }),
    });
    if (!postRes.ok) {
      const postErr = await postRes.text();
      return { status: "failed", error: `LinkedIn post ${postRes.status}: ${postErr.slice(0, 200)}` };
    }
    const postId = postRes.headers.get("x-restli-id") || val.video;
    return { status: "uploaded", id: postId };
  } catch (err) {
    return { status: "failed", error: err.message };
  }
}

/**
 * Publishes rendered 16:9 and 9:16 videos to YouTube, Facebook, Instagram Reels, TikTok, Pinterest, X, and LinkedIn.
 * Platforms without credentials are cleanly skipped without throwing errors.
 */
export async function publishToAllPlatforms({ spec, meta, video16x9Path, video9x16Path, thumbPath, public9x16Url = null }) {
  const results = {
    youtube16x9: { status: "skipped", reason: "missing_credentials" },
    youtubeShorts: { status: "skipped", reason: "missing_credentials" },
    facebook: { status: "skipped", reason: "missing_credentials" },
    instagram: { status: "skipped", reason: "missing_credentials" },
    tiktok: { status: "skipped", reason: "missing_credentials" },
    pinterest: { status: "skipped", reason: "missing_credentials" },
    x: { status: "skipped", reason: "missing_credentials" },
    linkedin: { status: "skipped", reason: "missing_credentials" },
  };

  // 1) YouTube (16:9 + thumbnail + 9:16 Shorts)
  let ytToken = null;
  try {
    ytToken = await getYoutubeAccessToken();
  } catch (err) {
    results.youtube16x9 = { status: "failed", error: err.message };
    results.youtubeShorts = { status: "failed", error: err.message };
  }

  if (ytToken) {
    const privacyStatus = (process.env.YOUTUBE_PRIVACY_STATUS || "public").trim() || "public";
    try {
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
    } catch (err) {
      results.youtube16x9 = { status: "failed", error: err.message };
    }

    try {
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
    } catch (err) {
      results.youtubeShorts = { status: "failed", error: err.message };
    }
  }

  // 2) Facebook Page Video (16:9)
  results.facebook = await postFacebookVideo({
    videoPath: video16x9Path,
    title: meta.facebook.title,
    description: meta.facebook.description,
  });

  // 3) Instagram Reels (9:16 via resumable upload or public URL)
  results.instagram = await postInstagramReels({
    videoPath: video9x16Path,
    videoPublicUrl: public9x16Url,
    caption: meta.instagram.caption,
  });

  // 4) TikTok (9:16)
  results.tiktok = await postTikTokVideo({
    videoPath: video9x16Path,
    caption: meta.tiktok.caption,
  });

  // 5) Pinterest Video Pin (9:16)
  results.pinterest = await postPinterestVideoPin({
    videoPath: video9x16Path,
    title: meta.pinterest.title,
    description: meta.pinterest.description,
    link: meta.pinterest.link,
    altText: meta.pinterest.altText,
  });

  // 6) X / Twitter Video Tweet (16:9)
  results.x = await postXVideo({
    videoPath: video16x9Path,
    text: meta.x.text,
  });

  // 7) LinkedIn Video Post (16:9)
  results.linkedin = await postLinkedInVideo({
    videoPath: video16x9Path,
    title: meta.linkedin.title,
    commentary: meta.linkedin.commentary,
  });

  return results;
}
