# -*- coding: utf-8 -*-
"""
Motosiklet Takip Cihazları kategorisi için 10 adet 1200x675 (< 150 KB) özgün WebP görseli üretir:
- 3 adet image-generator sahne fotoğrafını 1200x675 WebP'ye optimize eder
- 7 adet birbirinden farklı teknik diyagram, kurulum şeması, harita illüstrasyonu ve Türkçe infografik üretir.
"""

from __future__ import annotations

import math
import os
from pathlib import Path
from typing import List, Tuple

import numpy as np
from PIL import Image, ImageDraw, ImageFilter, ImageFont

ROOT = Path(__file__).resolve().parent.parent
OUT_DIR = ROOT / "public" / "uploads" / "categories" / "motosiklet-takip-cihazlari"
ARTIFACT_DIR = Path(r"C:\Users\Monster\.gemini\antigravity\brain\883edb98-5bc8-41d1-9aa9-7531463b62d9")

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


def save_webp_limit(im: Image.Image, out_path: Path, max_bytes: int = 148 * 1024) -> None:
    out_path.parent.mkdir(parents=True, exist_ok=True)
    rgb = im.convert("RGB")
    for q in (84, 80, 76, 72, 68, 62):
        rgb.save(out_path, format="WEBP", quality=q, method=6)
        sz = out_path.stat().st_size
        if sz <= max_bytes:
            print(f"[IMG] {out_path.name}: {rgb.size} | {sz/1024:.1f} KB (q={q})")
            return
    print(f"[IMG] {out_path.name}: {rgb.size} | {out_path.stat().st_size/1024:.1f} KB (q=62)")


def convert_ai_scene(src_name: str, dst_name: str) -> None:
    src = ARTIFACT_DIR / src_name
    if not src.exists():
        raise FileNotFoundError(f"AI görseli bulunamadı: {src}")
    with Image.open(src) as im:
        rgb = im.convert("RGB")
        # 16:9 center crop then resize to 1200x675
        sw, sh = rgb.size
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
        resized = rgb.resize((W, H), Image.Resampling.LANCZOS).filter(
            ImageFilter.UnsharpMask(radius=1.0, percent=70, threshold=2)
        )
        save_webp_limit(resized, OUT_DIR / dst_name)


def draw_wrapped(
    d: ImageDraw.ImageDraw,
    x: int,
    y: int,
    text: str,
    font: ImageFont.FreeTypeFont,
    max_w: int,
    fill: Tuple[int, int, int],
    gap: int = 6,
) -> int:
    words = text.split()
    lines = []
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
    for ln in lines:
        d.text((x, cy), ln, font=font, fill=fill)
        bb = d.textbbox((0, 0), ln, font=font)
        cy += (bb[3] - bb[1]) + gap
    return cy


def draw_top_pill(d: ImageDraw.ImageDraw, x: int, y: int, text: str, font: ImageFont.FreeTypeFont) -> None:
    pw = int(d.textlength(text, font=font) + 36)
    d.rounded_rectangle((x, y, x + pw, y + 28), radius=14, fill=ORANGE)
    d.text((x + 18, y + 5), text, font=font, fill=WHITE)


def make_dark_grid_bg() -> Image.Image:
    yy, xx = np.mgrid[0:H, 0:W].astype(np.float32)
    dist = np.sqrt(((xx - W * 0.5) / (W * 0.65)) ** 2 + ((yy - H * 0.45) / (H * 0.6)) ** 2)
    glow = np.clip(1.0 - dist, 0.0, 1.0) ** 1.8
    r = DARK[0] + glow * 26.0
    g = DARK[1] + glow * 24.0
    b = DARK[2] + glow * 34.0
    arr = np.clip(np.stack([r, g, b], axis=2), 0, 255).astype(np.uint8)
    im = Image.fromarray(arr, mode="RGB")
    d = ImageDraw.Draw(im)
    for gx in range(40, W, 60):
        d.line((gx, 0, gx, H), fill=(26, 33, 49), width=1)
    for gy in range(40, H, 60):
        d.line((0, gy, W, gy), fill=(26, 33, 49), width=1)
    return im


