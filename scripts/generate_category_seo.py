# -*- coding: utf-8 -*-
"""
Digi Güvenlik — Tüm Kategoriler İçin Özgün SEO Makalesi + 10 WebP Görsel Üreticisi.
Kullanım:
  python scripts/generate_category_seo.py --slugs takip-cihazlari
  python scripts/generate_category_seo.py --all-missing
"""

from __future__ import annotations

import argparse
import base64
import io
import json
import os
import queue
import re
import sys
import threading
import time
from pathlib import Path
from typing import Any, Dict, List, Optional, Set, Tuple

from google import genai
from PIL import Image, ImageDraw, ImageFilter, ImageFont

ROOT = Path(__file__).resolve().parent.parent
ENV_PATH = ROOT / ".env.local"
DB_PATH = ROOT / "data" / "db.json"
BLOG_PATH = ROOT / "data" / "blog-posts.json"
CONTENT_DIR = ROOT / "content" / "categories"
UPLOADS_CAT_DIR = ROOT / "public" / "uploads" / "categories"

W, H = 1200, 675
ORANGE = (255, 96, 0)
ORANGE_LIGHT = (255, 138, 64)
ORANGE_SOFT = (255, 243, 235)
DARK = (17, 24, 39)
NAVY = (26, 34, 52)
SLATE = (71, 85, 105)
MUTED = (100, 116, 139)
BORDER = (226, 232, 240)
BG = (248, 250, 252)
WHITE = (255, 255, 255)
BLUE = (37, 99, 235)
EMERALD = (16, 185, 129)

TEXT_MODELS = ["gemini-3.5-flash-lite", "gemini-3.1-flash-lite", "gemini-4-argon", "gemini-4-hydrogen"]
IMAGE_MODELS = ["gemini-nano-banana-2.1", "gemini-3.1-flash-lite-image"]

# Kategori başına doğal ana anahtar kelime ve kardeş kategori önerileri
CATEGORY_CONFIG: Dict[str, Dict[str, Any]] = {
    "takip-cihazlari": {
        "primaryKeyword": "gps takip cihazı",
        "siblings": ["kablolu-arac-gps-takip", "kablosuz-miknatisli-gps-takip", "motosiklet-takip-cihazlari", "hayvan-gps-takip-cihazlari"],
        "toneNote": "Araç, motosiklet, kişisel varlık ve evcil dost güvenliği için genel GPS takip sistemleri rehberi.",
    },
    "kablolu-arac-gps-takip": {
        "primaryKeyword": "kablolu araç gps takip cihazı",
        "siblings": ["obd-ve-cakmaklik-gps-takip", "motosiklet-takip-cihazlari", "takip-cihazlari", "indirimli-urunler"],
        "toneNote": "Aküden beslenen, röleli motor kesme ve ACC kontak algılama özellikli kablolu araç GPS cihazları.",
    },
    "obd-ve-cakmaklik-gps-takip": {
        "primaryKeyword": "obd gps takip cihazı",
        "siblings": ["kablolu-arac-gps-takip", "kablosuz-miknatisli-gps-takip", "takip-cihazlari", "indirimli-urunler"],
        "toneNote": "OBD-II soketine veya çakmaklığa tak-çalıştır şekilde bağlanan araç GPS takip cihazları.",
    },
    "kablosuz-miknatisli-gps-takip": {
        "primaryKeyword": "mıknatıslı gps takip cihazı",
        "siblings": ["kablolu-arac-gps-takip", "motosiklet-takip-cihazlari", "takip-cihazlari", "indirimli-urunler"],
        "toneNote": "Kablo kesmeden güçlü mıknatısla sabitlenen, uzun bataryalı kablosuz GPS takip modelleri.",
    },
    "kisisel-ve-personel-gps-takip": {
        "primaryKeyword": "kişisel gps takip cihazı",
        "siblings": ["takip-cihazlari", "hayvan-gps-takip-cihazlari", "kablosuz-miknatisli-gps-takip", "indirimli-urunler"],
        "toneNote": "Yaşlı yakını, çocuk ve saha personeli güvenliği için açık rıza ile kullanılan SOS butonlu kişisel takip cihazları.",
    },
    "hayvan-gps-takip-cihazlari": {
        "primaryKeyword": "hayvan gps takip cihazı",
        "siblings": ["takip-cihazlari", "kisisel-ve-personel-gps-takip", "kablosuz-miknatisli-gps-takip", "indirimli-urunler"],
        "toneNote": "Kedi, köpek ve büyükbaş/küçükbaş hayvanlar için su geçirmez tasmalı ve güneş panelli GPS takip cihazları.",
    },
    "dinleme-cihazlari": {
        "primaryKeyword": "ortam ses dinleme cihazı",
        "siblings": ["ses-kayit-cihazlari", "takip-cihazlari", "indirimli-urunler"],
        "toneNote": "Yalnızca kendi mülkünüzde güvenlik ve ebeveyn/iş yeri denetimi için yasal çerçevede kullanılan GSM/akustik ses cihazları.",
    },
    "ses-kayit-cihazlari": {
        "primaryKeyword": "ses kayıt cihazı",
        "siblings": ["dinleme-cihazlari", "kalem-gizli-kameralar", "indirimli-urunler"],
        "toneNote": "Ders, toplantı, röportaj, yapay zeka transkripsiyon ve kendi mülkünüzde güvenlik amaçlı profesyonel ses kayıt cihazları.",
    },
    "indirimli-urunler": {
        "primaryKeyword": "indirimli güvenlik cihazları",
        "siblings": ["takip-cihazlari", "ses-kayit-cihazlari", "gizli-kameralar", "dinleme-cihazlari"],
        "toneNote": "Yüksek indirimli GPS takip, ses kayıt ve iç mekân güvenlik kamera fırsatları.",
    },
    "gizli-kameralar": {
        "primaryKeyword": "mini güvenlik kamerası",
        "siblings": ["wifi-gizli-kameralar", "masa-saati-gizli-kameralar", "duvar-saati-gizli-kameralar", "aksesuar-gizli-kameralar"],
        "toneNote": "Ev, ofis ve depo güvenliği için kompakt, WiFi IP ve gece görüşlü iç mekân güvenlik kameraları (yalnızca kendi mülkiyetinde yasal kullanım).",
    },
    "wifi-gizli-kameralar": {
        "primaryKeyword": "wifi mini güvenlik kamerası",
        "siblings": ["gizli-kameralar", "masa-saati-gizli-kameralar", "duvar-saati-gizli-kameralar", "indirimli-urunler"],
        "toneNote": "Telefondan canlı izleme, hareket bildirimi ve gece görüşü sunan WiFi IP mini güvenlik kameraları.",
    },
    "anahtarlik-gizli-kameralar": {
        "primaryKeyword": "anahtarlık mini kamera",
        "siblings": ["kalem-gizli-kameralar", "gizli-kameralar", "ses-kayit-cihazlari", "indirimli-urunler"],
        "toneNote": "Seyahat, saha notu ve kişisel güvenlik kayıtları için taşınabilir kompakt anahtarlık kameralar.",
    },
    "kalem-gizli-kameralar": {
        "primaryKeyword": "kalem kamera",
        "siblings": ["anahtarlik-gizli-kameralar", "ses-kayit-cihazlari", "gizli-kameralar", "indirimli-urunler"],
        "toneNote": "Ders, seminer, toplantı ve belgeleme amaçlı taşınabilir kalem tipi kameralar.",
    },
    "masa-saati-gizli-kameralar": {
        "primaryKeyword": "masa saati güvenlik kamerası",
        "siblings": ["duvar-saati-gizli-kameralar", "wifi-gizli-kameralar", "gizli-kameralar", "indirimli-urunler"],
        "toneNote": "Ev, çalışma odası, bebek odası ve ofis masasında iç mekân güvenliği sağlayan masa saati kameralar.",
    },
    "duvar-saati-gizli-kameralar": {
        "primaryKeyword": "duvar saati güvenlik kamerası",
        "siblings": ["masa-saati-gizli-kameralar", "wifi-gizli-kameralar", "gizli-kameralar", "indirimli-urunler"],
        "toneNote": "Mağaza, ofis, depo ve salon duvarında geniş açılı iç mekân güvenliği sağlayan duvar saati kameralar.",
    },
    "kol-saati-gizli-kameralar": {
        "primaryKeyword": "kol saati kamera",
        "siblings": ["anahtarlik-gizli-kameralar", "kalem-gizli-kameralar", "gizli-kameralar", "indirimli-urunler"],
        "toneNote": "Doğa yürüyüşü, saha çalışması ve kişisel video notları için bileğe takılan kompakt kol saati kameralar.",
    },
    "online-wifi-gizli-kameralar": {
        "primaryKeyword": "online wifi güvenlik kamerası",
        "siblings": ["wifi-gizli-kameralar", "gizli-kameralar", "masa-saati-gizli-kameralar", "indirimli-urunler"],
        "toneNote": "İnternet üzerinden uzaktan canlı izlenen WiFi IP güvenlik kameraları.",
    },
    "aksesuar-gizli-kameralar": {
        "primaryKeyword": "dekoratif iç mekan güvenlik kamerası",
        "siblings": ["wifi-gizli-kameralar", "masa-saati-gizli-kameralar", "hoparlor-gizli-kameralar", "gizli-kameralar"],
        "toneNote": "Ev ve ofis dekorasyonuna uyumlu (priz, ampul, adaptör, tablo vb.) iç mekân güvenlik kamera çözümleri.",
    },
    "hoparlor-gizli-kameralar": {
        "primaryKeyword": "hoparlör güvenlik kamerası",
        "siblings": ["masa-saati-gizli-kameralar", "wifi-gizli-kameralar", "aksesuar-gizli-kameralar", "gizli-kameralar"],
        "toneNote": "Bluetooth müzik hoparlörü formunda ev ve ofis iç mekân güvenliği sunan WiFi kameralı cihazlar.",
    },
    "akilli-gozluk-gizli-kameralar": {
        "primaryKeyword": "akıllı gözlük kamera",
        "siblings": ["gizli-kameralar", "wifi-gizli-kameralar", "kol-saati-gizli-kameralar", "aksesuar-gizli-kameralar"],
        "toneNote": "4K/1080P POV eller serbest video çekimi, yapay zeka çeviri, Bluetooth ses ve giyilebilir kamera teknolojisi sunan akıllı gözlük kameralar rehberi.",
    },
}


