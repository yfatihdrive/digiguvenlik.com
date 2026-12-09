# -*- coding: utf-8 -*-
"""Günlük YouTube Shorts video otomasyonu yapılandırması."""

import os
import shutil
from pathlib import Path

BASE_DIR = Path(__file__).resolve().parent
REPO_ROOT = BASE_DIR.parent


def _load_env_file(path: Path) -> None:
    if not path.exists():
        return
    for raw in path.read_text(encoding="utf-8").splitlines():
        line = raw.strip()
        if not line or line.startswith("#") or "=" not in line:
            continue
        k, v = line.split("=", 1)
        k = k.strip()
        v = v.strip().strip('"').strip("'")
        if k and k not in os.environ:
            os.environ[k] = v


_load_env_file(REPO_ROOT / ".env.local")
_load_env_file(REPO_ROOT / ".env")

SITE_URL = os.environ.get("NEXT_PUBLIC_SITE_URL", "https://digiguvenlik.company").rstrip("/")
SITE_NAME = "Digi Güvenlik"
WHATSAPP_TEXT = "0 216 825 10 57"
WHATSAPP_NUMBER = "0 216 825 10 87"
WHATSAPP_URL = "https://wa.me/902168251087"

YOUTUBE_CHANNEL_ID = os.environ.get("YOUTUBE_CHANNEL_ID", "UC1gllxZhl-nhveP3txDMHJg").strip()
YOUTUBE_CHANNEL_URL = f"https://www.youtube.com/channel/{YOUTUBE_CHANNEL_ID}"
INSTAGRAM_URL = os.environ.get("INSTAGRAM_URL", "https://www.instagram.com/digiguvenlik").strip()
FACEBOOK_URL = os.environ.get("FACEBOOK_URL", "https://www.facebook.com/digiguvenlik/").strip()
TIKTOK_URL = os.environ.get("TIKTOK_URL", "https://www.tiktok.com/@digiguvenlik").strip()

YOUTUBE_CLIENT_ID = os.environ.get("YOUTUBE_CLIENT_ID", "").strip()
YOUTUBE_CLIENT_SECRET = os.environ.get("YOUTUBE_CLIENT_SECRET", "").strip()
YOUTUBE_REFRESH_TOKEN = os.environ.get("YOUTUBE_REFRESH_TOKEN", "").strip()
YOUTUBE_PRIVACY_STATUS = os.environ.get("YOUTUBE_PRIVACY_STATUS", "public").strip() or "public"
YOUTUBE_CATEGORY_ID = "28"  # Science & Technology

FACEBOOK_PAGE_ID = os.environ.get("FACEBOOK_PAGE_ID", "").strip()
FACEBOOK_PAGE_ACCESS_TOKEN = os.environ.get("FACEBOOK_PAGE_ACCESS_TOKEN", "").strip()
INSTAGRAM_USER_ID = os.environ.get("INSTAGRAM_USER_ID", "").strip()
INSTAGRAM_ACCESS_TOKEN = os.environ.get("INSTAGRAM_ACCESS_TOKEN", "").strip()
TIKTOK_CLIENT_KEY = os.environ.get("TIKTOK_CLIENT_KEY", "").strip()
TIKTOK_CLIENT_SECRET = os.environ.get("TIKTOK_CLIENT_SECRET", "").strip()
TIKTOK_ACCESS_TOKEN = os.environ.get("TIKTOK_ACCESS_TOKEN", "").strip()
TIKTOK_REFRESH_TOKEN = os.environ.get("TIKTOK_REFRESH_TOKEN", "").strip()

TTS_VOICE = os.environ.get("YOUTUBE_TTS_VOICE", "tr-TR-AhmetNeural").strip()
TTS_RATE = os.environ.get("YOUTUBE_TTS_RATE", "+16%").strip()

