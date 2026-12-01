# -*- coding: utf-8 -*-
"""
Yangın Sensörü Wifi İP Kamera (yangin-sensoru-wifi-ip-kamera)
Kullanıcı tarafından yüklenen yangın/duman sensörü fotoğraflarını
Digi Güvenlik 720x1280 5 slaytlık Türkçe kurumsal WebP setine (v6)
dönüştürür ve data/db.json dosyasını günceller.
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
OUTPUT_DIR = ROOT / "public" / "uploads" / "products" / "yangin-sensoru-wifi-ip-kamera"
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


def tight_white_crop(img: Image.Image, pad: int = 16, thresh: int = 248) -> Image.Image:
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


def prep_studio() -> Image.Image:
    """Görsel 1: Saf beyaz zeminli yangın sensörü + Wi-Fi sinyal dalgaları."""
    im = to_rgb_white(INPUT_DIR / "media_1796155914259_3a9045f0.png")
    return tight_white_crop(im, pad=18)


def prep_ceiling_closeup() -> Image.Image:
    """Görsel 3: Tavan montajlı yangın sensörü yakın çekim (yazısız, temiz)."""
    im = Image.open(INPUT_DIR / "media_1796155941161_e8375f15.jpg").convert("RGB")
    w, h = im.size
    # Tavan dedektörüne odaklı üst-orta kadraj
    return im.crop((int(w * 0.08), 0, int(w * 0.92), int(h * 0.72)))


def prep_ceiling_scene() -> Image.Image:
    """Görsel 3: Tavan montajlı ortam görünümü (yazısız, temiz)."""
    return Image.open(INPUT_DIR / "media_1796155941161_e8375f15.jpg").convert("RGB")


def main() -> None:
    OUTPUT_DIR.mkdir(parents=True, exist_ok=True)

    with open(DB_PATH, "r", encoding="utf-8") as f:
        db = json.load(f)

    product = next((p for p in db["products"] if p.get("slug") == "yangin-sensoru-wifi-ip-kamera"), None)
    if not product:
        raise SystemExit("Ürün data/db.json içinde bulunamadı!")

    title = product["name"]
    category = product["category"]
    sku = product["sku"]

    studio_img = prep_studio()
    closeup_img = prep_ceiling_closeup()
    scene_img = prep_ceiling_scene()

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

    # Slayt 3: Yakın Çekim & Donanım Detayı
    detail_cards = [
        ("GERÇEK YANGIN SENSÖRÜ TASARIMI", "Standart tavan duman dedektörü görünümü ile sıfır dikkat çekme."),
        ("GENİŞ AÇILI TAVAN GÖRÜŞÜ", "Tavan montajıyla tüm odayı tek noktadan Full HD geniş açıyla izler."),
        ("7/24 CANLI İZLEME & BİLDİRİM", "iOS & Android uygulaması üzerinden uzaktan canlı izleme ve hareket uyarısı."),
    ]
    build_slide_3_detay(
        detail_img=closeup_img,
        title=title,
        pill_text="TAVAN TİPİ FULL HD GİZLİ KAMERA",
        detail_cards=detail_cards,
        out_path=OUTPUT_DIR / "3-detay-v6.webp",
    )

    # Slayt 4: Kullanım Alanları & Pratik Kurulum
    steps = [
        ("KARTI TAK", "Uyumlu microSD hafıza kartını dedektör içindeki yuvaya yerleştirin."),
        ("TAVANA MONTE ET", "Cihazı şarj edip tavana veya duvara kolayca sabitleyin."),
        ("CANLI İZLE", "Mobil uygulamadan Wi-Fi ağına bağlanıp her yerden canlı izleyin."),
    ]
    use_cases = [
        ("EV & SALON", "Tavan görünümüne tam uyum sağlayan güvenli izleme."),
        ("OFİS & TOPLANTI", "Çalışma alanlarında dikkat çekmeyen geniş açı koruma."),
        ("DEPO & MAĞAZA", "Stok ve kasa çevresinde 7/24 kesintisiz takip."),
        ("KORİDOR & GİRİŞ", "Giriş-çıkış noktalarında anlık hareket bildirimli kontrol."),
    ]
    build_slide_4_kullanim(
        app_img=scene_img,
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
    base_url = "/uploads/products/yangin-sensoru-wifi-ip-kamera"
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
