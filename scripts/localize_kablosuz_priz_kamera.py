# -*- coding: utf-8 -*-
"""
Kablosuz Priz Wifi İP Gizli Kamera (kablosuz-priz-wifi-ip-gizli-kamera)
Kullanıcı tarafından yüklenen Türk tipi topraklı priz görselindeki VİKO logosunu
çerçeve dokusunu bozmadan temizler ve Digi Güvenlik 720x1280 5 slaytlık Türkçe
kurumsal WebP setini (v7) oluşturarak data/db.json dosyasını günceller.
"""

from __future__ import annotations

import json
import sys
from pathlib import Path
from PIL import Image, ImageFilter

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT / "scripts"))

from product_image_template import (
    build_slide_1_ana,
    build_slide_2_ozellikler,
    build_slide_3_detay,
    build_slide_4_kullanim,
    build_slide_5_guvence,
)

INPUT_FILE = Path(
    r"C:/Users/Monster/.gemini/antigravity/brain/95a38fed-7f51-4519-b40f-316fb1af423f/.user_uploaded/media_1796155578490_abb3bdf1.png"
)
OUTPUT_DIR = ROOT / "public" / "uploads" / "products" / "kablosuz-priz-wifi-ip-guvenlik-kamera"
DB_PATH = ROOT / "data" / "db.json"

ORANGE = (255, 96, 0)
SKY = (56, 189, 248)
PURPLE = (168, 85, 247)
GREEN = (34, 197, 94)
AMBER = (245, 158, 11)
ROSE = (244, 63, 94)


def clean_viko_and_crop() -> Image.Image:
    """VİKO logosunu aynı yatay banttan temiz plastik doku kopyalayarak siler ve sıkı kırpar."""
    raw = Image.open(INPUT_FILE).convert("RGBA")
    bg = Image.new("RGBA", raw.size, (255, 255, 255, 255))
    im = Image.alpha_composite(bg, raw).convert("RGB")
    w, h = im.size  # 424x600

    # VİKO logosu sağ alt çerçevede (~ x: 290..360, y: 448..478).
    # Aynı y bandında sol alt çerçeveden (x: 65..155) temiz doku alıp yumuşak maske ile yapıştır.
    y0, y1 = int(h * 0.72), int(h * 0.82)
    dst_x0, dst_x1 = int(w * 0.67), int(w * 0.88)
    patch_w = dst_x1 - dst_x0
    src_x0 = int(w * 0.14)
    clean_patch = im.crop((src_x0, y0, src_x0 + patch_w, y1))

    # Yumuşak kenarlı maske ile sıfır dikişli geçiş
    mask = Image.new("L", clean_patch.size, 0)
    inner = Image.new("L", (patch_w - 8, (y1 - y0) - 8), 255)
    mask.paste(inner, (4, 4))
    mask = mask.filter(ImageFilter.GaussianBlur(radius=3))
    im.paste(clean_patch, (dst_x0, y0), mask)

    # Üst/alt saf beyaz boşlukları kırp (priz karesi yaklaşık y: 90..510)
    gray = im.convert("L")
    bbox = gray.point(lambda p: 255 if p < 252 else 0).getbbox()
    if bbox:
        pad = 12
        im = im.crop((
            max(0, bbox[0] - pad),
            max(0, bbox[1] - pad),
            min(w, bbox[2] + pad),
            min(h, bbox[3] + pad),
        ))
    return im


def make_closeup_crop(clean_img: Image.Image) -> Image.Image:
    """Slayt 3 için priz merkezine hafif yakın çekim."""
    w, h = clean_img.size
    m = int(w * 0.08)
    return clean_img.crop((m, m, w - m, h - m))


def main() -> None:
    OUTPUT_DIR.mkdir(parents=True, exist_ok=True)

    with open(DB_PATH, "r", encoding="utf-8") as f:
        db = json.load(f)

    product = next((p for p in db["products"] if p.get("slug") == "kablosuz-priz-wifi-ip-gizli-kamera"), None)
    if not product:
        raise SystemExit("Ürün data/db.json içinde bulunamadı!")

    title = product["name"]
    category = product["category"]
    sku = product["sku"]

    clean_img = clean_viko_and_crop()
    closeup_img = make_closeup_crop(clean_img)

    # Slayt 1: Ana Vitrin Kartı
    build_slide_1_ana(
        product_img=clean_img,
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
        ("GÜÇ & DEPOLAMA", "220V Kesintisiz Çalışma + Micro SD Destekli", ROSE),
    ]
    build_slide_2_ozellikler(
        showcase_img=clean_img,
        top_label="TEKNİK ÖZELLİKLER",
        title=title,
        features=features,
        out_path=OUTPUT_DIR / "2-ozellikler-v7.webp",
    )

    # Slayt 3: Yakın Çekim & Donanım Detayı
    detail_cards = [
        ("GERÇEK DUVAR PRİZİ GÖRÜNÜMÜ", "Standart topraklı duvar prizi tasarımı ile her ortamda doğal görünüm."),
        ("7/24 KESİNTİSİZ ÇALIŞMA", "220V şebeke elektriği desteğiyle şarj derdi olmadan kesintisiz kayıt."),
        ("UZAKTAN CANLI İZLEME & BİLDİRİM", "iOS & Android uygulaması üzerinden canlı izleme ve hareket bildirimi."),
    ]
    build_slide_3_detay(
        detail_img=closeup_img,
        title=title,
        pill_text="ÖZGÜN TASARIM & FULL HD",
        detail_cards=detail_cards,
        out_path=OUTPUT_DIR / "3-detay-v7.webp",
    )

    # Slayt 4: Kullanım Alanları & Pratik Kurulum
    steps = [
        ("KARTI TAK", "Uyumlu microSD hafıza kartını gizli yuvaya yerleştirin."),
        ("MONTAJ YAP", "Standart duvar prizi yerine monte edip 220V bağlantısını yapın."),
        ("CANLI İZLE", "Mobil uygulamadan Wi-Fi ağına bağlanıp 7/24 canlı izleyin."),
    ]
    use_cases = [
        ("EV & SALON", "Ev ortamında doğal duvar prizi görünümüyle güvenli izleme."),
        ("OFİS & ÇALIŞMA", "Masa ve çalışma odasında dikkat çekmeyen koruma."),
        ("DEPO & MAĞAZA", "Stok ve kasa çevresinde 7/24 kesintisiz takip."),
        ("GÜNLÜK GÜVENLİK", "Her mekânda pratik ve güvenilir uzaktan kontrol."),
    ]
    build_slide_4_kullanim(
        app_img=clean_img,
        title=title,
        steps=steps,
        use_cases=use_cases,
        out_path=OUTPUT_DIR / "4-kullanim-v7.webp",
    )

    # Slayt 5: Kapıda Ödeme & Güvence
    build_slide_5_guvence(
        product_img=clean_img,
        out_path=OUTPUT_DIR / "5-guvence-v7.webp",
    )

    # data/db.json güncelle
    base_url = "/uploads/products/kablosuz-priz-wifi-ip-guvenlik-kamera"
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
