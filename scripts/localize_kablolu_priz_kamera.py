# -*- coding: utf-8 -*-
"""
Kablolu Priz Wifi İP Gizli Kamera (kablolu-priz-wifi-ip-gizli-kamera)
Kullanıcı tarafından yüklenen 5 adet 3'lü kablolu priz fotoğrafını temizleyerek
Digi Güvenlik 720x1280 5 slaytlık Türkçe kurumsal WebP setine (v7) dönüştürür
ve data/db.json dosyasını günceller.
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
OUTPUT_DIR = ROOT / "public" / "uploads" / "products" / "kablolu-priz-wifi-ip-guvenlik-kamera"
DB_PATH = ROOT / "data" / "db.json"

ORANGE = (255, 96, 0)
SKY = (56, 189, 248)
PURPLE = (168, 85, 247)
GREEN = (34, 197, 94)
AMBER = (245, 158, 11)
ROSE = (244, 63, 94)


def to_rgb_white(path: Path) -> Image.Image:
    im = Image.open(path).convert("RGBA")
    bg = Image.new("RGBA", im.size, (255, 255, 255, 255))
    return Image.alpha_composite(bg, im).convert("RGB")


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


def prep_img1() -> Image.Image:
    return tight_white_crop(to_rgb_white(INPUT_DIR / "media_1796156458556_c8144784.jpg"), pad=14)


def prep_img2() -> Image.Image:
    return tight_white_crop(to_rgb_white(INPUT_DIR / "media_1796156472648_f3619709.png"), pad=14)


def prep_img3() -> Image.Image:
    return tight_white_crop(to_rgb_white(INPUT_DIR / "media_1796156481114_dae97d0d.png"), pad=12)


def prep_img4() -> Image.Image:
    """Üstteki ince siyah ekran görüntüsü şeridini kırp."""
    im = to_rgb_white(INPUT_DIR / "media_1796156508185_7b61efd8.png")
    im = im.crop((0, 8, im.width, im.height))
    return tight_white_crop(im, pad=14)


def prep_img5() -> Image.Image:
    """Sol alttaki Google Lens ikonunu ve sağ alttaki '500 x' rozetini temizle."""
    im = to_rgb_white(INPUT_DIR / "media_1796156525466_bb3aeadd.jpg")
    w, h = im.size
    d = ImageDraw.Draw(im)
    d.rectangle([0, h - 65, 55, h], fill=(255, 255, 255))
    d.rectangle([w - 60, h - 35, w, h], fill=(255, 255, 255))
    return tight_white_crop(im, pad=14)


def main() -> None:
    OUTPUT_DIR.mkdir(parents=True, exist_ok=True)

    with open(DB_PATH, "r", encoding="utf-8") as f:
        db = json.load(f)

    product = next((p for p in db["products"] if p.get("slug") == "kablolu-priz-wifi-ip-gizli-kamera"), None)
    if not product:
        raise SystemExit("Ürün data/db.json içinde bulunamadı!")

    title = product["name"]
    category = product["category"]
    sku = product["sku"]

    img1 = prep_img1()
    img2 = prep_img2()
    img3 = prep_img3()
    img4 = prep_img4()
    img5 = prep_img5()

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
        ("HAREKET ALGILAMA", "Akıllı Mobil Bildirim ve Otomatik Kayıt", AMBER),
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
        ("GERÇEK 3'LÜ KABLOLU PRİZ", "Standart topraklı 3'lü uzatma prizi tasarımı ile %100 doğal görünüm."),
        ("7/24 KESİNTİSİZ ÇALIŞMA", "220V şebeke elektriğiyle şarj derdi olmadan kesintisiz sesli video kaydı."),
        ("UZAKTAN CANLI İZLEME & BİLDİRİM", "iOS & Android uygulaması üzerinden canlı izleme ve hareket bildirimi."),
    ]
    build_slide_3_detay(
        detail_img=img5,
        title=title,
        pill_text="ÖZGÜN TASARIM & FULL HD",
        detail_cards=detail_cards,
        out_path=OUTPUT_DIR / "3-detay-v7.webp",
    )

    # Slayt 4: Kullanım Alanları & Pratik Kurulum
    steps = [
        ("KARTI TAK", "Uyumlu microSD hafıza kartını gizli yuvaya yerleştirin."),
        ("PRİZE TAK", "Kablolu prizin fişini 220V duvar prizine takın."),
        ("CANLI İZLE", "Mobil uygulamadan Wi-Fi ağına bağlanıp 7/24 canlı izleyin."),
    ]
    use_cases = [
        ("EV & SALON", "TV ünitesi ve çalışma alanında doğal görünümle güvenli izleme."),
        ("OFİS & ÇALIŞMA", "Masa altı ve bilgisayar yanında dikkat çekmeyen koruma."),
        ("DEPO & MAĞAZA", "Stok ve kasa çevresinde 7/24 kesintisiz takip."),
        ("GÜNLÜK GÜVENLİK", "Her ortamda pratik ve güvenilir uzaktan kontrol."),
    ]
    build_slide_4_kullanim(
        app_img=img3,
        title=title,
        steps=steps,
        use_cases=use_cases,
        out_path=OUTPUT_DIR / "4-kullanim-v7.webp",
    )

    # Slayt 5: Kapıda Ödeme & Güvence
    build_slide_5_guvence(
        product_img=img4,
        out_path=OUTPUT_DIR / "5-guvence-v7.webp",
    )

    # data/db.json güncelle
    base_url = "/uploads/products/kablolu-priz-wifi-ip-guvenlik-kamera"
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
