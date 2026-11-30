"""
Digi Güvenlik - DTX-1010 (30 Gün Ses Kayıt Cihazı)
Bölüm A: 5 adet 1200x1200 WebP ürün sayfası görseli üreticisi.
Tek komutla çalıştırılabilir: python scripts/make_site_images.py
"""

from __future__ import annotations

import os
from pathlib import Path
from typing import Tuple

import numpy as np
from PIL import Image, ImageDraw, ImageFilter, ImageFont

ROOT = Path(__file__).resolve().parent.parent
ASSETS_DIR = ROOT / "assets" / "images"
OUT_DIR = ROOT / "output" / "site-gorseller"
LOGO_PATH = ROOT / "public" / "digi-guvenlik-logo.png"

ORANGE = (255, 96, 0)       # #FF6000
ORANGE_SOFT = (255, 243, 235)
DARK = (20, 24, 33)         # #141821
SLATE = (74, 83, 98)        # #4A5362
MUTED = (120, 128, 142)     # #78808E
BORDER = (229, 233, 240)    # #E5E9F0
CARD_BG = (248, 249, 251)   # #F8F9FB
WHITE = (255, 255, 255)


def load_font(bold: bool = False, size: int = 32) -> ImageFont.FreeTypeFont:
    candidates = (
        [
            r"C:\Windows\Fonts\segoeuib.ttf",
            r"C:\Windows\Fonts\arialbd.ttf",
        ]
        if bold
        else [
            r"C:\Windows\Fonts\segoeui.ttf",
            r"C:\Windows\Fonts\arial.ttf",
        ]
    )
    for path in candidates:
        if os.path.exists(path):
            return ImageFont.truetype(path, size=size)
    return ImageFont.load_default()


def load_shield_icon(target_height: int) -> Image.Image:
    logo = Image.open(LOGO_PATH).convert("RGBA")
    shield = logo.crop((0, 0, 138, logo.height))
    bbox = shield.getbbox()
    if bbox:
        shield = shield.crop(bbox)
    w, h = shield.size
    new_w = max(1, int(round(w * (target_height / h))))
    return shield.resize((new_w, target_height), Image.Resampling.LANCZOS)


def draw_brand_lockup(
    canvas: Image.Image,
    x: int,
    y: int,
    shield_h: int = 44,
    show_domain: bool = False,
) -> int:
    """Sol üst veya üst alan için kalkan ikonu + Digi Güvenlik markasını çizer."""
    shield = load_shield_icon(shield_h)
    canvas.paste(shield, (x, y), shield)
    draw = ImageDraw.Draw(canvas)
    tx = x + shield.width + 14
    f_brand = load_font(bold=True, size=int(shield_h * 0.70))
    f_sub = load_font(bold=False, size=int(shield_h * 0.34))

    digi_w = draw.textlength("Digi ", font=f_brand)
    ty = y + (shield_h - int(shield_h * 0.78)) // 2 - (4 if show_domain else 0)
    draw.text((tx, ty), "Digi ", font=f_brand, fill=ORANGE)
    draw.text((tx + digi_w, ty), "Güvenlik", font=f_brand, fill=DARK)

    if show_domain:
        draw.text((tx, ty + int(shield_h * 0.76)), "digiguvenlik.company", font=f_sub, fill=MUTED)

    total_w = int(shield.width + 14 + digi_w + draw.textlength("Güvenlik", font=f_brand))
    return total_w


def load_clean_product(name: str) -> Image.Image:
    """Kullanıcının ürün fotoğrafını istenmeyen kırpıntı/etiketlerden arındırıp döndürür."""
    im = Image.open(ASSETS_DIR / name).convert("RGB")
    w, h = im.size
    if name == "01_el_beyaz.png":
        # Üstteki boş beyaz alanı azaltarak ürünü öne çıkar
        im = im.crop((0, 95, w, h))
    elif name == "03_urun_solo.png":
        # Alttaki 65x32x17mm kutusunu tamamen çıkar (y: 0..314)
        im = im.crop((0, 0, w, 314))
    elif name == "02_detay_klips.png":
        # Sol kenardaki karusel ok izini temizle
        im = im.crop((24, 0, w, h))
    elif name == "05_koyu_dalga.jpg":
        im = im.crop((24, 0, w, h))
    elif name == "06_koyu_el.jpg":
        im = im.crop((18, 0, w, h))
    return im


