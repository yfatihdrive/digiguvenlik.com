# -*- coding: utf-8 -*-
"""
Grup Priz Wifi İP Gizli Kamera (grup-priz-wifi-ip-gizli-kamera)
Kullanıcı tarafından yüklenen 3'lü USB + Type-C grup priz fotoğraflarını
Digi Güvenlik 720x1280 5 slaytlık Türkçe kurumsal WebP setine (v7) dönüştürür,
her görsele şık bir Wi-Fi rozeti ekler ve data/db.json dosyasını günceller.
"""

from __future__ import annotations

import json
import sys
from pathlib import Path
from PIL import Image, ImageDraw, ImageFont

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT / "scripts"))

from product_image_template import (
    build_slide_1_ana,
    build_slide_2_ozellikler,
    build_slide_3_detay,
    build_slide_4_kullanim,
    build_slide_5_guvence,
)

INPUT_DIR = Path(
    r"C:/Users/Monster/.gemini/antigravity/brain/95a38fed-7f51-4519-b40f-316fb1af423f/.user_uploaded"
)
OUTPUT_DIR = ROOT / "public" / "uploads" / "products" / "grup-priz-wifi-ip-guvenlik-kamera"
DB_PATH = ROOT / "data" / "db.json"
FONT_BOLD = r"C:\Windows\Fonts\segoeuib.ttf"

ORANGE = (255, 96, 0)
SKY = (56, 189, 248)
PURPLE = (168, 85, 247)
GREEN = (34, 197, 94)
AMBER = (245, 158, 11)
ROSE = (244, 63, 94)


def add_wifi_badge(
    img: Image.Image,
    pos: str = "top-left",
    label: str = "Wİ-Fİ",
    sublabel: str | None = "CANLI İZLEME",
) -> Image.Image:
    """Ürün fotoğrafına temiz, okunaklı, kurumsal Wi-Fi ikonu + rozeti ekler."""
    out = img.convert("RGB").copy()
    d = ImageDraw.Draw(out)
    w, h = out.size

    # Rozet boyutunu görsel genişliğine göre ölçekle
    scale = max(0.75, min(1.15, w / 520.0))
    bw = int((156 if sublabel else 118) * scale)
    bh = int((56 if sublabel else 44) * scale)
    pad = int(12 * scale)

    if pos == "top-left":
        x0, y0 = pad, pad
    elif pos == "top-right":
        x0, y0 = w - bw - pad, pad
    elif pos == "bottom-left":
        x0, y0 = pad, h - bh - pad
    else:
        x0, y0 = w - bw - pad, h - bh - pad

    x1, y1 = x0 + bw, y0 + bh

    # Koyu lacivert + turuncu çerçeveli şık hap rozet
    d.rounded_rectangle([x0, y0, x1, y1], radius=int(14 * scale), fill=(15, 23, 42), outline=ORANGE, width=max(2, int(2.5 * scale)))

    # Sol tarafta Wi-Fi sinyal dalgaları (3 yay + alt nokta)
    cx = x0 + int(28 * scale)
    cy = y0 + bh - int(14 * scale)
    dot_r = max(2, int(3.2 * scale))
    d.ellipse([cx - dot_r, cy - dot_r, cx + dot_r, cy + dot_r], fill=SKY)

    for r_base in (9, 16, 23):
        r = int(r_base * scale)
        d.arc(
            [cx - r, cy - r, cx + r, cy + r],
            start=225,
            end=315,
            fill=SKY,
            width=max(2, int(2.6 * scale)),
        )

    # Sağ tarafta "Wİ-Fİ" + isteğe bağlı alt metin
    tx = x0 + int(52 * scale)
    f_main = ImageFont.truetype(FONT_BOLD, int(20 * scale))
    if sublabel:
        f_sub = ImageFont.truetype(FONT_BOLD, int(10 * scale))
        d.text((tx, y0 + int(8 * scale)), label, font=f_main, fill=(255, 255, 255))
        d.text((tx, y0 + int(34 * scale)), sublabel, font=f_sub, fill=(253, 186, 116))
    else:
        d.text((tx, y0 + int(10 * scale)), label, font=f_main, fill=(255, 255, 255))

    return out