def build_nasil_calisir() -> None:
    """2) 4 Aşamalı Uydu → Modül → 4G → Uygulama Sinyal Akış Diyagramı"""
    im = make_dark_grid_bg()
    d = ImageDraw.Draw(im)

    d.rounded_rectangle((44, 28, 340, 60), radius=16, fill=ORANGE)
    d.text((62, 34), "TEKNİK ÇALIŞMA PRENSİBİ", font=load_font(True, 16), fill=WHITE)
    d.text((44, 74), "Motosiklet GPS Takip Sistemi Nasıl Çalışır?", font=load_font(True, 32), fill=WHITE)
    d.rectangle((44, 122, 220, 127), fill=ORANGE)

    steps = [
        ("01", "UYDU KONUMLAMA", "GPS + BeiDou + GLONASS", "Açık alanda 5 metreye kadar hassas koordinat verisi uydulardan alınır.", ORANGE),
        ("02", "ARAÇ MODÜLÜ", "Akü veya Mıknatıslı Kasa", "Titreşim, sarsıntı, ACC kontak veya sökülme sensörleri veriyi işler.", BLUE),
        ("03", "4G LTE / GSM AKTARIM", "Anlık Hücresel Veri", "Kör bölge hafızalı modem konum ve alarm paketini şifreli sunucuya iletir.", EMERALD),
        ("04", "MOBİL UYGULAMA", "iOS / Android / PC Web", "Canlı harita, geçmiş rota oynatma ve anlık uyarılar telefonunuza düşer.", ORANGE_LIGHT),
    ]

    cw, ch = 256, 375
    gap = 28
    sx = 44
    y0 = 175

    f_num = load_font(True, 24)
    f_h = load_font(True, 20)
    f_sub = load_font(True, 16)
    f_desc = load_font(False, 17)

    for i, (num, head, sub, desc, acc) in enumerate(steps):
        x0 = sx + i * (cw + gap)
        x1 = x0 + cw
        y1 = y0 + ch
        d.rounded_rectangle((x0, y0, x1, y1), radius=22, fill=NAVY, outline=acc, width=2)
        d.rounded_rectangle((x0 + 22, y0 + 24, x0 + 82, y0 + 84), radius=18, fill=acc)
        nw = d.textlength(num, font=f_num)
        d.text((x0 + 22 + (60 - nw) / 2, y0 + 38), num, font=f_num, fill=WHITE)

        d.text((x0 + 22, y0 + 106), head, font=f_h, fill=WHITE)
        d.text((x0 + 22, y0 + 140), sub, font=f_sub, fill=acc)
        d.line((x0 + 22, y0 + 174, x1 - 22, y0 + 174), fill=(51, 65, 85), width=2)
        draw_wrapped(d, x0 + 22, y0 + 194, desc, f_desc, cw - 44, (203, 213, 225), gap=8)

        # Bağlantı oku
        if i < 3:
            ax0 = x1 + 4
            ax1 = x1 + gap - 4
            ay = y0 + ch // 2
            d.line((ax0, ay, ax1, ay), fill=ORANGE, width=4)
            d.polygon([(ax1, ay), (ax1 - 9, ay - 7), (ax1 - 9, ay + 7)], fill=ORANGE)

    d.rounded_rectangle((44, 582, W - 44, 640), radius=14, fill=(22, 30, 46), outline=(51, 65, 85), width=1)
    d.text(
        (68, 599),
        "Sinyal Zayıf Alanlarda: WiFi + LBS baz istasyonu desteği ve kör nokta hafızası ile veri kaybı yaşanmaz.",
        font=load_font(False, 18),
        fill=(226, 232, 240),
    )
    save_webp_limit(im, OUT_DIR / "motosiklet-takip-cihazi-nasil-calisir.webp")


