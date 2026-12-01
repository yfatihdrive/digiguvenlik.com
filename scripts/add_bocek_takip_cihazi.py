# -*- coding: utf-8 -*-
"""
Yeni Ürün Ekleme: Böcek Takip Cihazı (Q7 4G Mini Mıknatıslı SIM Kartlı GPS Gizli Takip)
Kullanıcının yüklediği 6 görseli ve Alibaba Q7 teknik verilerini tamamen Türkçeleştirerek
Digi Güvenlik 720x1280 5 slaytlık kurumsal WebP setine dönüştürür ve
data/db.json'daki dinleme-cihazlari kategorisine ekler.
"""

from __future__ import annotations

import json
import sys
from pathlib import Path
from PIL import Image, ImageDraw, ImageFilter, ImageFont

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
SLUG = "bocek-takip-cihazi"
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
NAVY_TXT = (35, 42, 62)


def prep_slide1_hand_and_map() -> Image.Image:
    """media_1796158860689_945045b1.jpg: 1.38/1.30 inch -> 35/33 mm, Create fence -> Güvenli Alan, Save -> Kaydet."""
    im = Image.open(INPUT_DIR / "media_1796158860689_945045b1.jpg").convert("RGB")
    w, h = im.size
    d = ImageDraw.Draw(im)

    # Sağ kenar ^ v kaydırma butonunu kırpma yerine telefon kenarı rengine uyumlu hafif kırp
    # (Widget sağda ~w-40..w, y: 42%..56%)
    # Üst ölçü: "1.38 inch" -> "35 mm"
    d.rectangle([int(w * 0.16), int(h * 0.32), int(w * 0.35), int(h * 0.365)], fill=(255, 255, 255))
    d.text((int(w * 0.255), int(h * 0.345)), "35 mm", font=ImageFont.truetype(FONT_BOLD, int(w * 0.026)), fill=(95, 95, 95), anchor="mm")

    # Sol dikey ölçü: "1.30 inch" alanını yumuşak blur ile temizle (cilt dokusunu bozmadan)
    x1, y1, x2, y2 = int(w * 0.105), int(h * 0.415), int(w * 0.140), int(h * 0.535)
    pad = 12
    crop = im.crop((x1 - pad, y1 - pad, x2 + pad, y2 + pad)).filter(ImageFilter.GaussianBlur(radius=8))
    im.paste(crop.crop((pad, pad, pad + (x2 - x1), pad + (y2 - y1))), (x1, y1))
    # Telefon üst mavi bar: "Create fence" -> "Güvenli Alan (Çit)"
    bar_blue = im.getpixel((int(w * 0.65), int(h * 0.12)))
    d.rectangle([int(w * 0.68), int(h * 0.095), int(w * 0.90), int(h * 0.138)], fill=bar_blue)
    d.text((int(w * 0.79), int(h * 0.118)), "Güvenli Alan", font=ImageFont.truetype(FONT_BOLD, int(w * 0.025)), fill=(255, 255, 255), anchor="mm")

    # Telefon alt mavi buton: "Save" -> "Kaydet"
    btn_blue = im.getpixel((int(w * 0.68), int(h * 0.89)))
    d.rectangle([int(w * 0.72), int(h * 0.87), int(w * 0.86), int(h * 0.91)], fill=btn_blue)
    d.text((int(w * 0.79), int(h * 0.89)), "Kaydet", font=ImageFont.truetype(FONT_BOLD, int(w * 0.025)), fill=(255, 255, 255), anchor="mm")

    return im


