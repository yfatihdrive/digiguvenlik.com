# -*- coding: utf-8 -*-
"""
Instagram Reels (9:16), Facebook Reels + Yatay Video (9:16 & 16:9) ve TikTok (9:16) için
%100 özgün (fiyatsız) açıklamalar üretip resmi API'ler üzerinden otomatik video yayınlar.
API bilgisi eksik olan platformlar hata vermeden atlanır.
"""

import json
import re
import time
from pathlib import Path
from typing import Any, Dict, List, Optional
import requests

import config
import video_builder

GRAPH_BASE = "https://graph.facebook.com/v21.0"
RUPLOAD_BASE = "https://rupload.facebook.com/ig-api-upload/v21.0"
TIKTOK_API_BASE = "https://open.tiktokapis.com/v2"

SOCIAL_CAPTION_SCHEMA = {
    "type": "object",
    "properties": {
        "instagram_caption": {"type": "string"},
        "facebook_caption": {"type": "string"},
        "tiktok_caption": {"type": "string"},
    },
    "required": ["instagram_caption", "facebook_caption", "tiktok_caption"],
}


def _clean_caption(text: str) -> str:
    return re.sub(r"\n{3,}", "\n\n", (text or "").strip())


def build_social_captions(product: Dict[str, Any]) -> Dict[str, str]:
    """Her sosyal medya platformu için en başında BÜYÜK HARF ürün ismi geçen %100 özgün, fiyatsız metin üretir."""
    name = product["name"].split("—")[0].strip()
    name_upper = video_builder._tr_upper(name)
    cat = product.get("category", "Güvenlik Çözümleri").strip()
    url = f"{config.SITE_URL}/urun/{product['slug']}"
    raw_kws = [k.strip() for k in (product.get("seoKeywords") or "").split(",") if k.strip() and "fiyat" not in k.lower()]
    hashtags_ig = video_builder._build_product_hashtags(product, raw_kws, format_type="9:16").replace("#Shorts", "#Reels #Keşfet")
    hashtags_fb = video_builder._build_product_hashtags(product, raw_kws, format_type="16:9")
    hashtags_tt = video_builder._build_product_hashtags(product, raw_kws, format_type="9:16").replace("#Shorts", "#TikTokTürkiye #Keşfet")

    specs_txt = "; ".join(f"{s.get('label')}: {s.get('value')}" for s in product.get("specs", [])[:6])
    ref_notes = "; ".join(product.get("highlights", [])[:4])

    def _finalize(ig_body: str, fb_body: str, tt_body: str) -> Dict[str, str]:
        if url not in ig_body:
            ig_body = f"{ig_body}\n\nÜrün detayı: {url}"
        if url not in fb_body:
            fb_body = f"{fb_body}\n\nDetaylı inceleme ve sipariş: {url}"
        wa_line = f"💬 WhatsApp Sipariş & Destek: {config.WHATSAPP_URL} ({config.WHATSAPP_NUMBER})"
        if config.WHATSAPP_URL not in ig_body:
            ig_body = f"{ig_body}\n\n{wa_line}"
        if config.WHATSAPP_URL not in fb_body:
            fb_body = f"{fb_body}\n\n{wa_line}"
        ig_final = f"🔥 {name_upper}\n\n{ig_body}\n\n{hashtags_ig}"
        fb_final = f"🔥 {name_upper}\n\n{fb_body}\n\n{hashtags_fb}"
        tt_final = f"{name_upper} — {tt_body} {hashtags_tt}"
        return {
            "instagram": ig_final[:2150],
            "facebook": fb_final[:4500],
            "tiktok": tt_final[:2000],
        }

    if config.USE_OPENROUTER or config.GEMINI_API_KEY:
        try:
            prompt = (
                f"Sen Digi Güvenlik markasının sosyal medya içerik üreticisisin.\n"
                f"Aşağıdaki ürün için Instagram Reels, Facebook Video ve TikTok için 3 farklı, %100 ÖZGÜN Türkçe paylaşım metni yaz.\n"
                f"KURALLAR:\n"
                f"1. Sitedeki cümleleri ASLA birebir kopyalama; tamamen yeni ifadeler kullan.\n"
                f"2. ASLA fiyat, TL tutarı veya rakamla ücret bilgisi yazma.\n"
                f"3. Her platform metninde mutlaka '{name}' ürün adından bahset (Instagram 2-3 cümle, Facebook 3-4 cümle + 24 ay garanti/gizli kargo vurgusu, TikTok 1-2 kısa cümle).\n"
                f"4. Hashtag veya yabancı marka adı yazma (hashtagler sonradan eklenecek).\n"
                f"5. JSON alanları: instagram_caption, facebook_caption, tiktok_caption.\n\n"
                f"Ürün: {name}\n"
                f"Kategori: {cat}\n"
                f"Teknik Bilgiler: {specs_txt}\n"
                f"İlham Alınacak Özellikler: {ref_notes}\n"
                f"Ürün Linki: {url}\n"
            )
            if config.USE_OPENROUTER:
                data = config.generate_json_via_openrouter(prompt) or {}
                ig = _clean_caption(data.get("instagram_caption", ""))
                fb = _clean_caption(data.get("facebook_caption", ""))
                tt = _clean_caption(data.get("tiktok_caption", ""))
                all_txt = f"{ig}\n{fb}\n{tt}"
                if (
                    ig and fb and tt
                    and not video_builder._has_copied_sentences(all_txt, product)
                    and not re.search(r"\b(?:tl|lira)\b", all_txt, re.I)
                ):
                    return _finalize(ig, fb, tt)
            else:
                from google import genai
                client = genai.Client(api_key=config.GEMINI_API_KEY)
                for model_name in config.GEMINI_TEXT_MODELS:
                    try:
                        inter = client.interactions.create(
                            model=model_name,
                            input=prompt,
                            response_format={
                                "type": "text",
                                "mime_type": "application/json",
                                "schema": SOCIAL_CAPTION_SCHEMA,
                            },
                        )
                        data = json.loads(inter.output_text or "{}")
                        ig = _clean_caption(data.get("instagram_caption", ""))
                        fb = _clean_caption(data.get("facebook_caption", ""))
                        tt = _clean_caption(data.get("tiktok_caption", ""))
                        all_txt = f"{ig}\n{fb}\n{tt}"
                        if (
                            ig and fb and tt
                            and not video_builder._has_copied_sentences(all_txt, product)
                            and not re.search(r"\b(?:tl|lira)\b", all_txt, re.I)
                        ):
                            return _finalize(ig, fb, tt)
                    except Exception as exc:
                        print(f"  [Gemini Sosyal Metin uyarısı - {model_name}]: {type(exc).__name__}")
        except Exception:
            pass

    ig_fb = (
        f"{name} ile {cat.lower()} alanında gizli, pratik ve net çözüm! "
        f"24 ay resmi garanti, gizli kargo ve kapıda ödeme kolaylığıyla Digi Güvenlik'te."
    )
    fb_fb = (
        f"{name} modelinin günlük kullanımdaki avantajlarını ve öne çıkan teknik detaylarını 60 saniyede keşfedin. "
        f"Türkiye'nin her yerine ücretsiz gizli kargo ve kapıda ödeme ayrıcalığıyla gönderilir.\n"
        f"WhatsApp Destek: {config.WHATSAPP_URL} ({config.WHATSAPP_NUMBER})"
    )
    tt_fb = f"60 saniyede incelemesi! Gizli kargo & 24 ay garanti ile digiguvenlik.company'de."
    return _finalize(ig_fb, fb_fb, tt_fb)