def build_kurulum_semasi() -> None:
    """3) Sele Altı 9–90V Kablolu & Röleli Kurulum Şeması"""
    im = Image.new("RGB", (W, H), BG)
    d = ImageDraw.Draw(im)

    d.rectangle((0, 0, W, 114), fill=DARK)
    d.rectangle((0, 110, W, 114), fill=ORANGE)
    d.rounded_rectangle((44, 22, 290, 50), radius=14, fill=ORANGE)
    d.text((60, 27), "MONTAJ VE TESİSAT REHBERİ", font=load_font(True, 15), fill=WHITE)
    d.text((44, 58), "Kablolu (9–90V / 100V) Motosiklet GPS Kurulum Şeması", font=load_font(True, 30), fill=WHITE)

    # Sol panel: 4 pin bağlantı şeması diyagramı
    d.rounded_rectangle((44, 140, 620, 628), radius=22, fill=WHITE, outline=BORDER, width=2)
    d.text((70, 164), "4-PİN BAĞLANTI VE KONUMLANDIRMA", font=load_font(True, 19), fill=DARK)

    # Modül kutusu
    d.rounded_rectangle((66, 220, 232, 390), radius=18, fill=DARK, outline=ORANGE, width=3)
    d.text((86, 278), "GPS TAKİP", font=load_font(True, 20), fill=WHITE)
    d.text((100, 310), "MODÜLÜ", font=load_font(True, 20), fill=ORANGE_LIGHT)

    wires = [
        ("Kırmızı (+)", "Akü Artı (9–90V / 100V)", (220, 38, 38)),
        ("Siyah (-)", "Akü Eksi / Şasi", (30, 41, 59)),
        ("Turuncu (ACC)", "Kontak Açık Algılama", ORANGE),
        ("Sarı (Röle)", "Devre / Yakıt Kesme", (217, 119, 6)),
    ]
    wy = 225
    wf = load_font(True, 14)
    for wname, wdesc, wcol in wires:
        d.line((232, wy + 18, 286, wy + 18), fill=wcol, width=5)
        d.rounded_rectangle((286, wy, 598, wy + 40), radius=10, fill=(248, 250, 252), outline=wcol, width=2)
        d.text((300, wy + 9), f"{wname}: {wdesc}", font=wf, fill=DARK)
        wy += 52

    # Önerilen montaj kuralları alt kutu
    d.rounded_rectangle((74, 438, 592, 598), radius=16, fill=ORANGE_SOFT, outline=ORANGE, width=2)
    d.text((94, 456), "Montajda Altın Kurallar:", font=load_font(True, 18), fill=ORANGE)
    rules = [
        "• Modülün GPS anten yüzünü gökyüzüne bakacak şekilde sabitleyin.",
        "• Üstünü kalın metal plaka ile kapatmayın (plastik sele altı idealdir).",
        "• Egzoz ve yüksek ısı üreten motor bloğundan uzak konumlandırın.",
    ]
    ry = 490
    for r in rules:
        d.text((94, ry), r, font=load_font(False, 16), fill=DARK)
        ry += 32

    # Sağ panel: 4 Adımda Kurulum Süreci
    steps = [
        ("1. Konum Belirleme", "Sele altı veya grenaj içi kuru, titreşimi düşük bir nokta seçin."),
        ("2. Enerji Bağlantısı", "9–90V uyumlu girişi sigortalı akü hattına bağlayın; ters kutba dikkat edin."),
        ("3. Röle & Test", "Yakıt/devre kesme rölesi takılacaksa oto/moto elektrik ustası ile test edin."),
        ("4. Uygulama Eşleme", "SIM kart PIN kilidini kaldırıp mobil uygulamadan anlık konum alın."),
    ]
    sy = 140
    for st_title, st_desc in steps:
        d.rounded_rectangle((644, sy, W - 44, sy + 108), radius=18, fill=WHITE, outline=BORDER, width=2)
        d.rectangle((644, sy + 18, 652, sy + 90), fill=ORANGE)
        d.text((670, sy + 16), st_title, font=load_font(True, 20), fill=DARK)
        draw_wrapped(d, 670, sy + 50, st_desc, load_font(False, 16), 460, SLATE)
        sy += 126

    save_webp_limit(im, OUT_DIR / "motosiklet-takip-cihazi-kurulum.webp")


