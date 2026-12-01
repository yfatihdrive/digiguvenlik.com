# -*- coding: utf-8 -*-
"""
Oda Spreyi Wifi İP Gizli Kamera (oda-spreyi-wifi-ip-gizli-kamera)
Kullanıcı tarafından yüklenen 4 adet oda spreyi fotoğrafını (alttaki silik
filigranı temizleyerek) Digi Güvenlik 720x1280 5 slaytlık Türkçe kurumsal
WebP setine (v6) dönüştürür ve data/db.json dosyasını günceller.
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
OUTPUT_DIR = ROOT / "public" / "uploads" / "products" / "oda-spreyi-wifi-ip-guvenlik-kamera"
DB_PATH = ROOT / "data" / "db.json"

ORANGE = (255, 96, 0)
SKY = (56, 189, 248)
PURPLE = (168, 85, 247)
GREEN = (34, 197, 94)
AMBER = (245, 158, 11)
ROSE = (244, 63, 94)


def prep_front() -> Image.Image:
    im = Image.open(INPUT_DIR / "media_1796156725349_f647667e.jpg").convert("RGB")
    # En üstteki 4px ince koyu kenarı kırp
    return im.crop((0, 4, im.width, im.height))


def prep_dims() -> Image.Image:
    return Image.open(INPUT_DIR / "media_1796156750079_566718f2.jpg").convert("RGB")


def prep_tray_scene() -> Image.Image:
    """Alttaki silik Çince filigran şeridini (%7 alt kırpma) temizle."""
    im = Image.open(INPUT_DIR / "media_1796156735242_d9de90f6.jpg").convert("RGB")
    return im.crop((0, 0, im.width, int(im.height * 0.93)))


def prep_shelf_scene() -> Image.Image:
    return Image.open(INPUT_DIR / "media_1796156741260_b5ae62b4.jpg").convert("RGB")


def main() -> None:
    OUTPUT_DIR.mkdir(parents=True, exist_ok=True)

    with open(DB_PATH, "r", encoding="utf-8") as f:
        db = json.load(f)

    product = next((p for p in db["products"] if p.get("slug") == "oda-spreyi-wifi-ip-gizli-kamera"), None)
    if not product:
        raise SystemExit("Ürün data/db.json içinde bulunamadı!")

    title = product["name"]
    category = product["category"]
    sku = product["sku"]

    front_img = prep_front()
    dims_img = prep_dims()
    tray_img = prep_tray_scene()
    shelf_img = prep_shelf_scene()

    # Slayt 1: Ana Vitrin Kartı
    build_slide_1_ana(
        product_img=front_img,
        category_badge=category,
        title=title,
        out_path=OUTPUT_DIR / "1-ana-v6.webp",
    )

    # Slayt 2: Teknik Özellikler & Ölçüler İnfografik
    features = [
        ("ÜRÜN KODU", sku, ORANGE),
        ("KATEGORİ", category, SKY),
        ("GÖRÜNTÜ ÇÖZÜNÜRLÜĞÜ", "1080P Full HD / 4K Ultra Net Optik Sensör", GREEN),
        ("BAĞLANTI TİPİ", "Kablosuz Wi-Fi (iOS & Android Canlı İzleme)", PURPLE),
        ("HAREKET ALGILAMA", "Akıllı Mobil Bildirim ve Otomatik Kayıt", AMBER),
        ("ÖLÇÜ & DEPOLAMA", "210x90x80 mm + Micro SD Döngüsel Kayıt", ROSE),
    ]
    build_slide_2_ozellikler(
        showcase_img=dims_img,
        top_label="TEKNİK ÖZELLİKLER & ÖLÇÜLER",
        title=title,
        features=features,
        out_path=OUTPUT_DIR / "2-ozellikler-v6.webp",
    )

    # Slayt 3: Yakın Çekim & Donanım Detayı
    detail_cards = [
        ("GERÇEK ODA SPREYİ TASARIMI", "Otomatik oda kokusu dispenseri görünümü ile her ortamda %100 doğal uyum."),
        ("7/24 Wİ-Fİ CANLI İZLEME", "iOS & Android uygulaması üzerinden mesafe sınırı olmadan canlı izleme."),
        ("HAREKET SENSÖRÜ & SES KAYDI", "Hareket algılandığında telefona anlık bildirim ve senkronize ses kaydı."),
    ]
    build_slide_3_detay(
        detail_img=tray_img,
        title=title,
        pill_text="ÖZGÜN TASARIM & FULL HD",
        detail_cards=detail_cards,
        out_path=OUTPUT_DIR / "3-detay-v6.webp",
    )

    # Slayt 4: Kullanım Alanları & Pratik Kurulum
    steps = [
        ("KARTI TAK", "Uyumlu microSD hafıza kartını iç bölmedeki yuvaya yerleştirin."),
        ("YERLEŞTİR", "Cihazı şarj edip raf, tezgâh veya duvara kolayca konumlandırın."),
        ("CANLI İZLE", "Mobil uygulamadan Wi-Fi ağına bağlanıp 7/24 canlı izleyin."),
    ]
    use_cases = [
        ("EV & SALON", "Raf ve sehpa üzerinde doğal görünümle güvenli izleme."),
        ("OFİS & TOPLANTI", "Çalışma alanları ve koridorlarda dikkat çekmeyen koruma."),
        ("MAĞAZA & İŞ YERİ", "Müşteri ve kasa alanlarında kesintisiz uzaktan takip."),
        ("DUVAR & RAF MONTAJI", "İster duvara monte ister masaüstü esnek kullanım."),
    ]
    build_slide_4_kullanim(
        app_img=shelf_img,
        title=title,
        steps=steps,
        use_cases=use_cases,
        out_path=OUTPUT_DIR / "4-kullanim-v6.webp",
    )

    # Slayt 5: Kapıda Ödeme & Güvence
    build_slide_5_guvence(
        product_img=front_img,
        out_path=OUTPUT_DIR / "5-guvence-v6.webp",
    )

    # data/db.json güncelle
    base_url = "/uploads/products/oda-spreyi-wifi-ip-guvenlik-kamera"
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