def resize_sharpen(im: Image.Image, max_w: int, max_h: int) -> Image.Image:
    w, h = im.size
    scale = min(max_w / w, max_h / h)
    nw = max(1, int(round(w * scale)))
    nh = max(1, int(round(h * scale)))
    resized = im.resize((nw, nh), Image.Resampling.LANCZOS)
    return resized.filter(ImageFilter.UnsharpMask(radius=1.2, percent=85, threshold=2))


def make_studio_gradient_bg(size: int = 1200, top_col=(255, 255, 255), bot_col=(244, 246, 250)) -> Image.Image:
    y = np.linspace(0, 1, size, dtype=np.float32)[:, None]
    r = (top_col[0] * (1 - y) + bot_col[0] * y).astype(np.uint8)
    g = (top_col[1] * (1 - y) + bot_col[1] * y).astype(np.uint8)
    b = (top_col[2] * (1 - y) + bot_col[2] * y).astype(np.uint8)
    arr = np.repeat(np.stack([r, g, b], axis=2), size, axis=1)
    return Image.fromarray(arr, mode="RGB")


def get_edge_bg_color(photo: Image.Image) -> Tuple[int, int, int]:
    """Fotoğrafın üst/yan kenar piksellerinden ortalama arka plan rengini bulur."""
    arr = np.array(photo.convert("RGB"), dtype=np.float32)
    top = arr[2, :, :]
    left = arr[:, 2, :]
    right = arr[:, -3, :]
    samples = np.concatenate([top, left, right], axis=0)
    med = np.median(samples, axis=0)
    return (int(med[0]), int(med[1]), int(med[2]))


def paste_rounded_card_with_photo(
    canvas: Image.Image,
    photo: Image.Image,
    box: Tuple[int, int, int, int],
    radius: int = 28,
    bg_color: Tuple[int, int, int] | None = None,
    border_color: Tuple[int, int, int] = BORDER,
    padding: int = 22,
    shadow_alpha: int = 28,
    valign: str = "center",
) -> None:
    x0, y0, x1, y1 = box
    cw, ch = x1 - x0, y1 - y0
    if bg_color is None:
        bg_color = get_edge_bg_color(photo)

    # Yumuşak stüdyo gölgesi
    shadow = Image.new("RGBA", (cw + 48, ch + 48), (0, 0, 0, 0))
    sd = ImageDraw.Draw(shadow)
    sd.rounded_rectangle((24, 28, 24 + cw, 28 + ch), radius=radius, fill=(18, 24, 38, shadow_alpha))
    shadow = shadow.filter(ImageFilter.GaussianBlur(14))
    canvas.paste(shadow, (x0 - 24, y0 - 18), shadow)

    # Kart gövdesi (fotoğrafın kenar rengiyle birebir uyumlu)
    card = Image.new("RGBA", (cw, ch), (*bg_color, 255))
    mask = Image.new("L", (cw, ch), 0)
    ImageDraw.Draw(mask).rounded_rectangle((0, 0, cw - 1, ch - 1), radius=radius, fill=255)

    # Fotoğrafı kartın içine sığdır
    avail_w = cw - 2 * padding
    avail_h = ch - (padding if valign == "bottom" else 2 * padding)
    fit = resize_sharpen(photo, avail_w, avail_h)
    fx = (cw - fit.width) // 2
    if valign == "bottom":
        fy = ch - fit.height
    else:
        fy = (ch - fit.height) // 2

    # Kenar yumuşatma maskesiyle kart zeminine pürüzsüz kaynaştır
    fw, fh = fit.size
    yy, xx = np.mgrid[0:fh, 0:fw].astype(np.float32)
    dx = np.minimum(xx, fw - 1 - xx) / max(1.0, fw * 0.06)
    dy_top = yy / max(1.0, fh * 0.06)
    dy_bot = 1.0 if valign == "bottom" else (fh - 1 - yy) / max(1.0, fh * 0.06)
    alpha = np.clip(np.minimum(dx, np.minimum(dy_top, dy_bot)), 0.0, 1.0)
    edge_mask = Image.fromarray((alpha * 255).astype(np.uint8), mode="L")
    card.paste(fit.convert("RGBA"), (fx, fy), edge_mask)

    cd = ImageDraw.Draw(card)
    cd.rounded_rectangle((0, 0, cw - 1, ch - 1), radius=radius, outline=border_color, width=2)

    canvas.paste(card, (x0, y0), mask)


