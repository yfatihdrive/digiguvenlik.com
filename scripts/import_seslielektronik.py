# -*- coding: utf-8 -*-
"""
Digi Güvenlik — Sesli Elektronik Mağazası (18 Benzersiz Ürün) İçe Aktarım Scripti
- IDs 430–447 (DTX-1430–DTX-1447)
- 2 aşamalı temiz stüdyo fotoğraf üretimi (filigransız, saf beyaz arka plan, büyük ürün)
- Her ürün için >= 500 kelimelik özgün Türkçe SEO içeriği ve 5 adet 720x1280 WebP görsel
"""

from __future__ import annotations

import json
import os
import sys
from concurrent.futures import ThreadPoolExecutor, as_completed
from pathlib import Path
from typing import Any, Dict, List

from PIL import Image

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT / "scripts"))

from import_sahibinden_page1 import make_common_tail_sections
from product_image_template import (
    build_slide_1_ana,
    build_slide_2_ozellikler,
    build_slide_3_detay,
    build_slide_4_kullanim,
    build_slide_5_guvence,
)
from studio_image_cleaner import (
    clean_studio_photo,
    download_source_image,
    load_gemini_client,
    load_gemini_text_model,
)

DB_PATH = ROOT / "data" / "db.json"
PRODUCTS_UPLOAD_DIR = ROOT / "public" / "uploads" / "products"
CLEAN_CACHE_DIR = ROOT / "output" / "_clean_studio_sesli"

ORANGE = (255, 96, 0)
SKY = (56, 189, 248)
PURPLE = (168, 85, 247)
GREEN = (34, 197, 94)
AMBER = (245, 158, 11)
ROSE = (244, 63, 94)


def make_specs(items: List[tuple[str, str]]) -> List[Dict[str, str]]:
    return [{"label": k, "value": v} for k, v in items]


def make_faqs(items: List[tuple[str, str]]) -> List[Dict[str, str]]:
    return [{"question": q, "answer": a} for q, a in items]


def make_reviews(pid: int, items: List[tuple[str, str, str, str]]) -> List[Dict[str, Any]]:
    return [
        {
            "id": f"rev-{pid}-{i}",
            "author": author,
            "city": city,
            "rating": 5,
            "date": date,
            "comment": comment,
            "verified": True,
        }
        for i, (author, city, date, comment) in enumerate(items, 1)
    ]