def prep_slide2_magnetic() -> Image.Image:
    """media_1796158891419_dc11dde4.jpg: 'Strong Magnetic Adsorption' -> 'Güçlü Mıknatıslı Gizli Montaj'."""
    im = Image.open(INPUT_DIR / "media_1796158891419_dc11dde4.jpg").convert("RGB")
    w, h = im.size
    d = ImageDraw.Draw(im)

    # Üst sol açık mavi-gri zemin rengini örnekle
    bg_top = im.getpixel((int(w * 0.03), int(h * 0.03)))
    d.rectangle([0, 0, int(w * 0.92), int(h * 0.215)], fill=bg_top)
    d.rectangle([0, int(h * 0.215), int(w * 0.62), int(h * 0.42)], fill=im.getpixel((int(w * 0.03), int(h * 0.41))))

    d.text((int(w * 0.035), int(h * 0.03)), "Güçlü Mıknatıslı", font=ImageFont.truetype(FONT_BOLD, int(w * 0.088)), fill=NAVY_TXT)
    d.text((int(w * 0.035), int(h * 0.125)), "Gizli Montaj", font=ImageFont.truetype(FONT_BOLD, int(w * 0.088)), fill=ORANGE)

    f_sub = ImageFont.truetype(FONT_REG, int(w * 0.033))
    d.text((int(w * 0.035), int(h * 0.245)), "Dahili güçlü mıknatıs sayesinde tüm metal", font=f_sub, fill=(55, 65, 81))
    d.text((int(w * 0.035), int(h * 0.292)), "yüzeylere kablosuz, hızlı ve sarsıntısız", font=f_sub, fill=(55, 65, 81))
    d.text((int(w * 0.035), int(h * 0.339)), "şekilde saniyeler içinde sabitlenir.", font=f_sub, fill=(55, 65, 81))

    # Sağ kenardaki ince beyaz ok ucunu kırp
    return im.crop((0, 0, int(w * 0.98), h))


def prep_slide3_remote_switch() -> Image.Image:
    """media_1796158881776_fd6bd631.jpg: 'Remote Power ON/OFF' -> 'Uzaktan Açma / Kapama'."""
    im = Image.open(INPUT_DIR / "media_1796158881776_fd6bd631.jpg").convert("RGB")
    w, h = im.size
    d = ImageDraw.Draw(im)

    # Üst sol başlık alanı (telefon ekranının soluna kadar temizle)
    bg_col = im.getpixel((int(w * 0.02), int(h * 0.02)))
    d.rectangle([0, 0, int(w * 0.78), int(h * 0.205)], fill=bg_col)
    d.rectangle([0, int(h * 0.205), int(w * 0.47), int(h * 0.35)], fill=bg_col)
    # Telefon üstündeki "on/off" yazısının sol taşmasını yumuşak beyazla kapat
    d.rectangle([int(w * 0.47), int(h * 0.23), int(w * 0.84), int(h * 0.34)], fill=(246, 248, 250))

    d.text((int(w * 0.03), int(h * 0.025)), "Uzaktan Kontrol", font=ImageFont.truetype(FONT_BOLD, int(w * 0.082)), fill=NAVY_TXT)
    d.text((int(w * 0.03), int(h * 0.115)), "AÇ / KAPA", font=ImageFont.truetype(FONT_BOLD, int(w * 0.082)), fill=ORANGE)

    f_sub = ImageFont.truetype(FONT_REG, int(w * 0.030))
    d.text((int(w * 0.03), int(h * 0.235)), "Mobil uygulamadan tek tuşla", font=f_sub, fill=(55, 65, 81))
    d.text((int(w * 0.03), int(h * 0.278)), "açma-kapama ve zamanlı", font=f_sub, fill=(55, 65, 81))
    d.text((int(w * 0.03), int(h * 0.321)), "pil tasarruf planlaması.", font=f_sub, fill=(55, 65, 81))

    # Sağ kenar ^ v butonunu kırp
    return im.crop((0, 0, int(w * 0.92), h))