def build_miknatisli_montaj() -> None:
    """5) Mıknatıslı & Kablosuz Modellerde Batarya ve Montaj Karşılaştırması"""
    im = Image.new("RGB", (W, H), BG)
    d = ImageDraw.Draw(im)

    d.rectangle((0, 0, W, 114), fill=DARK)
    d.rectangle((0, 110, W, 114), fill=ORANGE)
    draw_top_pill(d, 44, 22, "TESİSATSIZ & MIKNATISLI SEÇENEKLER", load_font(True, 15))
    d.text((44, 58), "Kablosuz Mıknatıslı Modeller: Batarya ve Kullanım Süreleri", font=load_font(True, 29), fill=WHITE)

    cards = [
        {
            "cap": "500 mAh",
            "title": "Ultra Mini (35×35 mm)",
            "bar_ratio": 0.28,
            "color": BLUE,
            "pts": [
                "~35 × 35 mm kompakt boyut",
                "4G LTE + GPS + BeiDou + WiFi",
                "Kablo kesmeden gizli yerleştirme",
            ],
        },
        {
            "cap": "2700 mAh",
            "title": "IP65 Sökülme Alarmlı",
            "bar_ratio": 0.65,
            "color": EMERALD,
            "pts": [
                "Günde 1 konum modunda 3 yıla kadar",
                "<15 µA ultra düşük uyku tüketimi",
                "IP65 su koruma + sökülme sensörü",
            ],
        },
        {
            "cap": "5000 mAh",
            "title": "Uzun Bekleme 4G GPS",
            "bar_ratio": 0.92,
            "color": ORANGE,
            "pts": [
                "Tek şarjda 1 haftaya kadar bekleme",
                "Anti-şok, aşırı hız ve sanal çit",
                "Güçlü mıknatıslı metal taban",
            ],
        },
    ]

    cw = 356
    gap = 22
    sx = 44
    y0, y1 = 144, 622

    for i, c in enumerate(cards):
        x0 = sx + i * (cw + gap)
        x1 = x0 + cw
        d.rounded_rectangle((x0, y0, x1, y1), radius=22, fill=WHITE, outline=BORDER, width=2)
        d.rounded_rectangle((x0 + 22, y0 + 22, x0 + 184, y0 + 68), radius=14, fill=c["color"])
        d.text((x0 + 38, y0 + 31), c["cap"], font=load_font(True, 24), fill=WHITE)

        d.text((x0 + 22, y0 + 88), c["title"], font=load_font(True, 22), fill=DARK)

        # Kapasite çubuğu
        d.text((x0 + 22, y0 + 136), "Otonom Çalışma Potansiyeli", font=load_font(True, 15), fill=MUTED)
        d.rounded_rectangle((x0 + 22, y0 + 162, x1 - 22, y0 + 182), radius=10, fill=(226, 232, 240))
        fill_w = int((cw - 44) * c["bar_ratio"])
        d.rounded_rectangle((x0 + 22, y0 + 162, x0 + 22 + fill_w, y0 + 182), radius=10, fill=c["color"])

        py = y0 + 214
        for pt in c["pts"]:
            d.rounded_rectangle((x0 + 22, py, x1 - 22, py + 72), radius=14, fill=BG, outline=BORDER, width=1)
            d.ellipse((x0 + 36, py + 28, x0 + 48, py + 40), fill=c["color"])
            draw_wrapped(d, x0 + 62, py + 15, pt, load_font(False, 16), cw - 96, DARK)
            py += 84

    save_webp_limit(im, OUT_DIR / "motosiklet-takip-cihazi-miknatisli-montaj.webp")