def load_env_local() -> None:
    if not ENV_PATH.exists():
        return
    for line in ENV_PATH.read_text(encoding="utf-8").splitlines():
        line = line.strip()
        if not line or line.startswith("#") or "=" not in line:
            continue
        k, v = line.split("=", 1)
        os.environ.setdefault(k.strip(), v.strip().strip('"').strip("'"))


def get_client() -> genai.Client:
    load_env_local()
    key = os.environ.get("GEMINI_API_KEY", "").strip()
    if not key:
        raise RuntimeError("GEMINI_API_KEY .env.local içinde bulunamadı.")
    return genai.Client(api_key=key)


def with_retry(fn, label: str, max_attempts: int = 3, call_timeout_s: int = 75):
    delay = 2.5
    last_err = None
    for attempt in range(1, max_attempts + 1):
        q: queue.Queue = queue.Queue(maxsize=1)

        def _worker():
            try:
                q.put((True, fn(attempt)))
            except Exception as exc:
                q.put((False, exc))

        t = threading.Thread(target=_worker, daemon=True)
        t.start()
        try:
            ok, payload = q.get(timeout=call_timeout_s)
            if ok:
                return payload
            raise payload
        except Exception as exc:
            if isinstance(exc, queue.Empty):
                exc = TimeoutError(f"{call_timeout_s}s zaman aşımı")
            last_err = exc
            msg = re.sub(r"AIza[0-9A-Za-z\-_]+", "[REDACTED]", str(exc))
            print(f"  [Retry {attempt}/{max_attempts}] {label}: {type(exc).__name__} - {msg[:160]}")
            if attempt < max_attempts:
                time.sleep(delay)
                delay *= 1.8
    raise RuntimeError(f"{label} başarısız: {type(last_err).__name__}: {last_err}")


def load_font(bold: bool = False, size: int = 24) -> ImageFont.FreeTypeFont:
    cands = (
        [r"C:\Windows\Fonts\segoeuib.ttf", r"C:\Windows\Fonts\arialbd.ttf"]
        if bold
        else [r"C:\Windows\Fonts\segoeui.ttf", r"C:\Windows\Fonts\arial.ttf"]
    )
    for p in cands:
        if os.path.exists(p):
            return ImageFont.truetype(p, size=size)
    return ImageFont.load_default()


