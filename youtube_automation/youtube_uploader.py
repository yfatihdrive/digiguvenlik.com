# -*- coding: utf-8 -*-
"""YouTube Data API v3 üzerinden OAuth 2.0 Refresh Token ile otomatik video yükleyici."""

from pathlib import Path
from typing import Any, Dict, List
from google.auth.transport.requests import Request
from google.oauth2.credentials import Credentials
from googleapiclient.discovery import build
from googleapiclient.http import MediaFileUpload

import config


def _get_credentials() -> Credentials:
    if not (config.YOUTUBE_CLIENT_ID and config.YOUTUBE_CLIENT_SECRET and config.YOUTUBE_REFRESH_TOKEN):
        raise RuntimeError(
            "YOUTUBE_CLIENT_ID, YOUTUBE_CLIENT_SECRET veya YOUTUBE_REFRESH_TOKEN tanımlı değil. "
            "Detaylar için YOUTUBE-OTOMASYON-KURULUM.md dosyasını inceleyin."
        )
    creds = Credentials(
        token=None,
        refresh_token=config.YOUTUBE_REFRESH_TOKEN,
        token_uri="https://oauth2.googleapis.com/token",
        client_id=config.YOUTUBE_CLIENT_ID,
        client_secret=config.YOUTUBE_CLIENT_SECRET,
    )
    creds.refresh(Request())
    return creds


def upload_video(
    video_path: Path,
    title: str,
    description: str,
    tags: List[str],
    privacy_status: str = config.YOUTUBE_PRIVACY_STATUS,
) -> Dict[str, Any]:
    creds = _get_credentials()
    youtube = build("youtube", "v3", credentials=creds)

    body = {
        "snippet": {
            "title": title[:100],
            "description": description[:5000],
            "tags": tags[:20],
            "categoryId": config.YOUTUBE_CATEGORY_ID,
            "defaultLanguage": "tr",
            "defaultAudioLanguage": "tr",
        },
        "status": {
            "privacyStatus": privacy_status,
            "selfDeclaredMadeForKids": False,
        },
    }

    media = MediaFileUpload(
        str(video_path),
        mimetype="video/mp4",
        chunksize=2 * 1024 * 1024,
        resumable=True,
    )
    req = youtube.videos().insert(part="snippet,status", body=body, media_body=media)

    response = None
    while response is None:
        _, response = req.next_chunk()

    vid = response["id"]
    return {
        "id": vid,
        "url": f"https://youtube.com/shorts/{vid}",
        "channel_id": config.YOUTUBE_CHANNEL_ID,
    }


def update_video_metadata(
    video_id: str,
    title: str,
    description: str,
    tags: List[str],
) -> Dict[str, Any]:
    creds = _get_credentials()
    youtube = build("youtube", "v3", credentials=creds)

    body = {
        "id": video_id,
        "snippet": {
            "title": title[:100],
            "description": description[:5000],
            "tags": tags[:20],
            "categoryId": config.YOUTUBE_CATEGORY_ID,
            "defaultLanguage": "tr",
            "defaultAudioLanguage": "tr",
        },
    }
    response = youtube.videos().update(part="snippet", body=body).execute()
    vid = response.get("id", video_id)
    snippet = response.get("snippet", {})
    return {
        "id": vid,
        "url": f"https://www.youtube.com/watch?v={vid}",
        "title": snippet.get("title", title[:100]),
        "tags": snippet.get("tags", tags[:20]),
    }


def set_thumbnail(video_id: str, thumb_path: Path) -> bool:
    """YouTube videosuna özel kapak görseli yükler (hesap yetkili değilse uyarı verip devam eder)."""
    if not thumb_path.exists():
        return False
    try:
        creds = _get_credentials()
        youtube = build("youtube", "v3", credentials=creds)
        media = MediaFileUpload(str(thumb_path), mimetype="image/jpeg")
        youtube.thumbnails().set(videoId=video_id, media_body=media).execute()
        print(f"  [YOUTUBE THUMBNAIL OK] video_id={video_id}")
        return True
    except Exception as exc:
        print(f"  [YOUTUBE THUMBNAIL UYARI - atlandı] {type(exc).__name__}: {exc}")
        return False