def build_harita_izleme() -> None:
    """6) Harita, Sanal Çit (Geofence) ve Anlık Bildirim Akışı İllüstrasyonu"""
    im = make_dark_grid_bg()
    d = ImageDraw.Draw(im)

    d.rounded_rectangle((44, 28, 332, 60), radius=16, fill=ORANGE)
    d.text((62, 34), "MOBİL UYGULAMA & HARİTA", font=load_font(True, 16), fill=WHITE)
    d.text((44, 74), "Canlı Rota, Sanal Çit ve Anlık Hırsızlık Uyarıları", font=load_font(True, 31), fill=WHITE)

    # Sol: Stilize vektörel şehir haritası + rota + sanal çit
    mx0, my0, mx1, my1 = 44, 146, 736, 628
    d.rounded_rectangle((mx0, my0, mx1, my1), radius=24, fill=(20, 27, 42), outline=(60, 74, 100), width=2)

    # Şehir yolları
    for vx in range(mx0 + 60, mx1 - 20, 95):
        d.line((vx, my0 + 18, vx, my1 - 18), fill=(35, 46, 68), width=3)
    for hy in range(my0 + 55, my1 - 20, 82):
        d.line((mx0 + 18, hy, mx1 - 18, hy), fill=(35, 46, 68), width=3)

    # Sanal çit (Geofence) yarı saydam dairesi (RGBA katmanı)
    fcx, fcy, fr = 485, 385, 138
    gf_overlay = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    gfd = ImageDraw.Draw(gf_overlay)
    gfd.ellipse((fcx - fr, fcy - fr, fcx + fr, fcy + fr), fill=(255, 96, 0, 42), outline=(255, 96, 0, 230), width=4)
    im = Image.alpha_composite(im.convert("RGBA"), gf_overlay).convert("RGB")
    d = ImageDraw.Draw(im)
    gf_lbl = "SANAL ÇİT ALANI"
    gf_f = load_font(True, 15)
    gfw = d.textlength(gf_lbl, font=gf_f)
    d.text((fcx - gfw / 2, fcy + fr - 34), gf_lbl, font=gf_f, fill=ORANGE_LIGHT)

    # Rota çizgisi
    pts = [(120, 520), (225, 520), (225, 360), (380, 360), (485, 385)]
    d.line(pts, fill=ORANGE, width=7)
    d.ellipse((108, 508, 132, 532), fill=EMERALD, outline=WHITE, width=3)
    d.ellipse((fcx - 16, fcy - 16, fcx + 16, fcy + 16), fill=ORANGE, outline=WHITE, width=4)

    pill_txt = "5 Metre GPS Doğruluğu • Canlı İzleme"
    pill_f = load_font(True, 15)
    pill_w = int(d.textlength(pill_txt, font=pill_f) + 34)
    d.rounded_rectangle((mx0 + 22, my0 + 20, mx0 + 22 + pill_w, my0 + 60), radius=12, fill=DARK, outline=ORANGE, width=2)
    d.text((mx0 + 39, my0 + 29), pill_txt, font=pill_f, fill=WHITE)

    # Sağ: 4 Anlık Uyarı Kartı
    alerts = [
        ("Titreşim & Sarsıntı Alarmı", "Park halindeki motosiklete temas edildiğinde anında bildirim.", ORANGE),
        ("Sanal Çit İhlal Uyarısı", "Belirlenen park veya çalışma bölgesi dışına çıkıldığında alarm.", BLUE),
        ("Güç / Akü Kesinti Bildirimi", "Harici enerji kesildiğinde yedek pil devreye girer ve uyarır.", (239, 68, 68)),
        ("Geçmiş Rota & Hız Kaydı", "Günlük gidilen güzergâh ve duraklama noktaları arşivlenir.", EMERALD),
    ]
    ay = 146
    for ahead, adesc, acol in alerts:
        d.rounded_rectangle((762, ay, W - 44, ay + 106), radius=18, fill=NAVY, outline=BORDER, width=1)
        d.rectangle((762, ay + 18, 770, ay + 88), fill=acol)
        d.text((788, ay + 16), ahead, font=load_font(True, 19), fill=WHITE)
        draw_wrapped(d, 788, ay + 48, adesc, load_font(False, 15), 348, (203, 213, 225))
        ay += 125

    save_webp_limit(im, OUT_DIR / "motosiklet-takip-cihazi-harita-canli-izleme.webp")