def save_webp_under(im: Image.Image, out_path: Path, max_bytes: int = 146 * 1024) -> int:
    out_path.parent.mkdir(parents=True, exist_ok=True)
    rgb = im.convert("RGB")
    sw, sh = rgb.size
    if (sw, sh) != (W, H):
        target_ratio = W / H
        cur_ratio = sw / sh
        if cur_ratio > target_ratio:
            nw = int(round(sh * target_ratio))
            x0 = (sw - nw) // 2
            rgb = rgb.crop((x0, 0, x0 + nw, sh))
        elif cur_ratio < target_ratio:
            nh = int(round(sw / target_ratio))
            y0 = (sh - nh) // 2
            rgb = rgb.crop((0, y0, sw, y0 + nh))
        rgb = rgb.resize((W, H), Image.Resampling.LANCZOS).filter(
            ImageFilter.UnsharpMask(radius=0.9, percent=60, threshold=2)
        )
    for q in (84, 80, 76, 72, 68, 62, 56):
        rgb.save(out_path, format="WEBP", quality=q, method=6)
        sz = out_path.stat().st_size
        if sz <= max_bytes:
            return sz
    return out_path.stat().st_size


def draw_top_pill(d: ImageDraw.ImageDraw, x: int, y: int, text: str, font: ImageFont.FreeTypeFont) -> None:
    pw = int(d.textlength(text, font=font) + 36)
    d.rounded_rectangle((x, y, x + pw, y + 28), radius=14, fill=ORANGE)
    d.text((x + 18, y + 5), text, font=font, fill=WHITE)


def draw_wrapped(
    d: ImageDraw.ImageDraw,
    x: int,
    y: int,
    text: str,
    font: ImageFont.FreeTypeFont,
    max_w: int,
    fill: Tuple[int, int, int],
    gap: int = 5,
    max_lines: int = 3,
) -> int:
    words = text.split()
    lines: List[str] = []
    cur = ""
    for w in words:
        cand = f"{cur} {w}".strip()
        if d.textlength(cand, font=font) <= max_w:
            cur = cand
        else:
            if cur:
                lines.append(cur)
            cur = w
    if cur:
        lines.append(cur)
    cy = y
    for ln in lines[:max_lines]:
        d.text((x, cy), ln, font=font, fill=fill)
        bb = d.textbbox((0, 0), ln, font=font)
        cy += (bb[3] - bb[1]) + gap
    return cy


def render_comparison_infographic(title: str, cols: List[Dict[str, Any]], out_path: Path) -> int:
    im = Image.new("RGB", (W, H), BG)
    d = ImageDraw.Draw(im)
    d.rectangle((0, 0, W, 118), fill=DARK)
    d.rectangle((0, 114, W, 118), fill=ORANGE)
    draw_top_pill(d, 44, 22, "DİGİ GÜVENLİK • KARŞILAŞTIRMA", load_font(True, 15))
    tf = load_font(True, 30 if d.textlength(title, font=load_font(True, 30)) <= W - 88 else 25)
    d.text((44, 60), title, font=tf, fill=WHITE)

    accents = [ORANGE, BLUE, EMERALD]
    cw, gap, sx, cy0, cy1 = 356, 22, 44, 142, 622
    f_badge = load_font(True, 13)
    f_ctitle = load_font(True, 22)
    f_lbl = load_font(True, 14)
    f_val = load_font(False, 15)

    for idx, col in enumerate(cols[:3]):
        acc = accents[idx % 3]
        x0 = sx + idx * (cw + gap)
        x1 = x0 + cw
        d.rounded_rectangle((x0, cy0, x1, cy1), radius=20, fill=WHITE, outline=BORDER, width=2)
        d.rounded_rectangle((x0, cy0, x1, cy0 + 88), radius=20, fill=NAVY)
        d.rectangle((x0, cy0 + 64, x1, cy0 + 88), fill=NAVY)
        d.rectangle((x0, cy0 + 86, x1, cy0 + 90), fill=acc)

        badge = col["badge"].upper()[:26]
        bw = int(d.textlength(badge, font=f_badge) + 24)
        d.rounded_rectangle((x0 + 20, cy0 + 14, x0 + 20 + bw, cy0 + 38), radius=12, fill=acc)
        d.text((x0 + 32, cy0 + 17), badge, font=f_badge, fill=WHITE)
        d.text((x0 + 20, cy0 + 47), col["title"][:28], font=f_ctitle, fill=WHITE)

        ry = cy0 + 106
        for r_idx, row in enumerate(col["rows"][:5]):
            if r_idx > 0:
                d.line((x0 + 20, ry - 8, x1 - 20, ry - 8), fill=(241, 245, 249), width=2)
            d.text((x0 + 20, ry), row["label"].upper()[:28], font=f_lbl, fill=acc)
            draw_wrapped(d, x0 + 20, ry + 21, row["value"], f_val, cw - 40, DARK, gap=3, max_lines=2)
            ry += 78

    d.text((44, 640), "Not: Özellikler modele göre değişir • Güncel teknik detaylar için ürün sayfalarını inceleyin.", font=load_font(True, 15), fill=MUTED)
    return save_webp_under(im, out_path)


def render_checklist_infographic(title: str, items: List[Dict[str, str]], out_path: Path) -> int:
    im = Image.new("RGB", (W, H), BG)
    d = ImageDraw.Draw(im)
    d.rectangle((0, 0, W, 112), fill=DARK)
    d.rectangle((0, 108, W, 112), fill=ORANGE)
    draw_top_pill(d, 44, 20, "SATIN ALMA KONTROL LİSTESİ", load_font(True, 15))
    tf = load_font(True, 30 if d.textlength(title, font=load_font(True, 30)) <= W - 88 else 25)
    d.text((44, 58), title, font=tf, fill=WHITE)

    f_num = load_font(True, 20)
    f_h = load_font(True, 19)
    f_d = load_font(False, 15)
    card_w, card_h, gap_y = 544, 112, 18

    for idx, it in enumerate(items[:7]):
        x0 = 44 if idx < 4 else 612
        y0 = 136 + (idx if idx < 4 else idx - 4) * (card_h + gap_y)
        x1, y1 = x0 + card_w, y0 + card_h
        d.rounded_rectangle((x0, y0, x1, y1), radius=18, fill=WHITE, outline=BORDER, width=2)
        d.rounded_rectangle((x0 + 18, y0 + 28, x0 + 70, y0 + 80), radius=14, fill=ORANGE)
        num = f"{idx + 1:02d}"
        nw = d.textlength(num, font=f_num)
        d.text((x0 + 18 + (52 - nw) / 2, y0 + 40), num, font=f_num, fill=WHITE)
        d.text((x0 + 88, y0 + 18), it["title"][:40], font=f_h, fill=DARK)
        draw_wrapped(d, x0 + 88, y0 + 50, it["desc"], f_d, card_w - 108, SLATE, gap=4, max_lines=2)

    bx0, by0, bx1, by1 = 612, 136 + 3 * (card_h + gap_y), 612 + card_w, 136 + 3 * (card_h + gap_y) + card_h
    d.rounded_rectangle((bx0, by0, bx1, by1), radius=18, fill=DARK, outline=ORANGE, width=3)
    d.text((bx0 + 26, by0 + 22), "DİGİ GÜVENLİK GÜVENCESİ", font=load_font(True, 18), fill=ORANGE)
    d.text((bx0 + 26, by0 + 56), "2 Yıl Garanti • Kapıda Ödeme • Ücretsiz Gizli Kargo", font=load_font(True, 19), fill=WHITE)
    return save_webp_under(im, out_path)


