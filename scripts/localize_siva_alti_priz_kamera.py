# -*- coding: utf-8 -*-
"""
Sıva Altı Priz Kompakt Gizli Kamera (siva-alti-priz-kompakt-gizli-kamera)
Kullanıcı tarafından yüklenen 3 adet sıva altı priz fotoğrafını Digi Güvenlik
720x1280 5 slaytlık Türkçe kurumsal WebP setine (v7) dönüştürür ve
data/db.json dosyasını günceller.
"""

from __future__ import annotations

import json
import sys
from pathlib import Path
from PIL import Image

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
OUTPUT_DIR = ROOT / "public" / "uploads" / "products" / "siva-alti-priz-guvenli-kamera"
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


def prep_angled() -> Image.Image:
    im = to_rgb_white(INPUT_DIR / "media_1796156955760_1ad4dd1b.png")
    return im.crop((0, 4, im.width, im.height))


def prep_front_white() -> Image.Image:
    im = to_rgb_white(INPUT_DIR / "media_1796156962836_f06ec4ca.png")
    # En alttaki 4px ince koyu kenar çizgisini kırp
    return im.crop((0, 0, im.width, im.height - 4))


def prep_glass_front() -> Image.Image:
    return to_rgb_white(INPUT_DIR / "media_1796156982262_2e2f2391.png")


def main() -> None:
    OUTPUT_DIR.mkdir(parents=True, exist_ok=True)

    with open(DB_PATH, "r", encoding="utf-8") as f:
        db = json.load(f)

    product = next((p for p in db["products"] if p.get("slug") == "siva-alti-priz-kompakt-gizli-kamera"), None)
    if not product:
        raise SystemExit("Ürün data/db.json içinde bulunamadı!")

    title = product["name"]
    category = product["category"]
    sku = product["sku"]

    angled_img = prep_angled()
    front_img = prep_front_white()
    glass_img = prep_glass_front()

    # Slayt 1: Ana Vitrin Kartı
    build_slide_1_ana(
        product_img=angled_img,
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
        showcase_img=glass_img,
        top_label="TEKNİK ÖZELLİKLER",
        title=title,
        features=features,
        out_path=OUTPUT_DIR / "2-ozellikler-v7.webp",
    )

    # Slayt 3: Yakın Çekim & Donanım Detayı
    detail_cards = [
        ("MODERN SIVA ALTI PRİZ TASARIMI", "Şık çerçeveli standart topraklı sıva altı priz ile %100 doğal görünüm."),
        ("7/24 KESİNTİSİZ ŞEBEKE GÜCÜ", "220V elektrik hattıyla şarj derdi olmadan kesintisiz sesli video kaydı."),
        ("UZAKTAN CANLI İZLEME & BİLDİRİM", "iOS & Android uygulaması üzerinden canlı izleme ve hareket bildirimi."),
    ]
    build_slide_3_detay(
        detail_img=front_img,
        title=title,
        pill_text="SIVA ALTI KOMPAKT & FULL HD",
        detail_cards=detail_cards,
        out_path=OUTPUT_DIR / "3-detay-v7.webp",
    )

    # Slayt 4: Kullanım Alanları & Pratik Kurulum
    steps = [
        ("KARTI TAK", "Uyumlu microSD hafıza kartını gizli yuvaya yerleştirin."),
        ("MONTAJ YAP", "Standart sıva altı buat kasasına monte edip 220V bağlayın."),
        ("CANLI İZLE", "Mobil uygulamadan Wi-Fi ağına bağlanıp 7/24 canlı izleyin."),
    ]
    use_cases = [
        ("EV & SALON", "Modern dekorasyona tam uyum sağlayan güvenli izleme."),
        ("OFİS & ÇALIŞMA", "Masa ve çalışma odasında dikkat çekmeyen koruma."),
        ("DEPO & MAĞAZA", "Stok ve kasa çevresinde 7/24 kesintisiz takip."),
        ("GÜNLÜK GÜVENLİK", "Her ortamda pratik ve güvenilir uzaktan kontrol."),
    ]
    build_slide_4_kullanim(
        app_img=angled_img,
        title=title,
        steps=steps,
        use_cases=use_cases,
        out_path=OUTPUT_DIR / "4-kullanim-v7.webp",
    )

    # Slayt 5: Kapıda Ödeme & Güvence
    build_slide_5_guvence(
        product_img=glass_img,
        out_path=OUTPUT_DIR / "5-guvence-v7.webp",
    )

    # data/db.json güncelle
    base_url = "/uploads/products/siva-alti-priz-guvenli-kamera"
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
