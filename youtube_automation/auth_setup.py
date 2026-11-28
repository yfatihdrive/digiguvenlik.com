# -*- coding: utf-8 -*-
"""
digiguvenlik@gmail.com YouTube kanalı (UC1gllxZhl-nhveP3txDMHJg) için
tek seferlik OAuth 2.0 Refresh Token alma aracı.

Kullanım:
  1) Google Cloud Console'dan 'Desktop app' OAuth client_id & client_secret alın.
  2) client_secret.json dosyasını youtube_automation/client_secret.json olarak kaydedin
     VEYA ortam değişkeni olarak YOUTUBE_CLIENT_ID ve YOUTUBE_CLIENT_SECRET verin.
  3) python youtube_automation/auth_setup.py çalıştırıp tarayıcıda digiguvenlik@gmail.com
     ile onay verin. Çıkan YOUTUBE_REFRESH_TOKEN değerini GitHub Secrets'a ekleyin.
"""

import os
from pathlib import Path
from google_auth_oauthlib.flow import InstalledAppFlow

SCOPES = ["https://www.googleapis.com/auth/youtube.upload"]
SECRET_FILE = Path(__file__).resolve().parent / "client_secret.json"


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

    creds = flow.run_local_server(port=8765, prompt="consent", access_type="offline")
    print("\n=== BAŞARILI — Aşağıdaki bilgileri GitHub Secrets ve .env.local içine kaydedin ===")
    print(f"YOUTUBE_CLIENT_ID={creds.client_id}")
    print(f"YOUTUBE_CLIENT_SECRET={creds.client_secret}")
    print(f"YOUTUBE_REFRESH_TOKEN={creds.refresh_token}")


if __name__ == "__main__":
    main()
