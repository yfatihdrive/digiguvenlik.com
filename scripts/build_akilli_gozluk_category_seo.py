# -*- coding: utf-8 -*-
"""
Akıllı Gözlük Gizli Kameralar kategorisi için:
1. 10 adet 1200x675 kurumsal Digi Güvenlik WebP görseli üretir (public/uploads/categories/akilli-gozluk-gizli-kameralar/)
2. Tam kapsamlı Türkçe SEO makale JSON dosyasını oluşturur (content/categories/akilli-gozluk-gizli-kameralar.json)
"""

from __future__ import annotations

import json
from pathlib import Path
from typing import List, Tuple
from PIL import Image, ImageDraw, ImageFont

ROOT = Path(__file__).resolve().parent.parent
CAT_SLUG = "akilli-gozluk-gizli-kameralar"
OUT_IMG_DIR = ROOT / "public" / "uploads" / "categories" / CAT_SLUG
OUT_JSON = ROOT / "content" / "categories" / f"{CAT_SLUG}.json"
CACHE_DIR = ROOT / "output" / "_alibaba_gozluk"

W, H = 1200, 675
FONT_BOLD = r"C:\Windows\Fonts\segoeuib.ttf"
FONT_REG = r"C:\Windows\Fonts\segoeui.ttf"

ORANGE = (255, 96, 0)
DARK = (15, 23, 42)
NAVY = (26, 36, 56)
SLATE = (71, 85, 105)
WHITE = (255, 255, 255)
BG_LIGHT = (248, 250, 252)
SKY = (56, 189, 248)
GREEN = (34, 197, 94)
PURPLE = (168, 85, 247)


def fb(sz: int) -> ImageFont.FreeTypeFont:
    return ImageFont.truetype(FONT_BOLD, sz)


def fr(sz: int) -> ImageFont.FreeTypeFont:
    return ImageFont.truetype(FONT_REG, sz)


def wrap(d: ImageDraw.ImageDraw, text: str, font, max_w: int) -> List[str]:
    words = text.split()
    lines, cur = [], ""
    for w in words:
        cand = f"{cur} {w}".strip()
        if d.textbbox((0, 0), cand, font=font)[2] <= max_w or not cur:
            cur = cand
        else:
            lines.append(cur)
            cur = w
    if cur:
        lines.append(cur)
    return lines