def build_gece_park_ve_kvkk() -> None:
    """8) Gece Park Güvenliği & KVKK Yasal Kullanım İlkeleri Görseli"""
    im = Image.new("RGB", (W, H), BG)
    d = ImageDraw.Draw(im)

    d.rectangle((0, 0, W, 114), fill=DARK)
    d.rectangle((0, 110, W, 114), fill=ORANGE)
    d.rounded_rectangle((44, 22, 340, 50), radius=14, fill=ORANGE)
    d.text((60, 27), "GÜVENLİ PARK & YASAL KULLANIM", font=load_font(True, 15), fill=WHITE)
    d.text((44, 58), "Mülkiyet Koruması, Park Güvenliği ve KVKK İlkeleri", font=load_font(True, 30), fill=WHITE)

    # Sol sütun: Gece/Açık Alan Park Güvenliği
    d.rounded_rectangle((44, 144, 586, 628), radius=22, fill=WHITE, outline=BORDER, width=2)
    d.rounded_rectangle((44, 144, 586, 218), radius=22, fill=NAVY)
    d.rectangle((44, 194, 586, 218), fill=NAVY)
    d.text((72, 168), "Gece Parkta Çift Katmanlı Koruma", font=load_font(True, 22), fill=WHITE)

    park_items = [
        ("Fiziksel Kilit + Elektronik Takip", "Disk kilidi veya zincire ek olarak gizli GPS modülü ikinci katman oluşturur."),
        ("Sarsıntı ve Sökülme Uyarısı", "Gece saatlerinde şüpheli hareket veya kurcalamada telefona anlık bildirim gelir."),
        ("Yedek Batarya Güvencesi", "60–500 mAh dahili yedek pil, kablo müdahalesinde dahi sinyal vermeyi sürdürür."),
    ]
    py = 244
    for ph, pd in park_items:
        d.rounded_rectangle((68, py, 562, py + 112), radius=16, fill=BG, outline=BORDER, width=1)
        d.ellipse((86, py + 22, 102, py + 38), fill=ORANGE)
        d.text((116, py + 16), ph, font=load_font(True, 18), fill=DARK)
        draw_wrapped(d, 116, py + 48, pd, load_font(False, 16), 426, SLATE)
        py += 126

    # Sağ sütun: KVKK & Yasal Kullanım Çerçevesi
    d.rounded_rectangle((614, 144, W - 44, 628), radius=22, fill=WHITE, outline=ORANGE, width=2)
    d.rounded_rectangle((614, 144, W - 44, 218), radius=22, fill=ORANGE)
    d.rectangle((614, 194, W - 44, 218), fill=ORANGE)
    d.text((642, 168), "Yasal Kullanım ve KVKK Sınırları", font=load_font(True, 22), fill=WHITE)

    legal_items = [
        ("Yalnızca Kendi Aracınız İçin", "Takip cihazları yalnızca kendi mülkiyetinizdeki motosiklet, scooter ve filolar içindir."),
        ("Açık Bilgilendirme (Rıza)", "Şirket veya kurye filolarında sürücülere KVKK kapsamında açık aydınlatma yapılmalıdır."),
        ("İzinsiz Kişi Takibi Yasaktır", "Başka kişilerin araçlarına izinsiz cihaz yerleştirmek TCK ve KVKK kapsamında suçtur."),
    ]
    ly = 244
    for lh, ld in legal_items:
        d.rounded_rectangle((638, ly, W - 68, ly + 112), radius=16, fill=ORANGE_SOFT, outline=(253, 186, 116), width=1)
        d.ellipse((656, ly + 22, 672, ly + 38), fill=DARK)
        d.text((686, ly + 16), lh, font=load_font(True, 18), fill=DARK)
        draw_wrapped(d, 686, ly + 48, ld, load_font(False, 16), 426, DARK)
        ly += 126

    save_webp_limit(im, OUT_DIR / "motosiklet-takip-cihazi-gece-park-guvenligi.webp")


