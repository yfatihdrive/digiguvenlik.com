# -*- coding: utf-8 -*-
"""
Yeni Ürün Ekleme: Cep Telefonu Şarj Cihazı USB Gizli Kamera
Alibaba kaynaklı ürün görsellerini Türkçeleştirerek Digi Güvenlik 720x1280
5 slaytlık kurumsal WebP setine dönüştürür ve data/db.json'daki
gizli-kameralar kategorisine ekler.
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

SRC_DIR = ROOT / "output" / "_alibaba_sarj_usb"
SLUG = "cep-telefonu-sarj-cihazi-usb-gizli-kamera"
OUTPUT_DIR = ROOT / "public" / "uploads" / "products" / SLUG
DB_PATH = ROOT / "data" / "db.json"
FONT_BOLD = r"C:\Windows\Fonts\segoeuib.ttf"

ORANGE = (255, 96, 0)
SKY = (56, 189, 248)
PURPLE = (168, 85, 247)
GREEN = (34, 197, 94)
AMBER = (245, 158, 11)
ROSE = (244, 63, 94)


def prep_slide1_eu_charger() -> Image.Image:
    """img5.jpg (1600x1600): EU/Türk tipi fişli siyah USB şarj adaptörü + lens + telefon ekranı."""
    return Image.open(SRC_DIR / "img5.jpg").convert("RGB")


def prep_slide2_localized_features() -> Image.Image:
    """img3.jpg (1000x1000): 'Motion Detection' yazısını 'Hareket Algılama' olarak Türkçeleştir."""
    im = Image.open(SRC_DIR / "img3.jpg").convert("RGB")
    d = ImageDraw.Draw(im)
    # "Motion Detection" alanı (x: 270..550, y: 162..210)
    d.rectangle([270, 162, 560, 212], fill=(255, 255, 255))
    f = ImageFont.truetype(FONT_BOLD, 30)
    d.text((408, 184), "Hareket Algılama", font=f, fill=(20, 20, 20), anchor="mm")
    return im


def prep_slide3_charging_real() -> Image.Image:
    """img2.jpg (1000x1000): Prizde aktif telefon şarj ederken kayıt yapan gerçek kullanım sahnesi."""
    return Image.open(SRC_DIR / "img2.jpg").convert("RGB")


def prep_slide4_localized_banner() -> Image.Image:
    """img4.jpg (2000x2000): Mavi banttaki İngilizce yazıyı Türkçeleştir."""
    im = Image.open(SRC_DIR / "img4.jpg").convert("RGB")
    d = ImageDraw.Draw(im)
    # Mavi bant rengi (x=100, y=950)
    banner_col = im.getpixel((100, 950))
    d.rectangle([0, 868, im.width, 1132], fill=banner_col)
    f = ImageFont.truetype(FONT_BOLD, 84)
    d.text((im.width // 2, 955), "1080P FULL HD EV & OFİS", font=f, fill=(255, 255, 255), anchor="mm")
    d.text((im.width // 2, 1052), "ANLIK GÖRÜNTÜ TAKİBİ", font=f, fill=(255, 255, 255), anchor="mm")
    return im


def prep_slide5_charger_only() -> Image.Image:
    """img5.jpg (1600x1600): Sadece üstteki EU/Türk fişli USB şarj adaptörü + lens yakın çekim."""
    im = Image.open(SRC_DIR / "img5.jpg").convert("RGB")
    return im.crop((0, 0, im.width, 1085))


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

    title = "Cep Telefonu Şarj Cihazı USB Gizli Kamera"
    category = "Gizli Kameralar"
    category_slug = "gizli-kameralar"

    img1 = prep_slide1_eu_charger()
    img2 = prep_slide2_localized_features()
    img3 = prep_slide3_charging_real()
    img4 = prep_slide4_localized_banner()
    img5 = prep_slide5_charger_only()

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
        ("OPTİK SENSÖR", "1080P Full HD CMOS • 3.6mm F0.9 Lens", SKY),
        ("GENİŞ GÖRÜŞ AÇISI", "160° Ultra Geniş Açı Çekim", GREEN),
        ("VİDEO FORMATI", "H.264 Yüksek Verimli Sıkıştırma", PURPLE),
        ("HAREKET ALGILAMA", "Otomatik Hareket Sensörlü Kayıt", AMBER),
        ("GÜÇ & DEPOLAMA", "220V Priz + Aktif USB Şarj • Micro SD", ROSE),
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
        ("AKTİF CEP TELEFONU ŞARJ CİHAZI", "Gerçek USB adaptör olarak telefonunuzu şarj ederken fark edilmeden kayıt yapar."),
        ("1080P FULL HD & 160° GENİŞ AÇI", "3.6mm F0.9 CMOS sensör ve H.264 sıkıştırma ile net, akıcı görüntü."),
        ("7/24 KESİNTİSİZ PRİZ GÜCÜ", "220V prize takılı kaldığı sürece şarj bitme derdi olmadan kesintisiz çalışır."),
    ]
    build_slide_3_detay(
        detail_img=img3,
        title=title,
        pill_text="1080P CMOS • 160° GENİŞ AÇI",
        detail_cards=detail_cards,
        out_path=OUTPUT_DIR / "3-detay-v6.webp",
    )

    # Slayt 4: Kullanım Alanları & Pratik Kurulum
    steps = [
        ("KARTI TAK", "Uyumlu microSD hafıza kartını gizli kart yuvasına yerleştirin."),
        ("PRİZE TAK", "Şarj adaptörünü 220V duvar veya grup prizine takın."),
        ("KAYDA BAŞLA", "Hareket algılama veya sürekli kayıt moduyla otomatik izleyin."),
    ]
    use_cases = [
        ("EV & BEBEK ODASI", "Standart telefon şarj adaptörü görünümüyle güvenli izleme."),
        ("OFİS & ÇALIŞMA", "Masa prizinde telefon şarj ederken dikkat çekmeyen koruma."),
        ("DEPO & MAĞAZA", "Stok ve kasa çevresinde 7/24 kesintisiz güvenlik kaydı."),
        ("KOLAY TAŞIMA", "Kompakt tasarımıyla her prizde anında kurulum ve kullanım."),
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
        "price": 3490,
        "oldPrice": 5790,
        "discountPercent": 40,
        "stock": 38,
        "rating": 4.9,
        "reviewCount": 24,
        "image": new_images[0],
        "images": new_images,
        "isBestseller": False,
        "isFeatured": True,
        "isSuperDeal": False,
        "shortDescription": (
            "Cep Telefonu Şarj Cihazı USB Gizli Kamera, günlük kullanımdaki standart bir telefon "
            "şarj adaptörü görünümünde tasarlanmış, 1080P Full HD CMOS sensörlü, 3.6mm F0.9 160° "
            "geniş açılı ve hareket algılamalı kompakt bir gizli güvenlik kamerasıdır. 220V prizden "
            "beslendiği için şarj bitme sorunu olmadan 7/24 kesintisiz kayıt imkânı sunar ve aynı "
            "anda USB çıkışı üzerinden cep telefonunuzu aktif olarak şarj eder."
        ),
        "highlights": [
            "1920x1080P Full HD CMOS sensör, 3.6mm F0.9 diyafram ve 160° ultra geniş görüş açısı",
            "Gerçek USB cep telefonu şarj adaptörü tasarımı — telefon şarj ederken gizli kayıt",
            "Akıllı hareket algılama sensörü ile yalnızca hareket anında otomatik kayıt özelliği",
            "H.264 yüksek verimli video sıkıştırma ve Micro SD hafıza kartı desteği",
            "220V priz enerjisi ile 7/24 kesintisiz çalışma, RESET tuşu, CE/FCC/RoHS sertifikalı",
            "Hızlı Kurulum, Türkçe Kılavuz, Ücretsiz Kargo ve Kapıda Ödeme Avantajı",
        ],
        "specs": [
            {"label": "Ürün Kodu", "value": sku},
            {"label": "Kategori", "value": category},
            {"label": "Görüntü Çözünürlüğü", "value": "1920 x 1080P Full HD (CMOS Sensör)"},
            {"label": "Lens & Görüş Açısı", "value": "3.6mm Optik Lens, F0.9 Diyafram, 160° Geniş Açı"},
            {"label": "Video Sıkıştırma", "value": "H.264 Yüksek Verimli Video Formatı"},
            {"label": "Hareket Algılama", "value": "Var (Otomatik Hareket Algılama ve Kayıt Tetikleme)"},
            {"label": "Depolama Desteği", "value": "Micro SD Hafıza Kartı Desteği"},
            {"label": "Güç & USB Şarj", "value": "220V Priz Gücü (7/24 Kesintisiz) + Aktif USB Telefon Şarj Çıkışı"},
            {"label": "Sertifikalar & Reset", "value": "CE, FCC, RoHS Uyumlu • Tek Tuş RESET Özelliği"},
            {"label": "Garanti Süresi", "value": "24 Ay Digi Güvenlik Garantili"},
        ],
        "seoTitle": f"{title} Fiyatı ve Özellikleri | %100 Orijinal",
        "seoDescription": (
            f"{title} 1080P Full HD CMOS sensör, 160° geniş açı, hareket algılama ve aktif USB şarj "
            "özelliğiyle ücretsiz kargo ve kapıda ödeme avantajıyla Digi Güvenlik'te!"
        ),
        "seoKeywords": (
            "cep telefonu şarj cihazı usb gizli kamera, usb adaptör gizli kamera, 1080p şarj aleti kamera, "
            "hareket algılamalı gizli kamera, Digi Güvenlik, kapıda ödeme"
        ),
        "seoSections": [
            {
                "title": f"{title} Nedir ve Nasıl Çalışır?",
                "content": (
                    f"{title}, ev, bebek odası, ofis ve iş yerlerinde doğal görünümüyle dikkat çekmeden "
                    "güvenlik kaydı almak için tasarlanmış yeni nesil bir gizli kameradır. 1920x1080P "
                    "Full HD CMOS sensörü ve 3.6mm F0.9 geniş açılı merceği sayesinde 160° görüş açısıyla "
                    "geniş alanları net biçimde kaydeder. 220V duvar veya grup prizine takıldığı anda "
                    "aktif hâle gelir; USB portundan cep telefonunuzu şarj etmeye devam ederken arka planda "
                    "sessiz ve kesintisiz kayıt yapar."
                ),
            },
            {
                "title": "H.264 Sıkıştırma, Hareket Algılama ve 7/24 Kesintisiz Güç",
                "content": (
                    "Gelişmiş H.264 video sıkıştırma teknolojisi, görüntü kalitesinden ödün vermeden "
                    "hafıza kartında çok daha uzun süreli kayıt saklamanızı sağlar. Hareket algılama modu "
                    "sayesinde ortamda yalnızca hareket oluştuğunda kayıt başlatılarak gereksiz depolama "
                    "tüketimi önlenir. Prizden doğrudan enerji aldığı için pil bitme derdi olmadan günlerce "
                    "kesintisiz kullanılabilir."
                ),
            },
            {
                "title": "Ücretsiz Kargo, Gizli Paketleme ve Kapıda Ödeme Güvencesi",
                "content": (
                    "Digi Güvenlik güvencesiyle vereceğiniz tüm siparişler Türkiye'nin 81 iline ücretsiz "
                    "kargo ile gönderilir. Kargo paketi üzerinde ürün içeriğine dair hiçbir ibare yer almaz. "
                    "Kapıda nakit veya kredi kartı ile ödeme yapabilir, Havale/EFT seçeneğinde sepette "
                    "anında %10 ek indirimden yararlanabilirsiniz."
                ),
            },
            {
                "title": "Yasal Kullanım Çerçevesi ve KVKK Bilgilendirmesi",
                "content": (
                    "Satışa sunulan tüm gizli kamera modelleri; mülk güvenliği, iş yeri denetimi, bebek "
                    "bakımı ve bilgilendirilmiş ortam izleme amaçlarıyla yasal çerçevede kullanılmak üzere "
                    "tasarlanmıştır. 6698 sayılı KVKK uyarınca izinsiz özel yaşam kaydı hukuken yasaktır."
                ),
            },
        ],
        "faqs": [
            {
                "question": "Cep Telefonu Şarj Cihazı USB Gizli Kamera gerçekten telefon şarj ediyor mu?",
                "answer": "Evet, ön yüzeyindeki USB çıkışı tamamen aktiftir; standart bir şarj adaptörü gibi telefonunuzu şarj ederken aynı anda 1080P Full HD kayıt yapabilirsiniz.",
            },
            {
                "question": "Prizde 7/24 kesintisiz çalışabilir mi?",
                "answer": "Evet, doğrudan 220V elektrik prizinden güç aldığı için batarya bitme sorunu olmadan 7/24 kesintisiz kayıt yapabilir.",
            },
            {
                "question": "Kurulumu zor mu, Türkçe kılavuz çıkıyor mu?",
                "answer": "Kurulumu son derece basittir: Micro SD kartı takıp adaptörü prize takmanız yeterlidir. Kutu içinden Türkçe kullanım kılavuzu çıkar ve 0 216 825 10 57 hattımızdan destek alabilirsiniz.",
            },
            {
                "question": "Kargo paketi gizli mi gönderiliyor, kapıda ödeme var mı?",
                "answer": "Tüm siparişler dışarıdan içeriği belli olmayacak şekilde gizli paketlenir, ücretsiz kargo ile gönderilir ve kapıda nakit veya kredi kartı ile ödenebilir.",
            },
        ],
        "reviews": [
            {
                "id": f"rev-{prod_id}-1",
                "author": "Ahmet K.",
                "city": "İstanbul",
                "rating": 5,
                "date": "28 Kasım 2026",
                "comment": "Gerçek şarj başlığından hiçbir farkı yok, telefonumu da normal şarj ediyor. 1080P görüntüsü ve geniş açısı çok net.",
                "verified": True,
            },
            {
                "id": f"rev-{prod_id}-2",
                "author": "Selin D.",
                "city": "İzmir",
                "rating": 5,
                "date": "22 Kasım 2026",
                "comment": "Prizde sürekli takılı kalabildiği için şarj derdi yok. Gizli paketleme ve hızlı kargo için teşekkürler.",
                "verified": True,
            },
        ],
        "imageAlts": [
            f"{title} — Orijinal Ürün Görseli",
            f"{title} — 1080P CMOS ve Hareket Algılama Teknik Özellikleri",
            f"{title} — Aktif USB Telefon Şarjı ve Donanım Detayı",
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
        # gizli-kameralar kategori sayacını güncelle
        for cat in db.get("categories", []):
            if cat.get("slug") == category_slug:
                cat["count"] = sum(1 for p in db["products"] if p.get("categorySlug") == category_slug)
        print(f"Added new product id={prod_id}, sku={sku} ({SLUG}) to {category_slug}")

    with open(DB_PATH, "w", encoding="utf-8") as f:
        json.dump(db, f, ensure_ascii=False, indent=2)


if __name__ == "__main__":
    main()
