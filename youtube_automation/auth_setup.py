# -*- coding: utf-8 -*-
"""
digiguvenlik@gmail.com YouTube kanalı (UC1gllxZhl-nhveP3txDMHJg) için
tek seferlik OAuth 2.0 Refresh Token alma aracı.
Alınan anahtarları doğrudan yerel .env.local dosyasına (ekrana basmadan) yazar.
"""

import os
from pathlib import Path
from google_auth_oauthlib.flow import InstalledAppFlow

SCOPES = [
    "https://www.googleapis.com/auth/youtube.upload",
    "https://www.googleapis.com/auth/youtube.force-ssl",
]
BASE_DIR = Path(__file__).resolve().parent
SECRET_FILE = BASE_DIR / "client_secret.json"
ENV_LOCAL = BASE_DIR.parent / ".env.local"


def _upsert_env_local(updates: dict) -> None:
    lines = ENV_LOCAL.read_text(encoding="utf-8").splitlines() if ENV_LOCAL.exists() else []
    seen = set()
    out_lines = []
    for raw in lines:
        stripped = raw.strip()
        if stripped and not stripped.startswith("#") and "=" in stripped:
            k = stripped.split("=", 1)[0].strip()
            if k in updates:
                out_lines.append(f"{k}={updates[k]}")
                seen.add(k)
                continue
        out_lines.append(raw)
    for k, v in updates.items():
        if k not in seen:
            out_lines.append(f"{k}={v}")
    ENV_LOCAL.write_text("\n".join(out_lines) + "\n", encoding="utf-8")


def main():
    if SECRET_FILE.exists():
        flow = InstalledAppFlow.from_client_secrets_file(str(SECRET_FILE), SCOPES)
    else:
        cid = os.environ.get("YOUTUBE_CLIENT_ID", "").strip()
        csec = os.environ.get("YOUTUBE_CLIENT_SECRET", "").strip()
        if not (cid and csec):
            raise SystemExit(
                "client_secret.json bulunamadı ve YOUTUBE_CLIENT_ID / YOUTUBE_CLIENT_SECRET env tanımlı değil."
            )
        client_config = {
            "installed": {
                "client_id": cid,
                "client_secret": csec,
                "auth_uri": "https://accounts.google.com/o/oauth2/auth",
                "token_uri": "https://oauth2.googleapis.com/token",
            }
        }
        flow = InstalledAppFlow.from_client_config(client_config, SCOPES)

    creds = flow.run_local_server(
        port=8769,
        prompt="consent",
        access_type="offline",
        open_browser=False,
        authorization_prompt_message="Lutfen bu linki tarayicida acin: {url}",
        success_message="Yetkilendirme tamamlandi! Bu sekmeyi kapatabilirsiniz.",
    )
    if not creds.refresh_token:
        raise SystemExit("Refresh token alınamadı. Lütfen Google hesabından uygulama erişimini kaldırıp tekrar deneyin.")

    _upsert_env_local(
        {
            "YOUTUBE_CLIENT_ID": creds.client_id,
            "YOUTUBE_CLIENT_SECRET": creds.client_secret,
            "YOUTUBE_REFRESH_TOKEN": creds.refresh_token,
        }
    )
    print("BASARILI: YOUTUBE_CLIENT_ID, YOUTUBE_CLIENT_SECRET ve YOUTUBE_REFRESH_TOKEN .env.local dosyasina kaydedildi.")


if __name__ == "__main__":
    main()
