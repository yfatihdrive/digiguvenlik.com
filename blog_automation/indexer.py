# -*- coding: utf-8 -*-
"""
Digi Güvenlik — Anlık Arama Motoru Bildirim Modülü
IndexNow (Bing/Yandex), WebSub (Google RSS Hub) ve Google Indexing API v3 destekler.

Kullanım:
  python blog_automation/indexer.py --latest
  python blog_automation/indexer.py --all-blog
  python blog_automation/indexer.py --urls https://digiguvenlik.company/blog/ornek
  python blog_automation/indexer.py --latest --dry-run
"""

import argparse
import json
import os
import sys
import urllib.error
import urllib.parse
import urllib.request
from pathlib import Path
from typing import Any, Dict, List

import config

DEFAULT_INDEXNOW_KEY = "d8f4a2e9c7b14f3a9e6d2c8b5a1f7e3d"
WEBSUB_HUB_URL = "https://pubsubhubbub.appspot.com/"
GOOGLE_INDEXING_ENDPOINT = "https://indexing.googleapis.com/v3/urlNotifications:publish"


def _load_blog_urls(latest_only: bool = False) -> List[str]:
    if not config.BLOG_POSTS_JSON.exists():
        return []
    posts = json.loads(config.BLOG_POSTS_JSON.read_text(encoding="utf-8") or "[]")
    if not posts:
        return []
    if latest_only:
        posts = posts[:1]
    urls = [f"{config.SITE_URL}/blog/{p['slug']}" for p in posts if p.get("slug")]
    if latest_only and urls:
        urls.append(f"{config.SITE_URL}/blog")
    return list(dict.fromkeys(urls))


def ping_indexnow(urls: List[str], key: str, dry_run: bool = False) -> Dict[str, Any]:
    host = urllib.parse.urlparse(config.SITE_URL).netloc
    key_location = f"{config.SITE_URL}/{key}.txt"
    payload = {
        "host": host,
        "key": key,
        "keyLocation": key_location,
        "urlList": urls,
    }
    if dry_run:
        return {"status": "dry_run", "endpoint": "https://api.indexnow.org/indexnow", "payload": payload}

    data = json.dumps(payload).encode("utf-8")
    req = urllib.request.Request(
        "https://api.indexnow.org/indexnow",
        data=data,
        headers={"Content-Type": "application/json; charset=utf-8"},
        method="POST",
    )
    try:
        with urllib.request.urlopen(req, timeout=15) as resp:
            return {"status": "ok", "http_code": resp.status, "count": len(urls)}
    except urllib.error.HTTPError as exc:
        body = exc.read().decode("utf-8", errors="ignore")[:250]
        return {"status": "error", "http_code": exc.code, "detail": body}
    except Exception as exc:
        return {"status": "error", "detail": str(exc)}


def ping_websub(feed_url: str, dry_run: bool = False) -> Dict[str, Any]:
    form_data = urllib.parse.urlencode({"hub.mode": "publish", "hub.url": feed_url}).encode("utf-8")
    if dry_run:
        return {"status": "dry_run", "endpoint": WEBSUB_HUB_URL, "feed_url": feed_url}

    req = urllib.request.Request(
        WEBSUB_HUB_URL,
        data=form_data,
        headers={"Content-Type": "application/x-www-form-urlencoded"},
        method="POST",
    )
    try:
        with urllib.request.urlopen(req, timeout=15) as resp:
            return {"status": "ok", "http_code": resp.status, "feed_url": feed_url}
    except urllib.error.HTTPError as exc:
        body = exc.read().decode("utf-8", errors="ignore")[:250]
        return {"status": "error", "http_code": exc.code, "detail": body}
    except Exception as exc:
        return {"status": "error", "detail": str(exc)}


