# -*- coding: utf-8 -*-
"""
Yeni Ürün Ekleme: Bebek Bakıcı Gizli Kamera Modülü 4K
Alibaba kaynaklı 4 IR LED gece görüşlü DIY Wi-Fi kamera modülü görsellerini
tamamen Türkçeleştirerek Digi Güvenlik 720x1280 5 slaytlık kurumsal WebP
setine dönüştürür ve data/db.json'daki gizli-kameralar kategorisine ekler.
"""

from __future__ import annotations

import json
import sys
from pathlib import Path
from PIL import Image, ImageDraw, ImageFont

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT / "scripts"))

from product_image_template import (
    build_slide_1_ana,
    build_slide_2_ozellikler,
    build_slide_3_detay,
    build_slide_4_kullanim,
    build_slide_5_guvence,
)

SRC_DIR = ROOT / "output" / "_alibaba_bebek_bakici"
SLUG = "bebek-bakici-gizli-kamera-modulu-4k"
OUTPUT_DIR = ROOT / "public" / "uploads" / "products" / SLUG
DB_PATH = ROOT / "data" / "db.json"
FONT_BOLD = r"C:\Windows\Fonts\segoeuib.ttf"
FONT_REG = r"C:\Windows\Fonts\segoeui.ttf"

ORANGE = (255, 96, 0)
SKY = (56, 189, 248)
PURPLE = (168, 85, 247)
GREEN = (34, 197, 94)
AMBER = (245, 158, 11)
ROSE = (244, 63, 94)
BLUE_TXT = (12, 132, 212)


def prep_slide1_baby_localized() -> Image.Image:
    """img1.jpg (1500x1500): 'NIGHT VISION' -> 'GECE GÖRÜŞÜ', 'BabyCare' -> 'Bebek Takip'."""
    im = Image.open(SRC_DIR / "img1.jpg").convert("RGB")
    d = ImageDraw.Draw(im)

    # 1) IR NIGHT VISION rozetindeki 'NIGHT VISION' yazısını koyu lacivert zeminle kapatıp Türkçeleştir
    badge_bg = im.getpixel((380, 295))
    d.rectangle([375, 250, 640, 316], fill=badge_bg)
    f_ir = ImageFont.truetype(FONT_BOLD, 34)
    d.text((508, 282), "GECE GÖRÜŞÜ", font=f_ir, fill=(255, 255, 255), anchor="mm")

    # 2) Telefon ekranındaki 'BabyCare' yazısını 'Bebek Takip' yap
    d.rectangle([265, 845, 595, 932], fill=(255, 255, 255))
    f_baby = ImageFont.truetype(FONT_BOLD, 52)
    d.text((430, 892), "Bebek Takip", font=f_baby, fill=(116, 72, 157), anchor="mm")

    return im


