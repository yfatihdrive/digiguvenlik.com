# -*- coding: utf-8 -*-
"""
Duvar Prizi Wifi İP Gizli Kamera (duvar-prizi-wifi-ip-gizli-kamera)
Kullanıcı tarafından yüklenen çift USB'li duvar prizi fotoğraflarındaki Almanca/İngilizce
başlıkları ve paylaşım/beğeni ikonlarını temizleyerek Digi Güvenlik 720x1280 5 slaytlık
Türkçe kurumsal WebP setini (v7) oluşturur ve data/db.json dosyasını günceller.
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
OUTPUT_DIR = ROOT / "public" / "uploads" / "products" / "duvar-prizi-wifi-ip-guvenlik-kamera"
DB_PATH = ROOT / "data" / "db.json"

ORANGE = (255, 96, 0)
SKY = (56, 189, 248)
PURPLE = (168, 85, 247)
GREEN = (34, 197, 94)
AMBER = (245, 158, 11)
ROSE = (244, 63, 94)


def tight_white_crop(img: Image.Image, pad: int = 12, thresh: int = 248) -> Image.Image:
    rgb = img.convert("RGB")
    gray = rgb.convert("L")
    mask = gray.point(lambda p: 255 if p < thresh else 0)
    bbox = mask.getbbox()
    if not bbox:
        return rgb
    return rgb.crop((
        max(0, bbox[0] - pad),
        max(0, bbox[1] - pad),
        min(rgb.width, bbox[2] + pad),
        min(rgb.height, bbox[3] + pad),
    ))


def prep_slide1_studio() -> Image.Image:
    """Görsel 1: Ön plandaki temiz çift USB'li duvar prizi (saf beyaz zemin)."""
    im = Image.open(INPUT_DIR / "media_1796156142146_f1c1ad1c.jpg").convert("RGB")
    # Öndeki tekli priz (x: 356..836, y: 158..620) — arka prizin kenarını tamamen dışarıda bırak
    single = im.crop((356, 158, 836, 620))
    return tight_white_crop(single, pad=12)


def prep_slide2_dimensions() -> Image.Image:
    """Görsel 4: Teknik ölçüler (80mm / 55mm / 50mm / 43mm) — sağ üst ikonları temizle."""
    im = Image.open(INPUT_DIR / "media_1796156162109_06816eac.jpg").convert("RGB")
    d = ImageDraw.Draw(im)
    # Sağ üstteki paylaş/kalp ikonlarını beyazla temizle
    d.rectangle([560, 0, im.width, 85], fill=(255, 255, 255))
    return tight_white_crop(im, pad=10)


def prep_slide3_usb_detail() -> Image.Image:
    """Görsel 3: USB + priz + uyumlu cihazlar — üstteki Almanca mavi bandı ve alt çizgiyi kırp."""
    im = Image.open(INPUT_DIR / "media_1796156154464_23e1e585.jpg").convert("RGB")
    # Üst mavi bant y=0..72 arası, en altta ince siyah çizgi var
    cropped = im.crop((0, 76, im.width, im.height - 8))
    return tight_white_crop(cropped, pad=10)


def prep_slide4_desk_scene() -> Image.Image:
    """Görsel 2: Masa üstü duvar prizi kullanım sahnesi — üstteki Almanca turkuaz bandı kırp."""
    im = Image.open(INPUT_DIR / "media_1796156150037_3d1ba352.jpg").convert("RGB")
    # Üst turkuaz bant y=0..85 arası
    return im.crop((0, 88, im.width, im.height))


def main() -> None:
    OUTPUT_DIR.mkdir(parents=True, exist_ok=True)

    with open(DB_PATH, "r", encoding="utf-8") as f:
        db = json.load(f)

    product = next((p for p in db["products"] if p.get("slug") == "duvar-prizi-wifi-ip-gizli-kamera"), None)
    if not product:
        raise SystemExit("Ürün data/db.json içinde bulunamadı!")

    title = product["name"]
    category = product["category"]
    sku = product["sku"]

    studio_img = prep_slide1_studio()
    dims_img = prep_slide2_dimensions()
    usb_img = prep_slide3_usb_detail()
    desk_img = prep_slide4_desk_scene()

    # Slayt 1: Ana Vitrin Kartı
    build_slide_1_ana(
        product_img=studio_img,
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
        ("ÇİFT USB + 220V PRİZ", "Aktif Topraklı Priz + 2x USB Şarj Çıkışı", AMBER),
        ("GÜÇ & DEPOLAMA", "220V 7/24 Kesintisiz + Micro SD Destekli", ROSE),
    ]
    build_slide_2_ozellikler(
        showcase_img=dims_img,
        top_label="TEKNİK ÖZELLİKLER & ÖLÇÜLER",
        title=title,
        features=features,
        out_path=OUTPUT_DIR / "2-ozellikler-v7.webp",
    )

    # Slayt 3: Yakın Çekim & Donanım Detayı
    detail_cards = [
        ("ÇİFT USB'Lİ GERÇEK DUVAR PRİZİ", "Telefon, tablet ve bilgisayar şarj edebilen aktif 2x USB ve 220V priz."),
        ("7/24 KESİNTİSİZ ÇALIŞMA", "Şebeke elektriğinden beslenerek şarj derdi olmadan kesintisiz kayıt."),
        ("UZAKTAN CANLI İZLEME & BİLDİRİM", "iOS & Android uygulaması üzerinden canlı izleme ve hareket bildirimi."),
    ]
    build_slide_3_detay(
        detail_img=usb_img,
        title=title,
        pill_text="2X USB ŞARJ + FULL HD GİZLİ KAMERA",
        detail_cards=detail_cards,
        out_path=OUTPUT_DIR / "3-detay-v7.webp",
    )

    # Slayt 4: Kullanım Alanları & Pratik Kurulum
    steps = [
        ("KARTI TAK", "Uyumlu microSD hafıza kartını gizli yuvaya yerleştirin."),
        ("MONTAJ YAP", "80x80 mm standart buat kasasına monte edip 220V bağlayın."),
        ("CANLI İZLE", "Mobil uygulamadan Wi-Fi ağına bağlanıp 7/24 canlı izleyin."),
    ]
    use_cases = [
        ("EV & SALON", "Ev ortamında aktif USB duvar prizi görünümüyle güvenli izleme."),
        ("OFİS & ÇALIŞMA", "Çalışma masası yanında hem şarj hem dikkat çekmeyen koruma."),
        ("DEPO & MAĞAZA", "Stok ve kasa çevresinde 7/24 kesintisiz takip."),
        ("OTEL & RESTORAN", "Ortak alanlarda doğal tasarımla güvenilir kontrol."),
    ]
    build_slide_4_kullanim(
        app_img=desk_img,
        title=title,
        steps=steps,
        use_cases=use_cases,
        out_path=OUTPUT_DIR / "4-kullanim-v7.webp",
    )

    # Slayt 5: Kapıda Ödeme & Güvence
    build_slide_5_guvence(
        product_img=studio_img,
        out_path=OUTPUT_DIR / "5-guvence-v7.webp",
    )

    # data/db.json güncelle
    base_url = "/uploads/products/duvar-prizi-wifi-ip-guvenlik-kamera"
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