def publish_instagram_reel(video_9x16: Path, caption: str) -> Optional[str]:
    """Meta Graph API v21.0 Resumable Upload ile 9:16 Reels yükler."""
    ig_id = config.INSTAGRAM_USER_ID
    token = config.INSTAGRAM_ACCESS_TOKEN
    if not (ig_id and token):
        print("  [INSTAGRAM ATLANDI] INSTAGRAM_USER_ID veya INSTAGRAM_ACCESS_TOKEN tanımlı değil.")
        return None

    init_res = requests.post(
        f"{GRAPH_BASE}/{ig_id}/media",
        params={"access_token": token},
        data={
            "media_type": "REELS",
            "upload_type": "resumable",
            "caption": caption[:2200],
            "share_to_feed": "true",
        },
        timeout=30,
    )
    init_res.raise_for_status()
    creation_id = init_res.json()["id"]

    file_bytes = video_9x16.read_bytes()
    rupload_url = init_res.json().get("uri") or f"{RUPLOAD_BASE}/{creation_id}"
    for attempt in range(2):
        up_res = requests.post(
            rupload_url,
            headers={
                "Authorization": f"OAuth {token}",
                "offset": "0",
                "file_size": str(len(file_bytes)),
                "Content-Type": "application/octet-stream",
            },
            data=file_bytes,
            timeout=180,
        )
        if up_res.ok:
            break
        if attempt == 0:
            time.sleep(3)
        else:
            raise RuntimeError(f"Instagram rupload {up_res.status_code}: {up_res.text[:300]}")

    for _ in range(24):
        st_res = requests.get(
            f"{GRAPH_BASE}/{creation_id}",
            params={"fields": "status_code", "access_token": token},
            timeout=20,
        )
        st_res.raise_for_status()
        status_code = st_res.json().get("status_code")
        if status_code == "FINISHED":
            break
        if status_code == "ERROR":
            raise RuntimeError(f"Instagram video işleme hatası: {st_res.text}")
        time.sleep(5)

    pub_res = requests.post(
        f"{GRAPH_BASE}/{ig_id}/media_publish",
        params={"access_token": token},
        data={"creation_id": creation_id},
        timeout=30,
    )
    pub_res.raise_for_status()
    media_id = pub_res.json()["id"]
    print(f"  [INSTAGRAM REEL OK] media_id={media_id}")
    return media_id