def build_comparison_infographic() -> None:
    """9) Kablolu vs. Kablosuz Mıknatıslı vs. SIM Kartsız Etiket Karşılaştırması"""
    im = Image.new("RGB", (W, H), BG)
    d = ImageDraw.Draw(im)

    d.rectangle((0, 0, W, 118), fill=DARK)
    d.rectangle((0, 114, W, 118), fill=ORANGE)
    draw_top_pill(d, 44, 22, "DİGİ GÜVENLİK • KARŞILAŞTIRMA", load_font(True, 15))
    d.text((44, 60), "Motosiklet Takip Cihazı Türleri: Hangisi Size Uygun?", font=load_font(True, 31), fill=WHITE)

    cols = [
        {
            "badge": "7/24 AKÜ BESLEMELİ",
            "title": "Kablolu (Röleli) GPS",
            "accent": ORANGE,
            "rows": [
                ("Güç Kaynağı", "9–90V / 9–100V Akü + Yedek Pil"),
                ("Montaj", "Sele altı 4-pin kablo tesisatı"),
                ("Bağlantı", "4G LTE / GSM + GPS / BeiDou"),
                ("Öne Çıkanlar", "Yakıt kesme, ACC, SOS, siren"),
                ("İdeal Kullanım", "Kurye filosu, günlük sürüş"),
            ],
        },
        {
            "badge": "TESİSATSIZ KURULUM",
            "title": "Kablosuz Mıknatıslı GPS",
            "accent": BLUE,
            "rows": [
                ("Güç Kaynağı", "500–2700–5000 mAh Dahili Pil"),
                ("Montaj", "Güçlü mıknatıs ile gizli sabitleme"),
                ("Bağlantı", "4G LTE / 2G GSM + WiFi / LBS"),
                ("Öne Çıkanlar", "Sökülme/titreşim alarmı, kolay yer"),
                ("İdeal Kullanım", "Garantiyi bozmak istemeyenler"),
            ],
        },
        {
            "badge": "ABONELİKSİZ",
            "title": "SIM Kartsız Akıllı Etiket",
            "accent": EMERALD,
            "rows": [
                ("Güç Kaynağı", "CR2032 Pil (Şarj gerektirmez)"),
                ("Montaj", "IP65 manyetik kılıf / 3M bant"),
                ("Bağlantı", "Apple Find My & Google Find Hub"),
                ("Öne Çıkanlar", "Aylık SIM/veri masrafı yok"),
                ("İdeal Kullanım", "Bisiklet, scooter ve yedek koruma"),
            ],
        },
    ]

    f_badge = load_font(True, 14)
    f_ctitle = load_font(True, 24)
    f_lbl = load_font(True, 15)
    f_val = load_font(False, 16)

    cw, gap, sx, cy0, cy1 = 356, 22, 44, 142, 622
    for idx, col in enumerate(cols):
        x0 = sx + idx * (cw + gap)
        x1 = x0 + cw
        d.rounded_rectangle((x0, cy0, x1, cy1), radius=20, fill=WHITE, outline=BORDER, width=2)
        d.rounded_rectangle((x0, cy0, x1, cy0 + 88), radius=20, fill=NAVY)
        d.rectangle((x0, cy0 + 64, x1, cy0 + 88), fill=NAVY)
        d.rectangle((x0, cy0 + 86, x1, cy0 + 90), fill=col["accent"])

        bw = int(d.textlength(col["badge"], font=f_badge) + 24)
        d.rounded_rectangle((x0 + 20, cy0 + 14, x0 + 20 + bw, cy0 + 38), radius=12, fill=col["accent"])
        d.text((x0 + 32, cy0 + 17), col["badge"], font=f_badge, fill=WHITE)
        d.text((x0 + 20, cy0 + 46), col["title"], font=f_ctitle, fill=WHITE)

        ry = cy0 + 106
        for r_idx, (lbl, val) in enumerate(col["rows"]):
            if r_idx > 0:
                d.line((x0 + 20, ry - 8, x1 - 20, ry - 8), fill=(241, 245, 249), width=2)
            d.text((x0 + 20, ry), lbl.upper(), font=f_lbl, fill=col["accent"])
            d.text((x0 + 20, ry + 22), val, font=f_val, fill=DARK)
            ry += 72

    d.text((44, 640), "Not: Özellikler modele göre değişir • Güncel teknik detaylar için ürün sayfalarını inceleyin.", font=load_font(True, 15), fill=MUTED)
    save_webp_limit(im, OUT_DIR / "motosiklet-takip-cihazi-karsilastirma-infografik.webp")


