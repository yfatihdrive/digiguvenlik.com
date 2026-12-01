# -*- coding: utf-8 -*-
"""
Sensörlü Gizli Wifi İp Modül Kamera (sensorlu-gizli-wifi-ip-modul-kamera)
Kullanıcı tarafından yüklenen 5 özgün ürün fotoğrafını İngilizce yazılardan ve
filigranlardan tamamen temizleyerek Digi Güvenlik 720x1280 5 slaytlık Türkçe
kurumsal WebP şablonuna dönüştürür ve data/db.json dosyasını günceller.
"""

from __future__ import annotations

import json
import sys
from pathlib import Path
from PIL import Image, ImageDraw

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
OUTPUT_DIR = ROOT / "public" / "uploads" / "products" / "sensorlu-guvenlik-wifi-ip-modul-kamera"
DB_PATH = ROOT / "data" / "db.json"

ORANGE = (255, 96, 0)
SKY = (56, 189, 248)
PURPLE = (168, 85, 247)
GREEN = (34, 197, 94)
AMBER = (245, 158, 11)
ROSE = (244, 63, 94)


def tight_white_crop(img: Image.Image, pad: int = 16, thresh: int = 246) -> Image.Image:
    """Saf beyaz kenar boşluklarını kırpar ve eşit dolgu ekler."""
    rgb = img.convert("RGB")
    gray = rgb.convert("L")
    mask = gray.point(lambda p: 255 if p < thresh else 0)
    bbox = mask.getbbox()
    if not bbox:
        return rgb
    x0 = max(0, bbox[0] - pad)
    y0 = max(0, bbox[1] - pad)
    x1 = min(rgb.width, bbox[2] + pad)
    y1 = min(rgb.height, bbox[3] + pad)
    return rgb.crop((x0, y0, x1, y1))


def prep_img_1() -> Image.Image:
    """Görsel 1: 'Mini Wifi Camera' başlığını ve alt ikon/filigran şeridini temizle."""
    im = Image.open(INPUT_DIR / "media_1796155243606_c90f319c.jpg").convert("RGB")
    # Sadece ürün kiti + parmak üstü lens yakın çekim dairesi + batarya + anten (y: 185..495)
    cropped = im.crop((10, 185, im.width - 10, 495))
    return tight_white_crop(cropped, pad=18)


def prep_img_2_specs() -> Image.Image:
    """Görsel 4: Üstteki 5 İngilizce ikonu kırp, sadece temiz modül kitini al."""
    im = Image.open(INPUT_DIR / "media_1796155258243_ce129189.jpg").convert("RGB")
    # Üst ikon bandı y=0..150 arası; ürün kiti y=155..630 arası
    cropped = im.crop((20, 155, im.width - 20, 635))
    return tight_white_crop(cropped, pad=16)


def prep_img_3_detail() -> Image.Image:
    """Görsel 2: Üstteki 4 İngilizce siyah ikonu (HD 1080P / WI-FI / APP support) kırp."""
    im = Image.open(INPUT_DIR / "media_1796155249668_a55ffcad.jpg").convert("RGB")
    # İkonlar y=0..210 arası; parmakla lens tutuşu + 2 yakın çekim dairesi + telefon y=220..660 arası
    cropped = im.crop((50, 220, im.width - 50, 660))
    return tight_white_crop(cropped, pad=14)


def prep_img_4_usage() -> Image.Image:
    """Görsel 3: Üstteki 'HD 1080P WiFi Wireless Camera' ve alttaki İngilizce ikonları temizle."""
    im = Image.open(INPUT_DIR / "media_1796155253745_36a5dc2b.jpg").convert("RGB")
    d = ImageDraw.Draw(im)
    # Sağ üstteki İngilizce metin bandını beyazla kapat (soldaki siyah flex lens şeridine dokunma)
    d.rectangle([200, 0, im.width, 108], fill=(255, 255, 255))
    # Alttaki 3 İngilizce ikonu (Long standby / 1080P HD / Support Micro) kırp
    cropped = im.crop((35, 35, im.width - 35, 530))
    return tight_white_crop(cropped, pad=10)


def prep_img_5_trust() -> Image.Image:
    """Görsel 5: Soldaki 'WiFi' ve 'mini Hidden Camera' rozetlerini temizle, ürün kitini koru."""
    im = Image.open(INPUT_DIR / "media_1796155276055_3a146a79.jpg").convert("RGB")
    d = ImageDraw.Draw(im)
    # Sol üstteki İngilizce WiFi ve mini Hidden Camera rozetlerini temizle
    d.rectangle([0, 0, 245, 310], fill=(255, 255, 255))
    return tight_white_crop(im, pad=16)