def publish_facebook_videos(
    video_9x16: Path,
    video_16x9: Path,
    title: str,
    caption: str,
    cover_16x9: Optional[Path] = None,
) -> Dict[str, Optional[str]]:
    """Facebook Sayfasına hem 9:16 Reels hem 16:9 yatay video + özel kapak yükler."""
    page_id = config.FACEBOOK_PAGE_ID
    token = config.FACEBOOK_PAGE_ACCESS_TOKEN
    out: Dict[str, Optional[str]] = {"facebook_reel_id": None, "facebook_16x9_id": None}
    if not (page_id and token):
        print("  [FACEBOOK ATLANDI] FACEBOOK_PAGE_ID veya FACEBOOK_PAGE_ACCESS_TOKEN tanımlı değil.")
        return out

    upper_title = f"{video_builder._tr_upper(title)} | Digi Güvenlik"

    # 1) 16:9 yatay sayfa videosu + özel kapak görseli
    try:
        with video_16x9.open("rb") as fh:
            vid_res = requests.post(
                f"https://graph-video.facebook.com/v21.0/{page_id}/videos",
                data={
                    "access_token": token,
                    "title": upper_title[:250],
                    "description": caption[:5000],
                },
                files={"source": (video_16x9.name, fh, "video/mp4")},
                timeout=180,
            )
        vid_res.raise_for_status()
        fb_vid_id = vid_res.json().get("id")
        out["facebook_16x9_id"] = fb_vid_id
        print(f"  [FACEBOOK 16:9 OK] video_id={fb_vid_id}")

        if fb_vid_id and cover_16x9 and cover_16x9.exists():
            try:
                with cover_16x9.open("rb") as ch:
                    th_res = requests.post(
                        f"{GRAPH_BASE}/{fb_vid_id}/thumbnails",
                        data={"access_token": token, "is_preferred": "true"},
                        files={"source": (cover_16x9.name, ch, "image/jpeg")},
                        timeout=60,
                    )
                if th_res.ok:
                    print(f"  [FACEBOOK 16:9 KAPAK OK] video_id={fb_vid_id}")
                else:
                    print(f"  [FACEBOOK 16:9 KAPAK UYARI] {th_res.status_code}: {th_res.text[:200]}")
            except Exception as tex:
                print(f"  [FACEBOOK 16:9 KAPAK UYARI] {type(tex).__name__}: {tex}")
    except Exception as exc:
        print(f"  [FACEBOOK 16:9 UYARI] {type(exc).__name__}: {exc}")

    # 2) 9:16 Facebook Reel
    try:
        init_res = requests.post(
            f"{GRAPH_BASE}/{page_id}/video_reels",
            params={"upload_phase": "start", "access_token": token},
            timeout=30,
        )
        init_res.raise_for_status()
        init_json = init_res.json()
        reel_vid_id = init_json["video_id"]
        upload_url = init_json["upload_url"]

        file_bytes = video_9x16.read_bytes()
        up_res = requests.post(
            upload_url,
            headers={
                "Authorization": f"OAuth {token}",
                "offset": "0",
                "file_size": str(len(file_bytes)),
                "Content-Type": "application/octet-stream",
            },
            data=file_bytes,
            timeout=180,
        )
        up_res.raise_for_status()

        fin_res = requests.post(
            f"{GRAPH_BASE}/{page_id}/video_reels",
            params={
                "access_token": token,
                "video_id": reel_vid_id,
                "upload_phase": "finish",
                "video_state": "PUBLISHED",
                "description": caption[:2200],
            },
            timeout=30,
        )
        fin_res.raise_for_status()
        out["facebook_reel_id"] = reel_vid_id
        print(f"  [FACEBOOK REEL 9:16 OK] video_id={reel_vid_id}")
    except Exception as exc:
        print(f"  [FACEBOOK REEL UYARI] {type(exc).__name__}: {exc}")

    return out


