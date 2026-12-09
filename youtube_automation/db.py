# -*- coding: utf-8 -*-
"""Üretilen ve YouTube'a yüklenen videolar için SQLite tekrar önleme veritabanı."""

import sqlite3
from datetime import datetime, timezone
from typing import Any, Dict, List, Optional
import config


def get_conn() -> sqlite3.Connection:
    conn = sqlite3.connect(config.SQLITE_DB_PATH)
    conn.row_factory = sqlite3.Row
    return conn


def init_db() -> None:
    with get_conn() as conn:
        conn.executescript(
            """
            CREATE TABLE IF NOT EXISTS videos (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                product_id INTEGER NOT NULL,
                slug TEXT UNIQUE NOT NULL,
                title TEXT NOT NULL,
                video_path TEXT,
                youtube_video_id TEXT,
                youtube_url TEXT,
                youtube_16x9_id TEXT,
                youtube_16x9_url TEXT,
                instagram_id TEXT,
                facebook_reel_id TEXT,
                facebook_16x9_id TEXT,
                tiktok_publish_id TEXT,
                status TEXT NOT NULL,
                duration_sec REAL,
                created_at TEXT NOT NULL,
                uploaded_at TEXT
            );
            """
        )
        existing_cols = {
            r["name"] for r in conn.execute("PRAGMA table_info(videos)").fetchall()
        }
        for col in (
            "youtube_16x9_id",
            "youtube_16x9_url",
            "instagram_id",
            "facebook_reel_id",
            "facebook_16x9_id",
            "tiktok_publish_id",
        ):
            if col not in existing_cols:
                conn.execute(f"ALTER TABLE videos ADD COLUMN {col} TEXT")

        conn.executescript(
            """
            CREATE TABLE IF NOT EXISTS blog_videos (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                slug TEXT UNIQUE NOT NULL,
                title TEXT NOT NULL,
                video_path TEXT,
                youtube_video_id TEXT,
                youtube_url TEXT,
                youtube_16x9_id TEXT,
                youtube_16x9_url TEXT,
                instagram_id TEXT,
                facebook_reel_id TEXT,
                facebook_16x9_id TEXT,
                tiktok_publish_id TEXT,
                status TEXT NOT NULL,
                duration_sec REAL,
                created_at TEXT NOT NULL,
                uploaded_at TEXT
            );
            """
        )


def get_uploaded_slugs() -> set:
    init_db()
    with get_conn() as conn:
        rows = conn.execute(
            "SELECT slug FROM videos WHERE status = 'uploaded'"
        ).fetchall()
    return {r["slug"] for r in rows}


def get_next_pending_product(
    products: List[Dict[str, Any]],
    target_slug: Optional[str] = None,
) -> Dict[str, Any]:
    """Hedef ürün verilmişse onu, yoksa henüz YouTube'a yüklenmemiş ilk stoklu ürünü seçer."""
    if target_slug:
        for p in products:
            if p.get("slug") == target_slug:
                return p
        raise ValueError(f"Ürün bulunamadı: {target_slug}")

    uploaded = get_uploaded_slugs()
    for p in products:
        vid_url = (p.get("videoUrl") or "").lower()
        if "youtube.com" in vid_url or "youtu.be" in vid_url:
            continue
        if int(p.get("stock", 0)) > 0 and p.get("slug") not in uploaded and p.get("images"):
            return p
    raise RuntimeError("Yüklenecek yeni stoklu ürün kalmadı.")


def record_video(
    product_id: int,
    slug: str,
    title: str,
    video_path: str,
    status: str,
    duration_sec: float,
    youtube_video_id: Optional[str] = None,
    youtube_url: Optional[str] = None,
    youtube_16x9_id: Optional[str] = None,
    youtube_16x9_url: Optional[str] = None,
    instagram_id: Optional[str] = None,
    facebook_reel_id: Optional[str] = None,
    facebook_16x9_id: Optional[str] = None,
    tiktok_publish_id: Optional[str] = None,
) -> None:
    init_db()
    now = datetime.now(timezone.utc).isoformat()
    uploaded_at = now if status == "uploaded" else None
    with get_conn() as conn:
        conn.execute(
            """
            INSERT INTO videos (
                product_id, slug, title, video_path,
                youtube_video_id, youtube_url,
                youtube_16x9_id, youtube_16x9_url,
                instagram_id, facebook_reel_id, facebook_16x9_id, tiktok_publish_id,
                status, duration_sec, created_at, uploaded_at
            )
            VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
            ON CONFLICT(slug) DO UPDATE SET
                title = excluded.title,
                video_path = excluded.video_path,
                youtube_video_id = COALESCE(excluded.youtube_video_id, videos.youtube_video_id),
                youtube_url = COALESCE(excluded.youtube_url, videos.youtube_url),
                youtube_16x9_id = COALESCE(excluded.youtube_16x9_id, videos.youtube_16x9_id),
                youtube_16x9_url = COALESCE(excluded.youtube_16x9_url, videos.youtube_16x9_url),
                instagram_id = COALESCE(excluded.instagram_id, videos.instagram_id),
                facebook_reel_id = COALESCE(excluded.facebook_reel_id, videos.facebook_reel_id),
                facebook_16x9_id = COALESCE(excluded.facebook_16x9_id, videos.facebook_16x9_id),
                tiktok_publish_id = COALESCE(excluded.tiktok_publish_id, videos.tiktok_publish_id),
                status = CASE
                    WHEN videos.status = 'uploaded' THEN 'uploaded'
                    ELSE excluded.status
                END,
                duration_sec = excluded.duration_sec,
                uploaded_at = COALESCE(excluded.uploaded_at, videos.uploaded_at)
            """,
            (
                int(product_id),
                slug,
                title,
                video_path,
                youtube_video_id,
                youtube_url,
                youtube_16x9_id,
                youtube_16x9_url,
                instagram_id,
                facebook_reel_id,
                facebook_16x9_id,
                tiktok_publish_id,
                status,
                float(duration_sec),
                now,
                uploaded_at,
            ),
        )