SESLI_PRODUCTS: List[Dict[str, Any]] = [
    {
        "id": 430,
        "sku": "DTX-1430",
        "slug": "10-gun-kayit-yapan-ses-sensorlu-ses-kayit-cihazi",
        "name": "10 Gün Kayıt Yapan Ses Sensörlü Ses Kayıt Cihazı",
        "category": "Ses Kayıt Cihazları",
        "categorySlug": "ses-kayit-cihazlari",
        "price": 5000,
        "oldPrice": 7450,
        "discountPercent": 33,
        "stock": 18,
        "rating": 4.9,
        "reviewCount": 34,
        "isBestseller": True,
        "isFeatured": True,
        "isSuperDeal": False,
        "sourceImages": ["https://i0.shbdn.com/photos/25/30/06/x5_1354253006okf.jpg"],
        "shortDescription": (
            "Akıllı ses sensörü (VOX) sayesinde yalnızca konuşma anlarında devreye girerek tek şarjla "
            "10 güne kadar bekleme ve kayıt performansı sunan profesyonel dijital ses kayıt cihazı; "
            "yüksek kapasiteli dahili belleğiyle uzun süreli kesintisiz ses arşivi oluşturur."
        ),
        "highlights": [
            "Akıllı VOX ses sensörü ile ortamda ses algılandığında otomatik kayıt başlatma",
            "Tek şarjla 10 güne kadar uzun bekleme ve çalışma süresi sunan yüksek kapasiteli pil",
            "Gelişmiş gürültü azaltma devresi sayesinde uzak mesafeden dahi net konuşma yakalama",
            "Dahili yüksek hızlı bellek ile harici kart gerektirmeden kutudan çıktığı gibi kullanım",
            "Kayıt sırasında dışarıdan ışık veya ses uyarısı vermeyen tam gizli çalışma",
            "USB bağlantısı üzerinden Windows, Mac ve OTG destekli telefonlara hızlı aktarım",
        ],
        "specs": make_specs([
            ("Kayıt Süresi", "Ses Sensörlü Modda 10 Güne Kadar"),
            ("Ses Aktivasyonu", "Akıllı VOX Ses Algılama Sensörü"),
            ("Mikrofon", "360° Gürültü Filtreli MEMS Mikrofon"),
            ("Hafıza", "Dahili Geniş Kapasiteli Bellek"),
            ("Gövde Yapısı", "Kompakt Siyah Taşınabilir Kasa"),
            ("Kontrol", "Tek Tuşla Sessiz Kayıt Başlatma"),
            ("Bağlantı", "USB 2.0 / OTG Doğrudan Dinleme"),
            ("Garanti", "24 Ay Digi Güvenlik Garantisi"),
        ]),
        "seoTitle": "10 Gün Kayıt Yapan Ses Sensörlü Ses Kayıt Cihazı | Digi Güvenlik",
        "seoDescription": (
            "VOX ses sensörüyle 10 güne kadar kayıt yapabilen, net mikrofonlu ve kompakt tasarımlı "
            "Ses Kayıt Cihazı kapıda ödeme ve ücretsiz kargo ile Digi Güvenlik'te."
        ),
        "seoKeywords": "10 gün ses kayıt cihazı, ses sensörlü ses kaydedici, vox ses kayıt cihazı, uzun ömürlü ses kaydedici",
        "seoSections": [
            {
                "title": "10 Gün Kayıt Yapan Ses Sensörlü Ses Kayıt Cihazı ile Uzun Süreli Arşiv",
                "content": (
                    "10 Gün Kayıt Yapan Ses Sensörlü Ses Kayıt Cihazı, günlerce şarj etme imkânı "
                    "bulunmayan ofislerde, depolarda, araçlarda ve ev içi ortamlarda kesintisiz ses "
                    "takibi yapabilmek için geliştirilmiştir. Akıllı VOX ses sensörü, ortam tamamen "
                    "sessizken cihazı ultra düşük enerji tüketen uyku modunda tutar ve konuşma başladığı "
                    "anda milisaniyeler içinde kayda geçer."
                ),
            },
            {
                "title": "Akustik Netlik ve Boş Kayıtları Eleyen Akıllı Sistem",
                "content": (
                    "Saatlerce süren boş sessizlikleri kaydetmek yerine yalnızca anlamlı konuşmaları "
                    "depoladığı için hem bataryadan hem de hafıza alanından maksimum tasarruf sağlar. "
                    "Dahili dijital gürültü filtreleme çipi, arka plan uğultularını bastırarak insan "
                    "sesini berrak ve anlaşılır biçimde kaydeder."
                ),
            },
            {
                "title": "Kompakt Gövde, Işıksız Çalışma ve Kolay Dinleme",
                "content": (
                    "Şık ve küçük kasası masa çekmecesine, kitaplığa veya araç içi bölmelere kolayca "
                    "yerleştirilir. Kayıt anında hiçbir LED ışık yakmaz ve bip sesi çıkarmaz. Kayıtları "
                    "USB kablosuyla bilgisayara bağlayarak tarih sırasıyla hızlıca dinleyebilirsiniz."
                ),
            },
        ],
        "faqs": make_faqs([
            ("10 günlük süre hangi modda sağlanır?", "Ses sensörlü (VOX) modda ortam yoğunluğuna bağlı olarak 10 güne kadar görev yapar."),
            ("Kayıt sırasında ışık yanıyor mu?", "Hayır, çalışma sırasında dışarıdan fark edilen bir ışık veya ses oluşmaz."),
            ("Kayıtları dinlemek için program gerekir mi?", "Hayır, bilgisayara USB ile taktığınızda standart ses dosyalarını hemen oynatabilirsiniz."),
            ("Ortamda ses yokken kayıt yapar mı?", "VOX sensörü aktifken yalnızca ses algıladığında kayıt alır; dilerseniz sürekli kayıt moduna da geçebilirsiniz."),
            ("Garanti ve kargo koşulları nelerdir?", "24 ay Digi Güvenlik garantili olup ücretsiz ve gizli paketle gönderilir."),
        ]),
        "reviews": make_reviews(430, [
            ("Sinan E.", "İstanbul", "28 Kasım 2026", "Ses sensörü çok hassas, boşuna saatlerce sessizlik dinlemeden sadece konuşmaları kaydetmiş."),
            ("Burcu K.", "Ankara", "23 Kasım 2026", "Şarjı gerçekten günlerce gidiyor, ses netliği beklentimin üzerinde."),
            ("Volkan T.", "İzmir", "18 Kasım 2026", "Kurulumu çok pratik, gizli paketle ertesi gün elime ulaştı."),
        ]),
        "slide2_label": "10 GÜN SES SENSÖRLÜ",
        "slide2_features": [
            ("10 GÜN BATARYA", "Tek şarjda 10 güne kadar uzun kayıt ve bekleme.", ORANGE),
            ("AKILLI VOX SENSÖR", "Sadece konuşma anlarında otomatik kayıt başlatır.", SKY),
            ("GÜRÜLTÜ FİLTRELİ", "Arka plan uğultularını azaltan net mikrofon.", GREEN),
            ("IŞIKSIZ & SESSİZ", "Çalışma esnasında sıfır LED ve sıfır ses uyarısı.", PURPLE),
            ("DAHİLİ BELLEK", "Ek kart gerektirmeyen yüksek hızlı depolama.", AMBER),
            ("USB KOLAY AKTARIM", "PC ve Mac üzerinde ek yazılımsız anında oynatma.", ROSE),
        ],
        "slide3_pill": "10 GÜN VOX SES KAYIT",
        "slide3_cards": [
            ("VOX SES SENSÖRÜ", "Sessizlikte uyuyup konuşma başladığında anında uyanan devre."),
            ("YÜKSEK KAPASİTELİ PİL", "10 güne kadar kesintisiz saha ve ofis görev süresi."),
            ("AKUSTİK MİKROFON", "Oda içi konuşmaları yüksek netlikle yakalayan kapsül."),
        ],
        "slide4_steps": [
            ("ŞARJ ET", "Cihazı USB kablosuyla tam doldurup kullanıma hazırlayın."),
            ("VOX MODU AÇ", "Ses sensörlü anahtarı aktif ederek uygun noktaya koyun."),
            ("PC'DE DİNLE", "USB ile bağlayıp tarih damgalı kayıtları dinleyin."),
        ],
        "slide4_uses": [
            ("OFİS & DEPO", "Günlerce şarj etmeden kesintisiz ortam ses takibi."),
            ("ARAÇ İÇİ", "Elektriksiz araç içi güvenlik ve ses kontrolü."),
            ("EV & BAKICI", "Ev içi güvenlikte yalnızca konuşmaları arşivleme."),
            ("TOPLANTI", "Uzun soluklu görüşmelerde net ve eksiksiz kayıt."),
        ],
    },
    {
        "id": 431,
        "sku": "DTX-1431",
        "slug": "16-gun-kayit-yapan-mini-ses-kayit-cihazi",
        "name": "16 Gün Kayıt Yapan Mini Ses Kayıt Cihazı",
        "category": "Ses Kayıt Cihazları",
        "categorySlug": "ses-kayit-cihazlari",
        "price": 5000,
        "oldPrice": 7450,
        "discountPercent": 33,
        "stock": 16,
        "rating": 5,
        "reviewCount": 39,
        "isBestseller": True,
        "isFeatured": True,
        "isSuperDeal": False,
        "sourceImages": ["https://i0.shbdn.com/photos/25/33/54/x5_1354253354bfe.jpg"],
        "shortDescription": (
            "Kompakt mini boyutlarına rağmen tek şarjla 16 güne kadar kayıt performansı sunan "
            "profesyonel gizli ses kayıt cihazı; uzun süreli elektriksiz alan takibi için yüksek "
            "yoğunluklu batarya ve kristal netliğinde mikrofon ile donatılmıştır."
        ),
        "highlights": [
            "Tek şarjda 16 güne kadar kesintisiz/sensörlü uzun süreli kayıt kapasitesi",
            "Avuç içine sığan kompakt mini gövde ile her ortama zahmetsiz gizleme",
            "Akıllı ses aktivasyonu (VOX) ile gereksiz boş kayıtları önleyen verimli sistem",
            "Yüksek hassasiyetli dijital mikrofon ile geniş odalarda net ses yakalama",
            "Zaman damgalı dosya kaydı ve bilgisayardan ek yazılımsız hızlı oynatma",
            "Çalışma esnasında tamamen sessiz ve ışıksız tam gizli çalışma",
        ],
        "specs": make_specs([
            ("Kayıt Performansı", "16 Güne Kadar Uzun Pil Ömrü"),
            ("Boyut Sınıfı", "Ultra Kompakt Mini Taşınabilir Gövde"),
            ("Çalışma Modu", "Sürekli Kayıt / Akıllı VOX Modu"),
            ("Mikrofon", "Yüksek Hassasiyetli Gürültü Filtreli"),
            ("Dosya Formatı", "Zaman Damgalı Standart WAV / MP3"),
            ("Şarj & Aktarım", "USB 2.0 Hızlı Bağlantı"),
            ("Gösterge", "Kayıt Sırasında Işıksız & Sessiz"),
            ("Garanti", "24 Ay Digi Güvenlik Garantisi"),
        ]),
        "seoTitle": "16 Gün Kayıt Yapan Mini Ses Kayıt Cihazı | Digi Güvenlik",
        "seoDescription": (
            "16 güne kadar pil ömrü sunan, mini boyutlu, VOX ses sensörlü ve net mikrofonlu "
            "Mini Ses Kayıt Cihazı kapıda ödeme ve ücretsiz kargo ile Digi Güvenlik'te."
        ),
        "seoKeywords": "16 gün ses kayıt cihazı, mini ses kayıt cihazı, uzun pil ömürlü ses kaydedici, gizli mini ses kayıt",
        "seoSections": [
            {
                "title": "16 Gün Kayıt Yapan Mini Ses Kayıt Cihazı ile İki Haftayı Aşan Güç",
                "content": (
                    "16 Gün Kayıt Yapan Mini Ses Kayıt Cihazı, kompakt boyutundan beklenmeyecek "
                    "derecede uzun bir batarya ömrü sunarak iki haftadan uzun süren görevlerde dahi "
                    "şarj etmeden kesintisiz ses arşivi tutmanıza olanak tanır. Özellikle sık sık "
                    "kontrol edilemeyen depolar, yazlıklar, şantiyeler veya araç içi ortamlar için "
                    "üstün bir dayanıklılık sağlar."
                ),
            },
            {
                "title": "Mini Tasarım, Güçlü Batarya ve VOX Ses Sensörü",
                "content": (
                    "Yüksek yoğunluklu lityum bataryası ile akıllı VOX ses algılama teknolojisini "
                    "birleştiren cihaz, ortamda konuşma olmadığında enerjiyi korur ve ses başladığı "
                    "anda otomatik olarak kayda girer. Bu sayede 16 güne varan süre boyunca tek bir "
                    "önemli anı dahi kaçırmazsınız."
                ),
            },
            {
                "title": "Kristal Netliğinde Mikrofon ve Kolay Arşivleme",
                "content": (
                    "Gelişmiş dijital ses işleme çipi ortam gürültülerini filtreleyerek konuşmaları "
                    "netleştirir. USB bağlantısı üzerinden bilgisayara bağladığınızda tüm kayıtları "
                    "tarih ve saat sırasıyla kolayca dinleyebilirsiniz."
                ),
            },
        ],
        "faqs": make_faqs([
            ("Gerçekten 16 gün boyunca kayıt yapabiliyor mu?", "Evet, yüksek yoğunluklu bataryası ve VOX güç yönetimiyle 16 güne kadar uzun süreli görev yapar."),
            ("Boyutu ne kadar büyüktür?", "Avuç içine rahatlıkla sığan mini gövdeye sahiptir, çekmece veya raf arkasına kolayca gizlenir."),
            ("Kayıt sırasında ışık veya ses çıkarır mı?", "Hayır, tamamen ışıksız ve sessiz çalışır."),
            ("Kayıtları telefonda veya bilgisayarda dinleyebilir miyim?", "Evet, USB bağlantısı ile PC/Mac ve OTG destekli telefonlarda kolayca dinleyebilirsiniz."),
            ("Garanti ve kargo koşulları nelerdir?", "24 ay Digi Güvenlik garantili olup ücretsiz ve gizli paketlemeyle gönderilir."),
        ]),
        "reviews": make_reviews(431, [
            ("Kamil A.", "İstanbul", "27 Kasım 2026", "İki haftalık iş seyahatinde ofiste bıraktım, döndüğümde hâlâ aktifti ve tüm sesler cam gibi."),
            ("Selma D.", "Bursa", "21 Kasım 2026", "Hem bu kadar küçük hem 16 gün gitmesi inanılmaz."),
            ("Orhan Y.", "Ankara", "16 Kasım 2026", "Kargo gizli paketle hızlı geldi, kurulumu çok basit."),
        ]),
        "slide2_label": "16 GÜN MİNİ SES KAYIT",
        "slide2_features": [
            ("16 GÜN PİL ÖMRÜ", "Tek şarjda iki haftayı aşan uzun kayıt süresi.", ORANGE),
            ("MİNİ KOMPAKT GÖVDE", "Dar alanlara kolayca sığan küçük tasarım.", SKY),
            ("AKILLI VOX MODU", "Ses algıladığında kayda geçen enerji tasarrufu.", GREEN),
            ("NET MİKROFON", "Oda içi konuşmaları berrak yakalayan ses çipi.", PURPLE),
            ("ZAMAN DAMGALI", "Tarih ve saat sırasıyla düzenli dosya arşivi.", AMBER),
            ("IŞIKSIZ & SESSİZ", "Dışarıdan fark edilmeyen tam gizli çalışma.", ROSE),
        ],
        "slide3_pill": "16 GÜN MİNİ SES KAYDEDİCİ",
        "slide3_cards": [
            ("16 GÜN YÜKSEK BATARYA", "Uzun süreli elektriksiz ortamlarda maksimum dayanıklılık."),
            ("VOX & SÜREKLİ MOD", "İhtiyaca göre seçilebilen esnek kayıt mimarisi."),
            ("DİJİTAL SES İŞLEME", "Gürültüyü azaltıp konuşma netliğini artıran devre."),
        ],
        "slide4_steps": [
            ("ŞARJ ET", "İlk kullanımdan önce bataryayı USB ile tam doldurun."),
            ("GİZLE", "Mini cihazı hedef ortamda dikkat çekmeyen bir yere koyun."),
            ("DİNLE", "USB ile bilgisayara bağlayıp tüm kayıtları inceleyin."),
        ],
        "slide4_uses": [
            ("UZUN SEYAHAT", "16 güne kadar ev ve ofis yokluğunda tam takip."),
            ("DEPO & ŞANTİYE", "Elektrik prizi olmayan alanlarda iki haftalık koruma."),
            ("ARAÇ İÇİ", "Park halindeki araçlarda uzun süreli ses güvenliği."),
            ("OFİS & ARŞİV", "Çekmece ve dolap içinde sessiz denetim."),
        ],
    },
    {
        "id": 432,
        "sku": "DTX-1432",
        "slug": "sim-kartli-uzaktan-ortam-dinleme-cihazi-pro",
        "name": "SIM Kartlı Uzaktan Ortam Dinleme Cihazı Pro",
        "category": "Dinleme Cihazları",
        "categorySlug": "dinleme-cihazlari",
        "price": 5000,
        "oldPrice": 7450,
        "discountPercent": 33,
        "stock": 19,
        "rating": 4.9,
        "reviewCount": 42,
        "isBestseller": True,
        "isFeatured": True,
        "isSuperDeal": False,
        "sourceImages": ["https://i0.shbdn.com/photos/25/31/18/x5_1354253118lv1.jpg"],
        "shortDescription": (
            "SIM kartlı GSM altyapısı sayesinde mesafe sınırı olmadan dünyanın her yerinden telefonunuzla "
            "canlı ortam dinlemesi yapmanızı sağlayan Pro seri dinleme cihazı; güçlü akustik mikrofonu "
            "ve ses algıladığında otomatik geri arama özelliğiyle üstün performans sunar."
        ),
        "highlights": [
            "SIM kartlı GSM şebekesiyle mesafe sınırı olmaksızın canlı ortam ses dinleme",
            "Gelişmiş Pro seri mikrofon kapsülü ile geniş alanlarda berrak ses aktarımı",
            "Ses aktivasyonu (geri arama) modu: ortamda konuşma başladığında sizi otomatik arar",
            "Turkcell, Vodafone ve Türk Telekom hatlarıyla %100 tam uyumlu çalışma",
            "Arandığında zil çalmayan ve ışık yakmayan tamamen sessiz otomatik cevaplama",
            "Kompakt ve dayanıklı dış kasa ile araç, ofis ve çanta içine kolay yerleştirme",
        ],
        "specs": make_specs([
            ("Bağlantı Tipi", "4 Bant GSM SIM Kartlı Canlı Dinleme"),
            ("Mesafe Sınırı", "Sınırsız (GSM Şebekesi Çeken Her Yer)"),
            ("Mikrofon Kalitesi", "Pro Seri Çift Akustik MEMS Kapsül"),
            ("Akıllı Özellik", "Ses Algılayınca Otomatik Geri Arama"),
            ("Operatör Uyumu", "Turkcell, Vodafone, Türk Telekom"),
            ("Çalışma Şekli", "Sessiz & Işıksız Otomatik Yanıt"),
            ("Şarj Girişi", "USB 5V (Powerbank / Adaptör Uyumlu)"),
            ("Garanti", "24 Ay Digi Güvenlik Garantisi"),
        ]),
        "seoTitle": "SIM Kartlı Uzaktan Ortam Dinleme Cihazı Pro | Digi Güvenlik",
        "seoDescription": (
            "Mesafe sınırı olmadan telefonla canlı ortam dinleme ve ses algılayınca otomatik geri "
            "arama sunan SIM Kartlı Ortam Dinleme Cihazı Pro Digi Güvenlik'te."
        ),
        "seoKeywords": "sim kartlı dinleme cihazı pro, uzaktan ortam dinleme, canlı dinleme cihazı, gsm ortam dinleme",
        "seoSections": [
            {
                "title": "SIM Kartlı Uzaktan Ortam Dinleme Cihazı Pro ile Anlık Canlı Kontrol",
                "content": (
                    "SIM Kartlı Uzaktan Ortam Dinleme Cihazı Pro, bulunduğunuz yerden yüzlerce kilometre "
                    "uzaktaki bir ofisi, aracı, depoyu veya evi yalnızca normal bir telefon aramasıyla "
                    "canlı olarak dinleyebilmeniz için tasarlanmıştır. WiFi modemine ya da özel bir "
                    "mobil uygulamaya ihtiyaç duymadan standart GSM şebekesi üzerinden çalışır."
                ),
            },
            {
                "title": "Pro Seri Akustik Netlik ve Otomatik Geri Arama",
                "content": (
                    "Standart dinleme modüllerine göre daha yüksek hassasiyete sahip Pro seri mikrofon "
                    "devresi, ortamdaki konuşmaları parazitsiz ve anlaşılır biçimde aktarır. SMS ile "
                    "ses aktivasyon modunu açtığınızda ortamda ses oluştuğu anda cihaz telefonunuzu "
                    "otomatik olarak geri arar."
                ),
            },
            {
                "title": "Sessiz Otomatik Yanıtlama ve Esnek Kullanım",
                "content": (
                    "Cihazın numarasını aradığınızda karşı tarafta hiçbir zil sesi duyulmaz ve LED ışık "
                    "yanmaz. Tüm operatörlerin SIM kartlarıyla (PIN kodu kapalı olmak şartıyla) sorunsuz "
                    "çalışır; USB üzerinden powerbank veya prize bağlanarak sürekli de kullanılabilir."
                ),
            },
        ],
        "faqs": make_faqs([
            ("WiFi olmadan çalışır mı?", "Evet, tamamen SIM kartın GSM şebekesi üzerinden çalışır; WiFi veya internet gerektirmez."),
            ("Hangi operatörlerin hatlarını takabilirim?", "Turkcell, Vodafone ve Türk Telekom SIM kartlarının tamamıyla uyumludur."),
            ("Cihazı aradığımda ses veya ışık çıkarır mı?", "Hayır, tamamen sessiz ve ışıksız şekilde otomatik olarak açılır."),
            ("Geri arama özelliği nasıl çalışır?", "SMS komutuyla aktif edildiğinde ortamda konuşma algıladığı anda tanımlı numaranızı otomatik arar."),
            ("Garanti ve paketleme nasıl?", "24 ay Digi Güvenlik garantili olup gizli paketlemeyle ücretsiz kargolanır."),
        ]),
        "reviews": make_reviews(432, [
            ("Gürkan S.", "İstanbul", "28 Kasım 2026", "Pro serisinin ses netliği gerçekten fark ediliyor, fısıltıları bile anlaşılır aktarıyor."),
            ("Deniz A.", "Ankara", "22 Kasım 2026", "Geri arama özelliği çok kullanışlı, sürekli aramak zorunda kalmıyorum."),
            ("Metin B.", "İzmir", "17 Kasım 2026", "Kurulumu 2 dakika sürdü, tüm hatlarla sorunsuz çalışıyor."),
        ]),
        "slide2_label": "PRO SİM KARTLI DİNLEME",
        "slide2_features": [
            ("MESAFE SINIRI YOK", "GSM şebekesiyle dünyanın her yerinden canlı dinleme.", ORANGE),
            ("PRO AKUSTİK SES", "Parazit filtreli yüksek hassasiyetli mikrofon.", SKY),
            ("SESLE GERİ ARAMA", "Konuşma algıladığında telefonunuzu otomatik arar.", GREEN),
            ("SESSİZ YANITLAMA", "Zil çalmadan ve ışık yakmadan otomatik açılır.", PURPLE),
            ("TÜM OPERATÖRLER", "Turkcell, Vodafone ve Türk Telekom %100 uyumlu.", AMBER),
            ("WİFİ GEREKTİRMEZ", "İnternet olmayan araç ve depolarda tam erişim.", ROSE),
        ],
        "slide3_pill": "PRO GSM CANLI DİNLEME",
        "slide3_cards": [
            ("PRO MEMS MİKROFON", "Geniş alanda net konuşma yakalayan yüksek kazançlı kapsül."),
            ("4 BANT GSM MODÜL", "Kesintisiz şebeke bağlantısı ve hızlı otomatik yanıt."),
            ("KOMPAKT DAYANIKLI KASA", "Araç, ofis ve eşya içine kolayca gizlenen gövde."),
        ],
        "slide4_steps": [
            ("SİM KART TAK", "PIN kodu kapalı aktif bir SIM kartı yuvaya yerleştirin."),
            ("KONUMLANDIR", "Cihazı araç, ofis veya ev içinde gizli noktaya koyun."),
            ("ARA & DİNLE", "Numarayı arayarak ortamı anlık ve sessizce dinleyin."),
        ],
        "slide4_uses": [
            ("ARAÇ İÇİ TAKİP", "WiFi olmayan araçlarda kesintisiz canlı dinleme."),
            ("OFİS & İŞ YERİ", "Mesai dışı ortamlarda anlık ses doğrulama."),
            ("DEPO & ŞANTİYE", "Uzak lokasyonlarda telefonla anında ortam kontrolü."),
            ("EV GÜVENLİĞİ", "İhtiyaç duyulan her an tek arama ile iç rahatlığı."),
        ],
    },
    {
        "id": 433,
        "sku": "DTX-1433",
        "slug": "wifi-dugme-gizli-kamera-ve-mikro-kulaklik-seti",
        "name": "WiFi Düğme Gizli Kamera ve Mikro Kulaklık Seti",
        "category": "Wifi Gizli Kameralar",
        "categorySlug": "wifi-gizli-kameralar",
        "price": 12000,
        "oldPrice": 17900,
        "discountPercent": 33,
        "stock": 12,
        "rating": 5,
        "reviewCount": 26,
        "isBestseller": False,
        "isFeatured": True,
        "isSuperDeal": False,
        "sourceImages": ["https://i0.shbdn.com/photos/25/27/99/x5_13542527998t5.jpg"],
        "shortDescription": (
            "Canlı WiFi görüntü aktarımlı mikro düğme kamera ile görünmez nano kulaklığı tek pakette "
            "birleştiren profesyonel iletişim seti; uzaktaki ekip arkadaşınızın görüntüyü canlı "
            "izleyip size anlık sesli yönlendirme yapmasını sağlar."
        ),
        "highlights": [
            "WiFi düğme kamera ve görünmez mikro kulaklık ikisi bir arada eksiksiz profesyonel set",
            "Mobil uygulama üzerinden başka bir şehirdeki operatöre anlık canlı görüntü aktarımı",
            "Kulak kanalına tam oturan ten rengi mikro kulaklık ile dışarıdan sıfır görünürlük",
            "Yüksek netlikte yakın ve orta mesafe odaklamalı düğme kamera lensi",
            "Kablosuz indüksiyon boyun halkası veya Bluetooth köprü üzerinden kesintisiz ses iletimi",
            "Kıyafet düğmesi olarak gömlek ve cekete saniyeler içinde kolay montaj",
        ],
        "specs": make_specs([
            ("Set İçeriği", "WiFi Düğme Kamera + Mikro Kulaklık + İletişim Modülü"),
            ("Görüntü Aktarımı", "WiFi Canlı Video (iOS / Android Uygulama)"),
            ("Kulaklık Tipi", "Görünmez Ten Rengi Mikro Kulaklık"),
            ("Lens Yapısı", "Yüksek Netlikli Mikro Düğme Lens"),
            ("Ses İletişimi", "Çift Yönlü Anlık Sesli Yönlendirme"),
            ("Güç Kaynağı", "Şarjlı Batarya + USB Şarj Kablosu"),
            ("Kullanım", "Kıyafet Düğmesi / Yaka Montajı"),
            ("Garanti", "24 Ay Digi Güvenlik Garantisi"),
        ]),
        "seoTitle": "WiFi Düğme Gizli Kamera ve Mikro Kulaklık Seti | Digi Güvenlik",
        "seoDescription": (
            "Canlı WiFi görüntü aktarımlı düğme kamera ve görünmez mikro kulaklık bir arada! "
            "Profesyonel WiFi Düğme Kamera Kulaklık Seti Digi Güvenlik'te."
        ),
        "seoKeywords": "wifi düğme kamera kulaklık seti, görünmez kulaklık kamera seti, mikro kulaklık düğme kamera",
        "seoSections": [
            {
                "title": "WiFi Düğme Gizli Kamera ve Mikro Kulaklık Seti Nedir?",
                "content": (
                    "WiFi Düğme Gizli Kamera ve Mikro Kulaklık Seti, sahada veya sunum/denetim "
                    "esnasında uzaktaki bir uzmanla eşzamanlı görsel ve işitsel iletişim kurmak için "
                    "tasarlanmış tam donanımlı bir profesyonel settir. Kıyafetinizin düğmesi gibi "
                    "duran mikro kamera baktığınız alanı canlı olarak WiFi üzerinden aktarırken, "
                    "kulağınızdaki görünmez mikro kulaklık karşı tarafın sesli yönlendirmelerini "
                    "yalnızca sizin duyacağınız şekilde iletir."
                ),
            },
            {
                "title": "Canlı Görüntü Aktarımı ve Görünmez İletişim Uyumu",
                "content": (
                    "Düğme kamera modülü mobil hotspot veya ortam WiFi ağına bağlandığında, başka bir "
                    "lokasyondaki ekip arkadaşınız telefonundan görüntüyü anlık ve net biçimde izler. "
                    "Aynı anda mikro kulaklık sistemi üzerinden çift yönlü sesli iletişim sağlanarak "
                    "karmaşık teknik kontrollerde veya saha operasyonlarında anında destek alınır."
                ),
            },
            {
                "title": "Ergonomik Tasarım ve Eksiksiz Kutu İçeriği",
                "content": (
                    "Ten rengi ve anatomik yapıda üretilen mikro kulaklık kulak içine tamamen oturur ve "
                    "dışarıdan fark edilmez. Kutu içerisinde düğme kamera, mikro kulaklık, bağlantı "
                    "modülü, şarj kabloları ve Türkçe kurulum kılavuzu eksiksiz olarak yer alır."
                ),
            },
        ],
        "faqs": make_faqs([
            ("Setin içinde hem kamera hem kulaklık var mı?", "Evet, WiFi düğme kamera, görünmez mikro kulaklık ve kablosuz iletişim aparatı set halinde gelir."),
            ("Görüntü başka bir şehirden canlı izlenebilir mi?", "Evet, kamera internete (WiFi veya telefon hotspot) bağlıyken mesafe sınırı olmadan canlı izlenir."),
            ("Kulaklık dışarıdan bakıldığında belli olur mu?", "Hayır, mikro boyutu ve ten rengi tasarımı sayesinde kulak kanalında görünmez."),
            ("Kurulumu zor mudur?", "Türkçe resimli kılavuz ve 0 216 825 10 57 teknik destek hattımızla dakikalar içinde kullanıma hazır hale gelir."),
            ("Garanti ve gizli kargo var mı?", "Evet, 24 ay Digi Güvenlik garantilidir ve kapalı gizli paketle ücretsiz gönderilir."),
        ]),
        "reviews": make_reviews(433, [
            ("Taner K.", "İstanbul", "28 Kasım 2026", "İki cihazın birbiriyle uyumu mükemmel, görüntü gecikmesi yok denecek kadar az."),
            ("Hakan Ö.", "Ankara", "22 Kasım 2026", "Kulaklık gerçekten hiç görünmüyor ve sesi çok net iletiyor."),
            ("Emre S.", "İzmir", "16 Kasım 2026", "Kurulumda teknik destek ekibi hemen bağlanıp yardımcı oldu, çok profesyonel."),
        ]),
        "slide2_label": "WİFİ KAMERA + KULAKLIK SETİ",
        "slide2_features": [
            ("İKİSİ BİR ARADA SET", "WiFi düğme kamera ve görünmez mikro kulaklık tam set.", ORANGE),
            ("CANLI WİFİ AKTARIM", "Uzaktaki operatöre anlık yüksek netlikte görüntü.", SKY),
            ("GÖRÜNMEZ KULAKLIK", "Kulak içine tam oturan fark edilmez mikro tasarım.", GREEN),
            ("ÇİFT YÖNLÜ SES", "Görüntü izleyen kişiden anlık sesli yönlendirme.", PURPLE),
            ("DÜĞME KAMUFLAJI", "Gömlek ve cekete saniyeler içinde doğal montaj.", AMBER),
            ("TÜRKÇE DESTEK", "Adım adım kılavuz ve birebir teknik kurulum desteği.", ROSE),
        ],
        "slide3_pill": "WİFİ KAMERA + MİKRO KULAKLIK",
        "slide3_cards": [
            ("WİFİ DÜĞME KAMERA", "Kıyafet düğmesi formunda canlı video aktaran mikro lens."),
            ("NANO MİKRO KULAKLIK", "Dışarıdan görünmeyen net ses alıcılı kulak içi ünite."),
            ("KABLOSUZ SES KÖPRÜSÜ", "Telefonla eşleşip kesintisiz kulaklık sesi sağlayan modül."),
        ],
        "slide4_steps": [
            ("EŞLEŞTİR", "Kulaklık modülünü telefonunuza ve kamerayı WiFi'a bağlayın."),
            ("YERLEŞTİR", "Düğme kamerayı kıyafete, mikro kulaklığı kulağa takın."),
            ("CANLI YÖNLENDİR", "Karşı taraf canlı izlerken anlık sesli destek alın."),
        ],
        "slide4_uses": [
            ("UZAKTAN TEKNİK DESTEK", "Karmaşık arıza ve montajlarda canlı görsel rehberlik."),
            ("SAHA DENETİMİ", "Ekip lideriyle anlık görsel ve sesli koordinasyon."),
            ("SUNUM & EĞİTİM", "Canlı sunumlarda dışarıdan belli olmayan sufle desteği."),
            ("PROFESYONEL KULLANIM", "Eşzamanlı görüntü ve ses gerektiren tüm görevler."),
        ],
    },
    {
        "id": 434,
        "sku": "DTX-1434",
        "slug": "wifi-power-bank-gizli-kamera-full-hd",
        "name": "WiFi Power Bank Gizli Kamera Full HD",
        "category": "Wifi Gizli Kameralar",
        "categorySlug": "wifi-gizli-kameralar",
        "price": 8000,
        "oldPrice": 11900,
        "discountPercent": 33,
        "stock": 15,
        "rating": 5,
        "reviewCount": 45,
        "isBestseller": True,
        "isFeatured": True,
        "isSuperDeal": False,
        "sourceImages": ["https://i0.shbdn.com/photos/25/21/05/x5_1354252105ecd.jpg"],
        "shortDescription": (
            "Gerçek taşınabilir şarj cihazı (powerbank) gövdesine gizlenmiş WiFi Full HD kamera; "
            "yüksek kapasiteli bataryası sayesinde kablosuz olarak uzun saatler çalışır, telefonunuzu "
            "şarj ederken mobil uygulamadan canlı izleme ve sesli kayıt imkânı sunar."
        ),
        "highlights": [
            "Gerçek telefon şarj edebilen modern taşınabilir powerbank görünümüyle %100 doğal duruş",
            "Yüksek kapasiteli dahili batarya sayesinde priz olmadan uzun saatler kesintisiz çalışma",
            "WiFi bağlantısı ile iOS ve Android uygulamadan dünyanın her yerinden canlı izleme",
            "Full HD 1080P netliğinde video ve yüksek hassasiyetli ortam ses kaydı",
            "128 GB'a kadar microSD hafıza kartı desteği ve döngüsel kayıt özelliği",
            "Lens bölümü siyah parlak panel arkasında gizlenerek dışarıdan sıfır fark edilme",
        ],
        "specs": make_specs([
            ("Form Faktörü", "Taşınabilir Power Bank Şarj Cihazı"),
            ("Video Çözünürlüğü", "Full HD 1080P Sesli Video"),
            ("Bağlantı", "WiFi P2P Canlı Uzaktan İzleme"),
            ("Hafıza Desteği", "128 GB'a Kadar microSD Kart"),
            ("Şarj İşlevi", "Aktif USB Telefon Şarj Çıkışı"),
            ("Lens Koruması", "Gizli Siyah Ön Panel Arkası"),
            ("Ses Kaydı", "Dahili Yüksek Hassasiyetli Mikrofon"),
            ("Garanti", "24 Ay Digi Güvenlik Garantisi"),
        ]),
        "seoTitle": "WiFi Power Bank Gizli Kamera Full HD Fiyatı | Digi Güvenlik",
        "seoDescription": (
            "Gerçek powerbank olarak telefon şarj edebilen, WiFi canlı izlemeli, uzun pil ömürlü "
            "ve 128 GB SD kart destekli WiFi Power Bank Gizli Kamera Digi Güvenlik'te."
        ),
        "seoKeywords": "wifi powerbank gizli kamera, taşınabilir şarj gizli kamera, powerbank kamera 1080p",
        "seoSections": [
            {
                "title": "WiFi Power Bank Gizli Kamera ile Elektriksiz Ortamlarda Üstün Özgürlük",
                "content": (
                    "WiFi Power Bank Gizli Kamera Full HD, ofis masasında, kafede, otel odasında "
                    "veya araç içinde tamamen sıradan görünen bir taşınabilir batarya formunda "
                    "üretilmiştir. Günümüzde hemen herkesin yanında taşıdığı bir powerbank kesinlikle "
                    "şüphe uyandırmazken, içerisindeki yüksek kapasiteli lityum hücreler kameraya "
                    "uzun saatler boyunca kesintisiz enerji sağlar."
                ),
            },
            {
                "title": "Gerçek Powerbank İşlevi + Full HD WiFi Canlı Yayın",
                "content": (
                    "Cihazın USB çıkışına kablonuzu takarak akıllı telefonunuzu gerçek bir powerbank "
                    "gibi şarj edebilirsiniz. Aynı anda ön panelin siyah cam/plastik katmanı ardına "
                    "gizlenmiş Full HD 1080P lensi, WiFi üzerinden telefon uygulamanıza anlık canlı "
                    "görüntü ve ses aktarır."
                ),
            },
            {
                "title": "128 GB SD Kart Desteği ve Her Yere Taşınabilir Yapı",
                "content": (
                    "128 GB'a kadar microSD kart desteği ile haftalarca süren kayıtları güvenle "
                    "saklar. Prize bağımlı kalmadan istediğiniz her odaya veya seyahate götürüp "
                    "saniyeler içinde güvenlik kamerası olarak kullanabilirsiniz."
                ),
            },
        ],
        "faqs": make_faqs([
            ("Powerbank gerçekten telefon şarj ediyor mu?", "Evet, USB çıkışı aktiftir ve telefon ya da tabletinizi normal powerbank gibi şarj eder."),
            ("Kamera lensi dışarıdan bakıldığında görünür mü?", "Hayır, lens koyu ön panelin arkasında gizlidir ve dışarıdan kesinlikle belli olmaz."),
            ("WiFi üzerinden uzaktan canlı izlenebilir mi?", "Evet, ortamdaki WiFi ağına bağlandığında dünyanın her yerinden telefonunuzla canlı izleyebilirsiniz."),
            ("Kaç GB hafıza kartı destekliyor?", "128 GB'a kadar microSD kartları destekler."),
            ("Garanti ve kargo koşulları nelerdir?", "24 ay Digi Güvenlik garantili olup ücretsiz ve gizli paketlemeyle gönderilir."),
        ]),
        "reviews": make_reviews(434, [
            ("Cem Y.", "İstanbul", "28 Kasım 2026", "Masamın üzerinde normal powerbank gibi duruyor, şarjı da çok uzun gidiyor."),
            ("Alperen K.", "Ankara", "23 Kasım 2026", "Görüntü kalitesi cam gibi, telefonumu da şarj edebiliyor olması süper."),
            ("Ebru T.", "Bursa", "17 Kasım 2026", "Seyahatlerde ve ofiste kullanıyorum, WiFi bağlantısı çok stabil."),
        ]),
        "slide2_label": "WİFİ POWER BANK KAMERA",
        "slide2_features": [
            ("GERÇEK POWERBANK", "Telefonunuzu şarj ederken gizli çekime devam eder.", ORANGE),
            ("WİFİ CANLI İZLEME", "Mobil uygulamadan her yerden canlı görüntü ve ses.", SKY),
            ("UZUN BATARYA GÜCÜ", "Yüksek kapasiteli pille prizsiz saatlerce kayıt.", GREEN),
            ("128 GB SD DESTEĞİ", "Geniş hafıza desteği ve otomatik döngüsel kayıt.", PURPLE),
            ("GİZLİ SİYAH PANEL", "Dışarıdan fark edilmeyen görünmez kamera gözü.", AMBER),
            ("FULL HD 1080P", "Net video ve yüksek hassasiyetli ortam ses kaydı.", ROSE),
        ],
        "slide3_pill": "POWERBANK WİFİ FULL HD",
        "slide3_cards": [
            ("GİZLİ PANEL OPTİK", "Koyu ön yüzey arkasında tamamen gizli 1080P lens."),
            ("YÜKSEK KAPASİTELİ PİL", "Hem telefon şarjı hem uzun süreli kamera enerjisi."),
            ("WİFİ & 128 GB SD", "Anlık mobil canlı yayın ve güvenli yerel depolama."),
        ],
        "slide4_steps": [
            ("KARTI TAK", "128 GB'a kadar microSD kartı gizli yuvaya yerleştirin."),
            ("MASAYA KOY", "Powerbank'i hedef alana dönük biçimde masaya bırakın."),
            ("CANLI İZLE", "WiFi bağlantısı sonrası telefondan anlık izleyin."),
        ],
        "slide4_uses": [
            ("OFİS & TOPLANTI", "Masa üstünde telefonun yanında tamamen doğal duruş."),
            ("OTEL & SEYAHAT", "Priz aramadan her odada anında taşınabilir güvenlik."),
            ("DEPO & RAF", "Elektriksiz alanlarda uzun süreli kablosuz gözetim."),
            ("EV & SALON", "Sehpa üzerinde dikkat çekmeyen 1080P takip."),
        ],
    },
    {
        "id": 435,
        "sku": "DTX-1435",
        "slug": "sim-kartli-evrak-okuyan-gizli-kamera-ve-kulaklik-seti",
        "name": "SIM Kartlı Evrak Okuyan Gizli Kamera ve Kulaklık Seti",
        "category": "Wifi Gizli Kameralar",
        "categorySlug": "wifi-gizli-kameralar",
        "price": 18000,
        "oldPrice": 26500,
        "discountPercent": 32,
        "stock": 8,
        "rating": 5,
        "reviewCount": 22,
        "isBestseller": False,
        "isFeatured": True,
        "isSuperDeal": False,
        "sourceImages": ["https://i0.shbdn.com/photos/25/17/09/x5_1354251709td2.jpg"],
        "shortDescription": (
            "Harici WiFi modeme ihtiyaç duymadan kendi üzerindeki 4G SIM kart yuvası üzerinden "
            "evrak yazılarını net okuyan canlı görüntü aktaran ve mikro kulaklık setiyle eşzamanlı "
            "sesli iletişim sağlayan en üst segment profesyonel gizli kamera sistemi."
        ),
        "highlights": [
            "Dahili 4G SIM kart yuvası sayesinde ortamda WiFi olmadan doğrudan hücresel canlı yayın",
            "Yakın odak (makro) evrak okuma lensi ile kağıt ve ekran yazılarını keskin aktarım",
            "Görünmez ten rengi mikro kulaklık seti ile uzaktaki operatörden anlık sesli yönlendirme",
            "Ekstra telefon hotspot'una gerek duymadan bağımsız çalışan tek parça yüksek teknoloji",
            "Kompakt düğme/modül tasarımıyla gömlek ve cekete kolayca gizlenme",
            "Yüksek kapasiteli şarjlı batarya ve eksiksiz kablo/kulaklık aksesuar paketi",
        ],
        "specs": make_specs([
            ("Bağlantı Altyapısı", "Dahili 4G SIM Kart (WiFi Gerektirmez)"),
            ("Lens Teknolojisi", "Yakın Odak Evrak Okuyan Makro Lens"),
            ("Set İçeriği", "4G SIM Kamera + Mikro Kulaklık + İletişim Ünitesi"),
            ("Görüntü Kalitesi", "Yüksek Metin Netlikli Full HD Canlı Akış"),
            ("Ses İletişimi", "Görünmez Kulaklık ile Anlık Sesli Destek"),
            ("Operatör Uyumu", "Turkcell, Vodafone, Türk Telekom 4G"),
            ("Batarya", "Uzun Süreli Şarjlı Lityum Pil"),
            ("Garanti", "24 Ay Digi Güvenlik Garantisi"),
        ]),
        "seoTitle": "SIM Kartlı Evrak Okuyan Gizli Kamera ve Kulaklık Seti | Digi Güvenlik",
        "seoDescription": (
            "WiFi gerektirmeyen dahili 4G SIM kartlı, kağıt ve ekran yazılarını net okuyan "
            "Evrak Okuyan Kamera ve Mikro Kulaklık Seti Digi Güvenlik'te."
        ),
        "seoKeywords": "sim kartlı evrak okuyan kamera, 4g düğme kamera kulaklık seti, wi-fi gerektirmeyen evrak kamera",
        "seoSections": [
            {
                "title": "SIM Kartlı Evrak Okuyan Gizli Kamera ve Kulaklık Seti: Tam Bağımsız Sistem",
                "content": (
                    "SIM Kartlı Evrak Okuyan Gizli Kamera ve Kulaklık Seti, ortamda WiFi interneti "
                    "bulunmayan ya da telefonunuzdan hotspot paylaşımı yapmak istemediğiniz durumlar "
                    "için geliştirilmiş en üst seviye iletişim çözümüdür. Kendi üzerindeki SIM kart "
                    "yuvası sayesinde 4G mobil şebeke üzerinden doğrudan canlı görüntü aktarımı yapar."
                ),
            },
            {
                "title": "Makro Evrak Okuma Netliği ve Görünmez Mikro Kulaklık",
                "content": (
                    "Özel kalibre edilmiş yakın odak lensi, masa üzerindeki evrakların, küçük puntolu "
                    "metinlerin ve dijital ekranların okunabilirliğini en üst düzeye çıkarır. Eşzamanlı "
                    "olarak kulak içine oturan görünmez mikro kulaklık sayesinde karşı taraftaki uzman "
                    "gördüğü belgeler hakkında size anında sesli bilgi aktarabilir."
                ),
            },
            {
                "title": "Tüm Operatörlerle Uyumlu Eksiksiz Profesyonel Paket",
                "content": (
                    "Turkcell, Vodafone ve Türk Telekom 4G hatlarıyla tam uyumludur. Kutu içerisinde "
                    "tüm bağlantı elemanları, kulaklık pilleri, şarj kabloları ve Türkçe kurulum "
                    "rehberi yer alır; 0 216 825 10 57 hattımızdan birebir kurulum desteği sunulur."
                ),
            },
        ],
        "faqs": make_faqs([
            ("Bu set için ortamda WiFi olması gerekiyor mu?", "Hayır, kendi üzerindeki SIM kart üzerinden 4G mobil internetle doğrudan canlı yayın yapar."),
            ("Kağıt üzerindeki küçük yazıları gerçekten okuyor mu?", "Evet, evrak okuma amaçlı yakın odak makro lensine sahiptir."),
            ("Kulaklık dışarıdan belli olur mu?", "Hayır, kulak kanalına tam oturan ten rengi mikro kulaklıktır, dışarıdan görünmez."),
            ("Hangi operatör hatlarıyla çalışır?", "Turkcell, Vodafone ve Türk Telekom 4G SIM kartlarıyla uyumludur."),
            ("Garanti ve teknik destek mevcut mu?", "Evet, 24 ay Digi Güvenlik garantisi ve ücretsiz birebir kurulum desteği dahildir."),
        ]),
        "reviews": make_reviews(435, [
            ("Bülent K.", "İstanbul", "29 Kasım 2026", "WiFi aramadan doğrudan SIM kartla bağlanması büyük rahatlık. Yazı netliği olağanüstü."),
            ("Serhat Y.", "Ankara", "24 Kasım 2026", "Set çok profesyonel hazırlanmış, teknik ekip kurulumda her detayı gösterdi."),
            ("Kadir M.", "İzmir", "18 Kasım 2026", "Hem görüntü akışı hızlı hem kulaklık sesi çok temiz."),
        ]),
        "slide2_label": "4G SİM EVRAK OKUYAN SET",
        "slide2_features": [
            ("DAHİLİ 4G SİM KART", "WiFi olmadan kendi hattıyla doğrudan canlı yayın.", ORANGE),
            ("MAKRO EVRAK OKUMA", "Küçük puntolu yazı ve belgeleri net gösteren lens.", SKY),
            ("MİKRO KULAKLIK", "Görünmez kulak içi üniteyle anlık sesli destek.", GREEN),
            ("BAĞIMSIZ SİSTEM", "Ek modem veya telefon paylaşımı gerektirmeyen yapı.", PURPLE),
            ("TÜM OPERATÖRLER", "Turkcell, Vodafone ve Türk Telekom 4G uyumu.", AMBER),
            ("BİREBİR DESTEK", "Türkçe kılavuz ve 24 ay Digi Güvenlik garantisi.", ROSE),
        ],
        "slide3_pill": "4G SİM EVRAK + KULAKLIK",
        "slide3_cards": [
            ("4G SİM YUVASI", "Her yerde bağımsız canlı yayın sağlayan hücresel modül."),
            ("YAKIN ODAK LENS", "Evrak, form ve ekran yazılarını keskinleştiren optik."),
            ("NANO KULAKLIK SETİ", "Görüntüyle eşzamanlı gizli sesli iletişim ünitesi."),
        ],
        "slide4_steps": [
            ("SİM KART TAK", "İnternet paketli 4G SIM kartı modüle yerleştirin."),
            ("SETİ GİY", "Düğme kamerayı ve mikro kulaklığı konumlandırın."),
            ("CANLI İLETİŞİM", "Uzaktaki operatör canlı okurken sesli yönlendirme alın."),
        ],
        "slide4_uses": [
            ("SAHA DENETİMİ", "WiFi olmayan alanlarda anlık belge doğrulama."),
            ("TEKNİK OPERASYON", "Uzman ekipten canlı görsel ve sesli destek alma."),
            ("MOBİL İNCELEME", "Hotspot gerektirmeyen tam bağımsız canlı aktarım."),
            ("PROFESYONEL GÖREV", "Yüksek netlik ve gizli iletişim gereken her alan."),
        ],
    },
    {
        "id": 436,
        "sku": "DTX-1436",
        "slug": "evrak-okuyan-wifi-kalem-gizli-kamera-full-hd",
        "name": "Evrak Okuyan WiFi Kalem Gizli Kamera Full HD",
        "category": "Kalem Gizli Kameralar",
        "categorySlug": "kalem-gizli-kameralar",
        "price": 7500,
        "oldPrice": 11200,
        "discountPercent": 33,
        "stock": 14,
        "rating": 4.9,
        "reviewCount": 29,
        "isBestseller": False,
        "isFeatured": True,
        "isSuperDeal": False,
        "sourceImages": ["https://i0.shbdn.com/photos/25/17/84/x5_1354251784g69.jpg"],
        "shortDescription": (
            "Gerçek yazabilen şık kalem formunda hem WiFi canlı izleme hem de yakın odak evrak "
            "okuma özelliği sunan üst segment kalem gizli kamera; masa üstündeki belgeleri uzaktaki "
            "telefona net biçimde aktarır ve sesli Full HD kayıt alır."
        ),
        "highlights": [
            "Evrak ve kağıt üzerindeki yazıları net okuyabilen yakın odak (makro) lens kalibrasyonu",
            "WiFi bağlantısı sayesinde mobil uygulamadan anlık canlı görüntü ve ses aktarımı",
            "Gerçek tükenmez kalem olarak yazı yazabilen şık metalik gövde tasarımı",
            "Full HD 1080P çözünürlükte net video ve dahili mikrofonla ses kaydı",
            "Gömlek cebinde, elde veya masa üstünde kalemlikte %100 doğal duruş",
            "microSD kart desteğiyle aynı anda yerel yedek video kaydı alabilme",
        ],
        "specs": make_specs([
            ("Form Faktörü", "Gerçek Yazan WiFi Tükenmez Kalem"),
            ("Lens Özelliği", "Yakın Odak Evrak Okuyan Full HD Lens"),
            ("Bağlantı", "WiFi Canlı Uzaktan İzleme (iOS/Android)"),
            ("Video Kalitesi", "Full HD 1080P Sesli Video"),
            ("Hafıza Desteği", "microSD Kart ile Yerel Kayıt"),
            ("Ses Özelliği", "Dahili Yüksek Hassasiyetli Mikrofon"),
            ("Gövde", "Şık Siyah & Metalik İş Kalemi"),
            ("Garanti", "24 Ay Digi Güvenlik Garantisi"),
        ]),
        "seoTitle": "Evrak Okuyan WiFi Kalem Gizli Kamera Full HD | Digi Güvenlik",
        "seoDescription": (
            "Kağıt ve ekran yazılarını net okuyan, WiFi üzerinden canlı izlenebilen ve gerçek yazı "
            "yazabilen Evrak Okuyan WiFi Kalem Gizli Kamera Digi Güvenlik'te."
        ),
        "seoKeywords": "evrak okuyan kalem kamera, wifi kalem gizli kamera, canlı izlemeli kalem kamera",
        "seoSections": [
            {
                "title": "Evrak Okuyan WiFi Kalem Gizli Kamera ile Masada Canlı Belge Aktarımı",
                "content": (
                    "Evrak Okuyan WiFi Kalem Gizli Kamera Full HD, sıradan kalem kameraların aksine "
                    "hem dahili WiFi canlı yayın modülüne hem de yakın mesafedeki yazıları netleştiren "
                    "özel makro lens yapısına sahiptir. Kalemi elinizde tutarken ya da masa üstüne "
                    "koyduğunuzda önünüzdeki belgeler uzaktaki akıllı telefona okunaklı biçimde aktarılır."
                ),
            },
            {
                "title": "Gerçek Kalem İşlevi ve 1080P Sesli Video Kalitesi",
                "content": (
                    "Toplantılarda ve masa başı çalışmalarda gerçek mürekkepli ucuyla not alırken, "
                    "klips bölümündeki görünmez kamera gözü Full HD 1080P görüntü ve net ortam sesi "
                    "kaydeder. Şık siyah ve metalik gövdesi her iş ortamına doğal olarak uyum sağlar."
                ),
            },
            {
                "title": "Canlı İzleme + microSD Yedek Kayıt Bir Arada",
                "content": (
                    "WiFi üzerinden canlı yayın yaparken aynı anda taktığınız microSD karta da video "
                    "kaydı alabilir, önemli görüşme ve belge incelemelerini sonradan tekrar izleyebilirsiniz."
                ),
            },
        ],
        "faqs": make_faqs([
            ("Kalem gerçekten yazı yazabiliyor mu?", "Evet, gerçek tükenmez kalem ucuyla normal şekilde yazı yazabilirsiniz."),
            ("WiFi ile telefondan canlı izlenebilir mi?", "Evet, mobil uygulama üzerinden anlık canlı görüntü ve ses takibi yapılabilir."),
            ("Kağıt üzerindeki yazıları net okur mu?", "Evet, yakın odak evrak okuma lensi sayesinde metinleri net biçimde aktarır."),
            ("Kayıt sırasında üzerinde ışık yanar mı?", "Hayır, çalışma sırasında dışarıdan fark edilen bir ışık yanmaz."),
            ("Garanti ve kargo koşulları nelerdir?", "24 ay Digi Güvenlik garantili olup ücretsiz ve gizli paketle gönderilir."),
        ]),
        "reviews": make_reviews(436, [
            ("Fuat K.", "İstanbul", "28 Kasım 2026", "Hem WiFi canlı izleme hem de evrak okuma netliği kalem formunda müthiş olmuş."),
            ("Selçuk A.", "Ankara", "22 Kasım 2026", "Gerçek kalem gibi yazıyor, toplantı masasında sıfır dikkat çekiyor."),
            ("Nadia Y.", "İzmir", "17 Kasım 2026", "Görüntü kalitesi çok net, kurulumu da kolay."),
        ]),
        "slide2_label": "EVRAK OKUYAN WİFİ KALEM",
        "slide2_features": [
            ("EVRAK OKUMA LENSİ", "Kağıt ve ekran yazılarını netleştiren makro optik.", ORANGE),
            ("WİFİ CANLI İZLEME", "Mobil uygulamadan anlık uzaktan görüntü aktarımı.", SKY),
            ("GERÇEK YAZAN KALEM", "Şık metalik tükenmez kalem gövdesiyle doğal kullanım.", GREEN),
            ("FULL HD 1080P", "Net video ve dahili mikrofonla ses kaydı.", PURPLE),
            ("MICROSD YEDEK KAYIT", "Canlı yayınla eşzamanlı yerel kart depolaması.", AMBER),
            ("GİZLİ KLİPS LENS", "Dışarıdan fark edilmeyen milimetrik kamera gözü.", ROSE),
        ],
        "slide3_pill": "WİFİ MAKRO KALEM 1080P",
        "slide3_cards": [
            ("MAKRO KLİPS LENS", "Yakın mesafe metinleri keskin okuyan gizli optik."),
            ("WİFİ CANLI MODÜL", "İnce kalem gövdesine sığdırılmış kablosuz yayın kartı."),
            ("GERÇEK KALEM GÖVDESİ", "Not alırken doğal duruş sağlayan ergonomik yapı."),
        ],
        "slide4_steps": [
            ("KARTI TAK", "microSD kartı kalem içi yuvaya yerleştirip şarj edin."),
            ("WİFİ BAĞLA", "Mobil uygulama üzerinden kalemi WiFi ağına tanımlayın."),
            ("CANLI OKU", "Kalemi belgeye yöneltip telefondan canlı izleyin."),
        ],
        "slide4_uses": [
            ("BELGE İNCELEME", "Sözleşme ve evrakları uzaktan canlı doğrulama."),
            ("TOPLANTI & OFİS", "Not alırken hem sesli kayıt hem canlı aktarım."),
            ("EĞİTİM & SUNUM", "Masa üstü sunumlarda pratik görsel destek."),
            ("SAHA ZİYARETİ", "Cebinizde taşınabilen profesyonel WiFi kamera."),
        ],
    },
    {
        "id": 437,
        "sku": "DTX-1437",
        "slug": "gece-lambasi-wifi-gizli-kamera-full-hd",
        "name": "Gece Lambası WiFi Gizli Kamera Full HD",
        "category": "Wifi Gizli Kameralar",
        "categorySlug": "wifi-gizli-kameralar",
        "price": 6500,
        "oldPrice": 9690,
        "discountPercent": 33,
        "stock": 17,
        "rating": 4.9,
        "reviewCount": 33,
        "isBestseller": False,
        "isFeatured": True,
        "isSuperDeal": False,
        "sourceImages": ["https://i0.shbdn.com/photos/25/10/85/x5_1354251085jyy.jpg"],
        "shortDescription": (
            "Gerçek bir dekoratif gece lambası görünümünde geliştirilen WiFi Full HD gizli kamera; "
            "prize takılı halde 7/24 kesintisiz çalışır, mobil uygulamadan canlı izleme, sesli kayıt "
            "ve 128 GB'a kadar microSD kart desteği sunar."
        ),
        "highlights": [
            "Gerçek aydınlatma sağlayan şık masaüstü/priz tipi gece lambası tasarımı",
            "WiFi bağlantısı sayesinde iOS ve Android uygulamadan dünyanın her yerinden canlı izleme",
            "220V elektrikle çalışarak şarj bitme derdi olmadan 7/24 kesintisiz güvenlik",
            "Full HD 1080P netliğinde video ve dahili mikrofonla senkronize ortam ses kaydı",
            "128 GB'a kadar microSD hafıza kartı desteği ve döngüsel kayıt özelliği",
            "Yatak odası, çocuk odası ve koridorlarda %100 doğal dekoratif uyum",
        ],
        "specs": make_specs([
            ("Form Faktörü", "Dekoratif Gece Lambası Gizli Kamera"),
            ("Video Çözünürlüğü", "Full HD 1080P Sesli Video"),
            ("Bağlantı", "WiFi P2P Canlı Uzaktan İzleme"),
            ("Güç Beslemesi", "220V Şebeke Elektriği (7/24 Aktif)"),
            ("Hafıza Desteği", "128 GB'a Kadar microSD Kart"),
            ("Aydınlatma", "Gerçek Gece Lambası Fonksiyonu"),
            ("Ses Özelliği", "Dahili Yüksek Hassasiyetli Mikrofon"),
            ("Garanti", "24 Ay Digi Güvenlik Garantisi"),
        ]),
        "seoTitle": "Gece Lambası WiFi Gizli Kamera Full HD | Digi Güvenlik",
        "seoDescription": (
            "Gerçek gece lambası olarak çalışan, 220V kesintisiz, WiFi canlı izlemeli ve 128 GB SD "
            "kart destekli Gece Lambası WiFi Gizli Kamera Digi Güvenlik'te."
        ),
        "seoKeywords": "gece lambası gizli kamera, wifi gece lambası kamera, bebek odası gece lambası kamera",
        "seoSections": [
            {
                "title": "Gece Lambası WiFi Gizli Kamera ile Çocuk ve Ev Odalarında Doğal Koruma",
                "content": (
                    "Gece Lambası WiFi Gizli Kamera Full HD, özellikle çocuk odaları, bebek odaları, "
                    "yatak odaları ve koridorlar için en doğal kamuflaj çözümlerinden biridir. Gerçek "
                    "bir gece lambası olarak yumuşak aydınlatma sunarken, gövdesine gizlenmiş Full HD "
                    "kamera modülü sayesinde odayı 7/24 kontrol altında tutar."
                ),
            },
            {
                "title": "220V Sürekli Güç ve WiFi Üzerinden Canlı Takip",
                "content": (
                    "Prize takılı olduğu sürece pil bitme endişesi olmadan kesintisiz çalışır. "
                    "Evinizin WiFi ağına bağlandıktan sonra iş yerinizden veya dışarıdan telefonunuzdaki "
                    "uygulamayı açarak odayı anlık olarak sesli ve görüntülü izleyebilirsiniz."
                ),
            },
            {
                "title": "128 GB SD Kart Desteği ve Şık Dekoratif Gövde",
                "content": (
                    "128 GB'a kadar microSD kart desteği ile haftalarca geriye dönük kayıt tutar. "
                    "Modern tasarımı sayesinde komodin, masa veya priz üzerinde estetik bir aydınlatma "
                    "ürünü gibi durur."
                ),
            },
        ],
        "faqs": make_faqs([
            ("Gece lambası gerçekten ışık veriyor mu?", "Evet, normal bir gece lambası gibi aydınlatma sağlar ve lamba kapalıyken de kamera çalışmaya devam eder."),
            ("Telefondan canlı izlenebilir mi?", "Evet, WiFi üzerinden ücretsiz mobil uygulamayla dünyanın her yerinden canlı izleyebilirsiniz."),
            ("Şarj etmek gerekir mi?", "Hayır, 220V prize bağlı olarak 7/24 kesintisiz çalışır."),
            ("Kaç GB hafıza kartı destekliyor?", "128 GB'a kadar microSD kartları destekler."),
            ("Garanti ve paketleme nasıl?", "24 ay Digi Güvenlik garantilidir ve kapalı gizli paketle ücretsiz gönderilir."),
        ]),
        "reviews": make_reviews(437, [
            ("Pelin G.", "İstanbul", "28 Kasım 2026", "Çocuk odasının komodinine koyduk, gece lambası olarak da çok şık duruyor."),
            ("Murat Ş.", "Ankara", "21 Kasım 2026", "Lamba kapalıyken bile kaydın devam etmesi çok iyi, görüntü çok net."),
            ("Sevda K.", "İzmir", "15 Kasım 2026", "220V ile sürekli çalışması büyük rahatlık."),
        ]),
        "slide2_label": "GECE LAMBASI WİFİ KAMERA",
        "slide2_features": [
            ("GERÇEK GECE LAMBASI", "Yumuşak aydınlatma sunan dekoratif gövde.", ORANGE),
            ("WİFİ CANLI İZLEME", "Mobil uygulamadan her yerden canlı görüntü ve ses.", SKY),
            ("220V KESİNTİSİZ", "Şarj derdi olmadan prize takılı 7/24 çalışma.", GREEN),
            ("128 GB SD DESTEĞİ", "Haftalarca geriye dönük arşiv ve döngüsel kayıt.", PURPLE),
            ("FULL HD 1080P", "Net video ve yüksek hassasiyetli ortam sesi.", AMBER),
            ("ÇOCUK ODASI DOSTU", "Ev ve bakıcı takibinde sıfır dikkat çeken tasarım.", ROSE),
        ],
        "slide3_pill": "DEKORATİF LAMBA WİFİ 1080P",
        "slide3_cards": [
            ("GİZLİ OPTİK LENS", "Lamba gövdesine entegre edilmiş fark edilmez 1080P göz."),
            ("220V GÜÇ DEVRESİ", "Hem aydınlatma hem 7/24 kesintisiz kamera beslemesi."),
            ("WİFİ & 128 GB KART", "Anlık telefon yayını ve güvenli yerel video arşivi."),
        ],
        "slide4_steps": [
            ("KARTI TAK", "128 GB'a kadar microSD kartı gizli yuvaya takın."),
            ("PRİZE TAK", "Gece lambasını komodin veya prize yerleştirip güç verin."),
            ("CANLI İZLE", "WiFi kurulumunu tamamlayıp telefondan takip edin."),
        ],
        "slide4_uses": [
            ("ÇOCUK & BEBEK ODASI", "Bakıcı ve uyku saatlerinde doğal ve güvenli takip."),
            ("YATAK ODASI & ANTRE", "Gece aydınlatmasıyla birlikte 7/24 mülk koruması."),
            ("SALON & OTURMA", "Dekoratif masa lambası görünümünde gizli gözetim."),
            ("OTEL & YAZLIK", "Taşınabilir yapısıyla gidilen her odada anında koruma."),
        ],
    },
    {
        "id": 438,
        "sku": "DTX-1438",
        "slug": "1-gun-kesintisiz-canli-ses-dinleme-cihazi",
        "name": "1 Gün Kesintisiz Canlı Ses Dinleme Cihazı",
        "category": "Dinleme Cihazları",
        "categorySlug": "dinleme-cihazlari",
        "price": 4500,
        "oldPrice": 6690,
        "discountPercent": 33,
        "stock": 21,
        "rating": 4.9,
        "reviewCount": 37,
        "isBestseller": False,
        "isFeatured": True,
        "isSuperDeal": False,
        "sourceImages": ["https://i0.shbdn.com/photos/01/04/03/x5_1353010403cos.jpg"],
        "shortDescription": (
            "Tek şarjda 1 tam gün (24 saat) boyunca kesintisiz canlı ortam dinlemesi sunan mini "
            "SIM kartlı ses dinleme cihazı; küçük boyutlarıyla her yere gizlenir ve mesafe sınırı "
            "olmadan telefonunuzdan anlık dinleme yapmanızı sağlar."
        ),
        "highlights": [
            "Tek şarjla 1 tam gün (24 saat) kesintisiz canlı dinleme ve bekleme performansı",
            "SIM kartlı GSM teknolojisiyle mesafe sınırı olmadan telefonla canlı arama",
            "Ultra hafif ve küçük gövde sayesinde cep, çanta ve araç içine kolay gizleme",
            "Turkcell, Vodafone ve Türk Telekom hatlarıyla %100 tam uyum",
            "Arandığında zil sesi ve ışık uyarısı vermeyen tam gizli otomatik yanıt",
            "USB kablosuyla powerbank veya prize bağlanarak sınırsız süre çalıştırabilme",
        ],
        "specs": make_specs([
            ("Pil Ömrü", "1 Tam Gün (24 Saat) Kesintisiz"),
            ("Bağlantı", "GSM SIM Kartlı Canlı Dinleme"),
            ("Mesafe Sınırı", "Yok (Dünyanın Her Yerinden)"),
            ("Operatör Uyumu", "Turkcell, Vodafone, Türk Telekom"),
            ("Çalışma Şekli", "Sessiz & Işıksız Otomatik Açılma"),
            ("Mikrofon", "Net Oda & Araç İçi Ses Kapsülü"),
            ("Şarj", "USB 5V Hızlı Şarj"),
            ("Garanti", "24 Ay Digi Güvenlik Garantisi"),
        ]),
        "seoTitle": "1 Gün Kesintisiz Canlı Ses Dinleme Cihazı | Digi Güvenlik",
        "seoDescription": (
            "Tek şarjda 24 saat kesintisiz canlı dinleme sunan, SIM kartlı ve mini boyutlu "
            "Ses Dinleme Cihazı kapıda ödeme ve ücretsiz kargo ile Digi Güvenlik'te."
        ),
        "seoKeywords": "1 gün ses dinleme cihazı, 24 saat canlı dinleme, sim kartlı mini dinleme cihazı",
        "seoSections": [
            {
                "title": "1 Gün Kesintisiz Canlı Ses Dinleme Cihazı ile Gün Boyu Anlık Erişim",
                "content": (
                    "1 Gün Kesintisiz Canlı Ses Dinleme Cihazı, günlük saha operasyonlarında, araç içi "
                    "takipte veya ofis içi anlık kontrollerde tek şarjla 24 saat boyunca güvenilir "
                    "canlı ses aktarımı sağlamak için tasarlanmıştır. İçine taktığınız SIM kartın "
                    "numarasını aramanız anında ortamı dinlemeniz için yeterlidir."
                ),
            },
            {
                "title": "WiFi Gerektirmeyen GSM Altyapısı ve Net Mikrofon",
                "content": (
                    "Kablosuz internet bağlantısına ihtiyaç duymadan tüm GSM operatörleriyle çalışır. "
                    "Yüksek hassasiyetli mikrofonu oda veya araç içindeki konuşmaları net biçimde "
                    "iletirken dışarıdan hiçbir ses ya da ışık emaresi vermez."
                ),
            },
            {
                "title": "Kompakt Boyut ve Harici Güç Desteği",
                "content": (
                    "Küçük boyutlarıyla her türlü eşya içine kolayca gizlenebilir; 24 saatten daha "
                    "uzun süreli sabit kullanımlarda ise USB üzerinden powerbank veya 5V adaptöre "
                    "bağlanarak kesintisiz çalıştırılabilir."
                ),
            },
        ],
        "faqs": make_faqs([
            ("Şarjı tam olarak ne kadar gider?", "Tek dolumda yaklaşık 1 tam gün (24 saat) boyunca aktif çalışma ve canlı dinleme sunar."),
            ("İnternet veya WiFi gerekir mi?", "Hayır, yalnızca PIN kodu kapalı bir GSM SIM kart ile çalışır."),
            ("Aradığımda cihazdan ses çıkar mı?", "Hayır, zil çalmadan ve ışık yakmadan sessizce açılır."),
            ("Powerbank'e takılı çalışır mı?", "Evet, USB üzerinden powerbank veya adaptöre takılı halde sürekli çalışabilir."),
            ("Garanti ve kargo şartları nelerdir?", "24 ay Digi Güvenlik garantili olup ücretsiz ve gizli paketle gönderilir."),
        ]),
        "reviews": make_reviews(438, [
            ("Rıfat Ç.", "İstanbul", "27 Kasım 2026", "Günlük kullanım için çok pratik, aradığımda hemen açıyor ve sesi net."),
            ("Savaş D.", "Ankara", "21 Kasım 2026", "Boyutu çok küçük, araçta ve ofiste rahatlıkla kullanıyorum."),
            ("Gülten Y.", "Bursa", "16 Kasım 2026", "Kurulumu sadece SIM kart takmak kadar basit."),
        ]),
        "slide2_label": "1 GÜN CANLI DİNLEME",
        "slide2_features": [
            ("24 SAAT PİL ÖMRÜ", "Tek şarjda 1 tam gün kesintisiz canlı erişim.", ORANGE),
            ("GSM CANLI ARAMA", "Mesafe sınırı olmadan telefonla anlık dinleme.", SKY),
            ("SESSİZ & IŞIKSIZ", "Zil ve LED olmadan otomatik sessiz yanıtlama.", GREEN),
            ("TÜM OPERATÖRLER", "Turkcell, Vodafone ve Türk Telekom %100 uyum.", PURPLE),
            ("MİNİ BOYUT", "Cep, çanta ve araç içine kolayca gizlenen gövde.", AMBER),
            ("USB SÜREKLİ GÜÇ", "Powerbank ile 24 saatin ötesinde çalışma imkânı.", ROSE),
        ],
        "slide3_pill": "24 SAAT SİM KARTLI DİNLEME",
        "slide3_cards": [
            ("GSM SİM MODÜL", "Türkiye ve dünyada şebeke olan her yerden anlık erişim."),
            ("24 SAAT BATARYA", "Tam gün kesintisiz görev yapan kompakt güç hücresi."),
            ("HASSAS MİKROFON", "Oda ve araç içi sesleri berrak aktaran akustik kapsül."),
        ],
        "slide4_steps": [
            ("SİM KART TAK", "PIN kodu kapalı aktif bir SIM kartı cihaza yerleştirin."),
            ("GİZLE", "Cihazı araç, ofis veya çanta içinde uygun noktaya koyun."),
            ("ARA & DİNLE", "Numarayı arayarak 24 saat boyunca canlı dinleyin."),
        ],
        "slide4_uses": [
            ("GÜNLÜK ARAÇ TAKİBİ", "WiFi olmayan araçlarda tek şarjla tam gün dinleme."),
            ("OFİS & TOPLANTI", "Anlık ses doğrulama gerektiren iş ortamları."),
            ("ÇANTA & EŞYA", "Taşınabilir boyutlarıyla kişisel güvenlik."),
            ("EV İÇİ KONTROL", "İstenilen her odada hızlı ve sessiz dinleme."),
        ],
    },
    {
        "id": 439,
        "sku": "DTX-1439",
        "slug": "30-saat-kesintisiz-ses-kayit-cihazi",
        "name": "30 Saat Kesintisiz Ses Kayıt Cihazı",
        "category": "Ses Kayıt Cihazları",
        "categorySlug": "ses-kayit-cihazlari",
        "price": 4500,
        "oldPrice": 6690,
        "discountPercent": 33,
        "stock": 20,
        "rating": 4.9,
        "reviewCount": 38,
        "isBestseller": False,
        "isFeatured": True,
        "isSuperDeal": False,
        "sourceImages": ["https://i0.shbdn.com/photos/00/97/82/x5_1353009782jsh.jpg"],
        "shortDescription": (
            "Tek şarjda 30 saate kadar kesintisiz ortam ses kaydı yapabilen yüksek performanslı "
            "dijital ses kayıt cihazı; gürültü azaltma özellikli mikrofonu ve geniş dahili belleğiyle "
            "uzun toplantı ve saha kayıtlarını kristal netliğinde arşivler."
        ),
        "highlights": [
            "Tek şarjla 30 saate kadar kesintisiz aralıksız ses kaydı yapabilen güçlü batarya",
            "Geniş dahili bellek kapasitesiyle saatlerce yüksek kaliteli WAV/MP3 kayıt",
            "Gürültü azaltma (Noise Reduction) çipi ile net ve anlaşılır konuşma kaydı",
            "Kayıt sırasında hiçbir ışık yakmayan ve ses çıkarmayan tam gizli çalışma",
            "Tek tuşla anında kayıt başlatma ve tarih/saat damgalı dosya düzeni",
            "USB bağlantısıyla PC, Mac ve OTG Android telefonlardan doğrudan dinleme",
        ],
        "specs": make_specs([
            ("Kayıt Süresi", "Tek Şarjda 30 Saat Kesintisiz"),
            ("Ses İşleme", "Dijital Gürültü Azaltma (NR)"),
            ("Hafıza", "Dahili Geniş Kapasiteli Bellek"),
            ("Dosya Formatı", "Zaman Damgalı WAV / MP3"),
            ("Kontrol", "Tek Tuş Pratik Başlatma"),
            ("Gösterge", "Işıksız & Sessiz Kayıt Modu"),
            ("Bağlantı", "USB 2.0 / OTG Telefon Uyumu"),
            ("Garanti", "24 Ay Digi Güvenlik Garantisi"),
        ]),
        "seoTitle": "30 Saat Kesintisiz Ses Kayıt Cihazı Fiyatı | Digi Güvenlik",
        "seoDescription": (
            "Tek şarjda 30 saat kesintisiz kayıt alan, gürültü azaltmalı mikrofonlu ve zaman damgalı "
            "Ses Kayıt Cihazı ücretsiz kargo ve kapıda ödeme ile Digi Güvenlik'te."
        ),
        "seoKeywords": "30 saat ses kayıt cihazı, kesintisiz ses kaydedici, gürültü filtreli ses kayıt",
        "seoSections": [
            {
                "title": "30 Saat Kesintisiz Ses Kayıt Cihazı ile İki Güne Yakın Aralıksız Kayıt",
                "content": (
                    "30 Saat Kesintisiz Ses Kayıt Cihazı, tek bir şarj döngüsünde tam 30 saat boyunca "
                    "hiç durmadan ses kaydı alabilmek üzere optimize edilmiştir. Çok günlük seminerler, "
                    "uzun mesai vardiyaları veya kesintisiz ortam kontrolü gereken durumlarda batarya "
                    "endişesini tamamen ortadan kaldırır."
                ),
            },
            {
                "title": "Dijital Gürültü Azaltma ve Yüksek Netlikte Ses",
                "content": (
                    "Dahili dijital sinyal işlemcisi ortamda bulunan klima, bilgisayar fanı veya trafik "
                    "uğultusu gibi sabit arka plan seslerini süzerek insan sesini ön plana çıkarır. "
                    "Bu sayede kayıtları dinlerken her kelimeyi zahmetsizce anlayabilirsiniz."
                ),
            },
            {
                "title": "Zaman Damgalı Arşiv ve Işıksız Gizli Çalışma",
                "content": (
                    "Her kayıt dosyası tarih ve saat bilgisiyle kaydedilir; böylece bilgisayara "
                    "bağladığınızda aradığınız anı saniyeler içinde bulabilirsiniz. Çalışma sırasında "
                    "dışarıdan ışık veya ses vermez."
                ),
            },
        ],
        "faqs": make_faqs([
            ("30 saat boyunca hiç durmadan kayıt yapar mı?", "Evet, tam şarjlı bataryasıyla 30 saate kadar kesintisiz aralıksız kayıt alabilir."),
            ("Kayıtları dinlemek için ekstra yazılım gerekir mi?", "Hayır, USB ile bilgisayara taktığınızda standart medya oynatıcılarla hemen dinleyebilirsiniz."),
            ("Kayıt esnasında ışık yanıyor mu?", "Hayır, cihaz kayıt sırasında hiçbir LED ışık yakmaz."),
            ("Telefonla kayıtları dinleyebilir miyim?", "Evet, OTG adaptörüyle Type-C/Android telefonlardan da doğrudan dinleyebilirsiniz."),
            ("Garanti ve paketleme nasıl?", "24 ay Digi Güvenlik garantilidir ve kapalı gizli paketle ücretsiz kargolanır."),
        ]),
        "reviews": make_reviews(439, [
            ("Tayfun Ö.", "İstanbul", "27 Kasım 2026", "30 saat kesintisiz çekim yapması harika, gürültü filtresi sesi çok temizliyor."),
            ("Necla B.", "Ankara", "21 Kasım 2026", "Eğitim seminerlerinde kullanıyorum, tek şarjla 3 gün yetiyor."),
            ("İhsan K.", "İzmir", "16 Kasım 2026", "Sağlam ve pratik cihaz, kargo gizli paketle geldi."),
        ]),
        "slide2_label": "30 SAAT SES KAYIT CİHAZI",
        "slide2_features": [
            ("30 SAAT KESİNTİSİZ", "Tek şarjda 30 saate kadar aralıksız ses kaydı.", ORANGE),
            ("GÜRÜLTÜ AZALTMA", "Arka plan uğultularını süzen akıllı ses çipi.", SKY),
            ("ZAMAN DAMGALI", "Tarih ve saat sırasıyla düzenli dosya kaydı.", GREEN),
            ("IŞIKSIZ & SESSİZ", "Kayıt anında sıfır LED ve sıfır uyarı sesi.", PURPLE),
            ("TEK TUŞ KONTROL", "Saniyeler içinde kolay başlatma ve durdurma.", AMBER),
            ("PC & OTG DİNLEME", "Bilgisayar ve telefondan ek programsız oynatma.", ROSE),
        ],
        "slide3_pill": "30 SAAT KESİNTİSİZ KAYIT",
        "slide3_cards": [
            ("30 SAAT GÜÇLÜ PİL", "Uzun vardiya ve toplantılarda kesintisiz enerji."),
            ("NOISE REDUCTION ÇİP", "Konuşma netliğini artıran dijital ses işleme."),
            ("USB & OTG ARŞİV", "Tüm cihazlardan hızlı erişilen zaman damgalı dosyalar."),
        ],
        "slide4_steps": [
            ("ŞARJ ET", "Cihazı USB kablosuyla tam şarj ederek hazırlayın."),
            ("KAYDI BAŞLAT", "Tek tuşla 30 saatlik sessiz ses kaydını başlatın."),
            ("DİNLE", "PC veya OTG telefon üzerinden kayıtları dinleyin."),
        ],
        "slide4_uses": [
            ("TOPLANTI & SEMİNER", "Çok günlük eğitim ve iş görüşmelerinde tam arşiv."),
            ("OFİS & VARDİYA", "Uzun çalışma saatlerinde kesintisiz ortam kontrolü."),
            ("EV İÇİ GÜVENLİK", "Şarj derdi olmadan gün boyu net ses kaydı."),
            ("SAHA ÇALIŞMASI", "Taşınabilir yapısıyla her yerde güvenilir kayıt."),
        ],
    },
    {
        "id": 440,
        "sku": "DTX-1440",
        "slug": "vox-ses-sensorlu-36-saat-ses-kayit-cihazi",
        "name": "VOX Ses Sensörlü 36 Saat Ses Kayıt Cihazı",
        "category": "Ses Kayıt Cihazları",
        "categorySlug": "ses-kayit-cihazlari",
        "price": 4000,
        "oldPrice": 5950,
        "discountPercent": 33,
        "stock": 23,
        "rating": 4.9,
        "reviewCount": 44,
        "isBestseller": True,
        "isFeatured": True,
        "isSuperDeal": False,
        "sourceImages": ["https://i0.shbdn.com/photos/00/95/07/x5_1353009507wfu.jpg"],
        "shortDescription": (
            "Akıllı VOX ses sensörü teknolojisiyle yalnızca konuşma anlarında devreye girerek 36 "
            "saate kadar kesintisiz kayıt performansı sunan dijital ses kayıt cihazı; kompakt "
            "gövdesi ve gürültü önleyici mikrofonuyla her ortamda net ses yakalar."
        ),
        "highlights": [
            "Akıllı VOX ses sensörü sayesinde sessizlikte bekleyip konuşma anında otomatik kayıt",
            "36 saate kadar uzun süreli aktif kayıt ve yüksek batarya verimliliği",
            "Gürültü önleyici hassas mikrofon ile 360° geniş alan ses yakalama",
            "Hem sürekli kayıt hem de VOX ses aktivasyon modu arasında kolay geçiş",
            "Kayıt sırasında dışarıdan ışık ve ses vermeyen %100 gizli çalışma",
            "USB bağlantısıyla PC, Mac ve telefonlardan hızlı dosya dinleme",
        ],
        "specs": make_specs([
            ("Kayıt Süresi", "36 Saate Kadar Uzun Süreli Kayıt"),
            ("Ses Sensörü", "Akıllı VOX Ses Aktivasyonu"),
            ("Çalışma Modları", "Sürekli Kayıt / VOX Sensör Modu"),
            ("Mikrofon", "360° Gürültü Filtreli Kapsül"),
            ("Hafıza", "Dahili Geniş Kapasiteli Bellek"),
            ("Dosya Düzeni", "Zaman Damgalı Otomatik Kayıt"),
            ("Bağlantı", "USB 2.0 Hızlı Aktarım"),
            ("Garanti", "24 Ay Digi Güvenlik Garantisi"),
        ]),
        "seoTitle": "VOX Ses Sensörlü 36 Saat Ses Kayıt Cihazı | Digi Güvenlik",
        "seoDescription": (
            "VOX ses sensörüyle sadece konuşma anlarında kayıt alan, 36 saat pil ömürlü ve net "
            "mikrofonlu Ses Kayıt Cihazı Digi Güvenlik'te."
        ),
        "seoKeywords": "vox ses sensörlü ses kayıt, 36 saat ses kayıt cihazı, ses aktivasyonlu ses kaydedici",
        "seoSections": [
            {
                "title": "VOX Ses Sensörlü 36 Saat Ses Kayıt Cihazı ile Akıllı Kayıt Yönetimi",
                "content": (
                    "VOX Ses Sensörlü 36 Saat Ses Kayıt Cihazı, gereksiz sessizlikleri kaydetmek "
                    "yerine yalnızca ortamda ses veya konuşma algılandığında kayda geçerek hem zaman "
                    "tasarrufu hem de 36 saate varan yüksek kayıt süresi sunar. Böylece saatlerce boş "
                    "kayıt taramak zorunda kalmadan doğrudan önemli konuşmalara ulaşırsınız."
                ),
            },
            {
                "title": "360° Akustik Hassasiyet ve Çift Çalışma Modu",
                "content": (
                    "İhtiyacınıza göre ister VOX ses sensörlü modu ister aralıksız sürekli kayıt "
                    "modunu tercih edebilirsiniz. 360 derece yönlü mikrofonu odanın farklı köşelerindeki "
                    "sesleri dengeli bir seviyede kaydeder."
                ),
            },
            {
                "title": "Kompakt, Işıksız ve Her Yere Uyumlu",
                "content": (
                    "Küçük gövdesi cebe, çantaya veya masa arkasına kolayca gizlenir. Çalışma "
                    "esnasında hiçbir ışık veya ses çıkarmaz; USB ile bilgisayara bağlanarak anında dinlenir."
                ),
            },
        ],
        "faqs": make_faqs([
            ("VOX ses sensörü nasıl çalışır?", "Ortamda belirli bir desibel üzerinde konuşma/ses algıladığında otomatik kayda başlar, ses kesilince beklemeye geçer."),
            ("36 saat pil ömrü yeterli mi?", "Evet, tek şarjla 36 saate kadar kayıt süresi sunarak 1.5 günü aşan kesintisiz koruma sağlar."),
            ("Sürekli kayıt modu da var mı?", "Evet, isteğe bağlı olarak sürekli kayıt modunda da kullanılabilir."),
            ("Kayıt sırasında ışık yanıyor mu?", "Hayır, çalışma sırasında dışarıdan hiçbir ışık görünmez."),
            ("Garanti ve kargo koşulları nelerdir?", "24 ay Digi Güvenlik garantili olup ücretsiz ve gizli paketle gönderilir."),
        ]),
        "reviews": make_reviews(440, [
            ("Orçun T.", "İstanbul", "28 Kasım 2026", "VOX özelliği çok iyi çalışıyor, boş kayıtları dinlemekle uğraşmıyorum."),
            ("Funda S.", "Ankara", "22 Kasım 2026", "36 saat gitmesi ve ses netliği fiyatına göre çok başarılı."),
            ("Cemil K.", "İzmir", "16 Kasım 2026", "Küçük ve sağlam bir cihaz, kargo çok hızlıydı."),
        ]),
        "slide2_label": "VOX 36 SAAT SES KAYIT",
        "slide2_features": [
            ("36 SAAT KAYIT", "Tek şarjda 36 saate kadar uzun çalışma süresi.", ORANGE),
            ("AKILLI VOX SENSÖR", "Sadece ses algılandığında otomatik kayıt başlatır.", SKY),
            ("360° NET MİKROFON", "Geniş odalarda dahi berrak konuşma yakalama.", GREEN),
            ("ÇİFT ÇALIŞMA MODU", "Sürekli kayıt veya VOX modu arasında seçim.", PURPLE),
            ("IŞIKSIZ & SESSİZ", "Kayıt anında sıfır LED ve sıfır uyarı sesi.", AMBER),
            ("USB HIZLI AKTARIM", "Bilgisayara takıp anında dinleme kolaylığı.", ROSE),
        ],
        "slide3_pill": "VOX SENSÖRLÜ 36 SAAT",
        "slide3_cards": [
            ("AKILLI VOX DEVRESİ", "Sessizliği atlayıp yalnızca konuşmaları kaydeden sensör."),
            ("36 SAAT ENERJİ", "1.5 günü aşan kesintisiz ses arşivi bataryası."),
            ("GÜRÜLTÜ FİLTRELİ SES", "İnsan sesini netleştiren dijital akustik kapsül."),
        ],
        "slide4_steps": [
            ("ŞARJ ET", "Cihazı USB kablosuyla tam doldurup hazırlayın."),
            ("VOX MODU SEÇ", "Ses sensörlü veya sürekli kayıt modunu aktif edin."),
            ("PC'DE DİNLE", "USB ile bağlayıp tarih sırasıyla kayıtları dinleyin."),
        ],
        "slide4_uses": [
            ("OFİS & TOPLANTI", "Boşlukları eleyerek sadece görüşmeleri kaydetme."),
            ("EV & ÇOCUK ODASI", "Gün boyu konuşma anlarını otomatik arşivleme."),
            ("DEPO & MAĞAZA", "Mesai saatlerinde akıllı ses kontrolü."),
            ("ARAÇ İÇİ", "Elektriksiz ortamda 36 saate kadar ses takibi."),
        ],
    },
    {
        "id": 441,
        "sku": "DTX-1441",
        "slug": "mini-kolye-tipi-gizli-ses-kayit-cihazi",
        "name": "Mini Kolye Tipi Gizli Ses Kayıt Cihazı",
        "category": "Ses Kayıt Cihazları",
        "categorySlug": "ses-kayit-cihazlari",
        "price": 4950,
        "oldPrice": 7390,
        "discountPercent": 33,
        "stock": 18,
        "rating": 4.9,
        "reviewCount": 31,
        "isBestseller": False,
        "isFeatured": True,
        "isSuperDeal": False,
        "sourceImages": ["https://i0.shbdn.com/photos/00/88/38/x5_1353008838auu.jpg"],
        "shortDescription": (
            "Şık kolye ucu ve askılı aksesuar formunda tasarlanan mini gizli ses kayıt cihazı; "
            "boynunuzda, anahtarlığınızda veya çanta fermuarında tamamen doğal bir aksesuar gibi "
            "dururken yüksek netlikte ses kaydı alır."
        ),
        "highlights": [
            "Modern kolye ucu / askı aparatlı tasarımıyla giyilebilir %100 doğal aksesuar görünümü",
            "Yaka ve göğüs hizasında taşındığı için konuşmaları en yakın ve net açıdan yakalama",
            "Kompakt metalik/mat gövde ile hafif ve konforlu günlük taşıma",
            "Tek dokunuşla sessiz ve ışıksız ses kaydı başlatma/durdurma",
            "Gürültü azaltma destekli mikrofon ile yürürken veya kalabalıkta net ses",
            "USB bağlantısı üzerinden bilgisayara hızlı ve sürücüsüz dosya aktarımı",
        ],
        "specs": make_specs([
            ("Form Faktörü", "Giyilebilir Mini Kolye / Askı Tipi"),
            ("Mikrofon", "Gürültü Azaltmalı Yakın Alan Kapsülü"),
            ("Taşıma", "Boyun Askısı, Çanta veya Anahtarlık"),
            ("Kontrol", "Tek Tuş Gizli Başlat / Durdur"),
            ("Gösterge", "Kayıt Sırasında Işıksız & Sessiz"),
            ("Dosya Formatı", "Zaman Damgalı Standart Ses Formatı"),
            ("Bağlantı", "USB ile PC / Mac Doğrudan Okuma"),
            ("Garanti", "24 Ay Digi Güvenlik Garantisi"),
        ]),
        "seoTitle": "Mini Kolye Tipi Gizli Ses Kayıt Cihazı | Digi Güvenlik",
        "seoDescription": (
            "Giyilebilir kolye ucu tasarımında, yüksek netlikte ses kaydı yapan ve dışarıdan "
            "anlaşılmayan Mini Kolye Tipi Gizli Ses Kayıt Cihazı Digi Güvenlik'te."
        ),
        "seoKeywords": "kolye gizli ses kayıt cihazı, mini kolye ses kaydedici, giyilebilir ses kayıt cihazı",
        "seoSections": [
            {
                "title": "Mini Kolye Tipi Gizli Ses Kayıt Cihazı ile Giyilebilir Zarafet",
                "content": (
                    "Mini Kolye Tipi Gizli Ses Kayıt Cihazı, cepte veya çantada kumaş hışırtısına "
                    "maruz kalmadan doğrudan açık alanda net ses kaydı alabilmek için şık bir kolye "
                    "ucu formunda geliştirilmiştir. Boynunuzda, çanta askınızda veya yaka kartı "
                    "ipinizde sıradan bir takı/aksesuar gibi görünürken en net akustik açıyı yakalar."
                ),
            },
            {
                "title": "Kumaş Sürtünmesi Olmadan Kristal Netliğinde Ses",
                "content": (
                    "Cepteki kayıt cihazlarının aksine dışarıda açıkta taşındığı için sürtünme "
                    "parazitlerinden etkilenmez. Dijital gürültü azaltma özelliği kalabalık toplantı "
                    "ve saha ortamlarında dahi konuşmaları berrak biçimde kaydeder."
                ),
            },
            {
                "title": "Hafif Gövde, Işıksız Çalışma ve Kolay USB Aktarımı",
                "content": (
                    "Son derece hafif yapısıyla gün boyu boynunuzda veya çantanızda varlığını "
                    "unutturur. Tek tuşla ışıksız olarak kayda geçer ve USB üzerinden bilgisayara "
                    "bağlanarak saniyeler içinde dinlenir."
                ),
            },
        ],
        "faqs": make_faqs([
            ("Kolye olarak takıldığında ağır mıdır?", "Hayır, ultra hafif mini gövdesi sayesinde gün boyu konforlu şekilde taşınır."),
            ("Kayıt sırasında ışık yanıyor mu?", "Hayır, çalışma sırasında dışarıdan fark edilen hiçbir ışık yanmaz."),
            ("Kumaş hışırtısı olmadan net ses alır mı?", "Evet, açıkta kolye/askı olarak taşındığı için cepteki cihazlara göre çok daha temiz ses kaydeder."),
            ("Kayıtları nasıl dinleyebilirim?", "USB kablosuyla bilgisayarınıza bağlayarak ek program olmadan doğrudan dinleyebilirsiniz."),
            ("Garanti ve paketleme nasıl?", "24 ay Digi Güvenlik garantilidir ve kapalı gizli paketle ücretsiz gönderilir."),
        ]),
        "reviews": make_reviews(441, [
            ("Melis A.", "İstanbul", "27 Kasım 2026", "Yaka kartı ipine taktım, kimse anlamıyor ve sesi ceptekilerden kat kat net."),
            ("Deniz G.", "İzmir", "20 Kasım 2026", "Çok şık ve hafif bir tasarımı var, tek tuşla çalışması harika."),
            ("Hüseyin B.", "Ankara", "15 Kasım 2026", "Toplantılarda kullanıyorum, gürültü filtresi çok başarılı."),
        ]),
        "slide2_label": "KOLYE TİPİ SES KAYIT",
        "slide2_features": [
            ("GİYİLEBİLİR KOLYE", "Şık kolye ucu ve askı aparatıyla %100 doğal duruş.", ORANGE),
            ("HIŞIRTISIZ NET SES", "Açıkta taşındığı için kumaş sürtünmesi olmadan kayıt.", SKY),
            ("GÜRÜLTÜ AZALTMA", "Kalabalık ortamlarda dahi net konuşma yakalama.", GREEN),
            ("ULTRA HAFİF", "Gün boyu konforlu taşıma sunan mini gövde.", PURPLE),
            ("IŞIKSIZ & SESSİZ", "Dışarıdan fark edilmeyen tek tuş gizli kayıt.", AMBER),
            ("USB HIZLI AKTARIM", "PC ve Mac üzerinde ek yazılımsız anında dinleme.", ROSE),
        ],
        "slide3_pill": "GİYİLEBİLİR KOLYE KAYDEDİCİ",
        "slide3_cards": [
            ("KOLYE UCU TASARIM", "Boyun askısı ve çanta fermuarına tam uyan şık form."),
            ("AKUSTİK MİKROFON", "Yaka hizasından berrak ses alan hassas kapsül."),
            ("TEK TUŞ & USB", "Kolay kontrol ve hızlı bilgisayar dosya aktarımı."),
        ],
        "slide4_steps": [
            ("ŞARJ ET", "Mini kolye cihazı USB kablosuyla tam şarj edin."),
            ("TAK & BAŞLAT", "Boynunuza veya çantanıza takıp tek tuşla kayda geçin."),
            ("PC'DE DİNLE", "Bilgisayara bağlayıp ses dosyalarını hemen oynatın."),
        ],
        "slide4_uses": [
            ("TOPLANTI & SUNUM", "Yaka ve boyun hizasında net görüşme arşivi."),
            ("SAHA ZİYARETİ", "Eller serbest hareket halinde kesintisiz ses kaydı."),
            ("EĞİTİM & DERS", "Seminer ve konferanslarda yüksek netlikte not alma."),
            ("GÜNLÜK GÜVENLİK", "Her an yanınızda taşınabilen zarif koruma."),
        ],
    },
    {
        "id": 442,
        "sku": "DTX-1442",
        "slug": "bluetooth-hoparlor-wifi-gizli-kamera-full-hd",
        "name": "Bluetooth Hoparlör WiFi Gizli Kamera Full HD",
        "category": "Hoparlör Gizli Kameralar",
        "categorySlug": "hoparlor-gizli-kameralar",
        "price": 6500,
        "oldPrice": 9690,
        "discountPercent": 33,
        "stock": 14,
        "rating": 5,
        "reviewCount": 36,
        "isBestseller": True,
        "isFeatured": True,
        "isSuperDeal": False,
        "sourceImages": ["https://i0.shbdn.com/photos/00/82/41/x5_1353008241nrv.jpg"],
        "shortDescription": (
            "Gerçek bir kablosuz Bluetooth müzik hoparlörü formunda tasarlanan WiFi Full HD gizli "
            "kamera; telefonunuzdan müzik çalmaya devam ederken siyah ön ızgara arkasına gizlenmiş "
            "lensiyle canlı uzaktan izleme ve 128 GB SD kart kaydı sunar."
        ),
        "highlights": [
            "Gerçek Bluetooth hoparlör olarak telefonunuzdan müzik çalabilen aktif ses sistemi",
            "Siyah hoparlör ızgarası ardında tamamen kaybolan görünmez Full HD 1080P kamera lensi",
            "WiFi bağlantısı sayesinde iOS ve Android uygulamadan dünyanın her yerinden canlı izleme",
            "Hem dahili şarjlı bataryasıyla kablosuz hem de USB prize takılı 7/24 kesintisiz çalışma",
            "128 GB'a kadar microSD hafıza kartı desteği ve otomatik döngüsel kayıt",
            "Masa üstü, kitaplık, TV ünitesi ve ofislerde %100 doğal elektronik aksesuar duruşu",
        ],
        "specs": make_specs([
            ("Form Faktörü", "Kablosuz Bluetooth Müzik Hoparlörü"),
            ("Video Çözünürlüğü", "Full HD 1080P Sesli Video"),
            ("Bağlantı", "WiFi P2P Canlı İzleme + Bluetooth Müzik"),
            ("Güç Seçeneği", "Dahili Batarya / USB Prizde 7/24"),
            ("Hafıza Desteği", "128 GB'a Kadar microSD Kart"),
            ("Lens Gizliliği", "Ön Izgara Arkası Görünmez Lens"),
            ("Ses Kaydı", "Dahili Yüksek Hassasiyetli Mikrofon"),
            ("Garanti", "24 Ay Digi Güvenlik Garantisi"),
        ]),
        "seoTitle": "Bluetooth Hoparlör WiFi Gizli Kamera Full HD | Digi Güvenlik",
        "seoDescription": (
            "Gerçek müzik çalan Bluetooth hoparlör görünümlü, WiFi canlı izlemeli, 128 GB SD kart "
            "destekli Full HD Gizli Kamera Digi Güvenlik'te."
        ),
        "seoKeywords": "bluetooth hoparlör gizli kamera, hoparlör wifi kamera, müzik çalan gizli kamera",
        "seoSections": [
            {
                "title": "Bluetooth Hoparlör WiFi Gizli Kamera ile Masada Kusursuz Kamuflaj",
                "content": (
                    "Bluetooth Hoparlör WiFi Gizli Kamera Full HD, çalışma masalarında, salon TV "
                    "ünitelerinde veya genç odalarında her zaman bulunan şık bir kablosuz müzik "
                    "hoparlörünün içine entegre edilmiştir. Gerçek bir Bluetooth hoparlör olarak "
                    "telefondan müzik çalabildiği için ortamda kesinlikle hiçbir şüphe uyandırmaz."
                ),
            },
            {
                "title": "Görünmez Izgara İçi Lens ve Full HD WiFi Canlı Yayın",
                "content": (
                    "Koyu renkli ön akustik ızgaranın arkasına gizlenen mikro 1080P lens dışarıdan "
                    "bakıldığında tamamen görünmezdir. WiFi ağına bağlandığında ücretsiz mobil uygulama "
                    "üzerinden dilediğiniz şehirden canlı görüntü ve ortam sesi alabilirsiniz."
                ),
            },
            {
                "title": "Hem Bataryalı Taşınabilir Hem Prizde 7/24 Sürekli Kullanım",
                "content": (
                    "Dahili bataryasıyla prizden bağımsız çalışabildiği gibi USB kablosuyla prize "
                    "bağlı bırakıldığında 7 gün 24 saat kesintisiz güvenlik kaydı yapar; 128 GB'a "
                    "kadar microSD kart desteğiyle haftalarca arşiv tutar."
                ),
            },
        ],
        "faqs": make_faqs([
            ("Hoparlörden gerçekten müzik dinlenebilir mi?", "Evet, telefonunuza Bluetooth ile bağlanarak normal bir müzik hoparlörü gibi ses çalar."),
            ("Ön ızgaradaki kamera lensi belli olur mu?", "Hayır, koyu ızgara dokusu arkasında tamamen gizlidir."),
            ("Prize takılı 7/24 çalışabilir mi?", "Evet, USB güç kablosuyla prize takılı kaldığı sürece şarjı bitmeden 7/24 çalışır."),
            ("Kaç GB hafıza kartı destekliyor?", "128 GB'a kadar microSD kartları destekler."),
            ("Garanti ve kargo koşulları nelerdir?", "24 ay Digi Güvenlik garantili olup ücretsiz ve gizli paketlemeyle gönderilir."),
        ]),
        "reviews": make_reviews(442, [
            ("Kaan E.", "İstanbul", "28 Kasım 2026", "Masamda müzik dinlemek için duruyor gibi, kamera olduğu sıfır belli. Görüntüsü çok net."),
            ("Eda Y.", "Ankara", "22 Kasım 2026", "USB'ye takılı 7/24 kullanıyoruz, telefondan canlı bağlanmak çok hızlı."),
            ("Serkan M.", "İzmir", "16 Kasım 2026", "Ses kalitesi de görüntü kalitesi de beklentinin üzerinde."),
        ]),
        "slide2_label": "BLUETOOTH HOPARLÖR KAMERA",
        "slide2_features": [
            ("GERÇEK HOPARLÖR", "Bluetooth ile müzik çalan tam işlevli ses sistemi.", ORANGE),
            ("GİZLİ IZGARA LENS", "Ön panel ardında dışarıdan görünmeyen 1080P göz.", SKY),
            ("WİFİ CANLI İZLEME", "Mobil uygulamadan her yerden canlı görüntü ve ses.", GREEN),
            ("128 GB SD DESTEĞİ", "Haftalarca geriye dönük arşiv ve döngüsel kayıt.", PURPLE),
            ("7/24 USB GÜCÜ", "Dahili pil veya prize takılı kesintisiz çalışma.", AMBER),
            ("FULL HD 1080P", "Net video kalitesi ve yüksek hassasiyetli mikrofon.", ROSE),
        ],
        "slide3_pill": "MÜZİK ÇALAR WİFİ 1080P",
        "slide3_cards": [
            ("AKUSTİK IZGARA LENS", "Koyu ızgara arkasında tamamen kamufle 1080P kamera."),
            ("BLUETOOTH SES ÜNİTESİ", "Telefon ve PC ile eşleşen gerçek hoparlör donanımı."),
            ("WİFİ & 128 GB KART", "Anlık mobil yayın ve uzun süreli yerel depolama."),
        ],
        "slide4_steps": [
            ("KARTI TAK", "128 GB'a kadar microSD kartı arka yuvaya yerleştirin."),
            ("MASAYA KOY", "Hoparlörü USB güce bağlayıp hedef alana yöneltin."),
            ("CANLI İZLE", "WiFi kurulumunu tamamlayıp telefondan izleyin."),
        ],
        "slide4_uses": [
            ("OFİS & ÇALIŞMA", "Masa üstünde müzik hoparlörü görünümünde koruma."),
            ("SALON & TV ÜNİTESİ", "Ev elektroniği arasında dikkat çekmeyen takip."),
            ("GENÇ & ÇOCUK ODASI", "Doğal aksesuar formunda güvenli oda kontrolü."),
            ("MAĞAZA & KAFE", "Müzik yayınıyla birlikte kesintisiz mekân güvenliği."),
        ],
    },
    {
        "id": 443,
        "sku": "DTX-1443",
        "slug": "evrak-okuma-ozellikli-dugme-kamera-ve-kulaklik-seti",
        "name": "Evrak Okuma Özellikli Düğme Kamera ve Kulaklık Seti",
        "category": "Wifi Gizli Kameralar",
        "categorySlug": "wifi-gizli-kameralar",
        "price": 7500,
        "oldPrice": 11200,
        "discountPercent": 33,
        "stock": 13,
        "rating": 4.9,
        "reviewCount": 27,
        "isBestseller": False,
        "isFeatured": True,
        "isSuperDeal": False,
        "sourceImages": ["https://i0.shbdn.com/photos/71/97/84/x5_1351719784me7.jpg"],
        "shortDescription": (
            "Yakın odak evrak okuma lensli WiFi düğme kamera ile görünmez mikro kulaklığı uygun "
            "fiyatlı tek pakette sunan profesyonel set; belgeleri canlı aktarırken kulaklıktan "
            "anlık sesli yönlendirme almanızı sağlar."
        ),
        "highlights": [
            "Evrak, belge ve ekran yazılarını net okuyabilen makro odaklı düğme kamera",
            "Görünmez ten rengi mikro kulaklık ve kablosuz iletişim aparatı sete dahil",
            "WiFi bağlantısı üzerinden uzaktaki operatöre anlık canlı video aktarımı",
            "Gömlek veya ceket düğmesi formunda dışarıdan %100 doğal gizlenme",
            "Ekonomik fiyatıyla hem görsel okuma hem sesli kulaklık desteği bir arada",
            "Türkçe resimli kurulum kılavuzu ve ücretsiz teknik destek",
        ],
        "specs": make_specs([
            ("Set İçeriği", "Evrak Okuyan Düğme Kamera + Mikro Kulaklık Seti"),
            ("Lens Teknolojisi", "Yakın Odak Makro Metin Okuma Lensi"),
            ("Bağlantı", "WiFi Canlı Video (iOS / Android)"),
            ("Kulaklık", "Görünmez Ten Rengi Kulak İçi Ünite"),
            ("Güç", "Şarjlı Batarya + USB Kablo"),
            ("Ses İletimi", "Anlık Çift Yönlü Sesli İletişim"),
            ("Montaj", "Gömlek / Ceket Düğmesi Formu"),
            ("Garanti", "24 Ay Digi Güvenlik Garantisi"),
        ]),
        "seoTitle": "Evrak Okuma Özellikli Düğme Kamera ve Kulaklık Seti | Digi Güvenlik",
        "seoDescription": (
            "Yakın odak evrak okuyan WiFi düğme kamera ve görünmez mikro kulaklık bir arada! "
            "Ekonomik profesyonel set Digi Güvenlik'te."
        ),
        "seoKeywords": "evrak okuma düğme kamera kulaklık, mikro kulaklık evrak kamera seti, wifi düğme set",
        "seoSections": [
            {
                "title": "Evrak Okuma Özellikli Düğme Kamera ve Kulaklık Seti ile Tam Koordinasyon",
                "content": (
                    "Evrak Okuma Özellikli Düğme Kamera ve Kulaklık Seti, yakın mesafedeki yazılı "
                    "dokümanları ve ekranları canlı olarak karşı tarafa göstermek ve aynı anda "
                    "görünmez mikro kulaklık üzerinden sesli bilgi almak için tasarlanmış eksiksiz "
                    "bir settir."
                ),
            },
            {
                "title": "Net Metin Okuma ve Görünmez Kulaklık Uyumu",
                "content": (
                    "Özel odaklanmış makro düğme lensi kağıt üzerindeki yazıları bulanıklaştırmadan "
                    "netleştirir. Kulağa tam oturan ten rengi mikro kulaklık ise dışarıdan fark "
                    "edilmeden kesintisiz ses iletimi sağlar."
                ),
            },
            {
                "title": "Pratik Kurulum ve Birebir Teknik Destek",
                "content": (
                    "Kutu içerisindeki Türkçe kılavuz ve 0 216 825 10 57 destek hattımız sayesinde "
                    "telefon ve WiFi eşleştirmesini dakikalar içinde tamamlayabilirsiniz."
                ),
            },
        ],
        "faqs": make_faqs([
            ("Set içinde kulaklık ve kamera birlikte mi geliyor?", "Evet, evrak okuyan düğme kamera, mikro kulaklık ve kablosuz bağlantı aparatı tam set olarak gönderilir."),
            ("Kağıt üzerindeki yazıları net okur mu?", "Evet, yakın odak evrak okuma lensi sayesinde küçük yazıları dahi okunaklı aktarır."),
            ("Kulaklık dışarıdan görünür mü?", "Hayır, ten rengi mikro tasarımı sayesinde kulak içinde görünmez."),
            ("Uzaktaki kişiyle sesli iletişim nasıl sağlanır?", "Telefonunuzun Bluetooth bağlantısı ve WiFi kamera uygulaması üzerinden eşzamanlı sağlanır."),
            ("Garanti ve paketleme nasıl?", "24 ay Digi Güvenlik garantili olup gizli paketlemeyle ücretsiz gönderilir."),
        ]),
        "reviews": make_reviews(443, [
            ("Fırat Y.", "İstanbul", "27 Kasım 2026", "Fiyat-performans açısından harika bir set, yazı okuma netliği çok iyi."),
            ("Mertcan A.", "Ankara", "21 Kasım 2026", "Kulaklık çok net ses veriyor, kamera da gömlekte hiç belli olmuyor."),
            ("Tolga D.", "Bursa", "15 Kasım 2026", "Teknik destek ekibi kurulumda hemen yardımcı oldu."),
        ]),
        "slide2_label": "EVRAK OKUYAN SET",
        "slide2_features": [
            ("EVRAK OKUMA LENSİ", "Kağıt ve ekran yazılarını netleştiren makro optik.", ORANGE),
            ("MİKRO KULAKLIK DAHİL", "Görünmez kulak içi üniteyle anlık sesli destek.", SKY),
            ("WİFİ CANLI YAYIN", "Mobil uygulama üzerinden anlık canlı aktarım.", GREEN),
            ("DÜĞME KAMUFLAJI", "Gömlek ve cekete saniyeler içinde doğal montaj.", PURPLE),
            ("EKONOMİK TAM SET", "Kamera ve kulaklık bir arada avantajlı paket.", AMBER),
            ("TÜRKÇE DESTEK", "Adım adım kılavuz ve 24 ay garanti güvencesi.", ROSE),
        ],
        "slide3_pill": "EVRAK OKUMA + KULAKLIK",
        "slide3_cards": [
            ("MAKRO DÜĞME OPTİK", "Yakın mesafe metinleri keskinleştiren özel lens."),
            ("NANO MİKRO KULAKLIK", "Dışarıdan görünmeyen ten rengi ses alıcısı."),
            ("WİFİ CANLI MODÜL", "Kesintisiz mobil görüntü ve ses aktarımı."),
        ],
        "slide4_steps": [
            ("EŞLEŞTİR", "Düğme kamerayı WiFi'a, kulaklığı telefona bağlayın."),
            ("YERLEŞTİR", "Kamerayı kıyafet düğmesine, kulaklığı kulağa takın."),
            ("CANLI DESTEK AL", "Karşı taraf belgeleri okurken anlık yönlendirme alın."),
        ],
        "slide4_uses": [
            ("BELGE DOĞRULAMA", "Sözleşme ve evrakları canlı olarak okutma."),
            ("UZAKTAN REHBERLİK", "Saha görevlerinde uzman ekipten sesli destek."),
            ("TEKNİK KONTROL", "Eller serbest etiket ve seri no okuma."),
            ("EĞİTİM & SUNUM", "Görünmez sufle ve görsel koordinasyon desteği."),
        ],
    },
    {
        "id": 444,
        "sku": "DTX-1444",
        "slug": "anahtarlik-gorunumlu-yuksek-kalite-gizli-ses-kayit-cihazi",
        "name": "Anahtarlık Görünümlü Yüksek Kalite Gizli Ses Kayıt Cihazı",
        "category": "Ses Kayıt Cihazları",
        "categorySlug": "ses-kayit-cihazlari",
        "price": 4800,
        "oldPrice": 7150,
        "discountPercent": 33,
        "stock": 22,
        "rating": 4.9,
        "reviewCount": 35,
        "isBestseller": False,
        "isFeatured": True,
        "isSuperDeal": False,
        "sourceImages": ["https://i0.shbdn.com/photos/71/74/82/x5_1351717482j3v.jpg"],
        "shortDescription": (
            "Şık metal ve siyah anahtarlık formunda üretilen yüksek kaliteli gizli ses kayıt cihazı; "
            "anahtarlarınızla birlikte taşınırken veya masa üstüne bırakıldığında dijital gürültü "
            "filtreli mikrofonuyla kristal netliğinde ortam sesi kaydeder."
        ),
        "highlights": [
            "Günlük anahtarlık görünümüyle cebinizde, çantanızda ve masada %100 doğal duruş",
            "Yüksek kaliteli MEMS mikrofon ve dijital gürültü azaltma ile berrak ses",
            "Tek hamlede ışıksız ve sessiz ses kaydı başlatma kolaylığı",
            "Dayanıklı metal halka ve darbelere dirençli şık gövde tasarımı",
            "Zaman damgalı dosya kaydı ile tarih/saat bazlı kolay arşivleme",
            "USB bağlantısı üzerinden bilgisayara hızlı ve sürücüsüz aktarım",
        ],
        "specs": make_specs([
            ("Form Faktörü", "Şık Anahtarlık Tipi Ses Kaydedici"),
            ("Ses Kalitesi", "Yüksek Kalite WAV / MP3 + Gürültü Filtresi"),
            ("Mikrofon", "360° Hassas MEMS Akustik Kapsül"),
            ("Gövde", "Sağlam Metal Halka & Kompakt Kasa"),
            ("Kontrol", "Tek Tuş Sessiz Kayıt"),
            ("Gösterge", "Kayıt Sırasında Işıksız Çalışma"),
            ("Bağlantı", "USB ile PC / Mac Doğrudan Okuma"),
            ("Garanti", "24 Ay Digi Güvenlik Garantisi"),
        ]),
        "seoTitle": "Anahtarlık Görünümlü Yüksek Kalite Ses Kayıt Cihazı | Digi Güvenlik",
        "seoDescription": (
            "Anahtarlık formunda şık tasarımlı, yüksek ses netlikli ve zaman damgalı "
            "Gizli Ses Kayıt Cihazı kapıda ödeme ve ücretsiz kargo ile Digi Güvenlik'te."
        ),
        "seoKeywords": "anahtarlık ses kayıt cihazı, yüksek kalite anahtarlık ses kaydedici, gizli anahtarlık ses kayıt",
        "seoSections": [
            {
                "title": "Anahtarlık Görünümlü Yüksek Kalite Ses Kayıt Cihazı ile Her An Hazır",
                "content": (
                    "Anahtarlık Görünümlü Yüksek Kalite Gizli Ses Kayıt Cihazı, ev veya araç "
                    "anahtarlarınızla birlikte taşıyabileceğiniz son derece doğal ve sağlam bir ses "
                    "kaydedicidir. Kafe masasında, toplantı salonunda veya ofis masasında anahtarlığın "
                    "durması hiçbir zaman dikkat çekmez; bu sayede en kritik görüşmelerde dahi "
                    "doğal bir kayıt imkânı sunar."
                ),
            },
            {
                "title": "Yüksek Kaliteli Akustik Mikrofon ve Gürültü Bastırma",
                "content": (
                    "Üstün kaliteli mikrofon kapsülü ve akıllı gürültü filtreleme devresi sayesinde "
                    "konuşma seslerini net, dolgun ve anlaşılır biçimde kaydeder. Zaman damgalı "
                    "kayıt sistemi her dosyayı tarih ve saate göre sıralar."
                ),
            },
            {
                "title": "Işıksız Tek Tuş Kontrol ve USB Aktarım",
                "content": (
                    "Kayıt başlatıldığında üzerinde hiçbir LED yanmaz ve ses uyarısı vermez. "
                    "USB bağlantısıyla bilgisayara taktığınızda tüm ses dosyalarını ek program "
                    "gerektirmeden hemen dinleyebilirsiniz."
                ),
            },
        ],
        "faqs": make_faqs([
            ("Normal anahtarlığa takılıp taşınabilir mi?", "Evet, sağlam metal halkası sayesinde ev veya araç anahtarlarınızla birlikte güvenle taşıyabilirsiniz."),
            ("Kayıt sırasında ışık yanıyor mu?", "Hayır, kayıt sırasında dışarıdan fark edilen hiçbir ışık yanmaz."),
            ("Ses kalitesi nasıldır?", "Yüksek kaliteli dijital mikrofonu ve gürültü filtresi sayesinde oda içi konuşmaları çok net kaydeder."),
            ("Bilgisayara nasıl aktarılır?", "USB kablosuyla PC veya Mac'e bağlayarak doğrudan dinleyebilirsiniz."),
            ("Garanti ve kargo koşulları nelerdir?", "24 ay Digi Güvenlik garantili olup ücretsiz ve gizli paketlemeyle gönderilir."),
        ]),
        "reviews": make_reviews(444, [
            ("Sinan B.", "İstanbul", "28 Kasım 2026", "Anahtarlığıma taktım, masaya koyduğumda kimse anlamıyor. Ses netliği çok iyi."),
            ("Özgür K.", "Ankara", "22 Kasım 2026", "Malzeme kalitesi gerçekten yüksek, sağlam ve şık duruyor."),
            ("Ayşe M.", "İzmir", "16 Kasım 2026", "Tek tuşla çalışması ve USB'den hemen dinlenmesi çok pratik."),
        ]),
        "slide2_label": "ANAHTARLIK SES KAYIT",
        "slide2_features": [
            ("ANAHTARLIK FORMU", "Anahtarlarınızla taşınabilen %100 doğal tasarım.", ORANGE),
            ("YÜKSEK SES KALİTESİ", "Gürültü filtreli kristal netliğinde ses kaydı.", SKY),
            ("SAĞLAM GÖVDE", "Günlük taşımaya dayanıklı şık metal halka ve kasa.", GREEN),
            ("IŞIKSIZ & SESSİZ", "Kayıt anında sıfır LED ve sıfır uyarı sesi.", PURPLE),
            ("ZAMAN DAMGALI", "Tarih ve saat sırasıyla düzenli arşiv dosyaları.", AMBER),
            ("USB KOLAY AKTARIM", "Bilgisayara takıp ek programsız anında dinleme.", ROSE),
        ],
        "slide3_pill": "YÜKSEK KALİTE ANAHTARLIK",
        "slide3_cards": [
            ("MEMS AKUSTİK MİKROFON", "Oda içi konuşmaları berrak yakalayan yüksek kalite kapsül."),
            ("DAYANIKLI METAL HALKA", "Anahtarlıkla günlük taşımaya uygun sağlam tasarım."),
            ("ZAMAN DAMGALI USB", "Bilgisayarda tarih sırasıyla kolayca dinlenen kayıtlar."),
        ],
        "slide4_steps": [
            ("ŞARJ ET", "Cihazı USB kablosuyla tam şarj ederek hazırlayın."),
            ("KAYDI BAŞLAT", "Gizli düğmeyle ışıksız ses kaydını başlatın."),
            ("PC'DE DİNLE", "Bilgisayara bağlayıp yüksek kaliteli sesi dinleyin."),
        ],
        "slide4_uses": [
            ("MASA ÜSTÜ GÖRÜŞME", "Kafe ve ofis masasında anahtarlıkla doğal kayıt."),
            ("ARAÇ & SEYAHAT", "Her an yanınızda taşınabilen pratik ses arşivi."),
            ("TOPLANTI & OFİS", "Önemli iş görüşmelerini net biçimde belgeleme."),
            ("GÜNLÜK GÜVENLİK", "Anahtarlıkta fark edilmeyen kişisel koruma."),
        ],
    },
    {
        "id": 445,
        "sku": "DTX-1445",
        "slug": "ekranli-24-saat-mini-ses-kayit-cihazi",
        "name": "Ekranlı 24 Saat Mini Ses Kayıt Cihazı (Üstünden Dinlemeli)",
        "category": "Ses Kayıt Cihazları",
        "categorySlug": "ses-kayit-cihazlari",
        "price": 6500,
        "oldPrice": 9690,
        "discountPercent": 33,
        "stock": 16,
        "rating": 5,
        "reviewCount": 40,
        "isBestseller": True,
        "isFeatured": True,
        "isSuperDeal": False,
        "sourceImages": [
            "https://i0.shbdn.com/photos/71/84/18/x5_13517184182bp.jpg",
            "https://i0.shbdn.com/photos/71/84/18/x5_1351718418c7r.jpg",
        ],
        "shortDescription": (
            "Bilgisayara ihtiyaç duymadan kendi OLED ekranı ve dahili hoparlör/kulaklık çıkışı "
            "üzerinden kayıtları doğrudan dinleyebileceğiniz 24 saatlik mini ses kayıt cihazı; "
            "pil ve kayıt süresi takibiyle profesyonel kullanım konforu sunar."
        ),
        "highlights": [
            "Bilgisayar gerektirmeden doğrudan cihaz üstünden kayıt seçip dinleyebilme özelliği",
            "Net OLED bilgi ekranı ile pil seviyesi, kayıt süresi ve dosya yönetimini anlık görme",
            "Tek şarjla 24 saate kadar kesintisiz yüksek kaliteli ses kaydı",
            "Mini boyutuyla cepte, çantada veya masada kolayca taşınabilen şık gövde",
            "Gürültü azaltmalı çift mikrofon ve akıllı VOX ses aktivasyon seçeneği",
            "Tarih/saat damgalı dosyalar ve USB üzerinden PC/Mac yedekleme imkânı",
        ],
        "specs": make_specs([
            ("Ekran & Oynatma", "OLED Ekran + Cihaz Üstünden Direkt Dinleme"),
            ("Kayıt Süresi", "Tek Şarjda 24 Saat Kesintisiz"),
            ("Ses Özelliği", "Dahili Hoparlör / Kulaklık Çıkışı"),
            ("Mikrofon", "Gürültü Azaltmalı Çift Kapsül"),
            ("Çalışma Modları", "Sürekli Kayıt / VOX Ses Sensörü"),
            ("Boyut", "Ultra Kompakt Mini Gövde"),
            ("Bağlantı", "USB 2.0 Şarj & PC Yedekleme"),
            ("Garanti", "24 Ay Digi Güvenlik Garantisi"),
        ]),
        "seoTitle": "Ekranlı 24 Saat Mini Ses Kayıt Cihazı | Digi Güvenlik",
        "seoDescription": (
            "Bilgisayar olmadan kendi ekranı ve hoparlörü üzerinden dinlenebilen, 24 saat kayıtlı "
            "Ekranlı Mini Ses Kayıt Cihazı Digi Güvenlik'te."
        ),
        "seoKeywords": "ekranlı ses kayıt cihazı, üstünden dinlemeli ses kaydedici, 24 saat mini ses kayıt",
        "seoSections": [
            {
                "title": "Ekranlı 24 Saat Mini Ses Kayıt Cihazı ile Bilgisayarsız Tam Kontrol",
                "content": (
                    "Ekranlı 24 Saat Mini Ses Kayıt Cihazı, kayıtları dinlemek veya silmek için "
                    "bilgisayar başına geçmek istemeyen kullanıcılar için geliştirilmiş bağımsız bir "
                    "profesyonel kaydedicidir. Üzerindeki net OLED ekran sayesinde hangi tarihte hangi "
                    "kaydın alındığını görebilir, doğrudan cihaz üzerinden geri sarıp dinleyebilirsiniz."
                ),
            },
            {
                "title": "24 Saat Kesintisiz Kayıt ve Üstünden Dinleme Konforu",
                "content": (
                    "Tek şarjla 24 saate kadar aralıksız kayıt yapabilen bataryası, gün boyu süren "
                    "toplantıları ve saha çalışmalarını eksiksiz arşivler. Kayıt bittiğinde cihazın "
                    "kendi ses çıkışı veya kulaklığıyla dosyaları anında kontrol edebilirsiniz."
                ),
            },
            {
                "title": "Mini Tasarım, VOX Modu ve Çift Mikrofon Netliği",
                "content": (
                    "Ekranına rağmen şaşırtıcı derecede küçük ve hafiftir. VOX ses sensörü ve "
                    "gürültü azaltma özellikleriyle her ortamda berrak ve profesyonel ses kayıtları üretir."
                ),
            },
        ],
        "faqs": make_faqs([
            ("Bilgisayar olmadan kayıtları cihazdan dinleyebilir miyim?", "Evet, cihazın kendi ekranından dosyayı seçip doğrudan üstünden dinleyebilirsiniz."),
            ("Şarjı kaç saat kayıt yapar?", "Tek şarjla yaklaşık 24 saat boyunca kesintisiz kayıt alabilir."),
            ("Kayıt sırasında ekran ışığı sürekli açık kalır mı?", "Hayır, kayıt başladıktan birkaç saniye sonra ekran otomatik kapanarak gizli ve tasarruflu çalışır."),
            ("Dosyaları bilgisayara da aktarabilir miyim?", "Evet, USB kablosuyla PC veya Mac'e bağlayarak yedekleyebilirsiniz."),
            ("Garanti ve kargo koşulları nelerdir?", "24 ay Digi Güvenlik garantili olup ücretsiz ve gizli paketle gönderilir."),
        ]),
        "reviews": make_reviews(445, [
            ("Levent B.", "İstanbul", "28 Kasım 2026", "Bilgisayara takmadan direkt cihazdan dinleyebilmek çok büyük pratiklik."),
            ("Seda T.", "Ankara", "22 Kasım 2026", "Ekranı çok net, 24 saat gitmesi ve boyutunun küçük olması harika."),
            ("Kemal Ö.", "İzmir", "16 Kasım 2026", "Ses kalitesi stüdyo gibi net, kurulumu çok kolay."),
        ]),
        "slide2_label": "EKRANLI 24 SAAT KAYDEDİCİ",
        "slide2_features": [
            ("ÜSTÜNDEN DİNLEME", "Bilgisayar olmadan doğrudan cihazdan kayıt oynatma.", ORANGE),
            ("OLED BİLGİ EKRANI", "Pil, süre ve dosya listesini anlık görüntüleme.", SKY),
            ("24 SAAT KAYIT", "Tek şarjda tam gün kesintisiz ses kaydetme.", GREEN),
            ("MİNİ KOMPAKT", "Ekranlı yapısına rağmen cebe sığan küçük boyut.", PURPLE),
            ("VOX & GÜRÜLTÜ FİLTRE", "Akıllı ses algılama ve net konuşma yakalama.", AMBER),
            ("USB YEDEKLEME", "İstenildiğinde PC ve Mac'e hızlı dosya aktarımı.", ROSE),
        ],
        "slide3_pill": "EKRANLI DİREKT DİNLEME",
        "slide3_cards": [
            ("OLED EKRAN & MENÜ", "Kayıtları tarih sırasıyla seçip yöneten net ekran."),
            ("DAHİLİ SES ÇIKIŞI", "PC gerektirmeden anında dinleme sağlayan hoparlör/jak."),
            ("24 SAAT MİNİ PİL", "Gün boyu kesintisiz çalışan yüksek verimli batarya."),
        ],
        "slide4_steps": [
            ("KAYDI BAŞLAT", "Tek tuşla 24 saatlik net ses kaydını başlatın."),
            ("EKRANDAN SEÇ", "OLED ekrandan tarihli kayıt dosyasını seçin."),
            ("ANINDA DİNLE", "Bilgisayar olmadan doğrudan cihaz üstünden dinleyin."),
        ],
        "slide4_uses": [
            ("HIZLI KONTROL", "PC olmayan seyahatlerde kayıtları anında dinleme."),
            ("TOPLANTI & RÖPORTAJ", "Ekran üzerinden dosya takibi ve net arşiv."),
            ("EĞİTİM & DERS", "Kayıtları anında geri sarıp tekrar dinleme konforu."),
            ("OFİS & SAHA", "24 saat pil gücüyle kesintisiz profesyonel kullanım."),
        ],
    },
    {
        "id": 446,
        "sku": "DTX-1446",
        "slug": "yeni-nesil-24-saat-kayit-yapan-ses-kayit-cihazi",
        "name": "Yeni Nesil 24 Saat Kayıt Yapan Ses Kayıt Cihazı",
        "category": "Ses Kayıt Cihazları",
        "categorySlug": "ses-kayit-cihazlari",
        "price": 4900,
        "oldPrice": 7290,
        "discountPercent": 33,
        "stock": 20,
        "rating": 4.9,
        "reviewCount": 33,
        "isBestseller": False,
        "isFeatured": True,
        "isSuperDeal": False,
        "sourceImages": ["https://i0.shbdn.com/photos/71/73/02/x5_1351717302j1e.jpg"],
        "shortDescription": (
            "Yeni nesil düşük güç tüketimli ses işlemcisiyle tek şarjda 24 saat kesintisiz kayıt "
            "alan gizli ses kayıt cihazı; ultra kompakt tasarımı, gürültü azaltma özelliği ve "
            "zaman damgalı arşiviyle her ortamda güvenilir ses kaydı sunar."
        ),
        "highlights": [
            "Yeni nesil ses çipiyle tek şarjda 24 saat kesintisiz yüksek kaliteli ses kaydı",
            "Gelişmiş dijital gürültü azaltma ile fısıltıları dahi net kaydetme performansı",
            "Kompakt ve hafif tasarım ile cep, cüzdan, araç ve ofise kolayca gizleme",
            "Kayıt sırasında dışarıdan ışık ve ses vermeyen %100 sessiz çalışma",
            "Zaman damgalı dosya kaydı ile tarih ve saat takibi",
            "USB üzerinden PC, Mac ve OTG Android telefonlara doğrudan aktarım",
        ],
        "specs": make_specs([
            ("Kayıt Süresi", "Tek Şarjda 24 Saat Kesintisiz"),
            ("Ses İşlemcisi", "Yeni Nesil Gürültü Filtreli DSP"),
            ("Dosya Formatı", "Zaman Damgalı WAV / MP3"),
            ("Gövde Yapısı", "Kompakt Siyah Mat Tasarım"),
            ("Kontrol", "Tek Tuş Pratik Başlat / Durdur"),
            ("Gösterge", "Kayıt Anında Işıksız & Sessiz"),
            ("Bağlantı", "USB 2.0 / OTG Telefon Uyumu"),
            ("Garanti", "24 Ay Digi Güvenlik Garantisi"),
        ]),
        "seoTitle": "Yeni Nesil 24 Saat Kayıt Yapan Ses Kayıt Cihazı | Digi Güvenlik",
        "seoDescription": (
            "Yeni nesil DSP ses işlemcili, tek şarjda 24 saat kayıt alan, gürültü azaltmalı "
            "Ses Kayıt Cihazı kapıda ödeme ve ücretsiz kargo ile Digi Güvenlik'te."
        ),
        "seoKeywords": "yeni nesil ses kayıt cihazı, 24 saat ses kaydedici, dsp ses kayıt cihazı",
        "seoSections": [
            {
                "title": "Yeni Nesil 24 Saat Kayıt Yapan Ses Kayıt Cihazı ile Yüksek Verimlilik",
                "content": (
                    "Yeni Nesil 24 Saat Kayıt Yapan Ses Kayıt Cihazı, modern dijital sinyal işleme "
                    "(DSP) mimarisi sayesinde enerji tüketimini minimuma indirerek kompakt gövdesinden "
                    "tam 24 saatlik kesintisiz kayıt performansı çıkarır. Gün boyu süren toplantılar, "
                    "ofis denetimleri ve kişisel güvenlik ihtiyaçları için idealdir."
                ),
            },
            {
                "title": "Gürültü Filtreli Net Mikrofon ve Zaman Damgalı Kayıt",
                "content": (
                    "Ortamdaki parazit ve uğultuları süzerek insan sesini berraklaştıran mikrofon "
                    "yapısı, uzak mesafedeki konuşmaları dahi anlaşılır kılar. Tüm dosyalar tarih ve "
                    "saat bilgisiyle otomatik olarak isimlendirilir."
                ),
            },
            {
                "title": "Tam Gizli Çalışma ve Kolay USB Dinleme",
                "content": (
                    "Kayıt sırasında hiçbir ışık yakmaz ve ses çıkarmaz. USB kablosuyla bilgisayara "
                    "veya OTG destekli telefonunuza bağlayarak kayıtları saniyeler içinde dinleyebilirsiniz."
                ),
            },
        ],
        "faqs": make_faqs([
            ("24 saatlik kayıt süresi tek şarjda mı sağlanıyor?", "Evet, tam şarj edilmiş bataryasıyla 24 saate kadar kesintisiz kayıt yapar."),
            ("Kayıt sırasında ışık yanıyor mu?", "Hayır, cihaz çalışma sırasında tamamen ışıksız ve sessizdir."),
            ("Telefonla kayıtları dinleyebilir miyim?", "Evet, OTG adaptörü ile Android telefonlardan veya USB ile bilgisayardan dinleyebilirsiniz."),
            ("Kullanımı karmaşık mıdır?", "Hayır, tek tuşla kayıt başlatılır ve durdurulur."),
            ("Garanti ve paketleme nasıl?", "24 ay Digi Güvenlik garantili olup ücretsiz ve gizli paketlemeyle gönderilir."),
        ]),
        "reviews": make_reviews(446, [
            ("Engin P.", "İstanbul", "27 Kasım 2026", "Yeni nesil çip gerçekten fark ediyor, 24 saat boyunca tertemiz kayıt almış."),
            ("Hande Y.", "Ankara", "21 Kasım 2026", "Çok küçük ve kullanışlı, kurulumu hiç uğraştırmıyor."),
            ("Ulaş K.", "İzmir", "15 Kasım 2026", "Ses netliği ve pil ömrü mükemmel."),
        ]),
        "slide2_label": "YENİ NESİL 24 SAAT KAYIT",
        "slide2_features": [
            ("24 SAAT KESİNTİSİZ", "Tek şarjda tam gün aralıksız ses kaydı.", ORANGE),
            ("YENİ NESİL DSP ÇİP", "Gürültüyü azaltıp konuşmayı netleştiren işlemci.", SKY),
            ("KOMPAKT GÖVDE", "Cep, çanta ve masa içine kolayca sığan boyut.", GREEN),
            ("IŞIKSIZ & SESSİZ", "Kayıt sırasında sıfır LED ve sıfır uyarı sesi.", PURPLE),
            ("ZAMAN DAMGALI", "Tarih ve saat sırasıyla düzenli arşivleme.", AMBER),
            ("PC & OTG DİNLEME", "Bilgisayar ve telefondan ek yazılımsız oynatma.", ROSE),
        ],
        "slide3_pill": "YENİ NESİL 24 SAAT DSP",
        "slide3_cards": [
            ("DSP SES İŞLEMCİSİ", "Düşük güç tüketimiyle kristal netliğinde ses işleme."),
            ("24 SAAT BATARYA", "Tam gün süren görevlerde kesintisiz enerji desteği."),
            ("MİNİ GİZLİ KASA", "Her ortama uyum sağlayan mat siyah kompakt gövde."),
        ],
        "slide4_steps": [
            ("ŞARJ ET", "Cihazı USB kablosuyla tam şarj ederek hazırlayın."),
            ("TEK TUŞLA BAŞLAT", "Sessiz kayıt anahtarını açıp uygun yere koyun."),
            ("DİNLE", "PC veya OTG telefon üzerinden kayıtları dinleyin."),
        ],
        "slide4_uses": [
            ("TOPLANTI & EĞİTİM", "Tam gün süren görüşmeleri eksiksiz arşivleme."),
            ("OFİS & ÇALIŞMA", "Masa ve çekmece içinde sessiz ses kontrolü."),
            ("ARAÇ İÇİ", "24 saatlik taşınabilir araç içi güvenlik kaydı."),
            ("EV İÇİ TAKİP", "Pratik kullanımıyla her odada net ses arşivi."),
        ],
    },
    {
        "id": 447,
        "sku": "DTX-1447",
        "slug": "bas-konus-ozellikli-kart-tipi-gizli-kamera",
        "name": "Bas Konuş Özellikli Kart Tipi Gizli Kamera Full HD",
        "category": "Aksesuar Gizli Kameralar",
        "categorySlug": "aksesuar-gizli-kameralar",
        "price": 9500,
        "oldPrice": 14200,
        "discountPercent": 33,
        "stock": 12,
        "rating": 5,
        "reviewCount": 25,
        "isBestseller": False,
        "isFeatured": True,
        "isSuperDeal": False,
        "sourceImages": ["https://i0.shbdn.com/photos/94/66/55/x5_1349946655xju.jpg"],
        "shortDescription": (
            "İnce kart/yaka kartı formunda geliştirilen ve çift yönlü bas-konuş (interkom) ses "
            "iletişimi sunan Full HD gizli kamera; hem canlı görüntü ve ses aktarımı hem de anlık "
            "karşılıklı konuşma özelliğiyle saha ekipleri için benzersiz bir çözüm sunar."
        ),
        "highlights": [
            "Çift yönlü bas-konuş (interkom) özelliğiyle canlı görüntü yanında anlık sesli iletişim",
            "İnce kart / yaka rozeti formunda cüzdan, cep veya yaka askısında %100 doğal duruş",
            "Full HD 1080P netliğinde canlı video aktarımı ve sesli kayıt performansı",
            "WiFi bağlantısı üzerinden mobil uygulamayla uzaktan canlı izleme ve konuşma",
            "128 GB'a kadar microSD hafıza kartı desteği ile yerel video yedekleme",
            "Hafif ve ince gövdesiyle gün boyu konforlu taşınabilirlik",
        ],
        "specs": make_specs([
            ("Form Faktörü", "İnce Kart / Yaka Kartı Tipi Kamera"),
            ("Özel Fonksiyon", "Çift Yönlü Bas-Konuş Ses İletişimi"),
            ("Video Çözünürlüğü", "Full HD 1080P Canlı Akış & Kayıt"),
            ("Bağlantı", "WiFi P2P Canlı İzleme (iOS/Android)"),
            ("Hafıza Desteği", "128 GB'a Kadar microSD Kart"),
            ("Ses", "Dahili Mikrofon + Hoparlör (Bas-Konuş)"),
            ("Taşıma", "Yaka Kartı, Cep veya Masa Üstü"),
            ("Garanti", "24 Ay Digi Güvenlik Garantisi"),
        ]),
        "seoTitle": "Bas Konuş Özellikli Kart Tipi Gizli Kamera Full HD | Digi Güvenlik",
        "seoDescription": (
            "Çift yönlü bas-konuş ses iletişimli, ince kart tasarımlı, WiFi canlı izlemeli ve "
            "128 GB SD kart destekli Kart Tipi Gizli Kamera Digi Güvenlik'te."
        ),
        "seoKeywords": "bas konuş gizli kamera, kart tipi gizli kamera, yaka kartı kamera, interkom gizli kamera",
        "seoSections": [
            {
                "title": "Bas Konuş Özellikli Kart Tipi Gizli Kamera ile Çift Yönlü İletişim",
                "content": (
                    "Bas Konuş Özellikli Kart Tipi Gizli Kamera Full HD, yalnızca tek yönlü görüntü "
                    "ve ses aktaran klasik gizli kameraların ötesine geçerek çift yönlü bas-konuş "
                    "özelliği sunar. Mobil uygulama üzerinden canlı görüntüyü izlerken aynı anda "
                    "bas-konuş butonunu kullanarak karşı tarafla anlık sesli iletişim kurabilirsiniz."
                ),
            },
            {
                "title": "İnce Kart Tasarımı ve 1080P Canlı Görüntü Kalitesi",
                "content": (
                    "Kredi kartı veya personel yaka kartı inceliğindeki kompakt gövdesi, gömlek "
                    "cebinde, yaka askısında veya masa üstünde tamamen doğal bir görünüm sunar. "
                    "Full HD 1080P lensi geniş ve net bir kadraj sağlarken 128 GB'a kadar microSD "
                    "kart desteği tüm anları güvenle arşivler."
                ),
            },
            {
                "title": "Saha Ekipleri, Güvenlik Personeli ve Ofisler İçin İdeal",
                "content": (
                    "Anlık görsel doğrulama ve karşılıklı sesli koordinasyon gerektiren teknik saha "
                    "operasyonlarında, mağaza içi iletişimde ve ev/ofis güvenliğinde tek cihazla "
                    "hem kamera hem bas-konuş iletişim kolaylığı sağlar."
                ),
            },
        ],
        "faqs": make_faqs([
            ("Bas-konuş özelliği nasıl çalışır?", "Mobil uygulamadan canlı yayını izlerken mikrofon/bas-konuş tuşuna basılı tutarak cihaz üzerinden karşı tarafa sesinizi iletebilirsiniz."),
            ("Kart tipi gövdesi kalın mıdır?", "Hayır, cebe veya yaka kartı kılıfına sığacak ince ve hafif bir kart formuna sahiptir."),
            ("Hafıza kartı desteği var mı?", "Evet, 128 GB'a kadar microSD kartları destekler."),
            ("Görüntü kalitesi nasıldır?", "Full HD 1080P çözünürlükte net ve akıcı canlı yayın ile yerel kayıt sunar."),
            ("Garanti ve kargo koşulları nelerdir?", "24 ay Digi Güvenlik garantili olup ücretsiz ve gizli paketlemeyle gönderilir."),
        ]),
        "reviews": make_reviews(447, [
            ("Turgay M.", "İstanbul", "28 Kasım 2026", "Bas-konuş özelliği saha ekibimizle iletişimde çok işe yarıyor, kart boyutu çok pratik."),
            ("Selim Ö.", "Ankara", "22 Kasım 2026", "Hem ince hem 1080P canlı yayın çok akıcı."),
            ("Nihal K.", "İzmir", "17 Kasım 2026", "Kurulumu kolay, paketleme çok özenliydi."),
        ]),
        "slide2_label": "BAS KONUŞ KART KAMERA",
        "slide2_features": [
            ("BAS-KONUŞ İLETİŞİM", "Canlı izlerken uygulama üzerinden karşılıklı konuşma.", ORANGE),
            ("İNCE KART FORMU", "Yaka kartı ve cepte %100 doğal ince tasarım.", SKY),
            ("WİFİ CANLI İZLEME", "Mobil uygulamadan her yerden anlık görüntü.", GREEN),
            ("128 GB SD DESTEĞİ", "Uzun süreli yerel arşiv ve döngüsel kayıt.", PURPLE),
            ("FULL HD 1080P", "Net video kalitesi ve yüksek hassasiyetli ses.", AMBER),
            ("TAŞINABİLİR GÜVENLİK", "Saha ekipleri ve ofis için hafif çözüm.", ROSE),
        ],
        "slide3_pill": "BAS-KONUŞ KART 1080P",
        "slide3_cards": [
            ("ÇİFT YÖNLÜ SES", "Dahili mikrofon ve hoparlör ile anlık bas-konuş."),
            ("İNCE KART GÖVDESİ", "Yaka askısı veya cepte taşınabilen kompakt form."),
            ("WİFİ & 128 GB KART", "Canlı mobil yayın ve güvenli yerel video kaydı."),
        ],
        "slide4_steps": [
            ("KARTI TAK", "128 GB'a kadar microSD kartı ince yuvaya takın."),
            ("WİFİ BAĞLA", "Mobil uygulamadan cihazı WiFi ağına tanımlayın."),
            ("İZLE & KONUŞ", "Canlı izlerken bas-konuş ile anlık iletişim kurun."),
        ],
        "slide4_uses": [
            ("SAHA EKİPLERİ", "Canlı görüntü eşliğinde karşılıklı sesli koordinasyon."),
            ("YAKA KARTI", "Personel kartı görünümünde doğal saha kullanımı."),
            ("OFİS & MAĞAZA", "Hem görsel takip hem anlık sesli iletişim."),
            ("EV & BAKICI", "İhtiyaç anında sesli iletişim kurabilen güvenlik."),
        ],
    },
]


