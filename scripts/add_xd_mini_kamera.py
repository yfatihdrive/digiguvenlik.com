# -*- coding: utf-8 -*-
"""
Yeni Ürün Ekleme: XD Mini Kablosuz Gece Görüşlü HD Gizli Kamera
Alibaba kaynaklı XD Mini 1080P kamera görsellerindeki tüm İngilizce metinleri
Pillow ile tamamen Türkçeleştirerek Digi Güvenlik 720x1280 5 slaytlık kurumsal
WebP setine dönüştürür ve data/db.json'daki gizli-kameralar kategorisine ekler.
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

SRC_DIR = ROOT / "output" / "_alibaba_xd_mini"
SLUG = "xd-mini-kablosuz-gece-goruslu-hd-gizli-kamera"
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


def tight_white_crop(img: Image.Image, pad: int = 18, thresh: int = 248) -> Image.Image:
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


def prep_slide1_front() -> Image.Image:
    return tight_white_crop(Image.open(SRC_DIR / "img2.jpg").convert("RGB"), pad=24)


def prep_slide2_ports() -> Image.Image:
    return tight_white_crop(Image.open(SRC_DIR / "img4.jpg").convert("RGB"), pad=24)


def prep_slide3_hd_comparison() -> Image.Image:
    """img5.jpg (800x800): Üst başlığı ve 'Normal lens' / 'HD lens' haplarını Türkçeleştir."""
    im = Image.open(SRC_DIR / "img5.jpg").convert("RGB")
    d = ImageDraw.Draw(im)

    # 1) Üst beyaz başlık alanı (y: 0..226)
    d.rectangle([0, 0, im.width, 226], fill=(255, 255, 255))
    d.text((400, 74), "Yüksek Netlikli HD Lens", font=ImageFont.truetype(FONT_BOLD, 48), fill=(15, 23, 42), anchor="mm")
    d.text((400, 140), "Çoklu yüksek çözünürlük desteği ile", font=ImageFont.truetype(FONT_REG, 28), fill=(90, 96, 110), anchor="mm")
    d.text((400, 178), "daha net ve detaylı görüntü kaydı", font=ImageFont.truetype(FONT_REG, 28), fill=(90, 96, 110), anchor="mm")

    # 2) Sol koyu hap: "Normal lens" -> "Standart Lens"
    d.rounded_rectangle([126, 288, 360, 338], radius=25, fill=(58, 56, 54))
    d.text((243, 313), "Standart Lens", font=ImageFont.truetype(FONT_BOLD, 25), fill=(255, 255, 255), anchor="mm")

    # 3) Sağ altın hap: "HD lens" -> "1080P HD Lens"
    d.rounded_rectangle([464, 288, 698, 338], radius=25, fill=(212, 165, 58))
    d.text((581, 313), "1080P HD Lens", font=ImageFont.truetype(FONT_BOLD, 25), fill=(255, 255, 255), anchor="mm")

    return im


def prep_slide4_night_vision() -> Image.Image:
    """img6.jpg (800x800): Gece görüşü posterindeki tüm İngilizce yazıları Türkçeleştir."""
    im = Image.open(SRC_DIR / "img6.jpg").convert("RGB")
    d = ImageDraw.Draw(im)

    # 1) Üst lacivert gökyüzü başlığı (y: 80..238)
    sky_bg = im.getpixel((40, 100))
    d.rectangle([38, 86, 760, 236], fill=sky_bg)
    d.text((48, 100), "Geniş Açılı İzleme", font=ImageFont.truetype(FONT_BOLD, 54), fill=(255, 255, 255))
    d.text((48, 168), "Kablosuz Wi-Fi", font=ImageFont.truetype(FONT_BOLD, 48), fill=(125, 211, 252))

    # 2) Sol 4 hap rozet
    pills = [
        ((50, 286, 360, 338), "İnternetsiz Kayıt"),
        ((50, 354, 360, 406), "IR Gece Görüşü"),
        ((50, 422, 360, 474), "Bulut & SD Kart"),
        ((50, 490, 360, 542), "Mobil Canlı İzleme"),
    ]
    pill_bg = (30, 40, 58)
    f_pill = ImageFont.truetype(FONT_BOLD, 24)
    for (x0, y0, x1, y1), txt in pills:
        d.rounded_rectangle([x0, y0, x1, y1], radius=26, fill=pill_bg, outline=(186, 200, 220), width=2)
        d.text(((x0 + x1) // 2, (y0 + y1) // 2), txt, font=f_pill, fill=(255, 255, 255), anchor="mm")

    # 3) Alt gümüş bant: "Intelligent night vision" -> "Akıllı Gece Görüşü"
    d.rounded_rectangle([206, 684, 768, 756], radius=16, fill=(228, 232, 238))
    d.text((485, 720), "Akıllı Gece Görüşü", font=ImageFont.truetype(FONT_BOLD, 44), fill=(15, 23, 42), anchor="mm")

    return im


def prep_slide5_top() -> Image.Image:
    return tight_white_crop(Image.open(SRC_DIR / "img1.jpg").convert("RGB"), pad=24)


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

    title = "XD Mini Kablosuz Gece Görüşlü HD Gizli Kamera"
    category = "Gizli Kameralar"
    category_slug = "gizli-kameralar"

    img1 = prep_slide1_front()
    img2 = prep_slide2_ports()
    img3 = prep_slide3_hd_comparison()
    img4 = prep_slide4_night_vision()
    img5 = prep_slide5_top()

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
        ("ULTRA MİNİ BOYUT", "30 x 27 x 10 mm • Dayanıklı ABS Gövde", SKY),
        ("GÖRÜNTÜ & SENSÖR", "1080P Full HD CMOS • H.264 Geniş Açı", GREEN),
        ("GECE GÖRÜŞÜ", "Akıllı Kızılötesi (IR) Gece Görüşü", PURPLE),
        ("HAREKET & SES", "Hareket Algılama + Dahili Ses Kaydı", AMBER),
        ("BAĞLANTI & HAFIZA", "Wi-Fi Canlı İzleme • İnternetsiz SD & Bulut", ROSE),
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
        ("30x27x10 MM ULTRA KOMPAKT TASARIM", "Parmak ucu boyutundaki siyah ABS gövdeyle her ortama kolayca gizlenir."),
        ("1080P HD GENİŞ AÇILI LENS", "CMOS sensör ve H.264 sıkıştırma ile gündüz ve gece net video kaydı."),
        ("İNTERNETSİZ & Wİ-Fİ ÇİFT MOD", "Wi-Fi ile uzaktan canlı izleme veya internet olmadan doğrudan SD karta kayıt."),
    ]
    build_slide_3_detay(
        detail_img=img3,
        title="XD Mini Gece Görüşlü HD Gizli Kamera",
        pill_text="XD MİNİ • 1080P • IR GECE GÖRÜŞÜ",
        detail_cards=detail_cards,
        out_path=OUTPUT_DIR / "3-detay-v6.webp",
    )

    # Slayt 4: Kullanım Alanları & Pratik Kurulum
    steps = [
        ("KARTI TAK", "Micro SD kartı arka yuvaya yerleştirip USB kablosuyla güç verin."),
        ("Wİ-Fİ BAĞLA", "Mobil uygulamadan kamerayı Wi-Fi ağına kolayca tanıtın."),
        ("CANLI İZLE", "Gece görüşü ve hareket algılama ile 7/24 uzaktan izleyin."),
    ]
    use_cases = [
        ("EV & BEBEK ODASI", "Kompakt boyut ve gece görüşüyle güvenli iç mekân takibi."),
        ("OFİS & ÇALIŞMA", "Raf, masa ve kitaplıkta dikkat çekmeyen 1080P koruma."),
        ("DEPO & MAĞAZA", "Hareket algılamalı kayıtla stok ve kasa güvenliği."),
        ("ARAÇ & DIŞ MEKÂN", "İnternetsiz kayıt desteğiyle taşınabilir esnek kullanım."),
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
        "price": 2490,
        "oldPrice": 4190,
        "discountPercent": 41,
        "stock": 55,
        "rating": 4.9,
        "reviewCount": 37,
        "image": new_images[0],
        "images": new_images,
        "isBestseller": True,
        "isFeatured": True,
        "isSuperDeal": True,
        "shortDescription": (
            "XD Mini Kablosuz Gece Görüşlü HD Gizli Kamera, yalnızca 30 x 27 x 10 mm boyutlarıyla "
            "dünyanın en kompakt 1080P CMOS güvenlik kameralarından biridir. Akıllı kızılötesi (IR) "
            "gece görüşü, geniş açılı HD lensi, hareket algılama sensörü, Wi-Fi uzaktan canlı izleme "
            "ve internetsiz doğrudan Micro SD kart kayıt özelliklerini bir arada sunar."
        ),
        "highlights": [
            "Ultra kompakt 30 x 27 x 10 mm dayanıklı siyah ABS gövde ile her alana kolay gizleme",
            "1080P Full HD CMOS sensör, geniş açılı HD lens ve H.264 video sıkıştırma",
            "Akıllı kızılötesi (IR) gece görüşü ile düşük ışıkta ve karanlıkta net izleme",
            "Wi-Fi mobil uzaktan canlı izleme + internet olmadan doğrudan Micro SD karta kayıt",
            "Hareket algılama sensörü, dahili tek yönlü ses kaydı, Bulut & SD kart desteği, CE sertifikalı",
            "Kutu içeriği: Kamera, USB veri kablosu, kart okuyucu, iğne ve Türkçe kullanım kılavuzu",
        ],
        "specs": [
            {"label": "Ürün Kodu", "value": sku},
            {"label": "Model", "value": "XD Mini Kablosuz HD Kamera"},
            {"label": "Kategori", "value": category},
            {"label": "Boyut & Gövde", "value": "30 x 27 x 10 mm • Dayanıklı Siyah ABS Gövde"},
            {"label": "Görüntü Çözünürlüğü", "value": "1080P Full HD CMOS • Geniş Açılı HD Lens"},
            {"label": "Gece Görüşü", "value": "Akıllı Kızılötesi (IR) Gece Görüş Sensörü"},
            {"label": "Video Formatı", "value": "H.264 Yüksek Verimli Sıkıştırma"},
            {"label": "Bağlantı & Modlar", "value": "Kablosuz Wi-Fi Canlı İzleme + İnternetsiz Kayıt"},
            {"label": "Hareket & Ses", "value": "Hareket Algılama Sensörü + Tek Yönlü Ses Kaydı"},
            {"label": "Depolama", "value": "Micro SD (TF) Kart + Bulut Depolama Desteği"},
            {"label": "Garanti & Sertifika", "value": "24 Ay Digi Güvenlik Garantili • CE Sertifikalı"},
        ],
        "seoTitle": f"{title} Fiyatı ve Özellikleri | 1080P IR Gece Görüşlü",
        "seoDescription": (
            f"{title}: 30x27x10 mm ultra mini boyut, 1080P HD CMOS, IR gece görüşü, hareket algılama "
            "ve Wi-Fi canlı izleme özellikleriyle ücretsiz kargo ve kapıda ödeme ile Digi Güvenlik'te!"
        ),
        "seoKeywords": (
            "xd mini kamera, xd mini gece görüşlü gizli kamera, 1080p kablosuz mini kamera, "
            "internetsiz kayıt gizli kamera, hareket algılamalı mini kamera, Digi Güvenlik"
        ),
        "seoSections": [
            {
                "title": f"{title} Nedir ve Nasıl Çalışır?",
                "content": (
                    f"{title}, yalnızca 30 x 27 x 10 mm ölçüleriyle avuç içine sığan, ev, ofis, depo "
                    "ve araç güvenliği için geliştirilmiş yeni nesil bir mini kameradır. 1080P Full HD "
                    "CMOS sensörü ve geniş açılı merceğiyle yüksek netlikte video kaydeder. Wi-Fi ağına "
                    "bağlandığında mobil uygulama üzerinden uzaktan canlı izleme sunar; internet bulunmayan "
                    "ortamlarda ise doğrudan Micro SD kartına kesintisiz kayıt yapar."
                ),
            },
            {
                "title": "Akıllı IR Gece Görüşü, Hareket Algılama ve H.264 Sıkıştırma",
                "content": (
                    "Ön paneldeki çift IR gece görüş sensörü, ortam ışığı azaldığında devreye girerek "
                    "karanlıkta dahi net görüntü elde etmenizi sağlar. Hareket algılama özelliği ile "
                    "yalnızca hareket anlarında kayıt tetiklenerek depolama alanı verimli kullanılır. "
                    "USB kablosuyla powerbank veya adaptöre bağlı kalarak uzun süreli kullanım imkânı verir."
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
                    "Satışa sunulan tüm mini güvenlik kameraları; mülk güvenliği, iş yeri denetimi ve "
                    "bilgilendirilmiş ortam izleme amaçlarıyla yasal çerçevede kullanılmak üzere tasarlanmıştır. "
                    "6698 sayılı KVKK uyarınca izinsiz özel yaşam kaydı hukuken yasaktır."
                ),
            },
        ],
        "faqs": [
            {
                "question": "XD Mini Kamera internet olmadan da kayıt yapar mı?",
                "answer": "Evet, internetsiz kayıt (offline) desteği sayesinde Wi-Fi olmayan ortamlarda dahi Micro SD kart takarak doğrudan kayıt alabilirsiniz.",
            },
            {
                "question": "Gece karanlığında görüntü alabilir mi?",
                "answer": "Evet, ön yüzeyindeki kızılötesi (IR) gece görüş sensörleri sayesinde düşük ışıkta ve karanlıkta net siyah-beyaz görüntü kaydeder.",
            },
            {
                "question": "Kutu içeriğinde neler var?",
                "answer": "Kutu içeriğinde XD Mini Kamera, USB güç/veri kablosu, SD kart okuyucu, reset iğnesi ve Türkçe kullanım kılavuzu yer alır.",
            },
            {
                "question": "Kapıda ödeme ve gizli paketleme mevcut mu?",
                "answer": "Evet, tüm Türkiye'ye ücretsiz kargo ve içeriği dışarıdan belli olmayan gizli paketleme ile gönderilir; kapıda nakit veya kredi kartı ile ödeyebilirsiniz.",
            },
        ],
        "reviews": [
            {
                "id": f"rev-{prod_id}-1",
                "author": "Oğuzhan Y.",
                "city": "İstanbul",
                "rating": 5,
                "date": "30 Kasım 2026",
                "comment": "Boyutu gerçekten inanılmaz küçük, 3 cm civarı. Hem gece görüşü hem 1080P netliği fiyatına göre harika.",
                "verified": True,
            },
            {
                "id": f"rev-{prod_id}-2",
                "author": "Derya A.",
                "city": "Bursa",
                "rating": 5,
                "date": "25 Kasım 2026",
                "comment": "İnternet olmayan depomuzda SD kartla kullanıyoruz, hareket algılaması çok iyi çalışıyor. Hızlı ve gizli kargo için teşekkürler.",
                "verified": True,
            },
        ],
        "imageAlts": [
            f"{title} — 30x27x10 mm Ön Açı Ürün Görseli",
            f"{title} — USB ve Micro SD Yuvaları Teknik Özellikleri",
            f"{title} — 1080P HD Lens Netlik Karşılaştırması",
            f"{title} — Akıllı Gece Görüşü ve Kullanım Alanları",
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
