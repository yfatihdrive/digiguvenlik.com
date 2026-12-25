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

SITE_URL = os.environ.get("NEXT_PUBLIC_SITE_URL", "https://novassistek.com.tr").rstrip("/")
SITE_NAME = "Novassistek"
WHATSAPP_TEXT = "0 216 825 10 87"
WHATSAPP_NUMBER = "0 216 825 10 87"
WHATSAPP_URL = "https://wa.me/902168251087"

YOUTUBE_CHANNEL_ID = os.environ.get("YOUTUBE_CHANNEL_ID", "UCByzxinZ2XhhHdl5M7cNRkQ").strip()
YOUTUBE_CHANNEL_URL = f"https://www.youtube.com/channel/{YOUTUBE_CHANNEL_ID}"
INSTAGRAM_URL = os.environ.get("INSTAGRAM_URL", "https://www.instagram.com/novasisteknoloji").strip()
FACEBOOK_URL = os.environ.get("FACEBOOK_URL", "https://www.facebook.com/novasisteknoloji/").strip()
TIKTOK_URL = os.environ.get("TIKTOK_URL", "https://www.tiktok.com/@novasisteknoloji").strip()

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
TTS_RATE = os.environ.get("YOUTUBE_TTS_RATE", "+6%").strip()
BGM_ENABLED = os.environ.get("YOUTUBE_BGM_ENABLED", "true").strip().lower() not in ("0", "false", "no")

GROQ_API_KEY = os.environ.get("GROQ_API_KEY", "").strip()
GROQ_BASE_URL = os.environ.get("GROQ_BASE_URL", "https://api.groq.com/openai/v1").rstrip("/")
GROQ_TEXT_MODELS = [
    m for m in dict.fromkeys([
        os.environ.get("GROQ_TEXT_MODEL", "openai/gpt-oss-120b").strip(),
        "openai/gpt-oss-120b",
        "qwen/qwen3.8-27b",
        "openai/gpt-oss-20b",
    ]) if m
]

GEMINI_API_KEY = os.environ.get("GEMINI_API_KEY", "").strip()
GEMINI_TEXT_MODELS = [
    m for m in dict.fromkeys([
        os.environ.get("GEMINI_TEXT_MODEL", "gemini-2.5-flash").strip(),
        "gemini-2.5-flash",
        "gemini-2.0-flash",
        "gemini-2.5-flash-lite",
    ]) if m
]

SITE_DB_JSON = REPO_ROOT / "data" / "db.json"
PUBLIC_DIR = REPO_ROOT / "public"
SQLITE_DB_PATH = BASE_DIR / "youtube.db"
OUTPUT_DIR = BASE_DIR / "output"

WINDOWS_FFMPEG = r"C:\Users\Monster\AppData\Local\ffmpeg\ffmpeg-9.0.2-essentials_build\bin\ffmpeg.exe"
FFMPEG_BIN = (
    os.environ.get("FFMPEG_PATH", "").strip()
    or shutil.which("ffmpeg")
    or (WINDOWS_FFMPEG if Path(WINDOWS_FFMPEG).exists() else "ffmpeg")
)

VIDEO_W = 1080
VIDEO_H = 1920
VIDEO_16X9_W = 1920
VIDEO_16X9_H = 1080
VIDEO_FPS = 30
TARGET_DURATION_SEC = 55.0
