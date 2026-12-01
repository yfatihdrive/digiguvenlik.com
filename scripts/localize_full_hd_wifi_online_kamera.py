# -*- coding: utf-8 -*-
"""
Full HD Wifi Gizli Online Kamera (full-hd-wifi-gizli-online-kamera)
Kullanıcı tarafından yüklenen 2 ürün fotoğrafını Digi Güvenlik 720x1280
5 slaytlık Türkçe kurumsal WebP şablonuna dönüştürür ve data/db.json dosyasını günceller.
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
OUTPUT_DIR = ROOT / "public" / "uploads" / "products" / "full-hd-wifi-guvenlik-online-kamera"
DB_PATH = ROOT / "data" / "db.json"

ORANGE = (255, 96, 0)
SKY = (56, 189, 248)
PURPLE = (168, 85, 247)
GREEN = (34, 197, 94)
AMBER = (245, 158, 11)
ROSE = (244, 63, 94)


def tight_white_crop(img: Image.Image, pad: int = 14, thresh: int = 246) -> Image.Image:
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


def prep_studio() -> Image.Image:
    im = Image.open(INPUT_DIR / "media_1796155363243_72b80b6d.jpg").convert("RGB")
    return tight_white_crop(im, pad=16)


def prep_desk_closeup() -> Image.Image:
    """Masa üstü yakın çekim fotoğrafını modüle odaklanacak şekilde kırpar."""
    im = Image.open(INPUT_DIR / "media_1796155368839_1f026f7b.jpg").convert("RGB")
    w, h = im.size
    # Dikey fotoğrafta modül orta-alt bölgede; üst boşluğu biraz kırparak daha dolgun kadraj oluştur
    top = int(h * 0.16)
    bot = int(h * 0.86)
    return im.crop((0, top, w, bot))


def main() -> None:
    OUTPUT_DIR.mkdir(parents=True, exist_ok=True)

    with open(DB_PATH, "r", encoding="utf-8") as f:
        db = json.load(f)

    product = next((p for p in db["products"] if p.get("slug") == "full-hd-wifi-gizli-online-kamera"), None)
    if not product:
        raise SystemExit("Ürün data/db.json içinde bulunamadı!")

    title = product["name"]
    category = product["category"]
    sku = product["sku"]

    studio_img = prep_studio()
    desk_img = prep_desk_closeup()

    # Slayt 1: Ana Vitrin Kartı
    build_slide_1_ana(
        product_img=studio_img,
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
        showcase_img=studio_img,
        top_label="TEKNİK ÖZELLİKLER",
        title=title,
        features=features,
        out_path=OUTPUT_DIR / "2-ozellikler-v6.webp",
    )

    # Slayt 3: Yakın Çekim & Donanım Detayı (masa üstü yakın çekim)
    detail_cards = [
        ("GENİŞ AÇILI FULL HD LENS", "Esnek şerit kablolu ultra küçük mercek ile her ortama gizli kurulum."),
        ("7/24 ONLİNE CANLI İZLEME", "iOS & Android uygulaması üzerinden mesafe sınırı olmadan anlık izleme."),
        ("HAREKET SENSÖRÜ & SES", "Şüpheli harekette telefona anlık bildirim ve senkronize ses kaydı."),
    ]
    build_slide_3_detay(
        detail_img=desk_img,
        title=title,
        pill_text="FULL HD LENS & Wİ-Fİ ONLİNE",
        detail_cards=detail_cards,
        out_path=OUTPUT_DIR / "3-detay-v6.webp",
    )

    # Slayt 4: Kullanım Alanları & Pratik Kurulum (stüdyo + telefon canlı ekran)
    steps = [
        ("KARTI TAK", "Uyumlu microSD hafıza kartını modül üzerindeki yuvaya yerleştirin."),
        ("GÜCÜ AÇ", "Harici batarya veya USB güç bağlantısını modüle bağlayın."),
        ("ONLİNE İZLE", "Mobil uygulamadan Wi-Fi ağına bağlanıp her yerden canlı izleyin."),
    ]
    use_cases = [
        ("EV & SALON", "Ev ortamında görünmez modül yapısı ile güvenli izleme."),
        ("OFİS & ÇALIŞMA", "Masa ve çalışma odasında dikkat çekmeyen koruma."),
        ("DEPO & MAĞAZA", "Stok ve kasa çevresinde kesintisiz uzaktan takip."),
        ("ÖZEL ENTEGRASYON", "Esnek kablosuyla dilediğiniz objenin içine kolay montaj."),
    ]
    build_slide_4_kullanim(
        app_img=studio_img,
        title=title,
        steps=steps,
        use_cases=use_cases,
        out_path=OUTPUT_DIR / "4-kullanim-v6.webp",
    )

    # Slayt 5: Kapıda Ödeme & Güvence
    build_slide_5_guvence(
        product_img=studio_img,
        out_path=OUTPUT_DIR / "5-guvence-v6.webp",
    )

    # data/db.json güncelle
    base_url = "/uploads/products/full-hd-wifi-guvenlik-online-kamera"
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