def ping_google_indexing_api(urls: List[str], dry_run: bool = False) -> Dict[str, Any]:
    raw_sa = os.environ.get("GOOGLE_INDEXING_SA_JSON", "").strip()
    if not raw_sa:
        return {
            "status": "skipped",
            "reason": "GOOGLE_INDEXING_SA_JSON tanımlı değil; Google Indexing API atlandı.",
        }

    if dry_run:
        return {"status": "dry_run", "endpoint": GOOGLE_INDEXING_ENDPOINT, "urls": urls}

    try:
        from google.auth.transport.requests import Request as GoogleAuthRequest
        from google.oauth2 import service_account
    except ImportError as exc:
        return {"status": "error", "detail": f"google-auth paketi kurulu değil: {exc}"}

    try:
        sa_path = Path(raw_sa)
        if not raw_sa.startswith("{") and sa_path.exists():
            sa_info = json.loads(sa_path.read_text(encoding="utf-8"))
        else:
            sa_info = json.loads(raw_sa)

        creds = service_account.Credentials.from_service_account_info(
            sa_info,
            scopes=["https://www.googleapis.com/auth/indexing"],
        )
        creds.refresh(GoogleAuthRequest())
        token = creds.token
    except Exception as exc:
        return {"status": "error", "detail": f"Service account kimlik doğrulama hatası: {exc}"}

    results = []
    for u in urls:
        body = json.dumps({"url": u, "type": "URL_UPDATED"}).encode("utf-8")
        req = urllib.request.Request(
            GOOGLE_INDEXING_ENDPOINT,
            data=body,
            headers={
                "Content-Type": "application/json; charset=utf-8",
                "Authorization": f"Bearer {token}",
            },
            method="POST",
        )
        try:
            with urllib.request.urlopen(req, timeout=15) as resp:
                results.append({"url": u, "status": "ok", "http_code": resp.status})
        except urllib.error.HTTPError as exc:
            err_txt = exc.read().decode("utf-8", errors="ignore")[:250]
            results.append({"url": u, "status": "error", "http_code": exc.code, "detail": err_txt})
        except Exception as exc:
            results.append({"url": u, "status": "error", "detail": str(exc)})

    return {"status": "done", "results": results}


def notify_urls(urls: List[str], dry_run: bool = False) -> Dict[str, Any]:
    clean_urls = [u.strip() for u in urls if u and u.strip()]
    if not clean_urls:
        return {"status": "skipped", "reason": "Bildirilecek URL yok."}

    indexnow_key = os.environ.get("INDEXNOW_KEY", DEFAULT_INDEXNOW_KEY).strip() or DEFAULT_INDEXNOW_KEY
    feed_url = f"{config.SITE_URL}/blog/rss.xml"

    summary = {
        "urls": clean_urls,
        "indexnow": ping_indexnow(clean_urls, indexnow_key, dry_run=dry_run),
        "websub": ping_websub(feed_url, dry_run=dry_run),
        "google_indexing_api": ping_google_indexing_api(clean_urls, dry_run=dry_run),
    }
    return summary


def main() -> None:
    parser = argparse.ArgumentParser(description="Digi Güvenlik Anlık İndeksleme Bildirici")
    parser.add_argument("--latest", action="store_true", help="Son yayınlanan blog yazısını ve /blog sayfasını bildir")
    parser.add_argument("--all-blog", action="store_true", help="Tüm yayınlanmış blog yazılarını bildir")
    parser.add_argument("--urls", nargs="+", help="Özel URL listesi bildir")
    parser.add_argument("--dry-run", action="store_true", help="Ağ isteği atmadan önizleme döndür")
    args = parser.parse_args()

    urls: List[str] = []
    if args.urls:
        urls.extend(args.urls)
    if args.all_blog:
        urls.extend(_load_blog_urls(latest_only=False))
    elif args.latest or not urls:
        urls.extend(_load_blog_urls(latest_only=True))

    urls = list(dict.fromkeys(urls))
    res = notify_urls(urls, dry_run=args.dry_run)
    print(json.dumps(res, ensure_ascii=False, indent=2))


if __name__ == "__main__":
    main()
