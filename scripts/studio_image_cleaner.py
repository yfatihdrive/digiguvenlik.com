# -*- coding: utf-8 -*-
"""
Digi Güvenlik — Stüdyo Ürün Görseli Temizleyici
1. Gemini (gemini-2.5-flash-image) ile sahibinden.com filigranını, ilan no metnini ve
   arka planı tamamen kaldırıp ürünü saf beyaz stüdyo zeminine yerleştirir.
2. NumPy/PIL ile kenar bağlantılı açık gri/beyaz arka planı kesin (255,255,255) yapar
   ve ürünü sıkı kırparak (%3 beyaz pay ile) büyük ve keskin hale getirir.
"""

from __future__ import annotations

import io
import time
import urllib.request
from collections import deque
from pathlib import Path
from typing import Optional

import numpy as np
from google import genai
from google.genai import types
from PIL import Image, ImageFilter

ROOT = Path(__file__).resolve().parent.parent


def load_env_config() -> dict[str, str]:
    env: dict[str, str] = {}
    env_file = ROOT / ".env.local"
    if env_file.exists():
        for line in env_file.read_text(encoding="utf-8").splitlines():
            if "=" in line and not line.strip().startswith("#"):
                k, v = line.split("=", 1)
                env[k.strip()] = v.strip().strip('"').strip("'")
    return env


def load_gemini_client() -> genai.Client:
    env = load_env_config()
    api_key = env.get("GEMINI_API_KEY", "")
    if not api_key:
        raise RuntimeError("GEMINI_API_KEY .env.local içinde bulunamadı.")
    return genai.Client(api_key=api_key)


def load_gemini_text_model() -> str:
    env = load_env_config()
    return env.get("GEMINI_TEXT_MODEL", "gemini-3.5-flash-lite")


def download_source_image(url: str) -> Image.Image:
    req = urllib.request.Request(
        url,
        headers={
            "User-Agent": "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36",
            "Accept": "image/avif,image/webp,image/apng,image/*,*/*;q=0.8",
        },
    )
    with urllib.request.urlopen(req, timeout=25) as resp:
        data = resp.read()
    im = Image.open(io.BytesIO(data))
    im.load()
    return im.convert("RGB")


def enforce_pure_white_and_tight_crop(im: Image.Image) -> Image.Image:
    """
    Kenarlardan başlayarak neredeyse beyaz olan pikselleri (hayalet filigran izleri dahil)
    tam (255, 255, 255) beyazına çevirir ve ürünü %3 kenar payıyla sıkı kırpar.
    """
    rgb = im.convert("RGB")
    arr = np.array(rgb, dtype=np.uint8)
    h, w, _ = arr.shape

    r = arr[:, :, 0].astype(np.int16)
    g = arr[:, :, 1].astype(np.int16)
    b = arr[:, :, 2].astype(np.int16)
    mn = np.minimum(np.minimum(r, g), b)
    mx = np.maximum(np.maximum(r, g), b)

    # Çok muhafazakar saf-beyaz arka plan maskesi (beyaz ürün kenarlarını asla yemez)
    is_bg_cand = (mn >= 250) & ((mx - mn) <= 5)

    # Sınır piksellerinden BFS flood-fill ile dış arka planı bul
    visited = np.zeros((h, w), dtype=bool)
    q: deque[tuple[int, int]] = deque()

    for x in range(w):
        if is_bg_cand[0, x] and not visited[0, x]:
            visited[0, x] = True
            q.append((0, x))
        if is_bg_cand[h - 1, x] and not visited[h - 1, x]:
            visited[h - 1, x] = True
            q.append((h - 1, x))
    for y in range(h):
        if is_bg_cand[y, 0] and not visited[y, 0]:
            visited[y, 0] = True
            q.append((y, 0))
        if is_bg_cand[y, w - 1] and not visited[y, w - 1]:
            visited[y, w - 1] = True
            q.append((y, w - 1))

    while q:
        cy, cx = q.popleft()
        for ny, nx in ((cy - 1, cx), (cy + 1, cx), (cy, cx - 1), (cy, cx + 1)):
            if 0 <= ny < h and 0 <= nx < w and not visited[ny, nx] and is_bg_cand[ny, nx]:
                visited[ny, nx] = True
                q.append((ny, nx))

    arr[visited] = [255, 255, 255]

    # Sıkı kırpma: beyaz olmayan pikselleri bul
    non_white = np.any(arr < 248, axis=2)
    ys, xs = np.where(non_white)
    if len(ys) == 0 or len(xs) == 0:
        return Image.fromarray(arr)

    y0, y1 = int(ys.min()), int(ys.max()) + 1
    x0, x1 = int(xs.min()), int(xs.max()) + 1
    pw, ph = x1 - x0, y1 - y0
    pad = max(8, int(round(max(pw, ph) * 0.03)))

    cropped = Image.fromarray(arr[y0:y1, x0:x1])
    canvas = Image.new("RGB", (pw + 2 * pad, ph + 2 * pad), (255, 255, 255))
    canvas.paste(cropped, (pad, pad))
    return canvas.filter(ImageFilter.UnsharpMask(radius=1.0, percent=65, threshold=2))