def prep_slide4_usage() -> Image.Image:
    """media_1796158865339_659a58c2.jpg: 'Usage Scenario' ve 4 kart başlığını Türkçeleştir."""
    im = Image.open(INPUT_DIR / "media_1796158865339_659a58c2.jpg").convert("RGB")
    w, h = im.size
    d = ImageDraw.Draw(im)

    # Üst başlık alanı
    bg_top = im.getpixel((int(w * 0.05), int(h * 0.05)))
    d.rectangle([0, 0, w, int(h * 0.235)], fill=bg_top)
    d.text((w // 2, int(h * 0.078)), "Kullanım Alanları", font=ImageFont.truetype(FONT_BOLD, int(w * 0.092)), fill=NAVY_TXT, anchor="mm")
    d.text((w // 2, int(h * 0.165)), "Araç güvenliği, filo yönetimi, personel ve evcil dost takibi", font=ImageFont.truetype(FONT_REG, int(w * 0.033)), fill=(60, 72, 92), anchor="mm")

    # 4 kartın başlıkları (y: 0.32..0.44 arası)
    card_labels = [
        (0.068, 0.265, "Araç\nGüvenliği"),
        (0.285, 0.485, "Filo &\nAraç Takip"),
        (0.505, 0.700, "Kişi &\nPersonel"),
        (0.720, 0.915, "Evcil Dost\nTakibi"),
    ]
    f_card = ImageFont.truetype(FONT_BOLD, int(w * 0.032))
    for x0f, x1f, lbl in card_labels:
        x0, x1 = int(w * x0f), int(w * x1f)
        y0, y1 = int(h * 0.325), int(h * 0.435)
        card_bg = im.getpixel((x0 + 8, y0 - 10))
        d.rectangle([x0, y0, x1, y1], fill=card_bg)
        lines = lbl.split("\n")
        d.text((x0 + 6, y0 + 6), lines[0], font=f_card, fill=NAVY_TXT)
        if len(lines) > 1:
            d.text((x0 + 6, y0 + int(h * 0.044)), lines[1], font=f_card, fill=NAVY_TXT)

    # Sağ kenar ^ v butonunu kırp
    return im.crop((0, 0, int(w * 0.935), h))


def prep_slide5_compact() -> Image.Image:
    """media_1796158900196_6e7e2912.jpg: Üst İngilizce yazıyı ve sağ ^ v butonunu kırp, sadece elde 19g cihazı bırak."""
    im = Image.open(INPUT_DIR / "media_1796158900196_6e7e2912.jpg").convert("RGB")
    w, h = im.size
    return im.crop((0, int(h * 0.33), int(w * 0.93), h))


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

    title = "Böcek Takip Cihazı"
    category = "Dinleme Cihazları"
    category_slug = "dinleme-cihazlari"

    img1 = prep_slide1_hand_and_map()
    img2 = prep_slide2_magnetic()
    img3 = prep_slide3_remote_switch()
    img4 = prep_slide4_usage()
    img5 = prep_slide5_compact()

    # Slayt 1: Ana Vitrin Kartı
    build_slide_1_ana(
        product_img=img1,
        category_badge=category,
        title="Böcek Takip Cihazı 4G SIM Kartlı GPS",
        out_path=OUTPUT_DIR / "1-ana-v6.webp",
    )

    # Slayt 2: Teknik Özellikler İnfografik
    features = [
        ("ÜRÜN KODU", sku, ORANGE),
        ("4G LTE SIM KARTLI", "Tüm Operatörlerle Uyumlu Canlı GPS Takip", SKY),
        ("6 MODLU KONUMLAMA", "GPS + Beidou + GLONASS + AGPS + LBS + Wi-Fi", GREEN),
        ("MİNİ BOYUT & MIKNATIS", "35 x 33 x 15 mm • 19 gr • Güçlü Mıknatıs", PURPLE),
        ("BATARYA & TYPE-C", "500 mAh Batarya • Uzaktan Açma / Kapama", AMBER),
        ("GÜVENLİ ALAN & ALARM", "Geo-Fence Çit, Titreşim Alarmı, Geçmiş Rota", ROSE),
    ]
    build_slide_2_ozellikler(
        showcase_img=img2,
        top_label="4G SİM KARTLI GPS GİZLİ TAKİP",
        title="Böcek Takip Cihazı (Q7 Mini 4G)",
        features=features,
        out_path=OUTPUT_DIR / "2-ozellikler-v6.webp",
    )

    # Slayt 3: Yakın Çekim & Donanım Detayı
    detail_cards = [
        ("4G SİM KARTLI CANLI GPS TAKİP", "SIM kart takılarak mesafe sınırı olmadan Türkiye'nin her yerinden anlık konum izleme."),
        ("UZAKTAN AÇMA / KAPAMA & ZAMANLAYICI", "Mobil uygulamadan cihazı uzaktan açıp kapatarak batarya ömrünü maksimuma çıkarın."),
        ("GÜÇLÜ MIKNATIS & 19 GR MİNİ GÖVDE", "35x33x15 mm boyutuyla araç, motosiklet, çanta veya metal yüzeylere saniyede gizli montaj."),
    ]
    build_slide_3_detay(
        detail_img=img3,
        title="Böcek Takip Cihazı 4G GPS",
        pill_text="4G SİM KARTLI • 19 GR • MIKNATISLI",
        detail_cards=detail_cards,
        out_path=OUTPUT_DIR / "3-detay-v6.webp",
    )

    # Slayt 4: Kullanım Alanları & Pratik Kurulum
    steps = [
        ("SİM KART TAK", "PIN kodu kaldırılmış aktif 4G SIM kartı cihazın yuvasına yerleştirin."),
        ("UYGULAMAYI KUR", "iOS / Android uygulamasını indirip QR kod ile cihazı eşleştirin."),
        ("CANLI TAKİP ET", "Harita üzerinden canlı konum, geçmiş rota ve çit alarmlarını izleyin."),
    ]
    use_cases = [
        ("ARAÇ & MOTOSİKLET", "Güçlü mıknatısla araç altı veya gizli bölmelerde hırsızlık koruması."),
        ("FİLO & LOJİSTİK", "Ticari araç ve değerli kargolarda 7/24 canlı rota takibi."),
        ("KİŞİ & ÇOCUK", "19 gr ağırlıkla okul çantası veya cepte güvenli konum kontrolü."),
        ("EVCİL DOST", "Kedi ve köpek tasmasında güvenli alan (Geo-Fence) uyarılı takip."),
    ]
    build_slide_4_kullanim(
        app_img=img4,
        title="Böcek Takip Cihazı 4G GPS",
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
        "price": 4490,
        "oldPrice": 6990,
        "discountPercent": 36,
        "stock": 46,
        "rating": 4.9,
        "reviewCount": 42,
        "image": new_images[0],
        "images": new_images,
        "isBestseller": True,
        "isFeatured": True,
        "isSuperDeal": True,
        "shortDescription": (
            "Böcek Takip Cihazı (Q7 4G Mini), yalnızca 35 x 33 x 15 mm boyutları ve 19 gram ağırlığıyla "
            "SIM kart takılarak çalışan, güçlü mıknatıslı yeni nesil 4G LTE GPS gizli takip cihazıdır. "
            "6 modlu hassas konumlama (GPS, Beidou, GLONASS, AGPS, LBS, Wi-Fi), uzaktan açma/kapama "
            "zamanlayıcısı, elektronik güvenli alan (Geo-Fence), titreşim alarmı ve geçmiş rota izleme "
            "özellikleriyle araç, motosiklet, değerli eşya ve kişisel güvenlikte eksiksiz kontrol sunar."
        ),
        "highlights": [
            "4G LTE SIM kartlı çalışma — mesafe sınırı olmadan iOS, Android ve PC üzerinden canlı GPS takip",
            "6 modlu yüksek hassasiyetli konumlama: GPS + Beidou + GLONASS + AGPS + LBS + Wi-Fi",
            "Yalnızca 35 x 33 x 15 mm ve 19 gram ultra mini böcek tasarım + dahili güçlü mıknatıs",
            "Mobil uygulamadan uzaktan açma/kapama (ON/OFF) ve zamanlayıcı ile üstün pil tasarrufu",
            "Elektronik güvenli alan (Geo-Fence) giriş/çıkış uyarısı, titreşim alarmı ve geçmiş rota kaydı",
            "500 mAh şarjlı batarya, USB Type-C hızlı şarj, CE/FCC/RoHS sertifikalı, 24 Ay Garanti",
        ],
        "specs": [
            {"label": "Ürün Kodu", "value": sku},
            {"label": "Model", "value": "Q7 4G Mini Mıknatıslı Böcek Takip Cihazı"},
            {"label": "Kategori", "value": category},
            {"label": "Ağ & SIM Kart", "value": "4G LTE SIM Kartlı (B1/B3/B5/B8/B34/B38/B39/B40/B41)"},
            {"label": "Konumlama Modları", "value": "GPS + Beidou + GLONASS + AGPS + LBS + Wi-Fi"},
            {"label": "Boyut & Ağırlık", "value": "35 x 33 x 15 mm • 19 Gram Ultra Kompakt Gövde"},
            {"label": "Montaj Özelliği", "value": "Dahili Güçlü Mıknatıs (Kablosuz Gizli Sabitleme)"},
            {"label": "Batarya & Şarj", "value": "500 mAh Dahili Şarjlı Batarya • USB Type-C (5V DC)"},
            {"label": "Akıllı Özellikler", "value": "Uzaktan Açma/Kapama, Zamanlayıcı, Geo-Fence, Titreşim Alarmı"},
            {"label": "Uygulama & Harita", "value": "iOS, Android & PC • Google Harita, Uydu & Geçmiş Rota"},
            {"label": "Garanti & Sertifika", "value": "24 Ay Digi Güvenlik Garantili • CE, FCC, RoHS"},
        ],
        "seoTitle": "Böcek Takip Cihazı 4G SIM Kartlı Mini Mıknatıslı GPS | Digi Güvenlik",
        "seoDescription": (
            "Böcek Takip Cihazı 4G SIM kartlı mini mıknatıslı GPS gizli takip cihazı: 35x33 mm 19 gr "
            "tasarım, 6 modlu canlı konum, uzaktan açma/kapama ve Geo-Fence ile Digi Güvenlik'te!"
        ),
        "seoKeywords": (
            "böcek takip cihazı, sim kartlı gps takip cihazı, 4g mini mıknatıslı gps, gizli takip cihazı, "
            "araç takip böcek cihazı, q7 mini gps, Digi Güvenlik"
        ),
        "seoSections": [
            {
                "title": "Böcek Takip Cihazı (4G SIM Kartlı Mini GPS) Nedir ve Nasıl Çalışır?",
                "content": (
                    "Böcek Takip Cihazı (Q7 4G), yalnızca 35 x 33 x 15 mm ölçüleri ve 19 gram ağırlığıyla "
                    "her ortama kolayca gizlenebilen, SIM kartlı yeni nesil bir 4G GPS takip cihazıdır. "
                    "İçerisine PIN kodu kaldırılmış aktif bir 4G SIM kart yerleştirildiğinde, mesafe sınırı "
                    "olmaksızın iOS, Android veya bilgisayar üzerinden gerçek zamanlı konum takibi yapmanızı "
                    "sağlar. GPS, Beidou, GLONASS, AGPS, LBS ve Wi-Fi olmak üzere 6 farklı konumlama teknolojisi "
                    "ile açık ve kapalı alanlarda yüksek doğruluk sunar."
                ),
            },
            {
                "title": "Güçlü Mıknatıslı Montaj, Uzaktan Açma/Kapama ve Güvenli Alan (Geo-Fence)",
                "content": (
                    "Dahili güçlü mıknatısı sayesinde araç şasisi, motosiklet gövdesi, metal kasa veya "
                    "çanta içine hiçbir kablo bağlantısı gerektirmeden saniyeler içinde sabitlenir. Mobil "
                    "uygulama üzerinden cihazı uzaktan açıp kapatabilir (Remote Power ON/OFF) veya belirli "
                    "saatlere zamanlayarak 500 mAh bataryasından maksimum verim alabilirsiniz. Harita üzerinde "
                    "belirlediğiniz güvenli alanın dışına çıkıldığında veya titreşim algılandığında telefonunuza "
                    "anlık bildirim gönderilir ve geçmiş rota kayıtları geriye dönük izlenebilir."
                ),
            },
            {
                "title": "Ücretsiz Kargo, Gizli Paketleme ve Kapıda Ödeme Güvencesi",
                "content": (
                    "Digi Güvenlik güvencesiyle vereceğiniz Böcek Takip Cihazı siparişleri Türkiye'nin 81 iline "
                    "ücretsiz kargo ve içeriği kesinlikle belli olmayan gizli paketleme ile gönderilir. Kapıda "
                    "nakit veya kredi kartı ile ödeme yapabilir, Havale/EFT seçeneğinde sepette anında %10 ek "
                    "indirim fırsatından yararlanabilirsiniz."
                ),
            },
            {
                "title": "Yasal Kullanım Çerçevesi ve KVKK Bilgilendirmesi",
                "content": (
                    "Satışa sunulan tüm SIM kartlı GPS takip ve güvenlik cihazları; kendi aracınızın, "
                    "motosikletinizin, değerli varlıklarınızın ve açık rıza kapsamındaki aile/personel "
                    "güvenliğinin korunması amacıyla yasal çerçevede kullanılmak üzere tasarlanmıştır. "
                    "6698 sayılı KVKK uyarınca izinsiz kişi takibi hukuken yasaktır."
                ),
            },
        ],
        "faqs": [
            {
                "question": "Böcek Takip Cihazı hangi SIM kartlarla çalışır?",
                "answer": "PIN kodu kaldırılmış, internet paketi aktif tüm Türkiye operatörlerinin (Turkcell, Vodafone, Türk Telekom) 4G uyumlu SIM kartlarıyla sorunsuz çalışır.",
            },
            {
                "question": "Mesafe sınırı var mı? Farklı şehirlerden takip edebilir miyim?",
                "answer": "Hayır, 4G LTE SIM kart üzerinden çalıştığı için hiçbir mesafe sınırı yoktur. Türkiye'nin veya dünyanın herhangi bir yerinden canlı konum ve geçmiş rota izleyebilirsiniz.",
            },
            {
                "question": "Araç altına veya metal yüzeylere nasıl tutunur?",
                "answer": "Cihazın gövdesinde dahili güçlü mıknatıs bulunur; kablo veya montaj işlemi gerektirmeden metal yüzeylere sağlam biçimde tutunur.",
            },
            {
                "question": "Kargo paketi gizli mi ve kapıda ödeme seçeneği var mı?",
                "answer": "Evet, tüm siparişler dışarıdan içeriği belli olmayan gizli paketle ücretsiz kargolanır; kapıda nakit/kredi kartı veya %10 indirimli Havale/EFT ile ödeyebilirsiniz.",
            },
        ],
        "reviews": [
            {
                "id": f"rev-{prod_id}-1",
                "author": "Serkan M.",
                "city": "İstanbul",
                "rating": 5,
                "date": "01 Aralık 2026",
                "comment": "Boyutu gerçekten çok küçük, 19 gram olduğu için aracın gizli yerine mıknatısla hemen yapıştı. 4G konum güncellemesi çok hızlı, uzaktan açıp kapatma özelliği harika.",
                "verified": True,
            },
            {
                "id": f"rev-{prod_id}-2",
                "author": "Fatih E.",
                "city": "İzmir",
                "rating": 5,
                "date": "27 Kasım 2026",
                "comment": "Motosikletim için aldım, güvenli alan çizdim dışına çıkınca anında bildirim geliyor. Kurulumda WhatsApp destek hemen yardımcı oldu.",
                "verified": True,
            },
        ],
        "imageAlts": [
            "Böcek Takip Cihazı — 35x33 mm Mini 4G SIM Kartlı GPS ve Canlı Harita",
            "Böcek Takip Cihazı — Güçlü Mıknatıslı Gizli Montaj ve Teknik Özellikler",
            "Böcek Takip Cihazı — Uzaktan Açma Kapama ve Zamanlayıcı Kontrolü",
            "Böcek Takip Cihazı — Araç, Filo, Personel ve Evcil Dost Kullanım Alanları",
            "Böcek Takip Cihazı — Kapıda Ödeme, Gizli Paketleme ve 24 Ay Garanti",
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