def _refresh_tiktok_token() -> Optional[str]:
    if not (config.TIKTOK_CLIENT_KEY and config.TIKTOK_CLIENT_SECRET and config.TIKTOK_REFRESH_TOKEN):
        return config.TIKTOK_ACCESS_TOKEN or None
    res = requests.post(
        f"{TIKTOK_API_BASE}/oauth/token/",
        headers={"Content-Type": "application/x-www-form-urlencoded"},
        data={
            "client_key": config.TIKTOK_CLIENT_KEY,
            "client_secret": config.TIKTOK_CLIENT_SECRET,
            "grant_type": "refresh_token",
            "refresh_token": config.TIKTOK_REFRESH_TOKEN,
        },
        timeout=30,
    )
    if res.ok and res.json().get("access_token"):
        return res.json()["access_token"]
    return config.TIKTOK_ACCESS_TOKEN or None


def publish_tiktok_video(video_9x16: Path, caption: str) -> Optional[str]:
    """TikTok Content Posting API v2 Direct Post ile 9:16 MP4 yükler."""
    token = _refresh_tiktok_token()
    if not token:
        print("  [TIKTOK ATLANDI] TIKTOK_ACCESS_TOKEN (veya Client Key + Refresh Token) tanımlı değil.")
        return None

    file_bytes = video_9x16.read_bytes()
    size = len(file_bytes)
    init_res = requests.post(
        f"{TIKTOK_API_BASE}/post/publish/video/init/",
        headers={
            "Authorization": f"Bearer {token}",
            "Content-Type": "application/json; charset=UTF-8",
        },
        json={
            "post_info": {
                "title": caption[:2200],
                "privacy_level": "PUBLIC_TO_EVERYONE",
                "disable_duet": False,
                "disable_comment": False,
                "disable_stitch": False,
                "video_cover_timestamp_ms": 0,
            },
            "source_info": {
                "source": "FILE_UPLOAD",
                "video_size": size,
                "chunk_size": size,
                "total_chunk_count": 1,
            },
        },
        timeout=30,
    )
    init_res.raise_for_status()
    data = init_res.json().get("data", {})
    publish_id = data.get("publish_id")
    upload_url = data.get("upload_url")
    if not (publish_id and upload_url):
        raise RuntimeError(f"TikTok init yanıtı eksik: {init_res.text}")

    up_res = requests.put(
        upload_url,
        headers={
            "Content-Type": "video/mp4",
            "Content-Length": str(size),
            "Content-Range": f"bytes 0-{size - 1}/{size}",
        },
        data=file_bytes,
        timeout=180,
    )
    up_res.raise_for_status()
    print(f"  [TIKTOK OK] publish_id={publish_id}")
    return publish_id


def publish_all(
    product: Dict[str, Any],
    video_9x16: Path,
    video_16x9: Path,
    cover_9x16: Optional[Path] = None,
    cover_16x9: Optional[Path] = None,
) -> Dict[str, Optional[str]]:
    """Yapılandırılmış tüm sosyal platformlara özgün metinler + kapaklarla otomatik yükleme yapar."""
    captions = build_social_captions(product)
    name = product["name"].split("—")[0].strip()
    results: Dict[str, Optional[str]] = {
        "instagram_id": None,
        "facebook_reel_id": None,
        "facebook_16x9_id": None,
        "tiktok_publish_id": None,
    }

    try:
        results["instagram_id"] = publish_instagram_reel(video_9x16, captions["instagram"])
    except Exception as exc:
        print(f"  [INSTAGRAM UYARI] {type(exc).__name__}: {exc}")

    try:
        fb_res = publish_facebook_videos(
            video_9x16,
            video_16x9,
            name,
            captions["facebook"],
            cover_16x9=cover_16x9,
        )
        results.update(fb_res)
    except Exception as exc:
        print(f"  [FACEBOOK UYARI] {type(exc).__name__}: {exc}")

    try:
        results["tiktok_publish_id"] = publish_tiktok_video(video_9x16, captions["tiktok"])
    except Exception as exc:
        print(f"  [TIKTOK UYARI] {type(exc).__name__}: {exc}")

    return results