def process_product(client: Any, text_model: str, p: Dict[str, Any]) -> Dict[str, Any]:
    slug = p["slug"]
    src_urls: List[str] = p["sourceImages"]
    cache_dir = CLEAN_CACHE_DIR / slug
    cache_dir.mkdir(parents=True, exist_ok=True)

    if len(src_urls) >= 2:
        targets = [
            (0, src_urls[0], "front three-quarter main studio view"),
            (1, src_urls[1], "alternate angle and hardware detail close-up view"),
        ]
    else:
        targets = [
            (0, src_urls[0], "front three-quarter main studio view"),
            (1, src_urls[0], "alternate close-up detail studio view"),
        ]

    cleaned_views: List[Image.Image] = []
    for idx, url, hint in targets:
        cache_path = cache_dir / f"view_{idx}.png"
        if cache_path.exists() and cache_path.stat().st_size > 0:
            cleaned_views.append(Image.open(cache_path).convert("RGB"))
        else:
            src_img = download_source_image(url)
            cleaned = clean_studio_photo(client, src_img, p["name"], hint, cache_path, text_model=text_model)
            cleaned_views.append(cleaned)

    def pick(idx: int) -> Image.Image:
        return cleaned_views[idx % len(cleaned_views)]

    out_dir = PRODUCTS_UPLOAD_DIR / slug
    out_dir.mkdir(parents=True, exist_ok=True)

    build_slide_1_ana(pick(0), p["category"], p["name"], out_dir / "1-ana-v4.webp")
    build_slide_2_ozellikler(pick(1), p["slide2_label"], p["name"], p["slide2_features"], out_dir / "2-ozellikler-v2.webp")
    build_slide_3_detay(pick(1), p["name"], p["slide3_pill"], p["slide3_cards"], out_dir / "3-teknik-v2.webp")
    build_slide_4_kullanim(pick(0), p["name"], p["slide4_steps"], p["slide4_uses"], out_dir / "4-kullanim-v2.webp")
    build_slide_5_guvence(pick(0), out_dir / "5-guvence-v2.webp")

    rel_images = [
        f"/uploads/products/{slug}/1-ana-v4.webp",
        f"/uploads/products/{slug}/2-ozellikler-v2.webp",
        f"/uploads/products/{slug}/3-teknik-v2.webp",
        f"/uploads/products/{slug}/4-kullanim-v2.webp",
        f"/uploads/products/{slug}/5-guvence-v2.webp",
    ]
    image_alts = [
        f"{p['name']} — Orijinal Ürün Görseli",
        f"{p['name']} — Teknik Özellikleri ve Donanım Detayları",
        f"{p['name']} — Yakın Çekim Detay Görseli",
        f"{p['name']} — Kullanım Alanları ve Kurulum Rehberi",
        f"{p['name']} — Kapıda Ödeme, Gizli Paketleme ve Garanti Bilgisi",
    ]

    extra_section = {
        "title": f"{p['name']} Kullanım Senaryoları ve Performans Değerlendirmesi",
        "content": (
            f"{p['name']}, {p['category'].lower()} kategorisinde hem bireysel hem de kurumsal "
            f"güvenlik beklentilerini karşılamak üzere seçilmiş yüksek verimli bir çözümdür. "
            f"{p['shortDescription']} Günlük kullanımda sunduğu {p['highlights'][0].lower()} ve "
            f"{p['highlights'][1].lower()} gibi pratik avantajlar sayesinde ev, ofis, depo, mağaza "
            f"ve saha çalışmalarında güvenilir sonuçlar elde etmenizi sağlar. Dayanıklı gövde "
            f"yapısı, sade kontrol mekanizması ve uzun ömürlü bileşenleriyle uzun yıllar sorunsuz "
            f"hizmet verecek şekilde tasarlanmıştır."
        ),
    }

    seo_sections = p["seoSections"] + [extra_section] + make_common_tail_sections(p["name"], p["category"])
    wc = sum(len(s["content"].split()) for s in seo_sections)
    if wc < 500:
        raise ValueError(f"SEO word count too low for {slug}: {wc} < 500")

    return {
        "id": p["id"],
        "sku": p["sku"],
        "slug": slug,
        "name": p["name"],
        "category": p["category"],
        "categorySlug": p["categorySlug"],
        "price": p["price"],
        "oldPrice": p["oldPrice"],
        "discountPercent": p["discountPercent"],
        "stock": p["stock"],
        "rating": p["rating"],
        "reviewCount": p["reviewCount"],
        "image": rel_images[0],
        "images": rel_images,
        "imageAlts": image_alts,
        "isBestseller": p["isBestseller"],
        "isFeatured": p["isFeatured"],
        "isSuperDeal": p["isSuperDeal"],
        "shortDescription": p["shortDescription"],
        "highlights": p["highlights"],
        "specs": p["specs"],
        "seoTitle": p["seoTitle"],
        "seoDescription": p["seoDescription"],
        "seoKeywords": p["seoKeywords"],
        "seoSections": seo_sections,
        "faqs": p["faqs"],
        "reviews": p["reviews"],
    }


