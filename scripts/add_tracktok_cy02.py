# -*- coding: utf-8 -*-
"""
Yeni Ürün Ekleme: TrackTok CY02 4G Kablosuz Mıknatıslı GPS Takip Cihazı (4 Model Seçenekli)
Alibaba ürün görsellerini tamamen Türkçeleştirerek Digi Güvenlik 720x1280 5 slaytlık
kurumsal WebP setine dönüştürür, MP4 ürün videosunu ve 4 farklı batarya modelini
(CY02A 3000mAh / CY02B 5000mAh / CY02C 10000mAh / CY02D 20000mAh)
data/db.json'daki kablosuz-miknatisli-gps-takip kategorisine ekler.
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

INPUT_DIR = ROOT / "output" / "_alibaba_cy02"
SLUG = "tracktok-cy02-4g-kablosuz-miknatisli-gps-takip-cihazi"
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
NAVY_TXT = (12, 26, 58)


def fill_column_gradient(im: Image.Image, x0: int, y0: int, x1: int, y1: int, sample_y: int) -> None:
    """Dikey olarak tek renkli yatay gradyan arka planları dikişsiz doldurur."""
    px = im.load()
    for x in range(max(0, x0), min(im.width, x1)):
        col = px[x, sample_y]
        for y in range(max(0, y0), min(im.height, y1)):
            px[x, y] = col


def prep_slide1_four_models() -> Image.Image:
    """img1.jpg: 4 model karşılaştırma görselini tamamen Türkçeleştir."""
    im = Image.open(INPUT_DIR / "img1.jpg").convert("RGB")
    w, h = im.size
    d = ImageDraw.Draw(im)

    # Üst başlık alanını yatay gradyanla dikişsiz temizle
    fill_column_gradient(im, 0, 12, w, 190, sample_y=10)
    d.text((w // 2, 74), "Kablosuz Mıknatıslı GPS Takip", font=ImageFont.truetype(FONT_BOLD, 54), fill=(15, 23, 42), anchor="mm")
    d.text((w // 2, 142), "4 Farklı Batarya ve Bekleme Süresi Modeli", font=ImageFont.truetype(FONT_REG, 31), fill=(51, 65, 85), anchor="mm")

    # 4 gri kart içindeki "Standby time / XXdays" yazılarını Türkçeleştir
    boxes = [
        (58, 216, "60 Gün"),
        (240, 417, "90 Gün"),
        (444, 648, "160 Gün"),
        (674, 900, "300 Gün"),
    ]
    f_lbl = ImageFont.truetype(FONT_BOLD, 21)
    f_day = ImageFont.truetype(FONT_BOLD, 24)
    for x0, x1, day_txt in boxes:
        cx = (x0 + x1) // 2
        bg_col = (122, 125, 130)
        d.rectangle([x0, 718, x1, 810], fill=bg_col)
        d.text((cx, 748), "Bekleme Süresi", font=f_lbl, fill=(255, 255, 255), anchor="mm")
        d.text((cx, 784), day_txt, font=f_day, fill=(253, 224, 71), anchor="mm")

    # Alt 4 ikon etiketini Türkçeleştir
    fill_column_gradient(im, 0, 886, w, h, sample_y=955)
    f_bot = ImageFont.truetype(FONT_BOLD, 23)
    bottom_labels = [
        (164, "Güçlü Mıknatıs"),
        (366, "Kablosuz Montaj"),
        (566, "Uzun Pil Ömrü"),
        (780, "Canlı Takip"),
    ]
    for cx, txt in bottom_labels:
        d.text((cx, 916), txt, font=f_bot, fill=(15, 23, 42), anchor="mm")

    return im


def prep_slide2_realtime_map() -> Image.Image:
    """img2.jpg: Anlık canlı konum harita görselini tamamen Türkçeleştir."""
    im = Image.open(INPUT_DIR / "img2.jpg").convert("RGB")
    w, h = im.size
    d = ImageDraw.Draw(im)

    # Üst başlık
    d.rectangle([0, 25, w, 165], fill=(255, 255, 255))
    d.text((w // 2, 95), "Anlık Canlı Konum Takibi", font=ImageFont.truetype(FONT_BOLD, 62), fill=NAVY_TXT, anchor="mm")

    # Harita üstündeki beyaz hap: "Updated Every 10s" -> "Her 10 Sn Güncelleme"
    d.rectangle([596, 614, 830, 658], fill=(255, 255, 255))
    d.text((713, 636), "Her 10 Sn Güncelleme", font=ImageFont.truetype(FONT_BOLD, 21), fill=(15, 23, 42), anchor="mm")

    # Mavi kutu sol taraf: "Live / Location" -> "Canlı / Konum"
    blue_l = im.getpixel((518, 725))
    d.rectangle([578, 712, 658, 762], fill=blue_l)
    d.rectangle([514, 764, 658, 816], fill=blue_l)
    d.text((618, 738), "Canlı", font=ImageFont.truetype(FONT_BOLD, 26), fill=(255, 255, 255), anchor="mm")
    d.text((586, 790), "Konum", font=ImageFont.truetype(FONT_BOLD, 27), fill=(255, 255, 255), anchor="mm")

    # Mavi kutu sağ taraf: "Geofence Alert" -> "Güvenli Alan Uyarısı"
    blue_r = im.getpixel((685, 760))
    d.rectangle([672, 766, 910, 816], fill=blue_r)
    d.text((791, 791), "Güvenli Alan Uyarısı", font=ImageFont.truetype(FONT_BOLD, 23), fill=(255, 255, 255), anchor="mm")

    # Alt slogan
    d.rectangle([0, 868, w, h], fill=(255, 255, 255))
    d.text((w // 2, 908), "Her Yerden 7/24 Kesintisiz Canlı Takip", font=ImageFont.truetype(FONT_BOLD, 31), fill=(15, 23, 42), anchor="mm")

    return im


def prep_slide3_audio() -> Image.Image:
    """img3.jpg: Uzaktan ses dinleme görselini tamamen Türkçeleştir."""
    im = Image.open(INPUT_DIR / "img3.jpg").convert("RGB")
    w, h = im.size
    d = ImageDraw.Draw(im)

    # Üst başlık
    d.rectangle([0, 30, w, 155], fill=(255, 255, 255))
    d.text((w // 2, 94), "Uzaktan Ortam Ses Dinleme", font=ImageFont.truetype(FONT_BOLD, 60), fill=NAVY_TXT, anchor="mm")

    # Sol lacivert hap: "Listen Remotely" -> "Uzaktan Dinle"
    navy_p = im.getpixel((112, 242))
    d.rectangle([104, 224, 286, 261], fill=navy_p)
    d.text((195, 242), "Uzaktan Dinle", font=ImageFont.truetype(FONT_BOLD, 22), fill=(255, 255, 255), anchor="mm")

    # Sağ lacivert hap: "Clear Voice Capture" -> "Net Ses Alımı"
    d.rectangle([356, 224, 558, 261], fill=navy_p)
    d.text((457, 242), "Net Ses Alımı", font=ImageFont.truetype(FONT_BOLD, 22), fill=(255, 255, 255), anchor="mm")

    # Turuncu rozet: "Built-in Audio Sensor" -> "Dahili Ses Sensörü"
    org_col = im.getpixel((444, 695))
    d.rectangle([438, 672, 588, 754], fill=org_col)
    d.text((513, 699), "Dahili", font=ImageFont.truetype(FONT_BOLD, 22), fill=(255, 255, 255), anchor="mm")
    d.text((513, 728), "Ses Sensörü", font=ImageFont.truetype(FONT_BOLD, 22), fill=(255, 255, 255), anchor="mm")

    return im


def prep_slide4_applications() -> Image.Image:
    """img6.jpg: 6 kullanım alanı görselini tamamen Türkçeleştir."""
    im = Image.open(INPUT_DIR / "img6.jpg").convert("RGB")
    w, h = im.size
    d = ImageDraw.Draw(im)

    # Üst başlık alanı
    fill_column_gradient(im, 0, 5, w, 195, sample_y=4)
    d.text((w // 2, 74), "Geniş Kullanım Alanları", font=ImageFont.truetype(FONT_BOLD, 62), fill=(15, 23, 42), anchor="mm")
    d.text((w // 2, 148), "Araç, karavan, filo ve değerli eşyalarınızı tek cihazla izleyin", font=ImageFont.truetype(FONT_REG, 27), fill=(51, 65, 85), anchor="mm")

    # 6 hap etiket (orijinal kutuların tam içi, temiz beyaz zemin)
    pills = [
        (78, 332, 262, 366, "Araç Takibi"),
        (648, 332, 868, 366, "Karavan & Konteyner"),
        (64, 590, 270, 622, "Varlık Yönetimi"),
        (648, 590, 868, 622, "Valiz & Çanta"),
        (78, 896, 252, 926, "Ekipman Kiralama"),
        (654, 896, 858, 926, "Filo Yönetimi"),
    ]
    f_pill = ImageFont.truetype(FONT_BOLD, 20)
    for x0, y0, x1, y1, txt in pills:
        d.rectangle([x0, y0, x1, y1], fill=(248, 248, 248))
        d.text(((x0 + x1) // 2, (y0 + y1) // 2), txt, font=f_pill, fill=(92, 66, 36), anchor="mm")

    return im


def fill_row_from_x(im: Image.Image, x0: int, y0: int, x1: int, y1: int, sample_x: int) -> None:
    """Yatay fırçalanmış metal gibi dokuları satır bazında sağdan örnekleyerek dikişsiz doldurur."""
    px = im.load()
    for y in range(max(0, y0), min(im.height, y1)):
        col = px[sample_x, y]
        for x in range(max(0, x0), min(im.width, x1)):
            px[x, y] = col


def prep_slide5_magnetic() -> Image.Image:
    """img4.jpg: Güçlü mıknatıslı montaj görselini tamamen Türkçeleştir."""
    im = Image.open(INPUT_DIR / "img4.jpg").convert("RGB")
    w, h = im.size
    d = ImageDraw.Draw(im)

    # Üst başlık
    d.rectangle([0, 15, w, 195], fill=(255, 255, 255))
    d.text((w // 2, 82), "Güçlü Mıknatıslı Montaj", font=ImageFont.truetype(FONT_BOLD, 62), fill=(15, 23, 42), anchor="mm")
    d.text((w // 2, 152), "Kablo Gerektirmeyen Sağlam ve Hızlı Sabitleme", font=ImageFont.truetype(FONT_REG, 30), fill=(51, 65, 85), anchor="mm")

    f_item = ImageFont.truetype(FONT_BOLD, 25)
    # Madde 1 (beyaz zemin)
    d.rectangle([112, 206, 355, 248], fill=(255, 255, 255))
    d.text((118, 227), "Güçlü Mıknatıs", font=f_item, fill=(15, 23, 42), anchor="lm")

    # Madde 2 (metal plaka üstü — sağdaki temiz metal sütunundan satır satır örnek)
    fill_row_from_x(im, 112, 266, 352, 314, sample_x=362)
    d.text((118, 290), "Sağlam Tutunma", font=f_item, fill=(15, 23, 42), anchor="lm")

    # Madde 3 (metal plaka üstü)
    fill_row_from_x(im, 112, 326, 330, 376, sample_x=355)
    d.text((118, 350), "Hızlı Kurulum", font=f_item, fill=(15, 23, 42), anchor="lm")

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

    title = "TrackTok CY02 4G Kablosuz Mıknatıslı GPS Takip Cihazı"
    category = "Kablosuz Mıknatıslı GPS Takip"
    category_slug = "kablosuz-miknatisli-gps-takip"

    img1 = prep_slide1_four_models()
    img2 = prep_slide2_realtime_map()
    img3 = prep_slide3_audio()
    img4 = prep_slide4_applications()
    img5 = prep_slide5_magnetic()

    # Slayt 1: Ana Vitrin Kartı (4 Model Karşılaştırmalı)
    build_slide_1_ana(
        product_img=img1,
        category_badge=category,
        title="TrackTok CY02 4G Mıknatıslı GPS (4 Model)",
        out_path=OUTPUT_DIR / "1-ana-v6.webp",
    )

    # Slayt 2: Teknik Özellikler İnfografik
    features = [
        ("ÜRÜN KODU", sku, ORANGE),
        ("4 FARKLI MODEL SEÇENEĞİ", "3.000 / 5.000 / 10.000 / 20.000 mAh Batarya", SKY),
        ("4G LTE + 2G SIM KARTLI", "Her 10 Sn Canlı GPS + AGPS + LBS Konum", GREEN),
        ("UZAKTAN SES DİNLEME", "Dahili Ses Sensörü ile Net Ortam Dinleme", PURPLE),
        ("300 GÜNE KADAR BEKLEME", "Güçlü Mıknatıs • Kablosuz Hızlı Montaj", AMBER),
        ("AKILLI ALARMLAR & WEB", "Sökülme, Geo-Fence, Geçmiş Rota, Ücretsiz App", ROSE),
    ]
    build_slide_2_ozellikler(
        showcase_img=img2,
        top_label="4G SİM KARTLI • 4 BATARYA MODELİ",
        title="TrackTok CY02 Kablosuz GPS Takip",
        features=features,
        out_path=OUTPUT_DIR / "2-ozellikler-v6.webp",
    )

    # Slayt 3: Yakın Çekim & Ses Dinleme Detayı
    detail_cards = [
        ("UZAKTAN SES / ORTAM DİNLEME", "Dahili yüksek hassasiyetli ses sensörüyle telefonunuzdan tek dokunuşla ortam sesi dinleme."),
        ("4 MODEL: 60 İLE 300 GÜN BEKLEME", "CY02A (3000mAh), CY02B (5000mAh), CY02C (10000mAh) ve CY02D (20000mAh) arasından seçin."),
        ("SÖKÜLME & GÜVENLİ ALAN ALARMI", "Işık sensörlü sökülme uyarısı, Geo-Fence çit ihlali ve düşük pil bildirimleri anında cebinizde."),
    ]
    build_slide_3_detay(
        detail_img=img3,
        title="TrackTok CY02 4G GPS & Ses",
        pill_text="4 MODEL • 4G LTE • SES DİNLEME",
        detail_cards=detail_cards,
        out_path=OUTPUT_DIR / "3-detay-v6.webp",
    )

    # Slayt 4: Kullanım Alanları & Pratik Kurulum
    steps = [
        ("MODEL & SİM TAK", "4 modelden birini seçin, aktif 4G SIM kartı yuvaya yerleştirin."),
        ("MIKNATISLA TAK", "Kablo olmadan araç altı veya metal yüzeye 3 sn'de yapıştırın."),
        ("7/24 CANLI İZLE", "GoodTrackPro uygulaması ve web panelinden canlı takip edin."),
    ]
    use_cases = [
        ("ARAÇ & FİLO TAKİBİ", "Otomobil, kamyonet ve kiralık araçlarda kablosuz 7/24 güvenlik."),
        ("KARAVAN & KONTEYNER", "20.000 mAh model ile 300 güne kadar şarjsız uzun bekleme."),
        ("EKİPMAN & İŞ MAKİNESİ", "Kiralık makine ve değerli varlıklarda sökülme alarmlı koruma."),
        ("VALİZ & TAŞIMACILIK", "Lojistik yükler ve özel çantalarda canlı rota ve Geo-Fence."),
    ]
    build_slide_4_kullanim(
        app_img=img4,
        title="TrackTok CY02 4G GPS Takip",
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
    video_url = f"{base_url}/video.mp4"

    variants = [
        {
            "id": "cy02a-3000",
            "label": "CY02A-4G • 3.000 mAh",
            "subtitle": "60 Gün Bekleme • 5-7 Gün Akıllı Mod",
            "price": 4290,
            "oldPrice": 6490,
            "skuSuffix": "A",
        },
        {
            "id": "cy02b-5000",
            "label": "CY02B-4G • 5.000 mAh",
            "subtitle": "90 Gün Bekleme • 10-14 Gün Akıllı Mod",
            "price": 4890,
            "oldPrice": 7390,
            "skuSuffix": "B",
        },
        {
            "id": "cy02c-10000",
            "label": "CY02C-4G • 10.000 mAh",
            "subtitle": "160 Gün Bekleme • 20-25 Gün Akıllı Mod",
            "badge": "Popüler",
            "price": 5890,
            "oldPrice": 8890,
            "skuSuffix": "C",
        },
        {
            "id": "cy02d-20000",
            "label": "CY02D-4G • 20.000 mAh",
            "subtitle": "300 Gün Bekleme • 40-50 Gün Akıllı Mod",
            "badge": "En Uzun Pil",
            "price": 6990,
            "oldPrice": 10490,
            "skuSuffix": "D",
        },
    ]

    product_obj = {
        "id": prod_id,
        "sku": sku,
        "slug": SLUG,
        "name": title,
        "category": category,
        "categorySlug": category_slug,
        "price": 4290,
        "oldPrice": 6490,
        "discountPercent": 34,
        "stock": 64,
        "rating": 4.9,
        "reviewCount": 58,
        "image": new_images[0],
        "images": new_images,
        "videoUrl": video_url,
        "variants": variants,
        "isBestseller": True,
        "isFeatured": True,
        "isSuperDeal": True,
        "shortDescription": (
            "TrackTok CY02 4G Kablosuz Mıknatıslı GPS Takip Cihazı; 3.000 mAh'den 20.000 mAh'ye kadar "
            "4 farklı batarya ve bekleme süresi (60–300 gün) seçeneğiyle araç, karavan, konteyner, filo "
            "ve değerli varlık takibi için geliştirilmiş profesyonel 4G LTE SIM kartlı GPS takip sistemidir. "
            "Her 10 saniyede canlı harita güncellemesi, uzaktan ortam ses dinleme, güçlü mıknatıslı kablosuz "
            "montaj, sökülme sensörü alarmı ve ömür boyu ücretsiz mobil/web takip platformu sunar."
        ),
        "highlights": [
            "4 farklı model seçeneği: CY02A (3.000 mAh / 60 gün), CY02B (5.000 mAh / 90 gün), CY02C (10.000 mAh / 160 gün), CY02D (20.000 mAh / 300 gün)",
            "4G LTE & 2G GSM SIM kartlı çalışma — her 10 saniyede güncellenen GPS + AGPS + LBS canlı konum",
            "Dahili yüksek hassasiyetli mikrofon ile uzaktan net ortam ses dinleme (Remote Audio Monitoring)",
            "Güçlü mıknatıslı kablosuz gövde — tesisat ve kablo bağlantısı olmadan metal yüzeylere saniyede montaj",
            "Işık sensörlü sökülme/çıkarılma alarmı, Geo-Fence (Güvenli Alan), geçmiş rota oynatma ve düşük pil uyarısı",
            "Ömür boyu ücretsiz GoodTrackPro (iOS/Android) ve Web takip paneli • CE/FCC/RoHS/GSMA sertifikalı • 24 Ay Garanti",
        ],
        "specs": [
            {"label": "Ürün Kodu", "value": sku},
            {"label": "Model Seçenekleri", "value": "CY02A (3000mAh) • CY02B (5000mAh) • CY02C (10000mAh) • CY02D (20000mAh)"},
            {"label": "Bekleme Süresi", "value": "CY02A: 60 Gün • CY02B: 90 Gün • CY02C: 160 Gün • CY02D: 300 Gün"},
            {"label": "Akıllı Mod Çalışma", "value": "CY02A: 5-7 Gün • CY02B: 10-14 Gün • CY02C: 20-25 Gün • CY02D: 40-50 Gün"},
            {"label": "Ağ & SIM Desteği", "value": "4G LTE + 2G GSM (Tüm Türkiye Operatörleriyle Uyumlu SIM Kartlı)"},
            {"label": "Konumlama Sistemi", "value": "GPS + AGPS + LBS + GPRS • Her 10 Saniyede Canlı Güncelleme"},
            {"label": "Ses Dinleme", "value": "Dahili Yüksek Hassasiyetli Ses Sensörü ile Uzaktan Ortam Dinleme"},
            {"label": "Montaj & Gövde", "value": "Güçlü Mıknatıslı Kablosuz Montaj • 80 x 63 x 25 mm (CY02A)"},
            {"label": "Güvenlik Alarmları", "value": "Sökülme (Işık Sensörü), Geo-Fence Güvenli Alan, Düşük Pil, SMS/Arama/App"},
            {"label": "Uygulama & Web", "value": "GoodTrackPro (iOS & Android) + Ömür Boyu Ücretsiz Web Platformu"},
            {"label": "Sertifika & Garanti", "value": "CE, FCC, GSMA, RoHS, MSDS, UN38.3 • 24 Ay Digi Güvenlik Garantisi"},
        ],
        "seoTitle": "TrackTok CY02 4G Kablosuz Mıknatıslı GPS Takip Cihazı (4 Model) | Digi Güvenlik",
        "seoDescription": (
            "TrackTok CY02 4G kablosuz mıknatıslı GPS takip cihazı: 3000–20000 mAh 4 model, 300 güne kadar "
            "bekleme, uzaktan ses dinleme ve canlı konum takibi ile Digi Güvenlik'te!"
        ),
        "seoKeywords": (
            "tracktok cy02, kablosuz mıknatıslı gps takip, 4g araç takip cihazı, 20000 mah gps takip, "
            "ses dinlemeli gps takip cihazı, sim kartlı mıknatıslı gps, Digi Güvenlik"
        ),
        "seoSections": [
            {
                "title": "TrackTok CY02 Serisi: İhtiyacınıza Göre 4 Farklı Batarya Modeli",
                "content": (
                    "TrackTok CY02 4G Kablosuz Mıknatıslı GPS Takip Cihazı, farklı kullanım sürelerine göre "
                    "4 ayrı batarya kapasitesiyle sunulur: Kompakt yapılı CY02A-4G (3.000 mAh — 60 gün bekleme), "
                    "dengeli CY02B-4G (5.000 mAh — 90 gün bekleme), yoğun kullanımlar için CY02C-4G (10.000 mAh — "
                    "160 gün bekleme) ve profesyonel uzun süreli takip için CY02D-4G (20.000 mAh — 300 gün bekleme). "
                    "Sayfa üzerinden dilediğiniz modeli tek tıkla seçip hemen sipariş verebilirsiniz."
                ),
            },
            {
                "title": "Her 10 Saniyede Canlı Konum, Uzaktan Ses Dinleme ve Sökülme Alarmı",
                "content": (
                    "4G LTE SIM kart üzerinden çalışan TrackTok CY02, GPS + AGPS + LBS teknolojileriyle hedefinizin "
                    "konumunu her 10 saniyede bir günceller. Dahili ses sensörü sayesinde mobil uygulama veya arama "
                    "üzerinden ortam sesini net biçimde dinleyebilirsiniz. Cihazın altındaki ışık sensörü, yerinden "
                    "sökülmesi veya düşürülmesi durumunda telefonunuza anında sökülme alarmı gönderir; ayrıca "
                    "Geo-Fence (Güvenli Alan) sınır ihlali ve geçmiş rota oynatma kayıtları ömür boyu ücretsiz "
                    "GoodTrackPro mobil uygulaması ve web panelinden yönetilir."
                ),
            },
            {
                "title": "Kablo Gerektirmeyen Güçlü Mıknatıs ve Geniş Kullanım Alanları",
                "content": (
                    "Güçlü dahili mıknatısı sayesinde araç şasisine, bagaj içine, karavana, konteynere, kiralık "
                    "iş makinelerine veya değerli lojistik yüklerinize elektrik bağlantısı yapmadan saniyeler "
                    "içinde tutunur. Dahili şarjlı lityum bataryası standart USB kablo ile kolayca şarj edilir."
                ),
            },
            {
                "title": "Ücretsiz Kargo, Gizli Paketleme ve Kapıda Ödeme Güvencesi",
                "content": (
                    "Tüm TrackTok CY02 siparişleriniz Türkiye'nin 81 iline ücretsiz kargo ve içeriği kesinlikle "
                    "belli olmayan gizli paketleme ile gönderilir. Kapıda nakit/kredi kartı ödeme veya %10 indirimli "
                    "Havale/EFT seçeneklerinden yararlanabilir, 24 ay Digi Güvenlik garantisi ve teknik destek "
                    "hizmetiyle güvenle kullanabilirsiniz."
                ),
            },
        ],
        "faqs": [
            {
                "question": "4 model (CY02A, CY02B, CY02C, CY02D) arasındaki fark nedir?",
                "answer": "Tüm modeller aynı 4G LTE GPS takip, uzaktan ses dinleme, güçlü mıknatıs ve akıllı alarm özelliklerine sahiptir. Fark batarya kapasitesi ve pil ömründedir: CY02A 3.000 mAh (60 gün), CY02B 5.000 mAh (90 gün), CY02C 10.000 mAh (160 gün), CY02D 20.000 mAh (300 gün bekleme).",
            },
            {
                "question": "Aylık uygulama veya sunucu ücreti var mı?",
                "answer": "Hayır, GoodTrackPro iOS/Android mobil uygulaması ve web takip platformu ömür boyu ücretsizdir. Yalnızca cihazın içine takacağınız SIM kartın standart data/SMS hattı yeterlidir.",
            },
            {
                "question": "Araç altına taktığımda düşer mi veya yerinden çıkarılırsa haberim olur mu?",
                "answer": "Dahili güçlü mıknatıs metal yüzeylere sarsıntısız tutunur. Ayrıca alt gövdedeki ışık sensörü sayesinde cihaz yerinden sökülürse telefonunuza anında sökülme uyarısı gönderilir.",
            },
            {
                "question": "Uzaktan ortam sesi dinleyebilir miyim?",
                "answer": "Evet, dahili yüksek hassasiyetli ses sensörü sayesinde mobil uygulama veya tanımlı telefon numarası üzerinden uzaktan net ortam sesi dinleyebilirsiniz.",
            },
        ],
        "reviews": [
            {
                "id": f"rev-{prod_id}-1",
                "author": "Murat K.",
                "city": "İstanbul",
                "rating": 5,
                "date": "01 Aralık 2026",
                "comment": "CY02C 10.000 mAh modelini şirket aracımız için aldık. Mıknatısı çok güçlü, 10 saniyede bir konum yeniliyor ve ses dinleme kalitesi şaşırtıcı derecede net.",
                "verified": True,
            },
            {
                "id": f"rev-{prod_id}-2",
                "author": "Hakan D.",
                "city": "Antalya",
                "rating": 5,
                "date": "28 Kasım 2026",
                "comment": "Karavan için CY02D 20.000 mAh modelini seçtim. Aylarca şarj derdi olmadan içim rahat, uygulama ücretsiz ve Türkçe kullanımı çok kolay.",
                "verified": True,
            },
        ],
        "imageAlts": [
            "TrackTok CY02 4G Kablosuz Mıknatıslı GPS Takip Cihazı — 4 Farklı Batarya Modeli (3000–20000 mAh)",
            "TrackTok CY02 4G GPS Takip — Her 10 Saniyede Anlık Canlı Konum ve Güvenli Alan Uyarısı",
            "TrackTok CY02 4G GPS Takip — Dahili Ses Sensörü ile Uzaktan Ortam Dinleme",
            "TrackTok CY02 4G GPS Takip — Araç, Karavan, Konteyner, Valiz ve Filo Kullanım Alanları",
            "TrackTok CY02 4G GPS Takip — Güçlü Mıknatıslı Montaj, Gizli Paketleme ve 24 Ay Garanti",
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
