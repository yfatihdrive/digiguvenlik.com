# -*- coding: utf-8 -*-
"""
Buat Kapağı Gizli Kamera WiFi Full HD (buat-kapagi-gizli-kamera-wifi-full-hd)
Kullanıcı tarafından yüklenen 5 adet buat kapağı fotoğrafını (Google Lens ve
ekran görüntüsü kenar izlerini temizleyerek) Digi Güvenlik 720x1280 5 slaytlık
Türkçe kurumsal WebP setine (v6) dönüştürür ve data/db.json dosyasını günceller.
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
OUTPUT_DIR = ROOT / "public" / "uploads" / "products" / "buat-kapagi-gizli-kamera-wifi-full-hd"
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


def prep_main() -> Image.Image:
    return tight_white_crop(to_rgb_white(INPUT_DIR / "media_1796157178989_be2b4ddb.png"), pad=14)


def prep_three_angles() -> Image.Image:
    """3 açılı kolaj: sol alt Google Lens ikonunu ve sağ alt '400' rozetini sil."""
    im = to_rgb_white(INPUT_DIR / "media_1796157164554_3b964264.png")
    w, h = im.size
    d = ImageDraw.Draw(im)
    d.rectangle([0, h - 62, 24, h], fill=(255, 255, 255))
    d.rectangle([w - 30, h - 30, w, h], fill=(255, 255, 255))
    return tight_white_crop(im, pad=10)


def prep_hand() -> Image.Image:
    return to_rgb_white(INPUT_DIR / "media_1796157169467_5bcac9fe.jpg")


def prep_profile() -> Image.Image:
    im = to_rgb_white(INPUT_DIR / "media_1796157188397_e7bfb4ff.png")
    # En üstteki 4px ince koyu kenarı kırp
    im = im.crop((0, 4, im.width, im.height))
    return tight_white_crop(im, pad=12)


def prep_angled() -> Image.Image:
    im = to_rgb_white(INPUT_DIR / "media_1796157159230_9205d241.png")
    # Sol kenardaki koyu şeridi kırp
    im = im.crop((8, 0, im.width, im.height))
    return tight_white_crop(im, pad=12)


def main() -> None:
    OUTPUT_DIR.mkdir(parents=True, exist_ok=True)

    with open(DB_PATH, "r", encoding="utf-8") as f:
        db = json.load(f)

    product = next((p for p in db["products"] if p.get("slug") == "buat-kapagi-gizli-kamera-wifi-full-hd"), None)
    if not product:
        raise SystemExit("Ürün data/db.json içinde bulunamadı!")

    title = product["name"]
    category = product["category"]
    sku = product["sku"]

    main_img = prep_main()
    angles_img = prep_three_angles()
    hand_img = prep_hand()
    profile_img = prep_profile()
    angled_img = prep_angled()

    # Slayt 1: Ana Vitrin Kartı
    build_slide_1_ana(
        product_img=main_img,
        category_badge=category,
        title=title,
        out_path=OUTPUT_DIR / "1-ana-v6.webp",
    )

    # Slayt 2: Teknik Özellikler İnfografik
    features = [
        ("ÜRÜN KODU", sku, ORANGE),
        ("FORM FAKTÖRÜ", "Standart Sıva Altı Buat Kapağı", SKY),
        ("ÇÖZÜNÜRLÜK", "Full HD 1080P Sesli Video Kaydı", GREEN),
        ("BAĞLANTI TİPİ", "Wi-Fi P2P Canlı Uzaktan İzleme", PURPLE),
        ("GÜÇ BESLEMESİ", "220V Elektrik Hattı (7/24 Kesintisiz)", AMBER),
        ("HAFIZA DESTEĞİ", "128 GB'a Kadar microSD Kart Desteği", ROSE),
    ]
    build_slide_2_ozellikler(
        showcase_img=angles_img,
        top_label="TEKNİK ÖZELLİKLER",
        title=title,
        features=features,
        out_path=OUTPUT_DIR / "2-ozellikler-v6.webp",
    )

    # Slayt 3: Yakın Çekim & Donanım Detayı
    detail_cards = [
        ("STANDART BUAT KAPAĞI TASARIMI", "Her bina ve ofis duvarında bulunan beyaz yuvarlak buat kapağı görünümü."),
        ("GENİŞ TAVAN ALTI GÖRÜŞ AÇISI", "Tavana yakın konumu sayesinde odanın tamamını tek noktadan izler."),
        ("7/24 KESİNTİSİZ 220V ÇALIŞMA", "Buat içindeki 220V elektrik hattına bağlanarak şarjsız kesintisiz kayıt."),
    ]
    build_slide_3_detay(
        detail_img=hand_img,
        title=title,
        pill_text="STANDART BUAT & FULL HD Wİ-Fİ",
        detail_cards=detail_cards,
        out_path=OUTPUT_DIR / "3-detay-v6.webp",
    )

    # Slayt 4: Kullanım Alanları & Pratik Kurulum
    steps = [
        ("KARTI TAK", "128 GB'a kadar microSD kartı kapak arkasındaki yuvaya takın."),
        ("MONTE ET", "220V bağlantıyı yapıp buat yuvasına tırnaklarıyla oturtun."),
        ("CANLI İZLE", "iOS & Android uygulamadan Wi-Fi ağına bağlanıp 7/24 izleyin."),
    ]
    use_cases = [
        ("EV & SALON", "Duvar üstü buat yuvasında sıfır dikkat çeken güvenli izleme."),
        ("OFİS & TOPLANTI", "Çalışma alanlarında tüm odayı gören geniş açılı koruma."),
        ("DEPO & MAĞAZA", "Stok ve kasa çevresinde 7/24 kesintisiz uzaktan takip."),
        ("KORİDOR & GİRİŞ", "Giriş-çıkış noktalarında anlık hareket bildirimli kontrol."),
    ]
    build_slide_4_kullanim(
        app_img=profile_img,
        title=title,
        steps=steps,
        use_cases=use_cases,
        out_path=OUTPUT_DIR / "4-kullanim-v6.webp",
    )

    # Slayt 5: Kapıda Ödeme & Güvence
    build_slide_5_guvence(
        product_img=angled_img,
        out_path=OUTPUT_DIR / "5-guvence-v6.webp",
    )

    # data/db.json güncelle
    base_url = "/uploads/products/buat-kapagi-gizli-kamera-wifi-full-hd"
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