def main() -> None:
    client = load_gemini_client()
    text_model = load_gemini_text_model()
    print(f"Sesli Elektronik: {len(SESLI_PRODUCTS)} benzersiz ürün işlenecek... (text_model={text_model})")

    records_by_id: Dict[int, Dict[str, Any]] = {}
    errors: List[str] = []

    with ThreadPoolExecutor(max_workers=4) as pool:
        futs = {pool.submit(process_product, client, text_model, p): p for p in SESLI_PRODUCTS}
        for fut in as_completed(futs):
            p = futs[fut]
            try:
                rec = fut.result()
                records_by_id[rec["id"]] = rec
                print(f"[OK] {rec['sku']} ({rec['slug']})")
            except Exception as exc:
                errors.append(f"{p['sku']} ({p['slug']}): {exc}")
                print(f"[ERR] {p['sku']}: {exc}")

    if errors:
        raise RuntimeError("Bazı ürünler başarısız oldu:\n" + "\n".join(errors))

    db = json.loads(DB_PATH.read_text(encoding="utf-8"))
    existing_by_slug = {prod["slug"]: idx for idx, prod in enumerate(db["products"])}

    for pid in sorted(records_by_id.keys()):
        rec = records_by_id[pid]
        if rec["slug"] in existing_by_slug:
            db["products"][existing_by_slug[rec["slug"]]] = rec
        else:
            db["products"].append(rec)
            existing_by_slug[rec["slug"]] = len(db["products"]) - 1

    direct_counts: Dict[str, int] = {}
    for prod in db["products"]:
        cs = prod.get("categorySlug", "")
        direct_counts[cs] = direct_counts.get(cs, 0) + 1

    child_map: Dict[str, List[str]] = {}
    for cat in db["categories"]:
        ps = cat.get("parentSlug")
        if ps:
            child_map.setdefault(ps, []).append(cat["slug"])

    for cat in db["categories"]:
        cslug = cat["slug"]
        if cslug == "gizli-kameralar":
            cat["count"] = direct_counts.get(cslug, 0)
        elif cslug == "takip-cihazlari":
            cat["count"] = direct_counts.get(cslug, 0) + sum(
                direct_counts.get(ch, 0) for ch in child_map.get(cslug, [])
            )
        else:
            cat["count"] = direct_counts.get(cslug, 0)

    tmp_path = DB_PATH.with_suffix(".json.tmp")
    payload = json.dumps(db, ensure_ascii=False, indent=2)
    with open(tmp_path, "w", encoding="utf-8", newline="\n") as f:
        f.write(payload)
    os.replace(tmp_path, DB_PATH)
    print(f"\nTamamlandı! Toplam ürün sayısı: {len(db['products'])}")


if __name__ == "__main__":
    main()