def render_fallback_diagram(title: str, subtitle: str, bullets: List[str], out_path: Path, variant: int = 0) -> int:
    """Görsel API kotası dolduğunda tamamen özgün koyu/açık teknik diyagram üretir."""
    im = Image.new("RGB", (W, H), DARK if variant % 2 == 0 else BG)
    d = ImageDraw.Draw(im)
    if variant % 2 == 0:
        d.rectangle((0, 0, W, 114), fill=NAVY)
        d.rectangle((0, 110, W, 114), fill=ORANGE)
        draw_top_pill(d, 44, 22, "TEKNİK REHBER GÖRSELİ", load_font(True, 15))
        d.text((44, 58), title[:62], font=load_font(True, 29), fill=WHITE)
        cy = 152
        for i, b in enumerate(bullets[:4]):
            d.rounded_rectangle((44, cy, W - 44, cy + 104), radius=18, fill=NAVY, outline=ORANGE if i == 0 else (51, 65, 85), width=2)
            d.rounded_rectangle((66, cy + 26, 118, cy + 78), radius=14, fill=ORANGE)
            d.text((82, cy + 38), f"0{i+1}", font=load_font(True, 20), fill=WHITE)
            draw_wrapped(d, 140, cy + 26, b, load_font(False, 20), W - 210, WHITE, max_lines=2)
            cy += 122
    else:
        d.rectangle((0, 0, W, 114), fill=DARK)
        d.rectangle((0, 110, W, 114), fill=ORANGE)
        draw_top_pill(d, 44, 22, subtitle.upper()[:34], load_font(True, 15))
        d.text((44, 58), title[:62], font=load_font(True, 29), fill=WHITE)
        cw, ch, gap = 540, 225, 30
        for i, b in enumerate(bullets[:4]):
            c, r = i % 2, i // 2
            x0 = 44 + c * (cw + gap)
            y0 = 148 + r * (ch + gap)
            d.rounded_rectangle((x0, y0, x0 + cw, y0 + ch), radius=20, fill=WHITE, outline=BORDER, width=2)
            d.rectangle((x0, y0 + 22, x0 + 10, y0 + ch - 22), fill=ORANGE)
            d.text((x0 + 30, y0 + 24), f"ADIM 0{i+1}", font=load_font(True, 16), fill=ORANGE)
            draw_wrapped(d, x0 + 30, y0 + 62, b, load_font(False, 20), cw - 60, DARK, gap=8, max_lines=4)
    return save_webp_under(im, out_path)


def generate_ai_image(client: genai.Client, prompt_en: str, out_path: Path) -> Tuple[int, str]:
    full_prompt = (
        f"{prompt_en}. Clean commercial editorial photography or minimalist modern technical illustration, "
        "16:9 widescreen composition, NO text, NO letters, NO numbers, NO watermarks, NO brand logos, "
        "NO recognizable celebrity faces, NO spy/creepy surveillance framing."
    )

    def _call(attempt: int):
        model = IMAGE_MODELS[(attempt - 1) % len(IMAGE_MODELS)]
        inter = client.interactions.create(
            model=model,
            input=full_prompt,
        )
        out_img = getattr(inter, "output_image", None)
        if out_img and getattr(out_img, "data", None):
            raw = out_img.data if isinstance(out_img.data, bytes) else base64.b64decode(out_img.data)
            return Image.open(io.BytesIO(raw)), model
        for out in getattr(inter, "outputs", []) or []:
            if getattr(out, "type", "") == "image" and getattr(out, "data", None):
                raw = out.data if isinstance(out.data, bytes) else base64.b64decode(out.data)
                return Image.open(io.BytesIO(raw)), model
        raise RuntimeError("Görsel çıktısı boş döndü")

    pil_img, used_model = with_retry(_call, f"AI Image ({out_path.name})", max_attempts=3, call_timeout_s=45)
    sz = save_webp_under(pil_img, out_path)
    return sz, used_model