GEMINI_API_KEY = os.environ.get("GEMINI_API_KEY", "").strip()
OPENROUTER_API_KEY = os.environ.get("OPENROUTER_API_KEY", "").strip()
OPENROUTER_BASE_URL = os.environ.get("OPENROUTER_BASE_URL", "https://openrouter.ai/api/v1").rstrip("/")
ACTIVE_OPENROUTER_KEY = OPENROUTER_API_KEY or (GEMINI_API_KEY if GEMINI_API_KEY.startswith("sk-or-") else "")
USE_OPENROUTER = bool(ACTIVE_OPENROUTER_KEY)

OPENROUTER_TEXT_MODELS = [
    m for m in dict.fromkeys([
        os.environ.get("OPENROUTER_TEXT_MODEL", "google/gemini-3.5-flash-lite").strip(),
        "google/gemini-3.5-flash-lite",
        "google/gemini-3.5-flash",
        "google/gemini-3.1-flash-lite",
    ]) if m
]

GEMINI_TEXT_MODELS = [
    m for m in dict.fromkeys([
        os.environ.get("GEMINI_TEXT_MODEL", "gemini-3.5-flash-lite").strip(),
        "gemini-3.5-flash-lite",
        "gemini-3.1-flash-lite",
        "gemini-2.5-flash",
    ]) if m
]


def generate_json_via_openrouter(prompt: str, timeout: int = 45) -> dict | None:
    """OpenRouter üzerinden JSON yanıt üretir (anahtarı asla loglamaz)."""
    if not ACTIVE_OPENROUTER_KEY:
        return None
    import json
    import re
    import urllib.request

    for model_name in OPENROUTER_TEXT_MODELS:
        try:
            payload = {
                "model": model_name,
                "messages": [{"role": "user", "content": prompt + "\n\nYALNIZCA geçerli JSON nesnesi döndür."}],
                "response_format": {"type": "json_object"},
                "temperature": 0.4,
            }
            req = urllib.request.Request(
                f"{OPENROUTER_BASE_URL}/chat/completions",
                data=json.dumps(payload).encode("utf-8"),
                headers={
                    "Authorization": f"Bearer {ACTIVE_OPENROUTER_KEY}",
                    "Content-Type": "application/json",
                    "HTTP-Referer": SITE_URL,
                    "X-Title": "Digi Guvenlik",
                },
                method="POST",
            )
            with urllib.request.urlopen(req, timeout=timeout) as resp:
                data = json.loads(resp.read().decode("utf-8"))
            raw = str(data["choices"][0]["message"]["content"]).strip()
            if raw.startswith("```"):
                raw = re.sub(r"^```(?:json)?\s*", "", raw, flags=re.I)
                raw = re.sub(r"\s*```$", "", raw)
            parsed = json.loads(raw)
            if isinstance(parsed, dict):
                return parsed
        except Exception as exc:
            print(f"  [OpenRouter uyarısı - {model_name}]: {type(exc).__name__}")
    return None

SITE_DB_JSON = REPO_ROOT / "data" / "db.json"
BLOG_POSTS_JSON = REPO_ROOT / "data" / "blog-posts.json"
PUBLIC_DIR = REPO_ROOT / "public"
SQLITE_DB_PATH = BASE_DIR / "youtube.db"
OUTPUT_DIR = BASE_DIR / "output"

WINDOWS_FFMPEG = r"C:\Users\Monster\AppData\Local\ffmpeg\ffmpeg-9.0.2-essentials_build\bin\ffmpeg.exe"
FFMPEG_BIN = (
    os.environ.get("FFMPEG_PATH", "").strip()
    or shutil.which("ffmpeg")
    or (WINDOWS_FFMPEG if Path(WINDOWS_FFMPEG).exists() else "ffmpeg")
)

VIDEO_W = 720
VIDEO_H = 1280
VIDEO_16X9_W = 1280
VIDEO_16X9_H = 720
VIDEO_FPS = 30
TARGET_DURATION_SEC = 60.0