def clean_studio_photo(
    client: genai.Client,
    src_img: Image.Image,
    product_name: str,
    angle_hint: str,
    cache_path: Path,
    text_model: str = "gemini-3.5-flash-lite",
) -> Image.Image:
    """
    2 aşamalı (Describe -> Fresh Studio Render) pipeline:
    A) Kaynak fotoğraftaki fiziksel ürünü metin olarak betimler (filigran/arka plan yok sayılır).
    B) Sadece metin açıklamasından sıfırdan saf beyaz arka planlı stüdyo fotoğrafı üretir.
    """
    if cache_path.exists() and cache_path.stat().st_size > 0:
        return Image.open(cache_path).convert("RGB")

    vision_prompt = (
        f"Describe ONLY the physical product '{product_name}' ({angle_hint}) shown in this photo "
        "in 2-3 precise sentences for a commercial studio product photographer: exact shape, color, "
        "material finish, camera lens placement, ports, buttons, cables, and accessories. "
        "If it is an electrical plug/socket/charger, specify standard European/Turkish 2-pin EU Type-C/F design. "
        "Completely IGNORE and NEVER mention any watermark, text overlay, listing number, or background."
    )

    desc: Optional[str] = None
    last_err: Optional[Exception] = None
    for attempt in range(1, 4):
        try:
            d_resp = client.models.generate_content(
                model=text_model,
                contents=[src_img, vision_prompt],
            )
            desc = (d_resp.text or "").strip()
            if desc:
                break
            raise RuntimeError("Boş ürün açıklaması döndü.")
        except Exception as exc:
            last_err = exc
            if attempt < 3:
                time.sleep(2.0 * attempt)

    if not desc:
        raise RuntimeError(f"Ürün betimleme başarısız ({cache_path.name}): {last_err}")

    studio_prompt = (
        f"Professional commercial e-commerce studio product photograph of: {desc} "
        f"Camera angle: {angle_hint}. Isolated on a 100% pure uniform solid white (#FFFFFF) seamless "
        "studio background, centered and LARGE filling 85% of the frame, crisp balanced commercial studio "
        "lighting, ultra-sharp photorealistic product photography, completely clean unmarked surface. "
        "Ensure clear, crisp 3D edge definition and a subtle soft natural studio contact shadow underneath "
        "so white or light-colored products stand out sharply and completely against the pure solid white "
        "(#FFFFFF) seamless studio background — never blend product edges into the background. "
        "ZERO text, ZERO watermarks, ZERO logos, ZERO hands, ZERO borders, ZERO props."
    )

    for attempt in range(1, 4):
        try:
            resp = client.models.generate_content(
                model="gemini-2.5-flash-image",
                contents=[studio_prompt],
                config=types.GenerateContentConfig(response_modalities=["IMAGE"]),
            )
            parts = (
                resp.candidates[0].content.parts
                if (resp.candidates and resp.candidates[0].content and resp.candidates[0].content.parts)
                else []
            )
            for part in parts:
                if part.inline_data and part.inline_data.data:
                    raw = Image.open(io.BytesIO(part.inline_data.data)).convert("RGB")
                    cleaned = enforce_pure_white_and_tight_crop(raw)
                    cache_path.parent.mkdir(parents=True, exist_ok=True)
                    cleaned.save(cache_path, format="PNG")
                    return cleaned
            raise RuntimeError("Gemini görsel parçası döndürmedi.")
        except Exception as exc:
            last_err = exc
            if attempt < 3:
                time.sleep(2.5 * attempt)

    raise RuntimeError(f"Stüdyo üretim başarısız ({cache_path.name}): {last_err}")