def paste_fit(canvas: Image.Image, src: Image.Image, box: Tuple[int, int, int, int], pad: int = 8) -> None:
    x0, y0, x1, y1 = box
    bw, bh = (x1 - x0) - 2 * pad, (y1 - y0) - 2 * pad
    im = src.convert("RGB")
    ratio = min(bw / im.width, bh / im.height)
    nw, nh = max(1, int(im.width * ratio)), max(1, int(im.height * ratio))
    resized = im.resize((nw, nh), Image.Resampling.LANCZOS)
    canvas.paste(resized, (x0 + pad + (bw - nw) // 2, y0 + pad + (bh - nh) // 2))


def load_sample_img(slug: str, idx: int = 1) -> Image.Image:
    p = CACHE_DIR / slug / "raw" / f"raw_{idx}.jpg"
    if p.exists():
        return Image.open(p).convert("RGB")
    # Fallback any raw image
    for cand in CACHE_DIR.glob("*/raw/raw_1.jpg"):
        return Image.open(cand).convert("RGB")
    return Image.new("RGB", (600, 600), WHITE)


def render_editorial_card(
    badge: str,
    title: str,
    subtitle: str,
    bullets: List[str],
    photo: Image.Image,
    out_path: Path,
    dark_mode: bool = True,
) -> None:
    bg = DARK if dark_mode else BG_LIGHT
    fg = WHITE if dark_mode else DARK
    sub_fg = (203, 213, 225) if dark_mode else SLATE
    card_bg = NAVY if dark_mode else WHITE

    canvas = Image.new("RGB", (W, H), bg)
    d = ImageDraw.Draw(canvas)

    # Üst ince turuncu vurgu şeridi
    d.rectangle([0, 0, W, 10], fill=ORANGE)

    # Sol metin alanı (x: 48..630)
    d.rounded_rectangle([48, 46, 360, 86], radius=20, fill=ORANGE)
    d.text((204, 66), badge.upper(), font=fb(17), fill=WHITE, anchor="mm")

    y = 112
    for ln in wrap(d, title, fb(38), 570)[:3]:
        d.text((48, y), ln, font=fb(38), fill=fg)
        y += 48

    y += 10
    for ln in wrap(d, subtitle, fr(21), 565)[:3]:
        d.text((48, y), ln, font=fr(21), fill=sub_fg)
        y += 30

    y += 22
    for b in bullets[:4]:
        d.rounded_rectangle([48, y, 610, y + 58], radius=14, fill=card_bg, outline=ORANGE if dark_mode else (226, 232, 240), width=2)
        d.ellipse([66, y + 22, 80, y + 36], fill=ORANGE)
        d.text((94, y + 17), b[:56], font=fb(19), fill=fg)
        y += 70

    # Sağ vitrin fotoğraf kutusu (x: 650..1152, y: 54..622)
    d.rounded_rectangle([650, 54, 1152, 622], radius=26, fill=WHITE, outline=ORANGE, width=3)
    paste_fit(canvas, photo, (660, 64, 1142, 612), pad=10)

    # Alt marka bandı
    d.text((48, H - 36), "DİGİ GÜVENLİK  •  AKILLI GÖZLÜK GİZLİ KAMERALAR REHBERİ  •  24 AY GARANTİ", font=fb(15), fill=ORANGE)

    out_path.parent.mkdir(parents=True, exist_ok=True)
    canvas.save(out_path, format="WEBP", quality=88, method=6)
    print(f"Saved category visual: {out_path.name}")


def main() -> None:
    OUT_IMG_DIR.mkdir(parents=True, exist_ok=True)

    visuals_spec = [
        (
            "akilli-gozluk-gizli-kameralar-genel-gorunum.webp",
            "GİYİLEBİLİR TEKNOLOJİ",
            "Akıllı Gözlük Gizli Kameralar",
            "4K/1080P POV eller serbest kayıt, yapay zeka çeviri ve açık kulak Bluetooth ses bir arada.",
            [
                "Sony 8MP / 12MP / 13MP Optik Sensörler",
                "4K & 1080P EIS Titreşim Önleyici Video",
                "ChatGPT & 100 Dil Anlık Yapay Zeka Çeviri",
                "35g Ultra Hafif TR90 & IP68 Suya Dayanıklılık",
            ],
            load_sample_img("w610t-4k-8mp-pov-vlog-ai-akilli-gozluk-kamera", 1),
            True,
        ),
        (
            "akilli-gozluk-kamera-calisma-prensibi.webp",
            "ÇALIŞMA PRENSİBİ",
            "Gözlük Çerçevesine Gömülü Optik Lens",
            "Mikro kamera lensi çerçeve köşesine estetik biçimde gizlenerek doğal görünüm sunar.",
            [
                "Tek Dokunuşla Video, Fotoğraf ve Ses Kaydı",
                "Hızlı Wi-Fi ile Telefona Anında Aktarım",
                "Çift Mikrofon ENC Gürültü Engelleme",
                "Manyetik veya USB Type-C Hızlı Şarj",
            ],
            load_sample_img("l802-4k-8mp-32gb-ip68-chatgpt-akilli-gozluk-kamera", 1),
            False,
        ),
        (
            "akilli-gozluk-secim-kontrol-listesi.webp",
            "SEÇİM REHBERİ",
            "Akıllı Gözlük Kamera Seçerken 4 Kritik Kriter",
            "İhtiyacınıza en uygun modeli seçmek için sensör, ağırlık, pil ve IP koruma sınıfını karşılaştırın.",
            [
                "Çözünürlük: 8MP, 12MP veya 13MP EIS Sensör",
                "Ağırlık: 35g–52g Gün Boyu Konforlu TR90",
                "Depolama: 4GB–32GB Dahili Bellek & Wi-Fi",
                "Koruma: IP54, IP65, IP67 veya IP68 Sertifika",
            ],
            load_sample_img("w630-4k-hd-chatgpt-yarim-cerceve-ai-akilli-gozluk-kamera", 1),
            True,
        ),
        (
            "akilli-gozluk-karsilastirma-infografik.webp",
            "TEKNİK KARŞILAŞTIRMA",
            "POV Vlog, Spor, İş ve AR Modelleri",
            "Günlük güneş gözlüğü, mavi ışık filtreli ofis gözlüğü ve AR ekranlı çeviri gözlükleri.",
            [
                "W610T / W630: 4K EIS & 35g Ultra Hafif",
                "L801 / L802: 32GB Dahili Bellek & IP68",
                "V06 Spor: 13MP & 6 Eksen Jiroskop Sabitleme",
                "M12 / INMO GO3 / Rokid: AR Ekran & Teleprompter",
            ],
            load_sample_img("m12-ar-optik-dalga-kilavuzlu-100-dil-ceviri-akilli-gozluk-kamera", 1),
            False,
        ),
        (
            "akilli-gozluk-one-cikan-modeller.webp",
            "ÖNE ÇIKAN MODELLER",
            "En Çok Tercih Edilen AI Gözlük Kameralar",
            "Digi Güvenlik koleksiyonunda 24 ay garantili ve Türkçe kılavuzlu 19 özel model.",
            [
                "WST04 Sony IMX219 8MP • IP67 Manyetik Şarj",
                "G19 Sony 8MP • DeepSeek Toplantı Özeti AI",
                "CY05max • 2000 mAh Deri Şarj Kutulu",
                "Rokid 12MP 2K • Qualcomm AI İşlemci",
            ],
            load_sample_img("rokid-12mp-2k-qualcomm-ai-akilli-gozluk-kamera", 1),
            True,
        ),
        (
            "akilli-gozluk-kimler-icin-uygun.webp",
            "KULLANIM SENARYOLARI",
            "Seyahat, Spor, İş ve Günlük Yaşam",
            "Ellerinizi serbest bırakarak gördüğünüz açıdan yüksek netlikte video ve ses kaydedin.",
            [
                "Seyahat & Vlog: Birinci Şahıs (POV) Çekim",
                "Yurt Dışı & İş: 25–100 Dil Anlık Sesli Çeviri",
                "Bisiklet & Doğa: Titreşimsiz 6 Eksen EIS",
                "Toplantı & Eğitim: Sesli Not ve Transkripsiyon",
            ],
            load_sample_img("v06-spor-13mp-4k-6-eksen-eis-akilli-gozluk-kamera", 1),
            False,
        ),
        (
            "akilli-gozluk-kurulum-ve-ipuclari.webp",
            "PRATİK KURULUM",
            "3 Adımda Hızlı Eşleştirme ve Kullanım",
            "iOS ve Android uyumlu mobil uygulamalarla saniyeler içinde kurulum ve aktarım.",
            [
                "1. Manyetik veya Type-C Kablo ile Tam Şarj",
                "2. Bluetooth / Wi-Fi ile Uygulamaya Bağlanın",
                "3. Tek Dokunuş veya Sesli Komutla Kayıt Alın",
                "7/24 Türkçe Kurulum Desteği: 0 216 825 10 57",
            ],
            load_sample_img("g19-sony-8mp-2k-toplanti-notu-ai-akilli-gozluk-kamera", 1),
            True,
        ),
        (
            "akilli-gozluk-yasal-kullanim-kvkk.webp",
            "YASAL ÇERÇEVE & KVKK",
            "Sorumlu ve Yasal Kullanım Bilgilendirmesi",
            "Tüm giyilebilir kamera modelleri kişisel güvenlik ve bilgilendirilmiş kayıt içindir.",
            [
                "6698 Sayılı KVKK Mevzuatına Tam Uyum",
                "Seyahat, Spor ve Kişisel Güvenlik Amaçlı",
                "Üçüncü Kişilerin Özel Hayatına Saygı İlkesi",
                "%100 Orijinal Faturalı & 24 Ay Garantili",
            ],
            load_sample_img("y03-13mp-mavi-isik-filtreli-ai-akilli-gozluk-kamera", 1),
            False,
        ),
        (
            "akilli-gozluk-gunluk-kullanim-detay.webp",
            "ERGONOMİ & TASARIM",
            "Mavi Işık Filtreli, Fotokromik ve UV400 Camlar",
            "Güneşli açık hava veya ofis ekran ışığı için değiştirilebilir modern cam seçenekleri.",
            [
                "UV400 Polarize Güneş Gözlüğü Modelleri",
                "Güneşte Kararan Fotokromik Akıllı Camlar",
                "Bilgisayar Başında Mavi Işık Filtresi",
                "Titanyum Alaşım ve Yaylı Dayanıklı Menteşe",
            ],
            load_sample_img("l801-8mp-4k-32gb-ip68-fotokromik-akilli-gozluk-kamera", 1),
            True,
        ),
        (
            "akilli-gozluk-teknik-bakim-rehberi.webp",
            "BAKIM & GÜVENCE",
            "Uzun Ömürlü Kullanım ve Digi Güvenlik Farkı",
            "Kapıda ödeme, gizli paketleme, ücretsiz kargo ve 2 yıl teknik servis güvencesi.",
            [
                "Önce Teslim Al Sonra Ödeme Yap Avantajı",
                "Havale / EFT ile Sepette Anında %10 İndirim",
                "%100 Gizli Paketleme ve Ücretsiz Kargo",
                "24 Ay Digi Güvenlik Teknik Servis Garantisi",
            ],
            load_sample_img("cy05max-2000mah-deri-sarj-kutulu-ai-akilli-gozluk-kamera", 1),
            False,
        ),
    ]

    img_meta = []
    for fname, badge, title, sub, bullets, photo, dark in visuals_spec:
        render_editorial_card(badge, title, sub, bullets, photo, OUT_IMG_DIR / fname, dark_mode=dark)
        img_meta.append({
            "url": f"/uploads/categories/{CAT_SLUG}/{fname}",
            "alt": f"{title} — Akıllı Gözlük Gizli Kamera Rehberi",
            "caption": sub,
            "width": W,
            "height": H,
        })

    seo_doc = {
        "slug": CAT_SLUG,
        "primaryKeyword": "akıllı gözlük kamera",
        "secondaryKeywords": [
            "akıllı gözlük gizli kamera",
            "4k kameralı güneş gözlüğü",
            "yapay zeka çevirili akıllı gözlük",
            "pov video gözlüğü",
            "bluetooth sesli kameralı gözlük",
        ],
        "seoTitle": "Akıllı Gözlük Gizli Kameralar Fiyatları ve Modelleri",
        "metaDescription": "4K/8MP/13MP kamera, EIS sabitleme, ChatGPT sesli asistan ve anlık çeviri destekli akıllı gözlük gizli kamera modelleri 24 ay garanti ve kapıda ödeme ile Digi Güvenlik'te!",
        "h1": "Akıllı Gözlük Gizli Kameralar ve Yapay Zeka Destekli Giyilebilir Teknoloji",
        "ogImage": img_meta[0]["url"],
        "ogImageAlt": img_meta[0]["alt"],
        "updatedAt": "2026-12-02",
        "introParagraphs": [
            {
                "segments": [
                    {"text": "Akıllı gözlük kamera", "href": f"/kategori/{CAT_SLUG}"},
                    {"text": " modelleri, günlük güneş gözlüğü veya mavi ışık filtreli şık çerçeve görünümünü yüksek çözünürlüklü POV video kaydı, Bluetooth açık kulak ses ve yapay zeka çeviri özellikleriyle birleştirir."},
                ]
            },
            {
                "segments": [
                    {"text": "Tüm giyilebilir ve kompakt çözümleri "},
                    {"text": "gizli kameralar", "href": "/kategori/gizli-kameralar"},
                    {"text": " kategorimizde inceleyebilir, kablosuz canlı izleme odaklı alternatifler için "},
                    {"text": "wifi gizli kameralar", "href": "/kategori/wifi-gizli-kameralar"},
                    {"text": " sayfamıza göz atabilirsiniz."},
                ]
            },
        ],
        "heroImage": img_meta[0],
        "sections": [
            {
                "id": "nedir-nasil-calisir",
                "heading": "Akıllı Gözlük Gizli Kameralar Nedir, Nasıl Çalışır?",
                "paragraphs": [
                    {"text": "Akıllı gözlük gizli kameralar, çerçeve köşesine ustalıkla yerleştirilmiş 8MP, 12MP veya 13MP mikro optik lens sayesinde tam olarak baktığınız açıdan (birinci şahıs / POV) eller serbest video ve fotoğraf kaydı alabilen giyilebilir cihazlardır."},
                    {"text": "Dahili Wi-Fi ve Bluetooth modülleri üzerinden akıllı telefonunuzdaki uygulamayla eşleşir; çektiğiniz 4K veya 1080P videoları kablosuz olarak telefonunuza aktarabilir, açık kulak stereo hoparlörleriyle müzik dinleyip telefon görüşmelerinizi yanıtlayabilirsiniz."},
                ],
                "image": img_meta[1],
            },
            {
                "id": "secerken-dikkat-edilmesi-gerekenler",
                "heading": "Akıllı Gözlük Kamera Seçerken Nelere Dikkat Edilmeli?",
                "paragraphs": [
                    {"text": "Uzun süreli günlük kullanımda çerçevenin ağırlığı (35g–52g arası TR90 veya titanyum menteşeli tasarımlar) büyük konfor farkı yaratır. Hareketli dış mekân çekimleri için 6 eksenli EIS görüntü sabitleme ve IP65/IP68 suya dayanıklılık sınıfları önceliklendirilmelidir."},
                    {"text": "Yurt dışı seyahatleri, sunumlar ve iş toplantıları için ChatGPT/DeepSeek destekli anlık çeviri, sesli not ve AR dalga kılavuzlu teleprompter özelliklerine sahip M12, INMO GO3 veya Rokid serileri öne çıkar."},
                ],
                "image": img_meta[2],
            },
            {
                "id": "karsilastirma",
                "heading": "Akıllı Gözlük Kamera Modelleri Karşılaştırması",
                "paragraphs": [
                    {"text": "Koleksiyonumuzda her kullanım senaryosuna özel 19 farklı model yer alır: ultra hafif POV vlog modelleri (W610T, W630), 32GB dahili hafızalı ve IP68 korumalı iş modelleri (L801, L802), 13MP spor modelleri (V06, Y03) ve AR ekranlı profesyonel çeviri gözlükleri (M12, INMO GO3, Rokid)."},
                ],
                "image": img_meta[3],
            },
            {
                "id": "kimler-icin-uygun",
                "heading": "Kimler İçin Uygun? Başlıca Kullanım Alanları",
                "paragraphs": [
                    {"text": "Seyahat vlog içerik üreticileri, bisiklet ve outdoor spor tutkunları, çok dilli iş toplantılarına katılan profesyoneller ve günlük hayatta eller serbest kayıt kolaylığı arayan kullanıcılar için idealdir."},
                ],
                "image": img_meta[5],
            },
            {
                "id": "kurulum-ve-ipuclari",
                "heading": "Kurulum, Şarj ve Pratik Kullanım İpuçları",
                "paragraphs": [
                    {"text": "İlk kullanımdan önce manyetik veya USB Type-C kablosuyla gözlüğünüzü tam şarj edin. Ardından mobil uygulama üzerinden Bluetooth ve Wi-Fi eşleştirmesini tamamlayarak tek dokunuşla video çekimine, anlık çeviriye veya sesli asistana erişebilirsiniz."},
                ],
                "image": img_meta[6],
            },
            {
                "id": "yasal-kullanim-kvkk",
                "heading": "Yasal Kullanım ve Gizlilik (KVKK)",
                "paragraphs": [
                    {"text": "Akıllı gözlük kameralar; seyahat vlogu, spor çekimleri, kişisel güvenlik ve bilgilendirilmiş kayıt amaçlarıyla yasal çerçevede kullanılmalıdır. 6698 sayılı KVKK ve ilgili mevzuat gereğince üçüncü kişilerin özel hayatının gizliliğini ihlal eden izinsiz kayıt yapılması hukuken yasaktır."},
                ],
                "image": img_meta[7],
            },
        ],
        "faqs": [
            {
                "question": "Akıllı gözlük gizli kameralar dışarıdan belli olur mu?",
                "answer": "Hayır, kamera lensi çerçeve köşesine estetik biçimde gömülüdür; güneş gözlüğü, fotokromik veya mavi ışık filtreli şeffaf cam seçenekleriyle tamamen doğal bir gözlük görünümü sunar.",
            },
            {
                "question": "Yapay zeka anlık çeviri özelliği Türkçe destekliyor mu?",
                "answer": "Evet, AI çeviri destekli modellerimiz (25 ila 100 dil arası destekli seriler) Türkçe dâhil birçok dünya dilinde gerçek zamanlı sesli veya altyazılı çeviri imkânı sunar.",
            },
            {
                "question": "Çekilen videoları telefona nasıl aktarabilirim?",
                "answer": "Wi-Fi destekli modellerde mobil uygulama üzerinden kablosuz ve yüksek hızda aktarım yapabilir, Type-C/manyetik kablolu modellerde doğrudan bilgisayara bağlayabilirsiniz.",
            },
            {
                "question": "Garanti, kargo ve kapıda ödeme koşulları nelerdir?",
                "answer": "Tüm akıllı gözlük kameralarımız 24 ay Digi Güvenlik garantilidir; Türkiye'nin 81 iline ücretsiz kargo, %100 gizli paketleme ve kapıda nakit/kredi kartı ödeme seçeneğiyle gönderilir.",
            },
        ],
        "closing": {
            "heading": "Yeni Nesil Akıllı Gözlük Kameraları Keşfedin",
            "paragraphs": [
                {"text": "4K çözünürlük, EIS sabitleme, yapay zeka çeviri ve açık kulak stereo ses özellikleriyle donatılmış 19 farklı akıllı gözlük gizli kamera modelini 24 ay garanti ve kapıda ödeme güvencesiyle hemen sipariş verebilirsiniz."},
            ],
            "ctaPrimaryLabel": "İndirimli Ürünleri İncele",
            "ctaPrimaryHref": "/kategori/indirimli-urunler",
            "ctaSecondaryLabel": "Tüm Ürünleri Gör",
            "ctaSecondaryHref": "/urunler",
        },
        "internalLinks": [
            {"label": "Gizli Kameralar", "href": "/kategori/gizli-kameralar", "type": "category"},
            {"label": "Wifi Gizli Kameralar", "href": "/kategori/wifi-gizli-kameralar", "type": "category"},
            {"label": "Kol Saati Gizli Kameralar", "href": "/kategori/kol-saati-gizli-kameralar", "type": "category"},
            {"label": "Aksesuar Gizli Kameralar", "href": "/kategori/aksesuar-gizli-kameralar", "type": "category"},
            {"label": "KVKK ve Veri Koruma", "href": "/kurumsal/kvkk-veri-koruma", "type": "legal"},
            {"label": "Tüm Güvenlik Ürünleri", "href": "/urunler", "type": "category"},
        ],
        "images": img_meta,
    }

    OUT_JSON.parent.mkdir(parents=True, exist_ok=True)
    OUT_JSON.write_text(json.dumps(seo_doc, ensure_ascii=False, indent=2), encoding="utf-8")
    print(f"Saved category SEO JSON: {OUT_JSON}")


if __name__ == "__main__":
    main()