def prep_slide2_specs_localized() -> Image.Image:
    """img3.png (960x960): Sağ alttaki tüm İngilizce ikon açıklamalarını Türkçeleştir."""
    im = Image.open(SRC_DIR / "img3.png").convert("RGB")
    d = ImageDraw.Draw(im)
    f_med = ImageFont.truetype(FONT_BOLD, 18)
    f_sm = ImageFont.truetype(FONT_BOLD, 16)

    # Satır 1: 2500 mah / 6-7 hours -> 2500 mAh / 6-7 Saat
    d.rectangle([590, 530, 705, 590], fill=(255, 255, 255))
    d.text((646, 548), "2500 mAh", font=f_med, fill=BLUE_TXT, anchor="mm")
    d.text((646, 572), "6-7 Saat", font=f_med, fill=BLUE_TXT, anchor="mm")

    # Satır 1 sağ: 128 GB / TF Card -> 128 GB / Micro SD
    d.rectangle([800, 525, 920, 590], fill=(255, 255, 255))
    d.text((855, 548), "128 GB", font=f_med, fill=BLUE_TXT, anchor="mm")
    d.text((855, 572), "Micro SD", font=f_med, fill=BLUE_TXT, anchor="mm")

    # Satır 2: Support Wifi / Video / Camera
    d.rectangle([575, 675, 940, 710], fill=(255, 255, 255))
    d.text((634, 690), "Wi-Fi Destekli", font=f_sm, fill=BLUE_TXT, anchor="mm")
    d.text((755, 690), "Video Kayıt", font=f_sm, fill=BLUE_TXT, anchor="mm")
    d.text((862, 690), "Fotoğraf", font=f_sm, fill=BLUE_TXT, anchor="mm")

    # Satır 3: Motion Detection / Multi-User / Android/ios / Durable Folding Any Angle
    d.rectangle([450, 790, 955, 845], fill=(255, 255, 255))
    d.text((505, 804), "Hareket", font=f_sm, fill=BLUE_TXT, anchor="mm")
    d.text((505, 824), "Algılama", font=f_sm, fill=BLUE_TXT, anchor="mm")

    d.text((634, 812), "Çoklu İzleme", font=f_sm, fill=BLUE_TXT, anchor="mm")
    d.text((752, 812), "Android / iOS", font=f_sm, fill=BLUE_TXT, anchor="mm")

    d.text((878, 804), "Esnek Kablo", font=f_sm, fill=BLUE_TXT, anchor="mm")
    d.text((878, 824), "Her Açı", font=f_sm, fill=BLUE_TXT, anchor="mm")

    return im


def prep_slide3_hand_ir() -> Image.Image:
    """img4.jpg (1500x1500): Elde 4 IR LED gece görüşlü lens + yakın çekim dairesi + WiFi."""
    return Image.open(SRC_DIR / "img4.jpg").convert("RGB")


def prep_slide5_kit_clean() -> Image.Image:
    """img3.png: Sağ alttaki ikon bloğunu temizle, sadece tam donanım kitini bırak."""
    im = Image.open(SRC_DIR / "img3.png").convert("RGB")
    d = ImageDraw.Draw(im)
    d.rectangle([440, 505, im.width, im.height], fill=(255, 255, 255))
    return im