def main() -> None:
    OUTPUT_DIR.mkdir(parents=True, exist_ok=True)

    with open(DB_PATH, "r", encoding="utf-8") as f:
        db = json.load(f)

    product = next((p for p in db["products"] if p.get("slug") == "grup-priz-wifi-ip-gizli-kamera"), None)
    if not product:
        raise SystemExit("Ürün data/db.json içinde bulunamadı!")

    title = product["name"]
    category = product["category"]
    sku = product["sku"]

    # 5 farklı yüklenen fotoğrafı hazırla ve her birine Wi-Fi rozeti yerleştir
    img1 = add_wifi_badge(Image.open(INPUT_DIR / "media_1796156308475_027f91d1.jpg"), pos="top-left", label="Wİ-Fİ", sublabel="CANLI İZLEME")
    img2 = add_wifi_badge(Image.open(INPUT_DIR / "media_1796156349785_81b22148.jpg"), pos="top-right", label="Wİ-Fİ", sublabel="IP KAMERA")
    img3 = add_wifi_badge(Image.open(INPUT_DIR / "media_1796156326205_4d421f86.jpg"), pos="bottom-right", label="Wİ-Fİ", sublabel="CANLI İZLEME")
    img4 = add_wifi_badge(Image.open(INPUT_DIR / "media_1796156341377_251d006e.jpg"), pos="top-right", label="Wİ-Fİ", sublabel="CANLI İZLEME")
    img5 = add_wifi_badge(Image.open(INPUT_DIR / "media_1796156314687_777003a8.jpg"), pos="top-right", label="Wİ-Fİ", sublabel="IP KAMERA")

    # Slayt 1: Ana Vitrin Kartı
    build_slide_1_ana(
        product_img=img1,
        category_badge=category,
        title=title,
        out_path=OUTPUT_DIR / "1-ana-v7.webp",
    )

    # Slayt 2: Teknik Özellikler İnfografik
    features = [
        ("ÜRÜN KODU", sku, ORANGE),
        ("KATEGORİ", category, SKY),
        ("GÖRÜNTÜ ÇÖZÜNÜRLÜĞÜ", "1080P Full HD / 4K Ultra Net Optik Sensör", GREEN),
        ("BAĞLANTI TİPİ", "Kablosuz Wi-Fi (iOS & Android Canlı İzleme)", PURPLE),
        ("USB + TYPE-C 20W", "3'lü Topraklı Priz + 20W Hızlı Şarj (PD+QC3.0)", AMBER),
        ("GÜÇ & DEPOLAMA", "220V 7/24 Kesintisiz + Micro SD Destekli", ROSE),
    ]
    build_slide_2_ozellikler(
        showcase_img=img2,
        top_label="TEKNİK ÖZELLİKLER",
        title=title,
        features=features,
        out_path=OUTPUT_DIR / "2-ozellikler-v7.webp",
    )

    # Slayt 3: Yakın Çekim & Donanım Detayı
    detail_cards = [
        ("AKTİF 3'LÜ PRİZ + 20W HIZLI ŞARJ", "USB + Type-C çıkışları ve 3500W topraklı priz ile tam aktif kullanım."),
        ("7/24 Wİ-Fİ CANLI İZLEME", "iOS & Android uygulaması üzerinden mesafe sınırı olmadan canlı izleme."),
        ("KESİNTİSİZ ŞEBEKE GÜCÜ", "220V elektrikle şarj derdi olmadan 7/24 kesintisiz sesli video kaydı."),
    ]
    build_slide_3_detay(
        detail_img=img3,
        title=title,
        pill_text="Wİ-Fİ CANLI İZLEME + 20W USB-C",
        detail_cards=detail_cards,
        out_path=OUTPUT_DIR / "3-detay-v7.webp",
    )

    # Slayt 4: Kullanım Alanları & Pratik Kurulum
    steps = [
        ("KARTI TAK", "Uyumlu microSD hafıza kartını gizli yuvaya yerleştirin."),
        ("PRİZE TAK", "Grup prizin fişini 220V prize takıp anahtarı açın."),
        ("Wİ-Fİ İZLE", "Mobil uygulamadan Wi-Fi ağına bağlanıp 7/24 canlı izleyin."),
    ]
    use_cases = [
        ("EV & SALON", "Modern grup priz görünümüyle dikkat çekmeyen güvenli izleme."),
        ("OFİS & MASA", "Çalışma masasında hem 20W hızlı şarj hem 7/24 koruma."),
        ("DEPO & MAĞAZA", "Stok ve kasa çevresinde kesintisiz uzaktan takip."),
        ("DUVARA MONTAJ", "Arka askı yuvalarıyla duvara sabitlenerek ideal görüş açısı."),
    ]
    build_slide_4_kullanim(
        app_img=img4,
        title=title,
        steps=steps,
        use_cases=use_cases,
        out_path=OUTPUT_DIR / "4-kullanim-v7.webp",
    )

    # Slayt 5: Kapıda Ödeme & Güvence
    build_slide_5_guvence(
        product_img=img5,
        out_path=OUTPUT_DIR / "5-guvence-v7.webp",
    )

    # data/db.json güncelle
    base_url = "/uploads/products/grup-priz-wifi-ip-guvenlik-kamera"
    new_images = [
        f"{base_url}/1-ana-v7.webp",
        f"{base_url}/2-ozellikler-v7.webp",
        f"{base_url}/3-detay-v7.webp",
        f"{base_url}/4-kullanim-v7.webp",
        f"{base_url}/5-guvence-v7.webp",
    ]
    product["image"] = new_images[0]
    product["images"] = new_images

    with open(DB_PATH, "w", encoding="utf-8") as f:
        json.dump(db, f, ensure_ascii=False, indent=2)

    print("data/db.json updated successfully for:", product["slug"])


if __name__ == "__main__":
    main()