# JSON Şeması (yapılandırılmış kategori makalesi)
SEGMENT_SCHEMA = {
    "type": "object",
    "properties": {
        "text": {"type": "string"},
        "href": {"type": "string"},
    },
    "required": ["text"],
}
PARA_SCHEMA = {
    "type": "object",
    "properties": {
        "text": {"type": "string"},
        "segments": {"type": "array", "items": SEGMENT_SCHEMA},
    },
}
ARTICLE_SCHEMA = {
    "type": "object",
    "properties": {
        "secondaryKeywords": {"type": "array", "items": {"type": "string"}},
        "seoTitle": {"type": "string"},
        "metaDescription": {"type": "string"},
        "h1": {"type": "string"},
        "introParagraphs": {"type": "array", "items": PARA_SCHEMA},
        "heroAlt": {"type": "string"},
        "heroCaption": {"type": "string"},
        "heroPromptEn": {"type": "string"},
        "sections": {
            "type": "array",
            "items": {
                "type": "object",
                "properties": {
                    "id": {"type": "string"},
                    "heading": {"type": "string"},
                    "paragraphs": {"type": "array", "items": PARA_SCHEMA},
                    "bullets": {"type": "array", "items": {"type": "string"}},
                    "imageAlt": {"type": "string"},
                    "imageCaption": {"type": "string"},
                    "imagePromptEn": {"type": "string"},
                    "imageFileSlug": {"type": "string"},
                    "productPicks": {
                        "type": "array",
                        "items": {
                            "type": "object",
                            "properties": {
                                "slug": {"type": "string"},
                                "title": {"type": "string"},
                                "summary": {"type": "string"},
                                "highlights": {"type": "array", "items": {"type": "string"}},
                            },
                            "required": ["slug", "title", "summary", "highlights"],
                        },
                    },
                },
                "required": ["id", "heading", "paragraphs"],
            },
        },
        "faqs": {
            "type": "array",
            "items": {
                "type": "object",
                "properties": {
                    "question": {"type": "string"},
                    "answer": {"type": "string"},
                },
                "required": ["question", "answer"],
            },
        },
        "closingHeading": {"type": "string"},
        "closingParagraphs": {"type": "array", "items": PARA_SCHEMA},
        "comparisonTitle": {"type": "string"},
        "comparisonColumns": {
            "type": "array",
            "items": {
                "type": "object",
                "properties": {
                    "badge": {"type": "string"},
                    "title": {"type": "string"},
                    "rows": {
                        "type": "array",
                        "items": {
                            "type": "object",
                            "properties": {
                                "label": {"type": "string"},
                                "value": {"type": "string"},
                            },
                            "required": ["label", "value"],
                        },
                    },
                },
                "required": ["badge", "title", "rows"],
            },
        },
        "checklistTitle": {"type": "string"},
        "checklistItems": {
            "type": "array",
            "items": {
                "type": "object",
                "properties": {
                    "title": {"type": "string"},
                    "desc": {"type": "string"},
                },
                "required": ["title", "desc"],
            },
        },
    },
    "required": [
        "secondaryKeywords",
        "seoTitle",
        "metaDescription",
        "h1",
        "introParagraphs",
        "heroAlt",
        "heroCaption",
        "heroPromptEn",
        "sections",
        "faqs",
        "closingHeading",
        "closingParagraphs",
        "comparisonTitle",
        "comparisonColumns",
        "checklistTitle",
        "checklistItems",
    ],
}


def get_category_products(db: dict, slug: str) -> List[dict]:
    cats = db["categories"]
    prods = db["products"]
    child_slugs = {c["slug"] for c in cats if c.get("parentSlug") == slug}

    if slug == "indirimli-urunler":
        matched = [p for p in prods if p.get("discountPercent", 0) >= 35]
    elif slug == "gizli-kameralar":
        matched = [
            p for p in prods
            if p.get("categorySlug") == "gizli-kameralar"
            or p.get("categorySlug") in child_slugs
            or "kamera" in p.get("categorySlug", "")
            or slug in (p.get("additionalCategorySlugs") or [])
        ]
    elif slug == "online-wifi-gizli-kameralar":
        matched = [p for p in prods if p.get("categorySlug") == "wifi-gizli-kameralar"]
    else:
        matched = [
            p for p in prods
            if p.get("categorySlug") == slug
            or p.get("categorySlug") in child_slugs
            or slug in (p.get("additionalCategorySlugs") or [])
        ]
    return matched


def count_article_words(art: dict) -> int:
    texts: List[str] = []

    def _cp(p: dict):
        if p.get("text"):
            texts.append(p["text"])
        for seg in p.get("segments") or []:
            texts.append(seg.get("text", ""))

    for p in art.get("introParagraphs") or []:
        _cp(p)
    for s in art.get("sections") or []:
        texts.append(s.get("heading", ""))
        for p in s.get("paragraphs") or []:
            _cp(p)
        texts.extend(s.get("bullets") or [])
        for pk in s.get("productPicks") or []:
            texts.extend([pk.get("title", ""), pk.get("summary", ""), *(pk.get("highlights") or [])])
    for fq in art.get("faqs") or []:
        texts.extend([fq.get("question", ""), fq.get("answer", "")])
    texts.append(art.get("closing", {}).get("heading", ""))
    for p in art.get("closing", {}).get("paragraphs") or []:
        _cp(p)
    return len(re.findall(r"[^\W_]+", " ".join(texts), flags=re.UNICODE))