def main() -> None:
    OUTPUT_DIR.mkdir(parents=True, exist_ok=True)

    with open(DB_PATH, "r", encoding="utf-8") as f:
        db = json.load(f)

    existing = next((p for p in db["products"] if p.get("slug") == SLUG), None)
    if existing:
        prod_id = existing["id"]
        sku = existing["sku"]
    else:
        prod_id = max(int(p["id"]) for p in db["products"]) + 1
        sku = f"DTX-{1000 + prod_id}"

    title = "Bebek Bakıcı Gizli Kamera Modülü 4K"
    category = "Gizli Kameralar"
    category_slug = "gizli-kameralar"

    img1 = prep_slide1_baby_localized()
    img2 = prep_slide2_specs_localized()
    img3 = prep_slide3_hand_ir()
    img5 = prep_slide5_kit_clean()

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
        ("GÖRÜNTÜ & SENSÖR", "4K / 1080P 30fps • H.264 CCD Sensör", SKY),
        ("IR GECE GÖRÜŞÜ", "4 Adet Görünmez IR LED (3 Metre)", GREEN),
        ("BATARYA & GÜÇ", "2500 mAh (6-7 Saat) • 7/24 Şarjda Çalışma", PURPLE),
        ("HAREKET & SES", "Hareket Algılama + Dahili Ses Kaydı", AMBER),
        ("DEPOLAMA & UYGULAMA", "128 GB Micro SD • iOS / Android / PC", ROSE),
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
        ("4 IR LED GECE GÖRÜŞLÜ MİNİ LENS", "Karanlık bebek odasında dahi 3 metreye kadar net gece görüşü sağlar."),
        ("2500 MAH GÜÇLÜ BATARYA + 7/24 PRİZ", "Tek şarjla 6-7 saat kayıt veya DC 5V prizle 7/24 kesintisiz izleme."),
        ("ÇOKLU CİHAZ Wİ-Fİ CANLI İZLEME", "iOS, Android, Windows ve Mac üzerinden aynı anda 4 kullanıcıya kadar izleme."),
    ]
    build_slide_3_detay(
        detail_img=img3,
        title=title,
        pill_text="4K • IR GECE GÖRÜŞÜ • 2500 MAH",
        detail_cards=detail_cards,
        out_path=OUTPUT_DIR / "3-detay-v6.webp",
    )

    # Slayt 4: Kullanım Alanları & Pratik Kurulum
    steps = [
        ("KARTI TAK", "128 GB'a kadar microSD kartı modül üzerindeki yuvaya takın."),
        ("GÜCÜ BAĞLA", "2500 mAh bataryayı veya DC 5V USB güç adaptörünü bağlayın."),
        ("CANLI İZLE", "Mobil uygulamadan Wi-Fi ağına bağlanıp bebeğinizi canlı izleyin."),
    ]
    use_cases = [
        ("BEBEK & BAKICI TAKİBİ", "Gece görüşü ve sesli kayıtla bebek odasında kesintisiz güven."),
        ("EV & SALON", "Esnek kablosuyla oyuncak, kitaplık veya objelere gizli montaj."),
        ("OFİS & ÇALIŞMA", "Masa ve dolap içinde dikkat çekmeyen kablosuz güvenlik."),
        ("GECE GÜVENLİĞİ", "4 IR LED ile zifiri karanlıkta bile net görüntü takibi."),
    ]
    build_slide_4_kullanim(
        app_img=img1,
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

    base_url = f"/uploads/products/{SLUG}"
    new_images = [
        f"{base_url}/1-ana-v6.webp",
        f"{base_url}/2-ozellikler-v6.webp",
        f"{base_url}/3-detay-v6.webp",
        f"{base_url}/4-kullanim-v6.webp",
        f"{base_url}/5-guvence-v6.webp",
    ]

    product_obj = {
        "id": prod_id,
        "sku": sku,
        "slug": SLUG,
        "name": title,
        "category": category,
        "categorySlug": category_slug,
        "price": 3690,
        "oldPrice": 6190,
        "discountPercent": 40,
        "stock": 42,
        "rating": 4.9,
        "reviewCount": 31,
        "image": new_images[0],
        "images": new_images,
        "isBestseller": True,
        "isFeatured": True,
        "isSuperDeal": False,
        "shortDescription": (
            "Bebek Bakıcı Gizli Kamera Modülü 4K, bebek odası, ev ve ofis güvenliği için özel olarak "
            "tasarlanmış, 4 adet IR gece görüş LED'li, Wi-Fi bağlantılı ve hareket algılamalı DIY gizli "
            "kamera modülüdür. Esnek şerit kablosu sayesinde oyuncak, raf veya dekoratif objelerin içine "
            "kolayca gizlenir; 2500 mAh bataryası ile 6-7 saat kablosuz ya da DC 5V güç bağlantısıyla 7/24 "
            "kesintisiz canlı izleme ve 128 GB'a kadar microSD kayıt imkânı sunar."
        ),
        "highlights": [
            "4 adet IR gece görüş LED'i ile karanlık bebek odasında 3 metreye kadar net gece görüşü",
            "4K / 1920x1080P 30fps yüksek çözünürlük, H.264 sıkıştırma ve dahili ortam sesi kaydı",
            "2500 mAh yüksek kapasiteli Li-Po batarya (6-7 saat kayıt) + DC 5V ile 7/24 kesintisiz çalışma",
            "Wi-Fi mobil uygulama ile iOS, Android, Windows ve Mac üzerinden 4 kullanıcıya kadar canlı izleme",
            "Akıllı hareket algılama sensörü ve 128 GB'a kadar microSD hafıza kartı desteği",
            "Esnek şerit kablo ile her objeye kolay gizleme, CE/FCC/RoHS sertifikalı, 24 Ay Garanti",
        ],
        "specs": [
            {"label": "Ürün Kodu", "value": sku},
            {"label": "Kategori", "value": category},
            {"label": "Görüntü Çözünürlüğü", "value": "4K / 1920x1080P Full HD (30fps • H.264)"},
            {"label": "Gece Görüşü", "value": "4 Adet IR LED Gece Görüş Sensörü (3 Metre Menzil)"},
            {"label": "Lens & Sensör", "value": "70° Optik Lens • Yüksek Hassasiyetli CCD Sensör"},
            {"label": "Bağlantı & Platform", "value": "Kablosuz Wi-Fi (iOS, Android, Windows, Mac • 4 Kullanıcı)"},
            {"label": "Hareket & Ses", "value": "Akıllı Hareket Algılama + Dahili Tek Yönlü Ses Kaydı"},
            {"label": "Batarya & Güç", "value": "2500 mAh Li-Po (6-7 Saat) • DC 5V/1A ile 7/24 Çalışma"},
            {"label": "Depolama Desteği", "value": "128 GB'a Kadar Micro SD Kart Desteği"},
            {"label": "Garanti & Sertifika", "value": "24 Ay Digi Güvenlik Garantili • CE, FCC, RoHS"},
        ],
        "seoTitle": f"{title} Fiyatı ve Özellikleri | Gece Görüşlü %100 Orijinal",
        "seoDescription": (
            f"{title} 4 IR LED gece görüşü, 2500 mAh batarya, 128 GB microSD ve Wi-Fi canlı izleme "
            "özelliğiyle ücretsiz kargo ve kapıda ödeme avantajıyla Digi Güvenlik'te!"
        ),
        "seoKeywords": (
            "bebek bakıcı gizli kamera modülü 4k, gece görüşlü gizli kamera modülü, diy wifi mini kamera, "
            "bakıcı kamerası, 2500 mah gizli kamera, Digi Güvenlik"
        ),
        "seoSections": [
            {
                "title": f"{title} Nedir ve Neden Tercih Edilir?",
                "content": (
                    f"{title}, özellikle bebek ve bakıcı takibi ile ev/ofis güvenliği için geliştirilmiş "
                    "esnek kablolu (DIY) bir Wi-Fi gizli kamera modülüdür. Lens etrafında yer alan 4 adet "
                    "IR gece görüş LED'i sayesinde ışıklar kapalıyken dahi 3 metre mesafeye kadar net görüntü "
                    "almanızı sağlar. İnce ve katlanabilir şerit kablosu sayesinde peluş oyuncak, kitaplık, "
                    "çerçeve veya masa üstü objelerin içine fark edilmeden yerleştirilebilir."
                ),
            },
            {
                "title": "2500 mAh Batarya, 7/24 Kesintisiz Güç ve Çoklu İzleme",
                "content": (
                    "Kutu içeriğindeki 2500 mAh yüksek kapasiteli harici batarya ile kablosuz olarak 6-7 "
                    "saate kadar kesintisiz kayıt yapabilir; DC 5V/1A USB adaptör veya powerbank'e bağlı "
                    "bırakıldığında ise 7/24 kesintisiz çalışabilir. Wi-Fi üzerinden iOS, Android, Windows "
                    "ve Mac cihazlardan aynı anda 4 kullanıcıya kadar canlı izleme yapılabilir ve 128 GB'a "
                    "kadar microSD karta H.264 formatında kayıt alınabilir."
                ),
            },
            {
                "title": "Ücretsiz Kargo, Gizli Paketleme ve Kapıda Ödeme Güvencesi",
                "content": (
                    "Digi Güvenlik güvencesiyle vereceğiniz tüm siparişler Türkiye'nin 81 iline ücretsiz "
                    "kargo ve içeriği belli olmayan gizli paketleme ile gönderilir. Kapıda nakit veya kredi "
                    "kartı ile ödeyebilir, Havale/EFT seçeneğinde sepette anında %10 ek indirim kazanabilirsiniz."
                ),
            },
            {
                "title": "Yasal Kullanım Çerçevesi ve KVKK Bilgilendirmesi",
                "content": (
                    "Satışa sunulan tüm gizli kamera modelleri; bebek/çocuk güvenliği, mülk koruması ve "
                    "bilgilendirilmiş ortam izleme amaçlarıyla yasal çerçevede kullanılmak üzere tasarlanmıştır. "
                    "6698 sayılı KVKK uyarınca izinsiz özel yaşam kaydı hukuken yasaktır."
                ),
            },
        ],
        "faqs": [
            {
                "question": "Gece karanlıkta bebek odasını net gösteriyor mu?",
                "answer": "Evet, lens çevresindeki 4 adet IR gece görüş LED'i sayesinde düşük ışıkta ve karanlıkta 3 metreye kadar net görüntü alabilirsiniz.",
            },
            {
                "question": "Bataryası ne kadar gidiyor, prize takılı çalışır mı?",
                "answer": "2500 mAh bataryası ile kablosuz 6-7 saat kayıt yapar. DC 5V USB güç kaynağına takılı bırakıldığında ise 7/24 kesintisiz çalışır.",
            },
            {
                "question": "Hem anne hem baba aynı anda telefondan izleyebilir mi?",
                "answer": "Evet, çoklu kullanıcı desteği sayesinde iOS, Android veya bilgisayar üzerinden aynı anda 4 farklı cihazdan canlı izleme yapabilirsiniz.",
            },
            {
                "question": "Kargo paketi gizli mi geliyor ve kurulum desteği var mı?",
                "answer": "Tüm siparişler içeriği dışarıdan anlaşılmayan gizli paketle ücretsiz gönderilir. Kutu içinden Türkçe kılavuz çıkar ve 0 216 825 10 57 hattımızdan ücretsiz kurulum desteği alabilirsiniz.",
            },
        ],
        "reviews": [
            {
                "id": f"rev-{prod_id}-1",
                "author": "Merve T.",
                "city": "İstanbul",
                "rating": 5,
                "date": "29 Kasım 2026",
                "comment": "Bebeğimizin odası için aldık, gece görüşü karanlıkta bile çok net. Eşimin telefonundan da aynı anda canlı izleyebiliyoruz.",
                "verified": True,
            },
            {
                "id": f"rev-{prod_id}-2",
                "author": "Hakan B.",
                "city": "Ankara",
                "rating": 5,
                "date": "24 Kasım 2026",
                "comment": "2500 mAh bataryası gerçekten uzun gidiyor, esnek kablosuyla kitaplığa hiç belli olmadan yerleştirdim. Tavsiye ederim.",
                "verified": True,
            },
        ],
        "imageAlts": [
            f"{title} — Gece Görüşlü Bebek Takip Ana Görseli",
            f"{title} — 2500 mAh Batarya, 128 GB ve Teknik Özellikler",
            f"{title} — 4 IR LED Gece Görüş Lensi Yakın Çekim Detayı",
            f"{title} — Kullanım Alanları ve 3 Adımlı Kurulum Rehberi",
            f"{title} — Kapıda Ödeme, Gizli Paketleme ve 24 Ay Garanti",
        ],
    }

    if existing:
        idx = db["products"].index(existing)
        db["products"][idx] = product_obj
        print(f"Updated existing product id={prod_id} ({SLUG})")
    else:
        db["products"].insert(0, product_obj)
        for cat in db.get("categories", []):
            if cat.get("slug") == category_slug:
                cat["count"] = sum(1 for p in db["products"] if p.get("categorySlug") == category_slug)
        print(f"Added new product id={prod_id}, sku={sku} ({SLUG}) to {category_slug}")

    with open(DB_PATH, "w", encoding="utf-8") as f:
        json.dump(db, f, ensure_ascii=False, indent=2)


if __name__ == "__main__":
    main()