def paste_blended_white_product(
    canvas: Image.Image,
    photo: Image.Image,
    center_x: int,
    center_y: int,
    max_w: int,
    max_h: int,
) -> Tuple[int, int, int, int]:
    """Beyaz/açık stüdyo arka planlı fotoğrafı zeminle kaynaştırarak yerleştirir."""
    fit = resize_sharpen(photo, max_w, max_h)
    pw, ph = fit.size

    # Kenarlarda yumuşak şeffaflık geçişi
    yy, xx = np.mgrid[0:ph, 0:pw].astype(np.float32)
    dx = np.minimum(xx, pw - 1 - xx) / max(1.0, pw * 0.08)
    dy = np.minimum(yy, ph - 1 - yy) / max(1.0, ph * 0.08)
    alpha = np.clip(np.minimum(dx, dy), 0.0, 1.0)
    # Açık gri/beyaz pikselleri tamamen temizleyerek beyaz arka planla bütünleştir
    arr = np.array(fit, dtype=np.float32)
    lum = arr.mean(axis=2)
    # Beyaza yakın piksellerde alpha azaltılmaz, sadece kenar geçişi yapılır
    mask = Image.fromarray((alpha * 255).astype(np.uint8), mode="L")

    # Altına yumuşak eliptik stüdyo gölgesi
    sh_w = int(pw * 0.62)
    sh_h = 34
    shadow = Image.new("RGBA", (sh_w + 40, sh_h + 40), (0, 0, 0, 0))
    ImageDraw.Draw(shadow).ellipse((20, 20, 20 + sh_w, 20 + sh_h), fill=(20, 25, 35, 34))
    shadow = shadow.filter(ImageFilter.GaussianBlur(12))

    x0 = center_x - pw // 2
    y0 = center_y - ph // 2
    canvas.paste(shadow, (center_x - shadow.width // 2, y0 + ph - 32), shadow)
    canvas.paste(fit, (x0, y0), mask)
    return (x0, y0, x0 + pw, y0 + ph)


def draw_pill(
    draw: ImageDraw.ImageDraw,
    x: int,
    y: int,
    text: str,
    font: ImageFont.FreeTypeFont,
    fill: Tuple[int, int, int] = ORANGE,
    text_fill: Tuple[int, int, int] = WHITE,
    pad_x: int = 20,
    pad_y: int = 10,
    outline: Tuple[int, int, int] | None = None,
) -> int:
    tw = draw.textlength(text, font=font)
    bbox = draw.textbbox((0, 0), text, font=font)
    th = bbox[3] - bbox[1]
    pw = int(tw + 2 * pad_x)
    ph = int(th + 2 * pad_y + 4)
    draw.rounded_rectangle((x, y, x + pw, y + ph), radius=ph // 2, fill=fill, outline=outline, width=2 if outline else 0)
    draw.text((x + pad_x, y + pad_y - bbox[1] // 2), text, font=font, fill=text_fill)
    return pw


def draw_wrapped_text(
    draw: ImageDraw.ImageDraw,
    x: int,
    y: int,
    text: str,
    font: ImageFont.FreeTypeFont,
    max_width: int,
    fill: Tuple[int, int, int],
    line_gap: int = 6,
) -> int:
    words = text.split()
    lines = []
    cur = ""
    for w in words:
        cand = (cur + " " + w).strip()
        if draw.textlength(cand, font=font) <= max_width:
            cur = cand
        else:
            if cur:
                lines.append(cur)
            cur = w
    if cur:
        lines.append(cur)

    cy = y
    for line in lines:
        draw.text((x, cy), line, font=font, fill=fill)
        bbox = draw.textbbox((0, 0), line, font=font)
        cy += (bbox[3] - bbox[1]) + line_gap
    return cy


def save_webp_under_limit(im: Image.Image, out_path: Path, max_bytes: int = 300 * 1024) -> Tuple[int, int]:
    im = im.convert("RGB")
    for q in (85, 82, 78, 74, 70):
        im.save(out_path, format="WEBP", quality=q, method=6)
        size = out_path.stat().st_size
        if size <= max_bytes:
            return size, q
    return out_path.stat().st_size, 70


# ---------------------------------------------------------------------------
# 1) ANA GÖRSEL
# ---------------------------------------------------------------------------
def build_image_1() -> Path:
    canvas = make_studio_gradient_bg(1200, (255, 255, 255), (245, 247, 250))
    draw = ImageDraw.Draw(canvas)

    # Üst ince marka şeridi
    draw_brand_lockup(canvas, 56, 48, shield_h=44, show_domain=False)
    f_badge = load_font(bold=True, size=24)
    badge_txt = "DTX-1010"
    bw = draw.textlength(badge_txt, font=f_badge) + 40
    draw_pill(draw, 1200 - 56 - int(bw), 48, badge_txt, f_badge, fill=ORANGE, text_fill=WHITE)

    # Merkez ürün fotoğrafı (altındaki boyut yazısı temizlenmiş solo ürün)
    solo = load_clean_product("03_urun_solo.png")
    paste_rounded_card_with_photo(canvas, solo, (165, 138, 1035, 1045), radius=42, padding=36, shadow_alpha=24)

    # Alt sade ürün kimliği
    f_sub = load_font(bold=True, size=26)
    footer = "30 Gün Ses Kayıt Cihazı  •  Ses Sensörü (VOX)  •  DSP Gürültü Engelleme"
    fw = draw.textlength(footer, font=f_sub)
    draw.text(((1200 - fw) // 2, 1090), footer, font=f_sub, fill=SLATE)
    draw.rectangle((460, 1138, 740, 1143), fill=ORANGE)

    out = OUT_DIR / "30-gun-ses-kayit-cihazi-1-ana-gorsel-v2.webp"
    sz, q = save_webp_under_limit(canvas, out)
    print(f"[1] {out.name}: {sz/1024:.1f} KB (q={q})")
    return out


# ---------------------------------------------------------------------------
# 2) ÖZELLİKLER İNFOGRAFİK
# ---------------------------------------------------------------------------
def build_image_2() -> Path:
    canvas = make_studio_gradient_bg(1200, (252, 253, 255), (242, 245, 250))
    draw = ImageDraw.Draw(canvas)

    # Üst başlık bloğu
    draw_brand_lockup(canvas, 56, 42, shield_h=40, show_domain=False)
    f_tag = load_font(bold=True, size=22)
    tag = "ÖNE ÇIKAN ÖZELLİKLER"
    tw = int(draw.textlength(tag, font=f_tag) + 36)
    draw_pill(draw, 1200 - 56 - tw, 42, tag, f_tag, fill=ORANGE_SOFT, text_fill=ORANGE, outline=ORANGE)

    f_title = load_font(bold=True, size=46)
    draw.text((56, 108), "30 Gün Ses Kayıt Cihazı (DTX-1010)", font=f_title, fill=DARK)
    draw.rectangle((56, 174, 240, 180), fill=ORANGE)

    # Sol tarafta ürün kartı (el alttan doğal çıksın)
    el_photo = load_clean_product("01_el_beyaz.png")
    paste_rounded_card_with_photo(
        canvas,
        el_photo,
        (56, 215, 536, 955),
        radius=28,
        border_color=BORDER,
        padding=18,
        valign="bottom",
    )

    # Kart altı küçük rozet (kartın dışında temiz şerit)
    draw.rounded_rectangle((56, 970, 536, 1026), radius=16, fill=WHITE, outline=BORDER, width=2)
    f_cap = load_font(bold=True, size=22)
    cap = "Dayanıklı Kasa • Kompakt Tasarım"
    cw = draw.textlength(cap, font=f_cap)
    draw.text((56 + (480 - cw) // 2, 984), cap, font=f_cap, fill=SLATE)

    # Sağ tarafta 6 temiz özellik kartı
    specs = [
        ("01", "30 Güne Kadar Kayıt", "Düşük güç tüketimli devre ile uzun süreli kayıt"),
        ("02", "Ses Sensörü (VOX)", "Yalnızca ses algılandığında otomatik kayıt başlatır"),
        ("03", "DSP Gürültü Engelleme", "Arka plan gürültüsünü azaltarak net ses sunar"),
        ("04", "WAV / MP3 Formatı", "Yaygın ses formatlarıyla kolay oynatma ve arşiv"),
        ("05", "USB 2.0 / Type-C", "Bilgisayar ve uyumlu cihazlara hızlı veri aktarımı"),
        ("06", "Li-Po Şarjlı Batarya", "Dayanıklı kasa içinde uzun ömürlü şarjlı yapı"),
    ]
    f_num = load_font(bold=True, size=22)
    f_h = load_font(bold=True, size=27)
    f_d = load_font(bold=False, size=20)

    sx0, sx1 = 568, 1144
    sy = 215
    card_h = 122
    gap = 13

    for idx, (num, title, desc) in enumerate(specs):
        cy0 = sy + idx * (card_h + gap)
        cy1 = cy0 + card_h
        draw.rounded_rectangle((sx0, cy0, sx1, cy1), radius=20, fill=WHITE, outline=BORDER, width=2)
        # Turuncu numara rozeti
        draw.rounded_rectangle((sx0 + 18, cy0 + 26, sx0 + 74, cy0 + 82), radius=14, fill=ORANGE)
        nw = draw.textlength(num, font=f_num)
        draw.text((sx0 + 18 + (56 - nw) // 2, cy0 + 38), num, font=f_num, fill=WHITE)

        draw.text((sx0 + 92, cy0 + 20), title, font=f_h, fill=DARK)
        draw.text((sx0 + 92, cy0 + 62), desc, font=f_d, fill=SLATE)

    # Alt bilgi şeridi
    draw.rounded_rectangle((56, 1058, 1144, 1142), radius=18, fill=DARK)
    f_bot = load_font(bold=True, size=24)
    bot_txt = "Türkçe Kılavuz   •   24 Ay Garanti   •   Aynı Gün Ücretsiz Kargo   •   digiguvenlik.company"
    btw = draw.textlength(bot_txt, font=f_bot)
    draw.text(((1200 - btw) // 2, 1084), bot_txt, font=f_bot, fill=WHITE)

    out = OUT_DIR / "30-gun-ses-kayit-cihazi-2-ozellikler-infografik.webp"
    sz, q = save_webp_under_limit(canvas, out)
    print(f"[2] {out.name}: {sz/1024:.1f} KB (q={q})")
    return out


# ---------------------------------------------------------------------------
# 3) DETAY & YAKIN ÇEKİM
# ---------------------------------------------------------------------------
def build_image_3() -> Path:
    canvas = make_studio_gradient_bg(1200, (255, 255, 255), (244, 246, 250))
    draw = ImageDraw.Draw(canvas)

    draw_brand_lockup(canvas, 56, 44, shield_h=40, show_domain=False)
    f_tag = load_font(bold=True, size=22)
    tag = "DETAY & BAĞLANTI"
    tw = int(draw.textlength(tag, font=f_tag) + 36)
    draw_pill(draw, 1200 - 56 - tw, 44, tag, f_tag, fill=ORANGE, text_fill=WHITE)

    f_title = load_font(bold=True, size=46)
    draw.text((56, 110), "Dayanıklı Kasa ve Type-C Veri Aktarımı", font=f_title, fill=DARK)
    draw.rectangle((56, 174, 240, 180), fill=ORANGE)

    # Sol ve sağ iki stüdyo kartı
    klips = load_clean_product("02_detay_klips.png")
    typec = load_clean_product("04_typec_aktarim.png")

    paste_rounded_card_with_photo(canvas, klips, (56, 215, 576, 895), radius=28, padding=24)
    paste_rounded_card_with_photo(canvas, typec, (624, 215, 1144, 895), radius=28, padding=24)

    # Kart altı açıklama kutuları
    f_ch = load_font(bold=True, size=28)
    f_cd = load_font(bold=False, size=22)

    draw.rounded_rectangle((56, 920, 576, 1085), radius=20, fill=CARD_BG, outline=BORDER, width=2)
    draw.rectangle((80, 945, 88, 1055), fill=ORANGE)
    draw.text((108, 942), "Dayanıklı Gövde & Klips", font=f_ch, fill=DARK)
    draw_wrapped_text(draw, 108, 990, "Pratik sabitleme klipsi ve kolay erişilen kayıt tuşları.", f_cd, 440, SLATE)

    draw.rounded_rectangle((624, 920, 1144, 1085), radius=20, fill=CARD_BG, outline=BORDER, width=2)
    draw.rectangle((648, 945, 656, 1055), fill=ORANGE)
    draw.text((676, 942), "USB 2.0 / Type-C Aktarım", font=f_ch, fill=DARK)
    draw_wrapped_text(draw, 676, 990, "WAV ve MP3 kayıtları saniyeler içinde aktarın ve dinleyin.", f_cd, 440, SLATE)

    f_foot = load_font(bold=False, size=22)
    foot = "DTX-1010  •  DSP Gürültü Engelleme  •  digiguvenlik.company"
    fw = draw.textlength(foot, font=f_foot)
    draw.text(((1200 - fw) // 2, 1122), foot, font=f_foot, fill=MUTED)

    out = OUT_DIR / "30-gun-ses-kayit-cihazi-3-detay-yakin-cekim.webp"
    sz, q = save_webp_under_limit(canvas, out)
    print(f"[3] {out.name}: {sz/1024:.1f} KB (q={q})")
    return out


# ---------------------------------------------------------------------------
# 4) KULLANIM ALANLARI (Ev, Ofis, Çalışma Odası, Depo)
# ---------------------------------------------------------------------------
def draw_area_icon(draw: ImageDraw.ImageDraw, kind: str, cx: int, cy: int) -> None:
    """Basit, temiz vektörel ikonlar çizer."""
    if kind == "ev":
        # Çatı + gövde
        draw.polygon([(cx, cy - 26), (cx - 28, cy - 2), (cx + 28, cy - 2)], outline=ORANGE, width=4)
        draw.rectangle((cx - 20, cy - 2, cx + 20, cy + 24), outline=ORANGE, width=4)
        draw.rectangle((cx - 6, cy + 8, cx + 6, cy + 24), fill=ORANGE)
    elif kind == "ofis":
        # Bina + pencereler
        draw.rectangle((cx - 22, cy - 26, cx + 22, cy + 24), outline=ORANGE, width=4)
        for px in (-12, 4):
            for py in (-16, -2, 10):
                draw.rectangle((cx + px, cy + py, cx + px + 8, cy + py + 7), fill=ORANGE)
    elif kind == "calisma":
        # Masa + ekran
        draw.rounded_rectangle((cx - 24, cy - 22, cx + 24, cy + 8), radius=4, outline=ORANGE, width=4)
        draw.line((cx, cy + 8, cx, cy + 22), fill=ORANGE, width=4)
        draw.line((cx - 16, cy + 22, cx + 16, cy + 22), fill=ORANGE, width=4)
    elif kind == "depo":
        # Koli / raf
        draw.rectangle((cx - 24, cy - 18, cx + 24, cy + 22), outline=ORANGE, width=4)
        draw.line((cx - 24, cy - 4, cx + 24, cy - 4), fill=ORANGE, width=4)
        draw.rectangle((cx - 8, cy + 2, cx + 8, cy + 10), fill=ORANGE)


def build_image_4() -> Path:
    canvas = make_studio_gradient_bg(1200, (254, 254, 255), (243, 245, 249))
    draw = ImageDraw.Draw(canvas)

    draw_brand_lockup(canvas, 56, 44, shield_h=40, show_domain=False)
    f_tag = load_font(bold=True, size=22)
    tag = "KULLANIM ALANLARI"
    tw = int(draw.textlength(tag, font=f_tag) + 36)
    draw_pill(draw, 1200 - 56 - tw, 44, tag, f_tag, fill=ORANGE_SOFT, text_fill=ORANGE, outline=ORANGE)

    f_title = load_font(bold=True, size=48)
    draw.text((56, 108), "Günlük ve Profesyonel Kullanım Alanları", font=f_title, fill=DARK)
    f_sub = load_font(bold=False, size=24)
    draw.text((56, 174), "Kendi mülkünüzde yasal ses kaydı, toplantı ve çalışma notları için idealdir.", font=f_sub, fill=SLATE)
    draw.rectangle((56, 218, 240, 224), fill=ORANGE)

    # Sol tarafta ürün fotoğrafı (el alttan doğal çıksın)
    el = load_clean_product("01_el_beyaz.png")
    paste_rounded_card_with_photo(canvas, el, (56, 256, 520, 1040), radius=28, padding=16, valign="bottom")

    # Sağ tarafta 4 kullanım alanı kartı
    areas = [
        ("ev", "Ev Ortamı", "Kendi yaşam alanınızda güvenlik ve kişisel sesli not kaydı."),
        ("ofis", "Ofis & Toplantı", "İş görüşmeleri, sunumlar ve kurumsal toplantı kayıtları."),
        ("calisma", "Çalışma Odası", "Ders, seminer, röportaj ve bireysel çalışma notları."),
        ("depo", "Depo & İşletme", "Kendi işletme ve deponuzda yasal ses kayıt takibi."),
    ]
    f_ah = load_font(bold=True, size=30)
    f_ad = load_font(bold=False, size=22)

    ax0, ax1 = 556, 1144
    ay = 256
    card_h = 178
    gap = 24

    for idx, (kind, title, desc) in enumerate(areas):
        cy0 = ay + idx * (card_h + gap)
        cy1 = cy0 + card_h
        draw.rounded_rectangle((ax0, cy0, ax1, cy1), radius=24, fill=WHITE, outline=BORDER, width=2)
        # İkon kutusu
        draw.rounded_rectangle((ax0 + 24, cy0 + 44, ax0 + 114, cy0 + 134), radius=20, fill=ORANGE_SOFT)
        draw_area_icon(draw, kind, ax0 + 69, cy0 + 89)
        draw.text((ax0 + 140, cy0 + 34), title, font=f_ah, fill=DARK)
        draw_wrapped_text(draw, ax0 + 140, cy0 + 82, desc, f_ad, 420, SLATE, line_gap=6)

    f_foot = load_font(bold=True, size=22)
    foot = "Türkçe Kullanım Kılavuzu ile Birlikte  •  digiguvenlik.company"
    fw = draw.textlength(foot, font=f_foot)
    draw.text(((1200 - fw) // 2, 1098), foot, font=f_foot, fill=SLATE)

    out = OUT_DIR / "30-gun-ses-kayit-cihazi-4-kullanim-alanlari.webp"
    sz, q = save_webp_under_limit(canvas, out)
    print(f"[4] {out.name}: {sz/1024:.1f} KB (q={q})")
    return out


# ---------------------------------------------------------------------------
# 5) KAPIDA ÖDEME & GÜVENCE + FİYAT KARTI
# ---------------------------------------------------------------------------
def build_image_5() -> Path:
    canvas = make_studio_gradient_bg(1200, (255, 255, 255), (243, 245, 249))
    draw = ImageDraw.Draw(canvas)

    draw_brand_lockup(canvas, 56, 44, shield_h=44, show_domain=True)
    f_badge = load_font(bold=True, size=24)
    btxt = "%37 İNDİRİM"
    bw = int(draw.textlength(btxt, font=f_badge) + 40)
    draw_pill(draw, 1200 - 56 - bw, 46, btxt, f_badge, fill=ORANGE, text_fill=WHITE)

    # Sol: ürün solo görsel
    solo = load_clean_product("03_urun_solo.png")
    paste_rounded_card_with_photo(canvas, solo, (56, 150, 560, 740), radius=30, padding=26)

    # Sağ: fiyat & teklif kartı
    px0, py0, px1, py1 = 592, 150, 1144, 740
    draw.rounded_rectangle((px0, py0, px1, py1), radius=30, fill=DARK)

    f_lbl = load_font(bold=True, size=24)
    draw.text((px0 + 42, py0 + 42), "30 GÜN SES KAYIT CİHAZI", font=f_lbl, fill=ORANGE)
    f_model = load_font(bold=True, size=36)
    draw.text((px0 + 42, py0 + 82), "DTX-1010", font=f_model, fill=WHITE)

    draw.line((px0 + 42, py0 + 148, px1 - 42, py0 + 148), fill=(55, 62, 78), width=2)

    # Liste fiyatı üstü çizili
    f_old = load_font(bold=False, size=36)
    old_txt = "6.750 TL"
    draw.text((px0 + 42, py0 + 186), old_txt, font=f_old, fill=(165, 173, 188))
    ow = draw.textlength(old_txt, font=f_old)
    draw.line((px0 + 40, py0 + 210, px0 + 44 + ow, py0 + 210), fill=ORANGE, width=4)

    # İndirim rozeti
    f_disc = load_font(bold=True, size=22)
    draw_pill(draw, px0 + 62 + int(ow), py0 + 184, "%37 İNDİRİM", f_disc, fill=ORANGE, text_fill=WHITE, pad_x=16, pad_y=8)

    # Güncel satış fiyatı
    f_price = load_font(bold=True, size=86)
    draw.text((px0 + 42, py0 + 244), "4.250 TL", font=f_price, fill=WHITE)

    # Vurgu kutuları
    f_pt = load_font(bold=True, size=24)
    bullets = [
        "• Aynı Gün Ücretsiz Kargo",
        "• Kapıda Nakit / Kartla Ödeme",
        "• 24 Ay Resmi Garanti + Türkçe Kılavuz",
    ]
    by = py0 + 392
    for b in bullets:
        draw.text((px0 + 42, by), b, font=f_pt, fill=(232, 236, 244))
        by += 44

    # Alt: 4 güvence kutusu
    guarantees = [
        ("Aynı Gün Kargo", "Ücretsiz hızlı gönderim"),
        ("Kapıda Ödeme", "Teslimatta güvenli ödeme"),
        ("24 Ay Garanti", "Yetkili servis güvencesi"),
        ("Türkçe Kılavuz", "Kolay kurulum ve destek"),
    ]
    gw = 254
    ggap = 24
    gy0, gy1 = 784, 1024
    f_gh = load_font(bold=True, size=27)
    f_gd = load_font(bold=False, size=21)

    for i, (gt, gd) in enumerate(guarantees):
        gx0 = 56 + i * (gw + ggap)
        gx1 = gx0 + gw
        draw.rounded_rectangle((gx0, gy0, gx1, gy1), radius=24, fill=WHITE, outline=BORDER, width=2)
        draw.rounded_rectangle((gx0 + 22, gy0 + 24, gx0 + 70, gy0 + 72), radius=14, fill=ORANGE_SOFT)
        # Tik işareti
        draw.line((gx0 + 35, gy0 + 48, gx0 + 43, gy0 + 57, gx0 + 57, gy0 + 39), fill=ORANGE, width=5)
        draw.text((gx0 + 22, gy0 + 96), gt, font=f_gh, fill=DARK)
        draw_wrapped_text(draw, gx0 + 22, gy0 + 142, gd, f_gd, gw - 44, SLATE)

    # En alt domain barı
    f_dom = load_font(bold=True, size=28)
    dom = "digiguvenlik.company"
    dw = draw.textlength(dom, font=f_dom)
    draw.text(((1200 - dw) // 2, 1086), dom, font=f_dom, fill=ORANGE)

    out = OUT_DIR / "30-gun-ses-kayit-cihazi-5-kapida-odeme-guvence.webp"
    sz, q = save_webp_under_limit(canvas, out)
    print(f"[5] {out.name}: {sz/1024:.1f} KB (q={q})")
    return out


def main() -> None:
    OUT_DIR.mkdir(parents=True, exist_ok=True)
    build_image_1()
    build_image_2()
    build_image_3()
    build_image_4()
    build_image_5()
    print("Bölüm A tamamlandı ->", OUT_DIR)


if __name__ == "__main__":
    main()