def get_uploaded_blog_slugs() -> set:
    init_db()
    with get_conn() as conn:
        rows = conn.execute(
            "SELECT slug FROM blog_videos WHERE status = 'uploaded'"
        ).fetchall()
    return {r["slug"] for r in rows}


def get_next_pending_blog(
    posts: List[Dict[str, Any]],
    target_slug: Optional[str] = None,
) -> Dict[str, Any]:
    """Hedef makale verilmişse onu, yoksa henüz YouTube'a yüklenmemiş ilk görselli blog yazısını seçer."""
    if target_slug:
        for p in posts:
            if p.get("slug") == target_slug:
                return p
        raise ValueError(f"Blog yazısı bulunamadı: {target_slug}")

    uploaded = get_uploaded_blog_slugs()
    for p in posts:
        vid_url = (p.get("youtubeVideoUrl") or "").lower()
        if "youtube.com" in vid_url or "youtu.be" in vid_url:
            continue
        imgs = p.get("images") or ([] if not p.get("featuredImage") else [p["featuredImage"]])
        if p.get("slug") not in uploaded and imgs:
            return p
    raise RuntimeError("Yüklenecek yeni blog yazısı kalmadı.")


def record_blog_video(
    slug: str,
    title: str,
    video_path: str,
    status: str,
    duration_sec: float,
    youtube_video_id: Optional[str] = None,
    youtube_url: Optional[str] = None,
    youtube_16x9_id: Optional[str] = None,
    youtube_16x9_url: Optional[str] = None,
    instagram_id: Optional[str] = None,
    facebook_reel_id: Optional[str] = None,
    facebook_16x9_id: Optional[str] = None,
    tiktok_publish_id: Optional[str] = None,
) -> None:
    init_db()
    now = datetime.now(timezone.utc).isoformat()
    uploaded_at = now if status == "uploaded" else None
    with get_conn() as conn:
        conn.execute(
            """
            INSERT INTO blog_videos (
                slug, title, video_path,
                youtube_video_id, youtube_url,
                youtube_16x9_id, youtube_16x9_url,
                instagram_id, facebook_reel_id, facebook_16x9_id, tiktok_publish_id,
                status, duration_sec, created_at, uploaded_at
            )
            VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
            ON CONFLICT(slug) DO UPDATE SET
                title = excluded.title,
                video_path = excluded.video_path,
                youtube_video_id = COALESCE(excluded.youtube_video_id, blog_videos.youtube_video_id),
                youtube_url = COALESCE(excluded.youtube_url, blog_videos.youtube_url),
                youtube_16x9_id = COALESCE(excluded.youtube_16x9_id, blog_videos.youtube_16x9_id),
                youtube_16x9_url = COALESCE(excluded.youtube_16x9_url, blog_videos.youtube_16x9_url),
                instagram_id = COALESCE(excluded.instagram_id, blog_videos.instagram_id),
                facebook_reel_id = COALESCE(excluded.facebook_reel_id, blog_videos.facebook_reel_id),
                facebook_16x9_id = COALESCE(excluded.facebook_16x9_id, blog_videos.facebook_16x9_id),
                tiktok_publish_id = COALESCE(excluded.tiktok_publish_id, blog_videos.tiktok_publish_id),
                status = CASE
                    WHEN blog_videos.status = 'uploaded' THEN 'uploaded'
                    ELSE excluded.status
                END,
                duration_sec = excluded.duration_sec,
                uploaded_at = COALESCE(excluded.uploaded_at, blog_videos.uploaded_at)
            """,
            (
                slug,
                title,
                video_path,
                youtube_video_id,
                youtube_url,
                youtube_16x9_id,
                youtube_16x9_url,
                instagram_id,
                facebook_reel_id,
                facebook_16x9_id,
                tiktok_publish_id,
                status,
                float(duration_sec),
                now,
                uploaded_at,
            ),
        )