def build_checklist_infographic() -> None:
    """10) Motosiklet Takip Cihazı Seçim Kontrol Listesi"""
    im = Image.new("RGB", (W, H), BG)
    d = ImageDraw.Draw(im)

    d.rectangle((0, 0, W, 112), fill=DARK)
    d.rectangle((0, 108, W, 112), fill=ORANGE)
    d.rounded_rectangle((44, 20, 310, 48), radius=14, fill=ORANGE)
    d.text((60, 25), "SATIN ALMA KONTROL LİSTESİ", font=load_font(True, 15), fill=WHITE)
    d.text((44, 56), "Motosiklet Takip Cihazı Seçerken 7 Kritik Kriter", font=load_font(True, 31), fill=WHITE)

    items: List[Tuple[str, str, str]] = [
        ("01", "Su ve Toz Koruması (IP65 / IP66)", "Yağmur, yıkama ve yol suyuna karşı kapalı kasa seçin."),
        ("02", "4G LTE & Çoklu Uydu Konumlama", "GPS + BeiDou + GLONASS + LBS ile hızlı ve kararlı sinyal."),
        ("03", "Yedek Batarya veya Pil Süresi", "Akü kesilse bile çalışan 60–500 mAh yedek pil veya uzun pil ömrü."),
        ("04", "Hırsızlık & Sarsıntı Alarmları", "Titreşim, sökülme, sanal çit ve güç kesintisi anlık bildirimi."),
        ("05", "Geniş Çalışma Voltajı (9–90V / 100V)", "Kablolu modellerde scooter, motosiklet ve elektrikli araç uyumu."),
        ("06", "Röleli Motor/Yakıt Kesme Desteği", "İhtiyaca göre uygulamadan güvenli devre kesme imkânı."),
        ("07", "Mobil Uygulama & Kayıt Geçmişi", "Türkçe iOS/Android uygulama, geçmiş rota ve kör bölge hafızası."),
    ]

    f_num = load_font(True, 20)
    f_h = load_font(True, 20)
    f_d = load_font(False, 15)
    card_w, card_h, gap_y = 544, 112, 18

    for idx, (num, head, desc) in enumerate(items):
        x0 = 44 if idx < 4 else 612
        y0 = 136 + (idx if idx < 4 else idx - 4) * (card_h + gap_y)
        x1, y1 = x0 + card_w, y0 + card_h
        d.rounded_rectangle((x0, y0, x1, y1), radius=18, fill=WHITE, outline=BORDER, width=2)
        d.rounded_rectangle((x0 + 18, y0 + 28, x0 + 70, y0 + 80), radius=14, fill=ORANGE)
        nw = d.textlength(num, font=f_num)
        d.text((x0 + 18 + (52 - nw) / 2, y0 + 40), num, font=f_num, fill=WHITE)
        d.text((x0 + 88, y0 + 20), head, font=f_h, fill=DARK)
        draw_wrapped(d, x0 + 88, y0 + 54, desc, f_d, card_w - 110, SLATE, gap=4)

    bx0, by0, bx1, by1 = 612, 136 + 3 * (card_h + gap_y), 612 + card_w, 136 + 3 * (card_h + gap_y) + card_h
    d.rounded_rectangle((bx0, by0, bx1, by1), radius=18, fill=DARK, outline=ORANGE, width=3)
    d.text((bx0 + 26, by0 + 22), "DİGİ GÜVENLİK GÜVENCESİ", font=load_font(True, 18), fill=ORANGE)
    d.text((bx0 + 26, by0 + 56), "2 Yıl Garanti • Kapıda Ödeme • Ücretsiz Gizli Kargo", font=load_font(True, 19), fill=WHITE)
    save_webp_limit(im, OUT_DIR / "motosiklet-takip-cihazi-secim-kontrol-listesi.webp")


def main() -> None:
    OUT_DIR.mkdir(parents=True, exist_ok=True)
    # 3 AI sahne fotoğrafı
    convert_ai_scene("01_hero_1795960472043.jpg", "motosiklet-takip-cihazi-genel-gorunum.webp")
    convert_ai_scene("04_su_gecirmezlik_1795960472286.jpg", "motosiklet-takip-cihazi-su-gecirmezlik-ip66.webp")
    convert_ai_scene("07_kurye_filo_1795960483375.jpg", "motosiklet-takip-cihazi-kurye-filo-kullanim.webp")
    # 7 teknik diyagram ve infografik
    build_nasil_calisir()
    build_kurulum_semasi()
    build_miknatisli_montaj()
    build_harita_izleme()
    build_gece_park_ve_kvkk()
    build_comparison_infographic()
    build_checklist_infographic()
    print("Toplam 10 özgün WebP hazır ->", OUT_DIR)


if __name__ == "__main__":
    main()