def generate_one_category(client: genai.Client, db: dict, blogs: List[dict], slug: str) -> Dict[str, Any]:
    cat = next(c for c in db["categories"] if c["slug"] == slug)
    cfg = CATEGORY_CONFIG[slug]
    primary_kw = cfg["primaryKeyword"]
    siblings = cfg["siblings"]
    cat_products = get_category_products(db, slug)

    # Örnek olarak en fazla 12 ürünün gerçek bilgilerini ver
    prod_facts = [
        {
            "slug": p["slug"],
            "name": p["name"],
            "shortDescription": p.get("shortDescription", ""),
            "specs": p.get("specs", [])[:8],
        }
        for p in cat_products[:12]
    ]
    valid_prod_slugs = {p["slug"] for p in db["products"]}
    valid_cat_slugs = {c["slug"] for c in db["categories"]}
    blog_links = [f"/blog/{b['slug']}" for b in blogs[:2]] + ["/blog"]

    allowed_links_info = {
        "product_links": [f"/urun/{p['slug']}" for p in cat_products[:8]],
        "category_links": [f"/kategori/{s}" for s in siblings if s in valid_cat_slugs],
        "blog_links": blog_links,
        "legal_links": ["/kurumsal/kvkk-veri-koruma", "/kurumsal/mesafeli-satis"],
    }

    prompt = f"""Sen kıdemli bir Türkçe SEO uzmanı ve teknik içerik editörüsün. E-ticaret sitesi: https://digiguvenlik.company

HEDEF KATEGORİ: {cat['name']} (slug: {slug})
ANA ANAHTAR KELİME: "{primary_kw}"
NOT: {cfg['toneNote']}

GERÇEK ÜRÜN VERİLERİ (Sadece bunları kullan, KESİNLİKLE mAh/GB/menzil/özellik UYDURMA ve SABİT FİYAT YAZMA):
{json.dumps(prod_facts, ensure_ascii=False)}

KULLANILABİLİR GEÇERLİ DAHİLİ LİNKLER (Başka URL uydurma):
{json.dumps(allowed_links_info, ensure_ascii=False)}

KESİN SEO VE İÇERİK KURALLARI:
1. UZUNLUK: Tüm metin toplamı EN AZ 1300-1500 kelime olmalıdır (kısa yazma!). Her bölümde 2-4 doyurucu, bilgilendirici paragraf yaz.
2. ANA ANAHTAR KELİME ("{primary_kw}"):
   - seoTitle: 36-44 karakter olsun (sonuna '| Digi Güvenlik' eklenince 52-60 karakter olacak). Ana kelime başta yer alsın.
   - metaDescription: 142-158 karakter olsun. Ana kelime başta, fayda + CTA (2 yıl garanti, kapıda ödeme vb.) içersin.
   - h1: Ana kelime ile başlasın (örn. "{primary_kw.title()} Modelleri ve Fiyatları").
   - İlk 100 kelimede (introParagraphs içinde) mutlaka geçsin.
   - En az 2 H2 başlığında geçsin. Doğal yoğunluk %1-1.5 arasında kalsın (keyword stuffing yapma).
3. ZORUNLU 7 H2 BÖLÜMÜ (`sections` dizisinde tam 7 bölüm üret):
   - 1. `id: "nedir-nasil-calisir"` -> "{cat['name']} Nedir, Nasıl Çalışır?"
   - 2. `id: "secerken-dikkat-edilmesi-gerekenler"` -> "{primary_kw.title()} Seçerken Dikkat Edilmesi Gerekenler" (7 maddelik `bullets` ekle; burada `imageFileSlug: "{slug}-secim-kontrol-listesi"` kullanılacak, yine de imageAlt ve imageCaption yaz)
   - 3. `id: "tur-ve-teknoloji-karsilastirmasi"` -> Modeller ve Teknolojiler Arasındaki Farklar (burada karşılaştırma infografiği kullanılacak; imageAlt ve imageCaption yaz)
   - 4. `id: "one-cikan-modeller"` -> "Öne Çıkan Modeller" (Gerçek ürünlerden {min(5, len(cat_products))} tanesini `productPicks` dizisine koy, yalnızca verilen gerçek slug ve özellikleri kullan, fiyat yazma, "güncel fiyatlar için ürün sayfasına bakın" de)
   - 5. `id: "kimler-icin-uygun"` -> "Kimler İçin Uygun? Kullanım Senaryoları" (4-5 maddelik `bullets` ekle)
   - 6. `id: "kurulum-ve-ipucu"` -> "Kurulum ve Kullanım İpuçları"
   - 7. `id: "yasal-kullanim-kvkk"` -> "Yasal Kullanım ve Gizlilik (KVKK)" (Cihazların YALNIZCA kendi mülkiyetindeki araç/ev/ofis/depo ve açık rıza çerçevesinde kullanılabileceğini; izinsiz kişi takibi, izinsiz dinleme veya gizli kaydın hukuka aykırı olduğunu net biçimde belirt. Asla casusluk/izinsiz takip teşvik etme.)
4. DAHİLİ LİNKLER: Paragrafları `segments` ile yazarak metin içinde doğal anchor metinleriyle yukarıdaki `category_links`, `blog_links` ve `legal_links` adreslerinden en az 6 farklı dahili linke tıklanabilir bağlantı ver ("buraya tıklayın" ASLA kullanma).
5. `faqs`: 6 adet gerçek kullanıcı sorusu (People Also Ask hedefli) + net kısa cevaplar.
6. `heroPromptEn` ve her bölümün `imagePromptEn` alanı: İngilizce, 16:9 widescreen, tamamen özgün editoryal sahne fotoğrafı veya teknik illüstrasyon betimi (NO text, NO logos, NO celebrity, NO spy framing).
7. `comparisonColumns`: tam 3 sütun, her sütunda tam 5 satır (`label` ve `value`), Türkçe, kısa ve öz (max 38 karakter/satır).
8. `checklistItems`: tam 7 madde (`title` max 36 karakter, `desc` max 75 karakter), Türkçe.
"""

    def _text_call(attempt: int):
        m = TEXT_MODELS[(attempt - 1) % len(TEXT_MODELS)]
        print(f"  [Text] {slug} -> {m}")
        inter = client.interactions.create(
            model=m,
            input=prompt,
            response_format={
                "type": "text",
                "mime_type": "application/json",
                "schema": ARTICLE_SCHEMA,
            },
        )
        return json.loads(inter.output_text or "{}")

    raw_gen = with_retry(_text_call, f"Makale JSON ({slug})", max_attempts=4, call_timeout_s=110)

    # Başlık ve meta açıklamayı karakter aralığına oturt
    seo_title = raw_gen["seoTitle"].replace("| Digi Güvenlik", "").strip()
    if len(seo_title) > 44:
        seo_title = seo_title[:44].rsplit(" ", 1)[0].strip()
    meta_desc = raw_gen["metaDescription"].strip()
    if len(meta_desc) > 158:
        meta_desc = meta_desc[:155].rsplit(" ", 1)[0].rstrip(".,;:") + "."

    out_dir = UPLOADS_CAT_DIR / slug
    out_dir.mkdir(parents=True, exist_ok=True)

    # 10 Görsel Üretimi: 1 Hero AI + 7 bölüm (2. karşılaştırma & 3. checklist infografik, diğer 5 AI) + 2 ekstra AI = 8 AI + 2 İnfografik
    images_meta: List[Dict[str, Any]] = []
    used_files: Set[str] = set()

    def _safe_fname(base: str, idx: int) -> str:
        clean = re.sub(r"[^a-z0-9\-]+", "-", base.lower()).strip("-") or f"{slug}-gorsel-{idx}"
        cand = f"{clean}.webp"
        while cand in used_files:
            cand = f"{clean}-{idx}.webp"
        used_files.add(cand)
        return cand

    # 1) Hero AI Image
    hero_fname = _safe_fname(f"{slug}-genel-gorunum", 1)
    hero_path = out_dir / hero_fname
    try:
        sz, mdl = generate_ai_image(client, raw_gen["heroPromptEn"], hero_path)
        print(f"    [AI 1/8] {hero_fname} ({sz/1024:.1f} KB, {mdl})")
    except Exception as e:
        print(f"    [Fallback 1/8] {hero_fname}: {e}")
        render_fallback_diagram(raw_gen["h1"], cat["name"], [b for b in (raw_gen["sections"][1].get("bullets") or [])[:4]], hero_path, 0)

    hero_img_obj = {
        "url": f"/uploads/categories/{slug}/{hero_fname}",
        "alt": raw_gen["heroAlt"],
        "caption": raw_gen["heroCaption"],
        "width": W,
        "height": H,
    }
    images_meta.append(hero_img_obj)

    # Bölümleri işle + görselleri üret
    processed_sections: List[Dict[str, Any]] = []
    ai_img_idx = 2
    valid_href_prefixes = ("/urun/", "/kategori/", "/blog", "/kurumsal/")

    def _clean_para(p: dict) -> dict:
        if p.get("segments"):
            cleaned_segs = []
            for seg in p["segments"]:
                s_obj: Dict[str, str] = {"text": seg["text"]}
                href = (seg.get("href") or "").strip()
                if href.startswith(valid_href_prefixes):
                    if href.startswith("/urun/") and href.split("/urun/")[1] not in valid_prod_slugs:
                        pass
                    elif href.startswith("/kategori/") and href.split("/kategori/")[1] not in valid_cat_slugs:
                        pass
                    else:
                        s_obj["href"] = href
                cleaned_segs.append(s_obj)
            return {"segments": cleaned_segs}
        return {"text": p.get("text", "")}

    for s_idx, sec in enumerate(raw_gen["sections"]):
        sec_out: Dict[str, Any] = {
            "id": sec["id"],
            "heading": sec["heading"],
            "paragraphs": [_clean_para(p) for p in sec.get("paragraphs") or []],
        }
        if sec.get("bullets"):
            sec_out["bullets"] = sec["bullets"]

        # ProductPicks doğrulama
        if sec.get("productPicks"):
            valid_picks = []
            seen_p = set()
            for pk in sec["productPicks"]:
                pslug = pk.get("slug", "")
                if pslug in valid_prod_slugs and pslug not in seen_p:
                    seen_p.add(pslug)
                    valid_picks.append(pk)
            if not valid_picks and cat_products:
                for rp in cat_products[:4]:
                    valid_picks.append({
                        "slug": rp["slug"],
                        "title": rp["name"],
                        "summary": rp.get("shortDescription", "")[:220],
                        "highlights": [f"{sp['label']}: {sp['value']}" for sp in (rp.get("specs") or [])[:3]],
                    })
            sec_out["productPicks"] = valid_picks

        # Görsel atama
        if s_idx == 1:
            # Kontrol listesi infografiği
            fname = _safe_fname(f"{slug}-secim-kontrol-listesi", 10)
            sz = render_checklist_infographic(raw_gen["checklistTitle"], raw_gen["checklistItems"], out_dir / fname)
            print(f"    [Infografik] {fname} ({sz/1024:.1f} KB)")
            im_obj = {
                "url": f"/uploads/categories/{slug}/{fname}",
                "alt": sec.get("imageAlt") or f"{primary_kw} seçim kontrol listesi infografiği",
                "caption": sec.get("imageCaption") or "Satın alma öncesinde kontrol edilmesi gereken 7 temel kriter.",
                "width": W,
                "height": H,
            }
        elif s_idx == 2:
            # Karşılaştırma infografiği
            fname = _safe_fname(f"{slug}-karsilastirma-infografik", 9)
            sz = render_comparison_infographic(raw_gen["comparisonTitle"], raw_gen["comparisonColumns"], out_dir / fname)
            print(f"    [Infografik] {fname} ({sz/1024:.1f} KB)")
            im_obj = {
                "url": f"/uploads/categories/{slug}/{fname}",
                "alt": sec.get("imageAlt") or f"{primary_kw} türleri karşılaştırma tablosu",
                "caption": sec.get("imageCaption") or "Kategorideki farklı modellerin teknik karşılaştırması.",
                "width": W,
                "height": H,
            }
        else:
            # AI sahne görseli (5 bölüm)
            base_slug = sec.get("imageFileSlug") or f"{slug}-{sec['id']}"
            fname = _safe_fname(base_slug, ai_img_idx)
            fpath = out_dir / fname
            prompt_en = sec.get("imagePromptEn") or raw_gen["heroPromptEn"]
            try:
                sz, mdl = generate_ai_image(client, prompt_en, fpath)
                print(f"    [AI {ai_img_idx}/8] {fname} ({sz/1024:.1f} KB, {mdl})")
            except Exception as e:
                print(f"    [Fallback {ai_img_idx}/8] {fname}: {e}")
                fb_bullets = sec.get("bullets") or [p.get("text", "")[:110] for p in sec_out["paragraphs"][:4]]
                render_fallback_diagram(sec["heading"], cat["name"], [b for b in fb_bullets if b], fpath, ai_img_idx)
            ai_img_idx += 1
            im_obj = {
                "url": f"/uploads/categories/{slug}/{fname}",
                "alt": sec.get("imageAlt") or f"{primary_kw} {sec['heading'].lower()} görseli",
                "caption": sec.get("imageCaption") or sec["heading"],
                "width": W,
                "height": H,
            }

        sec_out["image"] = im_obj
        images_meta.append(im_obj)
        processed_sections.append(sec_out)

    # Toplam 10 görsele tamamlamak için 2 adet daha özgün AI sahne görseli (ek galeri olarak render edilir)
    extra_prompts = [
        (
            f"{slug}-kullanim-senaryosu-detay",
            f"Clean daytime realistic lifestyle editorial photo illustrating practical everyday security use for {cat['name']}, tidy modern interior/office or vehicle setting, warm sunlight, no logos, no text",
            f"{primary_kw} günlük kullanım ve kurulum örneği",
            "Günlük kullanımda sade ve pratik konumlandırma örneği.",
        ),
        (
            f"{slug}-teknik-bakim-rehberi",
            f"Clean minimal studio macro photograph of a compact matte black modern electronic security hardware module on a clean architectural slate surface with soft orange accent lighting, no text, no brand marks",
            f"{primary_kw} donanım detay ve koruma yapısı",
            "Dayanıklı gövde yapısı ve uzun ömürlü donanım tasarımı.",
        ),
    ]
    for ex_base, ex_prompt, ex_alt, ex_cap in extra_prompts:
        fname = _safe_fname(ex_base, ai_img_idx)
        fpath = out_dir / fname
        try:
            sz, mdl = generate_ai_image(client, ex_prompt, fpath)
            print(f"    [AI {ai_img_idx}/8] {fname} ({sz/1024:.1f} KB, {mdl})")
        except Exception as e:
            print(f"    [Fallback {ai_img_idx}/8] {fname}: {e}")
            render_fallback_diagram(raw_gen["h1"], cat["name"], [f"{s['heading']}" for s in processed_sections[:4]], fpath, ai_img_idx)
        ai_img_idx += 1
        images_meta.append({
            "url": f"/uploads/categories/{slug}/{fname}",
            "alt": ex_alt,
            "caption": ex_cap,
            "width": W,
            "height": H,
        })

    # Dahili link envanteri (en az 10-15 geçerli link)
    internal_links: List[Dict[str, str]] = []
    seen_hrefs: Set[str] = set()

    def _add_link(label: str, href: str, ltype: str):
        if href not in seen_hrefs:
            seen_hrefs.add(href)
            internal_links.append({"label": label, "href": href, "type": ltype})

    for sec in processed_sections:
        for pk in sec.get("productPicks") or []:
            _add_link(pk["title"], f"/urun/{pk['slug']}", "product")
        for p in sec.get("paragraphs") or []:
            for seg in p.get("segments") or []:
                if seg.get("href"):
                    h = seg["href"]
                    lt = "product" if h.startswith("/urun/") else "category" if h.startswith("/kategori/") else "blog" if h.startswith("/blog") else "legal"
                    _add_link(seg["text"], h, lt)

    for s in siblings:
        if s in valid_cat_slugs:
            sc = next(c for c in db["categories"] if c["slug"] == s)
            _add_link(sc["name"], f"/kategori/{s}", "category")
    _add_link("Digi Güvenlik Blog", "/blog", "blog")
    _add_link("KVKK ve Veri Koruma", "/kurumsal/kvkk-veri-koruma", "legal")
    _add_link("Mesafeli Satış Sözleşmesi", "/kurumsal/mesafeli-satis", "legal")

    primary_cta_href = f"/kategori/{siblings[0]}" if siblings and siblings[0] in valid_cat_slugs else "/urunler"
    primary_cta_label = "İlgili Kategoriyi İncele"
    if "indirimli-urunler" in valid_cat_slugs and slug != "indirimli-urunler":
        primary_cta_href = "/kategori/indirimli-urunler"
        primary_cta_label = "İndirimli Ürünleri İncele"

    article_obj: Dict[str, Any] = {
        "slug": slug,
        "primaryKeyword": primary_kw,
        "secondaryKeywords": raw_gen["secondaryKeywords"][:8],
        "seoTitle": seo_title,
        "metaDescription": meta_desc,
        "h1": raw_gen["h1"],
        "ogImage": hero_img_obj["url"],
        "ogImageAlt": hero_img_obj["alt"],
        "updatedAt": "2026-11-29",
        "introParagraphs": [_clean_para(p) for p in raw_gen["introParagraphs"]],
        "heroImage": hero_img_obj,
        "sections": processed_sections,
        "faqs": raw_gen["faqs"][:7],
        "closing": {
            "heading": raw_gen["closingHeading"],
            "paragraphs": [_clean_para(p) for p in raw_gen["closingParagraphs"]],
            "ctaPrimaryLabel": primary_cta_label,
            "ctaPrimaryHref": primary_cta_href,
            "ctaSecondaryLabel": "Tüm Ürünleri Gör",
            "ctaSecondaryHref": "/urunler",
        },
        "internalLinks": internal_links[:15],
        "images": images_meta[:10],
    }

    wc = count_article_words(article_obj)
    # Eğer kelime sayısı 1120 altındaysa ek teknik paragraflarla otomatik zenginleştir (en fazla 2 tur)
    for exp_round in range(2):
        if wc >= 1120:
            break
        deficit = max(250, 1280 - wc)
        print(f"  [Expand #{exp_round+1}] {slug} kelime sayısı {wc} < 1120, +{deficit} kelime ekleniyor...")
        exp_prompt = f"""'{cat['name']}' ({primary_kw}) rehberinin teknik derinliğini artırmak için yalnızca verilen ürün verilerine dayanarak TOPLAM EN AZ {deficit + 120} kelimelik (her biri 90-120 kelimelik uzun, doyurucu) 5 adet bilgilendirici Türkçe paragraf yaz.
Kurallar: Sabit fiyat yazma, özellik uydurma, sadece JSON döndür: {{"extraParagraphs": ["...", "...", "...", "...", "..."]}}."""
        def _exp_call(attempt: int):
            m = TEXT_MODELS[(attempt - 1) % len(TEXT_MODELS)]
            inter = client.interactions.create(
                model=m,
                input=exp_prompt,
                response_format={
                    "type": "text",
                    "mime_type": "application/json",
                    "schema": {
                        "type": "object",
                        "properties": {"extraParagraphs": {"type": "array", "items": {"type": "string"}}},
                        "required": ["extraParagraphs"],
                    },
                },
            )
            return json.loads(inter.output_text or "{}")
        exp_res = with_retry(_exp_call, f"Genişletme ({slug})", max_attempts=3, call_timeout_s=60)
        extra_ps = [{"text": t} for t in (exp_res.get("extraParagraphs") or []) if t.strip()]
        if extra_ps:
            article_obj["sections"][0]["paragraphs"].extend(extra_ps[:2])
            article_obj["sections"][4]["paragraphs"].extend(extra_ps[2:4])
            article_obj["sections"][5]["paragraphs"].extend(extra_ps[4:])
        wc = count_article_words(article_obj)

    CONTENT_DIR.mkdir(parents=True, exist_ok=True)
    out_json = CONTENT_DIR / f"{slug}.json"
    out_json.write_text(json.dumps(article_obj, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    print(f"[DONE] {slug}: {wc} kelime | {len(article_obj['images'])} görsel | {len(article_obj['internalLinks'])} link | title={len(seo_title)+16} ch")
    return article_obj


def main() -> None:
    parser = argparse.ArgumentParser()
    parser.add_argument("--slugs", nargs="*", help="Üretilecek kategori slugları")
    parser.add_argument("--all-missing", action="store_true", help="Henüz JSON dosyası olmayan tüm kategorileri üret")
    args = parser.parse_args()

    db = json.loads(DB_PATH.read_text(encoding="utf-8"))
    blogs = json.loads(BLOG_PATH.read_text(encoding="utf-8"))
    blog_posts = blogs if isinstance(blogs, list) else blogs.get("posts", [])
    client = get_client()

    if args.all_missing:
        target_slugs = [
            c["slug"] for c in db["categories"]
            if c["slug"] in CATEGORY_CONFIG and not (CONTENT_DIR / f"{c['slug']}.json").exists()
        ]
    elif args.slugs:
        target_slugs = args.slugs
    else:
        print("Lütfen --slugs veya --all-missing belirtin.")
        sys.exit(1)

    print(f"Hedef kategoriler ({len(target_slugs)}):", target_slugs)
    for slug in target_slugs:
        generate_one_category(client, db, blog_posts, slug)


if __name__ == "__main__":
    main()
