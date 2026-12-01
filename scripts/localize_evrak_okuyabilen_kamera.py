# -*- coding: utf-8 -*-
"""
Evrak Okuyabilen Wifi Modül Kamera (evrak-okuyabilen-wifi-modul-kamera)
Kullanıcı tarafından yüklenen ürün fotoğraflarını İngilizce yazılardan ve
ekran görüntüsü ikonlarından temizleyerek Digi Güvenlik 720x1280 5 slaytlık
Türkçe kurumsal WebP setini (v6) oluşturur ve data/db.json dosyasını günceller.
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
OUTPUT_DIR = ROOT / "public" / "uploads" / "products" / "evrak-okuyabilen-wifi-modul-kamera"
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


def tight_white_crop(img: Image.Image, pad: int = 12, thresh: int = 246) -> Image.Image:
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
    """Görsel 2 (temiz stüdyo modül + parmak lens dairesi): sağ üstteki ufak toz noktalarını temizle."""
    im = to_rgb_white(INPUT_DIR / "media_1796155729692_1e68dd6c.png")
    d = ImageDraw.Draw(im)
    # Sağ üst boşluktaki silik kalıntıları beyazla temizle (x: 175..324, y: 0..205)
    d.rectangle([175, 0, im.width, 205], fill=(255, 255, 255))
    # Alt kenardaki ince gri çizgiyi kırp
    im = im.crop((0, 0, im.width, im.height - 8))
    return tight_white_crop(im, pad=12)


def prep_slide2_turkish_infographic() -> Image.Image:
    """Görsel 3 (zaten Türkçe: GENİŞ AÇI KAMERA / Wi Fi / 1080p FULLHD / 300 Dakika / 128GB)."""
    return to_rgb_white(INPUT_DIR / "media_1796155735937_c7fd986d.jpg")


def prep_slide3_hand_detail() -> Image.Image:
    """Görsel 5 (elde tutulan esnek lens + modül + batarya): üst/sağ ikonları ve alt Google Lens / 500x rozetlerini temizle."""
    im = to_rgb_white(INPUT_DIR / "media_1796155758550_eaf1d58d.jpg")
    w, h = im.size  # 551x542
    d = ImageDraw.Draw(im)
    # Sol kenar siyah şeridini temizle
    d.rectangle([0, 0, 10, h], fill=(255, 255, 255))
    # Üstteki 4K / WiFi / Google Play / App Store / telefon şeridini temizle (y: 0..118)
    d.rectangle([0, 0, w, 118], fill=(255, 255, 255))
    # Sağdaki WiFi ve 4K ULTRAHD rozetlerini temizle (x: 405..w, y: 110..275)
    d.rectangle([405, 110, w, 275], fill=(255, 255, 255))
    # Sol alt Google Lens ikonunu temizle
    d.rectangle([0, h - 65, 55, h], fill=(255, 255, 255))
    # Sağ alt "500 x" rozetini ve en alttaki ince siyah kenar çizgisini temizle
    d.rectangle([w - 60, h - 40, w, h], fill=(255, 255, 255))
    im = im.crop((0, 0, w, h - 6))
    return tight_white_crop(im, pad=12)


def prep_slide4_live_view() -> Image.Image:
    """Görsel 4 (4 ekranlı canlı telefon + mavi lens yakın çekim + modül): alttaki İngilizce ikonları temizle."""
    im = to_rgb_white(INPUT_DIR / "media_1796155743996_c202affb.png")
    w, h = im.size  # 367x363
    d = ImageDraw.Draw(im)
    # Sol alttaki İngilizce ikonları (HD1080P / Motion Detection / 24 hours loop recording) temizle
    d.rectangle([0, 275, 165, h], fill=(255, 255, 255))
    # Sol üstteki HD 1080P / WIFI ikonlarını da temizleyip sadece temiz telefon + modül bırak
    d.rectangle([0, 0, 130, 145], fill=(255, 255, 255))
    return tight_white_crop(im, pad=10)


def main() -> None:
    OUTPUT_DIR.mkdir(parents=True, exist_ok=True)

    with open(DB_PATH, "r", encoding="utf-8") as f:
        db = json.load(f)

    product = next((p for p in db["products"] if p.get("slug") == "evrak-okuyabilen-wifi-modul-kamera"), None)
    if not product:
        raise SystemExit("Ürün data/db.json içinde bulunamadı!")

    title = product["name"]
    category = product["category"]
    sku = product["sku"]

    img1 = prep_slide1_studio()
    img2 = prep_slide2_turkish_infographic()
    img3 = prep_slide3_hand_detail()
    img4 = prep_slide4_live_view()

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
        ("YÜKSEK NETLİK", "1080P Full HD / 4K Evrak ve Yazı Okuma Netliği", GREEN),
        ("BAĞLANTI TİPİ", "Kablosuz Wi-Fi (iOS & Android Canlı İzleme)", PURPLE),
        ("HAREKET ALGILAMA", "Akıllı Mobil Bildirim ve Otomatik Kayıt", AMBER),
        ("DEPOLAMA DESTEĞİ", "128GB Micro SD Kart Desteği (Döngüsel Kayıt)", ROSE),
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
        ("EVRAK & YAZI OKUYAN LENS", "Yüksek netlikli optik sensör ile yakın mesafede belge ve yazıları net okur."),
        ("20 CM ESNEK ŞERİT KABLO", "Ultra ince şerit kablo ve mini lens ucuyla her ortama kolay gizleme."),
        ("UZAKTAN 7/24 CANLI İZLEME", "iOS & Android mobil uygulama üzerinden mesafe sınırı olmadan canlı izleme."),
    ]
    build_slide_3_detay(
        detail_img=img3,
        title=title,
        pill_text="EVRAK OKUYAN FULL HD LENS",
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
        ("OFİS & EVRAK TAKİP", "Çalışma masası ve belge kontrolünde üstün netlik."),
        ("EV & SALON", "Ev ortamında görünmez modül yapısı ile güvenli izleme."),
        ("DEPO & MAĞAZA", "Stok ve kasa çevresinde kesintisiz uzaktan takip."),
        ("ÖZEL ENTEGRASYON", "Esnek kablosuyla dekoratif objelere kolay gizleme."),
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
        product_img=img1,
        out_path=OUTPUT_DIR / "5-guvence-v6.webp",
    )

    # data/db.json güncelle
    base_url = "/uploads/products/evrak-okuyabilen-wifi-modul-kamera"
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