def main() -> None:
    OUTPUT_DIR.mkdir(parents=True, exist_ok=True)

    with open(DB_PATH, "r", encoding="utf-8") as f:
        db = json.load(f)

    product = next((p for p in db["products"] if p.get("slug") == "sensorlu-gizli-wifi-ip-modul-kamera"), None)
    if not product:
        raise SystemExit("Ürün data/db.json içinde bulunamadı!")

    title = product["name"]
    category = product["category"]
    sku = product["sku"]

    img1 = prep_img_1()
    img2 = prep_img_2_specs()
    img3 = prep_img_3_detail()
    img4 = prep_img_4_usage()
    img5 = prep_img_5_trust()

    # Slayt 1: Ana Vitrin Kartı
    build_slide_1_ana(
        product_img=img1,
        category_badge=category,
        title=title,
        out_path=OUTPUT_DIR / "1-ana-v6.webp",
    )

    # Slayt 2: Teknik Özellikler İnfografik
    features = [
        ("ÜRÜN KODU", sku, ORANGE),
        ("KATEGORİ", category, SKY),
        ("GÖRÜNTÜ ÇÖZÜNÜRLÜĞÜ", "1080P Full HD / 4K Ultra Net Optik Sensör", GREEN),
        ("BAĞLANTI TİPİ", "Kablosuz Wi-Fi (iOS & Android Canlı İzleme)", PURPLE),
        ("HAREKET ALGILAMA", "Akıllı Mobil Bildirim ve Otomatik Kayıt", AMBER),
        ("DEPOLAMA DESTEĞİ", "Micro SD Kart Desteği (Döngüsel Kayıt)", ROSE),
    ]
    build_slide_2_ozellikler(
        showcase_img=img2,
        top_label="TEKNİK ÖZELLİKLER",
        title=title,
        features=features,
        out_path=OUTPUT_DIR / "2-ozellikler-v6.webp",
    )

    # Slayt 3: Yakın Çekim & Donanım Detayı
    detail_cards = [
        ("MİNİ İĞNE UCU LENS", "Esnek şerit kablolu ultra küçük optik lens ile her ortama kolay gizleme."),
        ("UZAKTAN CANLI İZLEME", "iOS & Android uygulaması üzerinden mesafe sınırı olmadan 7/24 canlı izleme."),
        ("HAREKET SENSÖRÜ & SES", "Hareket algıladığında telefona anlık bildirim ve senkronize ses kaydı."),
    ]
    build_slide_3_detay(
        detail_img=img3,
        title=title,
        pill_text="ULTRA MİNİ LENS & FULL HD",
        detail_cards=detail_cards,
        out_path=OUTPUT_DIR / "3-detay-v6.webp",
    )

    # Slayt 4: Kullanım Alanları & Pratik Kurulum
    steps = [
        ("KARTI TAK", "Uyumlu microSD hafıza kartını modül üzerindeki yuvaya yerleştirin."),
        ("GÜCÜ AÇ", "Harici Li-Po bataryayı veya USB güç kaynağını modüle bağlayın."),
        ("CANLI İZLE", "Mobil uygulamadan Wi-Fi ağına bağlanıp anlık canlı izleyin."),
    ]
    use_cases = [
        ("EV & SALON", "Ev ortamında görünmez modül yapısı ile güvenli izleme."),
        ("OFİS & ÇALIŞMA", "Masa ve çalışma odasında dikkat çekmeyen koruma."),
        ("DEPO & MAĞAZA", "Stok ve kasa çevresinde kesintisiz uzaktan takip."),
        ("ÖZEL TASARIM", "Esnek lens kablosuyla dekoratif objelere kolay entegrasyon."),
    ]
    build_slide_4_kullanim(
        app_img=img4,
        title=title,
        steps=steps,
        use_cases=use_cases,
        out_path=OUTPUT_DIR / "4-kullanim-v6.webp",
    )

    # Slayt 5: Kapıda Ödeme & Güvence
    build_slide_5_guvence(
        product_img=img5,
        out_path=OUTPUT_DIR / "5-guvence-v6.webp",
    )

    # data/db.json güncelle
    base_url = "/uploads/products/sensorlu-guvenlik-wifi-ip-modul-kamera"
    new_images = [
        f"{base_url}/1-ana-v6.webp",
        f"{base_url}/2-ozellikler-v6.webp",
        f"{base_url}/3-detay-v6.webp",
        f"{base_url}/4-kullanim-v6.webp",
        f"{base_url}/5-guvence-v6.webp",
    ]
    product["image"] = new_images[0]
    product["images"] = new_images

    with open(DB_PATH, "w", encoding="utf-8") as f:
        json.dump(db, f, ensure_ascii=False, indent=2)

    print("data/db.json updated successfully for:", product["slug"])


if __name__ == "__main__":
    main()
