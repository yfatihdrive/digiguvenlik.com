# -*- coding: utf-8 -*-
"""
Digi Güvenlik — Sahibinden Tüm Sayfalar (1–11) Ürün İçe Aktarım ve Stüdyo Görsel Yenileme Scripti
- Sayfa 1'deki 14 ürünün (ID 405–418) tüm görsellerini filigransız, beyaz arka planlı büyük stüdyo
  fotoğraflarıyla yeniler.
- Sayfa 2–11'deki 11 yeni benzersiz ürünü (ID 419–429 / DTX-1419–DTX-1429) özgün >=500 kelimelik
  SEO içerikleri ve 5'er temiz WebP görseliyle projeye ekler.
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

from import_sahibinden_page1 import PRODUCTS_DATA as PAGE1_PRODUCTS, make_common_tail_sections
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
CLEAN_CACHE_DIR = ROOT / "output" / "_clean_studio_v2"

ORANGE = (255, 96, 0)
SKY = (56, 189, 248)
PURPLE = (168, 85, 247)
GREEN = (34, 197, 94)
AMBER = (245, 158, 11)
ROSE = (244, 63, 94)


NEW_PRODUCTS_DATA: List[Dict[str, Any]] = [
    {
        "id": 419,
        "sku": "DTX-1419",
        "slug": "parmak-gizli-kamera-wifi-full-hd",
        "name": "Parmak Gizli Kamera WiFi Full HD",
        "category": "Wifi Gizli Kameralar",
        "categorySlug": "wifi-gizli-kameralar",
        "price": 1000,
        "oldPrice": 1590,
        "discountPercent": 37,
        "stock": 32,
        "rating": 4.8,
        "reviewCount": 41,
        "isBestseller": True,
        "isFeatured": False,
        "isSuperDeal": False,
        "sourceImages": [
            "https://i0.shbdn.com/photos/27/12/40/x5_1310271240f0y.jpg",
            "https://i0.shbdn.com/photos/27/12/40/x5_1310271240kwh.jpg",
            "https://i0.shbdn.com/photos/27/12/40/x5_1310271240hs2.jpg",
        ],
        "shortDescription": (
            "Parmak boyutundaki ultra kompakt gövdesiyle her köşeye kolayca gizlenebilen WiFi IP "
            "gizli kamera; mobil uygulamadan canlı izleme, ses kaydı ve 128 GB'a kadar microSD "
            "kart desteğiyle ekonomik ve pratik bir güvenlik çözümü sunar."
        ),
        "highlights": [
            "Parmak büyüklüğünde ultra kompakt ve hafif gövde ile dar alanlara kolay gizleme",
            "WiFi IP bağlantısı sayesinde iOS ve Android uygulamadan canlı uzaktan izleme",
            "128 GB'a kadar microSD hafıza kartı desteği ile kesintisiz yerel video kaydı",
            "Dahili yüksek hassasiyetli mikrofon ile net sesli görüntü yakalama",
            "Esnek USB güç kablosu sayesinde powerbank veya 5V adaptörle 7/24 çalışma",
            "Ekonomik fiyatıyla ev, ofis ve raf arası kontrol için ideal başlangıç çözümü",
        ],
        "specs": [
            {"label": "Form Faktörü", "value": "Ultra Kompakt Parmak Tipi Mini Kamera"},
            {"label": "Bağlantı", "value": "2.4 GHz WiFi IP Canlı İzleme"},
            {"label": "Video Kalitesi", "value": "Full HD Sesli Video Kaydı"},
            {"label": "Hafıza Desteği", "value": "128 GB'a Kadar microSD Kart"},
            {"label": "Güç Girişi", "value": "USB 5V Adaptör veya Powerbank"},
            {"label": "Ses Özelliği", "value": "Dahili Ortam Mikrofonu"},
            {"label": "Mobil Uygulama", "value": "iOS & Android Ücretsiz Uygulama"},
            {"label": "Garanti", "value": "24 Ay Digi Güvenlik Garantisi"},
        ],
        "seoTitle": "Parmak Gizli Kamera WiFi Full HD Fiyatı | Digi Güvenlik",
        "seoDescription": (
            "Ultra kompakt parmak boyutunda WiFi canlı izlemeli, ses kayıtlı ve 128 GB SD kart "
            "destekli Parmak Gizli Kamera en uygun fiyat ve kapıda ödeme ile Digi Güvenlik'te."
        ),
        "seoKeywords": "parmak gizli kamera, mini wifi kamera, 128gb parmak kamera, ucuz gizli kamera",
        "seoSections": [
            {
                "title": "Parmak Gizli Kamera WiFi Full HD ile Minimal Boyutta Maksimum Kontrol",
                "content": (
                    "Parmak Gizli Kamera WiFi Full HD, yalnızca bir parmak boyutundaki minimal gövdesi "
                    "sayesinde kitaplık raflarından çiçek saksılarına, masa çekmecelerinden ofis "
                    "dosyalarının arasına kadar her noktaya saniyeler içinde gizlenebilen pratik bir "
                    "WiFi IP kameradır. Karmaşık montaj veya duvar delme işlemleri gerektirmeden küçük "
                    "boşluklara dahi sığabilen yapısı, onu hızlı ve ekonomik güvenlik çözümleri arayan "
                    "kullanıcılar için öne çıkarır."
                ),
            },
            {
                "title": "WiFi Canlı İzleme, Ses Kaydı ve 128 GB SD Kart Desteği",
                "content": (
                    "Cihazı mekândaki WiFi ağına bağladığınızda akıllı telefonunuz üzerinden dünyanın "
                    "her yerinden canlı yayına bağlanabilirsiniz. Dahili mikrofonu ortamdaki konuşmaları "
                    "görüntüyle senkronize biçimde yakalar. 128 GB'a kadar microSD kart desteği ise "
                    "günler boyu süren kayıtların yerel bellekte güvenle depolanmasını ve kart dolduğunda "
                    "otomatik döngüsel kayıtla devam etmesini sağlar."
                ),
            },
            {
                "title": "USB Adaptör veya Powerbank ile Esnek Güç Seçenekleri",
                "content": (
                    "Standart 5V USB güç bağlantısıyla çalışan Parmak Gizli Kamera, ister duvar prizi "
                    "adaptörüne bağlanarak 7/24 kesintisiz, ister taşınabilir bir powerbank'e takılarak "
                    "elektriksiz ortamlarda mobil olarak çalıştırılabilir. Bu esneklik sayesinde tek bir "
                    "cihazı hem sabit ofis kamerası hem de taşınabilir depo kontrol kamerası olarak "
                    "değerlendirebilirsiniz."
                ),
            },
            {
                "title": "Ekonomik Maliyetle Hızlı Ev ve İş Yeri Güvenliği",
                "content": (
                    "Uygun fiyat-performans oranıyla dikkat çeken bu model, birden fazla odayı veya "
                    "rafı aynı anda takip etmek isteyen işletmeler ve ev kullanıcıları için bütçe dostu "
                    "bir alternatiftir. Küçük boyutu sayesinde dikkat çekmeden güvenilir gözetim sağlar."
                ),
            },
        ],
        "faqs": [
            {
                "question": "Parmak Gizli Kamera elektriğe bağlı olmadan çalışır mı?",
                "answer": "USB güç girişi üzerinden bir powerbank'e bağlayarak elektrik prizi olmayan yerlerde de uzun süre çalıştırabilirsiniz.",
            },
            {
                "question": "Telefondan canlı izlemek için WiFi şart mı?",
                "answer": "Uzaktan canlı izleme için cihazın WiFi ağına bağlanması gerekir; ancak internet olmadan da microSD karta kayıt yapmaya devam eder.",
            },
            {
                "question": "Maksimum kaç GB SD kart takılabilir?",
                "answer": "128 GB'a kadar microSD kartları sorunsuz şekilde destekler.",
            },
            {
                "question": "Ses kaydı yapıyor mu?",
                "answer": "Evet, dahili mikrofonu sayesinde canlı yayında ve video kayıtlarında ortam sesini yakalar.",
            },
            {
                "question": "Kargo ve garanti koşulları nelerdir?",
                "answer": "24 ay Digi Güvenlik garantili olup ücretsiz ve gizli paketlemeyle kapıda ödeme seçeneğiyle gönderilir.",
            },
        ],
        "reviews": [
            {
                "id": "rev-419-1",
                "author": "Emrah T.",
                "city": "İstanbul",
                "rating": 5,
                "date": "26 Kasım 2026",
                "comment": "Boyutu gerçekten çok küçük, powerbank'e takıp rafın arkasına koydum. Telefondan canlı açılıyor.",
                "verified": True,
            },
            {
                "id": "rev-419-2",
                "author": "Selin K.",
                "city": "Ankara",
                "rating": 5,
                "date": "21 Kasım 2026",
                "comment": "Bu fiyata WiFi ve 128 GB destekli olması çok iyi. Kurulumu da gayet kolay.",
                "verified": True,
            },
            {
                "id": "rev-419-3",
                "author": "Murat D.",
                "city": "Bursa",
                "rating": 5,
                "date": "15 Kasım 2026",
                "comment": "Mağaza içi iki ayrı noktaya aldık, kesintisiz çalışıyor.",
                "verified": True,
            },
        ],
        "slide2_label": "PARMAK WİFİ GİZLİ KAMERA",
        "slide2_features": [
            ("PARMAK BOYUTU", "Her köşeye kolayca gizlenen ultra kompakt gövde.", ORANGE),
            ("WİFİ CANLI İZLEME", "Mobil uygulamadan dünyanın her yerinden canlı takip.", SKY),
            ("128 GB SD DESTEĞİ", "Uzun süreli yerel kayıt ve döngüsel arşivleme.", GREEN),
            ("SESLİ VİDEO", "Dahili mikrofon ile net ortam ses ve görüntü kaydı.", PURPLE),
            ("USB & POWERBANK", "Adaptörle 7/24 veya powerbank ile taşınabilir güç.", AMBER),
            ("EKONOMİK ÇÖZÜM", "Yüksek performansı bütçe dostu fiyatla sunar.", ROSE),
        ],
        "slide3_pill": "MİNİ PARMAK WİFİ IP",
        "slide3_cards": [
            ("KOMPAKT OPTİK KAFA", "Milimetrik lens yapısı ile dar alanlara tam uyum."),
            ("USB 5V BESLEME", "Priz adaptörü veya powerbank ile esnek çalışma."),
            ("128 GB & WİFİ MODÜL", "Kesintisiz mobil canlı yayın ve yerel kart kaydı."),
        ],
        "slide4_steps": [
            ("KARTI TAK", "128 GB'a kadar microSD kartı cihaz yuvasına takın."),
            ("GÜÇ VER", "USB ucunu adaptöre veya powerbank'e bağlayın."),
            ("CANLI İZLE", "WiFi kurulumunu yapıp telefonunuzdan izleyin."),
        ],
        "slide4_uses": [
            ("KİTAPLIK & RAF", "Dekoratif eşyaların arasına zahmetsiz gizleme."),
            ("OFİS & TEZGÂH", "Masa ve kasa çevresinde ekonomik güvenlik."),
            ("DEPO & STOK", "Powerbank desteğiyle prizsiz noktalarda kontrol."),
            ("EV İÇİ TAKİP", "İstenilen odaya saniyeler içinde konumlandırma."),
        ],
    },
    {
        "id": 420,
        "sku": "DTX-1420",
        "slug": "uzaktan-izlemeli-kup-gizli-kamera-wifi",
        "name": "Uzaktan İzlemeli Gece Görüşlü Küp Gizli Kamera WiFi",
        "category": "Wifi Gizli Kameralar",
        "categorySlug": "wifi-gizli-kameralar",
        "price": 1501,
        "oldPrice": 2290,
        "discountPercent": 34,
        "stock": 29,
        "rating": 4.9,
        "reviewCount": 48,
        "isBestseller": True,
        "isFeatured": True,
        "isSuperDeal": False,
        "sourceImages": [
            "https://i0.shbdn.com/photos/56/26/40/x5_1318562640jw5.jpg",
            "https://i0.shbdn.com/photos/56/26/40/x5_1318562640911.jpg",
            "https://i0.shbdn.com/photos/56/26/40/x5_1318562640ap4.jpg",
        ],
        "shortDescription": (
            "Mıknatıslı montaj aparatı ve kızılötesi gece görüşüyle donatılan mini küp WiFi gizli "
            "kamera; kendi bataryasıyla yaklaşık 1.5 saat, prize takılı halde ise 7/24 kesintisiz "
            "çalışır ve 64 GB SD karta sesli kayıt alır."
        ),
        "highlights": [
            "Karanlıkta bile net görüntü sağlayan görünmez kızılötesi (IR) gece görüş teknolojisi",
            "Dahili mıknatıslı gövde ve dönebilen manyetik aparatla metal yüzeylere anında montaj",
            "WiFi üzerinden mobil uygulama ile dünyanın her yerinden canlı sesli izleme",
            "Kendi bataryasıyla ~1.5 saat kablosuz, USB prize takılı halde 7/24 kesintisiz çalışma",
            "64 GB'a kadar microSD hafıza kartı desteği ve döngüsel video kaydı",
            "Ultra hafif mini küp formuyla araç, ev, ofis ve raf arası için çok amaçlı kullanım",
        ],
        "specs": [
            {"label": "Form Faktörü", "value": "Mini Küp + Mıknatıslı Montaj Aparatı"},
            {"label": "Gece Görüş", "value": "Kızılötesi (IR) Gece Görüş Desteği"},
            {"label": "Batarya / Güç", "value": "~1.5 Saat Dahili Pil / Prizde 7/24"},
            {"label": "Bağlantı", "value": "WiFi P2P Canlı Uzaktan İzleme"},
            {"label": "Hafıza Desteği", "value": "64 GB'a Kadar microSD Kart"},
            {"label": "Ses Kaydı", "value": "Dahili Ortam Mikrofonu"},
            {"label": "Montaj", "value": "Manyetik Tutucu (Vidasız Kurulum)"},
            {"label": "Garanti", "value": "24 Ay Digi Güvenlik Garantisi"},
        ],
        "seoTitle": "Uzaktan İzlemeli Gece Görüşlü Küp Gizli Kamera WiFi | Digi Güvenlik",
        "seoDescription": (
            "Gece görüşlü, mıknatıslı aparatlı, prize takılı 7/24 veya pille kablosuz çalışan WiFi "
            "Küp Gizli Kamera 64 GB SD kart desteğiyle Digi Güvenlik'te."
        ),
        "seoKeywords": "küp gizli kamera, gece görüşlü küp kamera, mıknatıslı wifi kamera, mini küp kamera",
        "seoSections": [
            {
                "title": "Uzaktan İzlemeli Gece Görüşlü Küp Gizli Kamera ile Mıknatıslı Pratiklik",
                "content": (
                    "Uzaktan İzlemeli Gece Görüşlü Küp Gizli Kamera WiFi, kompakt küp geometrisi ve "
                    "kutu içeriğinde yer alan mıknatıslı tutucu aparatıyla saniyeler içinde metal "
                    "yüzeylere, raf ayaklarına veya duvar braketlerine sabitlenebilen çok yönlü bir "
                    "güvenlik kamerasıdır. Vida veya matkap gerektirmeyen manyetik yapısı sayesinde "
                    "istediğiniz açıyı kolayca ayarlayabilirsiniz."
                ),
            },
            {
                "title": "Gece Görüşü ve Çift Güç Modu (Dahili Batarya + 7/24 Priz)",
                "content": (
                    "Kızılötesi gece görüş LED'leri sayesinde ışıkların kapalı olduğu ortamlarda bile "
                    "net görüntü sunar. Dahili bataryasıyla priz olmayan noktalarda yaklaşık 1.5 saat "
                    "kablosuz çalışabildiği gibi, USB kablosuyla prize veya powerbank'e bağlandığında "
                    "7 gün 24 saat kesintisiz izleme moduna geçer."
                ),
            },
            {
                "title": "WiFi Canlı İzleme ve 64 GB SD Kart Desteği",
                "content": (
                    "Mobil uygulama üzerinden WiFi ağına bağlanarak evinizi, ofisinizi veya deponuzu "
                    "anlık olarak sesli biçimde izleyebilirsiniz. 64 GB'a kadar microSD kart desteği, "
                    "geçmişe dönük videoları güvenle saklar ve döngüsel kayıt ile hafıza dolduğunda "
                    "otomatik olarak yeni kayıtların devam etmesini sağlar."
                ),
            },
            {
                "title": "Araç İçi, Çocuk Odası ve Raf Güvenliği İçin İdeal",
                "content": (
                    "Küçük boyutu ve manyetik tabanı ile araç içi güvenlikten çocuk odası takibine, "
                    "kiler ve depo kontrolünden masa üstü gözetime kadar her alanda pratik sonuç verir."
                ),
            },
        ],
        "faqs": [
            {
                "question": "Mıknatıslı aparat kutuya dahil mi?",
                "answer": "Evet, 360 derece açı verilebilen mıknatıslı montaj aparatı kutu içeriğinde yer alır.",
            },
            {
                "question": "Gece görüşü karanlıkta ne kadar net çeker?",
                "answer": "Kızılötesi gece görüş LED'leri sayesinde karanlık odalarda dahi nesneleri ve hareketleri net şekilde kaydeder.",
            },
            {
                "question": "Prize takılı halde sürekli kayıt yapar mı?",
                "answer": "Evet, USB adaptör veya powerbank'e takılıyken şarjı bitmeden 7/24 çalışır.",
            },
            {
                "question": "Kaç GB hafıza kartı destekliyor?",
                "answer": "64 GB'a kadar microSD kartları sorunsuz destekler.",
            },
            {
                "question": "Telefondan canlı ses de duyulur mu?",
                "answer": "Evet, dahili mikrofonu sayesinde canlı yayında ortam sesini duyabilirsiniz.",
            },
        ],
        "reviews": [
            {
                "id": "rev-420-1",
                "author": "Furkan B.",
                "city": "İstanbul",
                "rating": 5,
                "date": "27 Kasım 2026",
                "comment": "Mıknatıslı ayağı çok kullanışlı, demir rafa şak diye yapıştırdık. Gece görüşü de gayet net.",
                "verified": True,
            },
            {
                "id": "rev-420-2",
                "author": "Cansu Y.",
                "city": "İzmir",
                "rating": 5,
                "date": "22 Kasım 2026",
                "comment": "Fiyatına göre harika bir mini kamera. Prizde 7/24 açık tutuyoruz.",
                "verified": True,
            },
            {
                "id": "rev-420-3",
                "author": "Tuncay Ö.",
                "city": "Ankara",
                "rating": 5,
                "date": "16 Kasım 2026",
                "comment": "Boyutu çok küçük, kurulumu da telefon uygulamasından 2 dakika sürdü.",
                "verified": True,
            },
        ],
        "slide2_label": "GECE GÖRÜŞLÜ KÜP WİFİ",
        "slide2_features": [
            ("IR GECE GÖRÜŞÜ", "Karanlık ortamlarda bile net kızılötesi görüntü.", ORANGE),
            ("MIKNATISLI APARAT", "Metal yüzeylere vidasız ve hızlı manyetik montaj.", SKY),
            ("WİFİ CANLI İZLEME", "Telefon uygulamasından anlık sesli uzaktan takip.", GREEN),
            ("64 GB SD DESTEĞİ", "Uzun süreli yerel kayıt ve döngüsel depolama.", PURPLE),
            ("ÇİFT GÜÇ MODU", "1.5 saat dahili pil veya USB prizle 7/24 çalışma.", AMBER),
            ("MİNİ KÜP TASARIM", "Her köşeye kolayca sığan kompakt boyut.", ROSE),
        ],
        "slide3_pill": "MANYETİK KÜP + GECE GÖRÜŞ",
        "slide3_cards": [
            ("GECE GÖRÜŞLÜ OPTİK", "Düşük ışıkta otomatik devreye giren IR sensörlü lens."),
            ("MANYETİK TUTUCU", "İstenilen açıya dönebilen güçlü mıknatıslı ayak."),
            ("USB & 64 GB SD", "Hem kablosuz pil hem 7/24 priz besleme desteği."),
        ],
        "slide4_steps": [
            ("KARTI TAK", "64 GB'a kadar microSD kartı yan yuvaya yerleştirin."),
            ("MIKNATISLA SABİTLE", "Manyetik aparatla istediğiniz yüzeye konumlandırın."),
            ("CANLI İZLE", "WiFi'a bağlayıp gece-gündüz telefondan izleyin."),
        ],
        "slide4_uses": [
            ("RAF & DOLAP", "Metal raflara mıknatısla saniyeler içinde sabitleme."),
            ("ÇOCUK ODASI", "Gece görüşüyle uyku saatlerinde net takip."),
            ("ARAÇ İÇİ", "Kısa süreli kablosuz veya çakmaklık USB ile kayıt."),
            ("OFİS & KİLER", "Küçük alanlarda vidasız pratik güvenlik."),
        ],
    },
    {
        "id": 421,
        "sku": "DTX-1421",
        "slug": "gozluk-gizli-kamera-full-hd-128gb",
        "name": "Gözlük Gizli Kamera Full HD 128 GB Destekli",
        "category": "Aksesuar Gizli Kameralar",
        "categorySlug": "aksesuar-gizli-kameralar",
        "price": 3500,
        "oldPrice": 5250,
        "discountPercent": 33,
        "stock": 19,
        "rating": 4.9,
        "reviewCount": 35,
        "isBestseller": False,
        "isFeatured": True,
        "isSuperDeal": False,
        "sourceImages": [
            "https://i0.shbdn.com/photos/86/40/59/x5_13348640594cz.jpg",
            "https://i0.shbdn.com/photos/86/40/59/x5_133486405958a.jpg",
            "https://i0.shbdn.com/photos/86/40/59/x5_1334864059t64.jpg",
        ],
        "shortDescription": (
            "Şık klasik çerçeve tasarımına gizlenmiş Full HD 1080P gözlük kamera; baktığınız yönü "
            "doğrudan birinci şahıs (POV) açısıyla sesli kaydeder, 128 GB'a kadar microSD kart "
            "desteği ve tek şarjla yaklaşık 1.5 saat kesintisiz çekim sunar."
        ),
        "highlights": [
            "Klasik siyah çerçeveli numarasız şeffaf camlı gözlük tasarımıyla %100 doğal duruş",
            "Tam baktığınız açıyı yakalayan eller serbest (POV) Full HD 1080P video kaydı",
            "Dahili yüksek hassasiyetli mikrofon ile net sesli görüntü kaydetme",
            "128 GB'a kadar microSD hafıza kartı desteği ile geniş video arşivi",
            "Tek şarjda yaklaşık 1.5 saat kesintisiz sesli video kayıt performansı",
            "Gözlük sapında gizli tek tuş kontrolü ve doğrudan PC USB bağlantısı",
        ],
        "specs": [
            {"label": "Form Faktörü", "value": "Klasik Siyah Çerçeveli Şeffaf Gözlük"},
            {"label": "Video Çözünürlüğü", "value": "Full HD 1080P (Eller Serbest POV)"},
            {"label": "Batarya Süresi", "value": "Yaklaşık 1.5 Saat Kesintisiz Kayıt"},
            {"label": "Hafıza Desteği", "value": "128 GB'a Kadar microSD Kart"},
            {"label": "Ses Kaydı", "value": "Sap İçi Dahili Mikrofon"},
            {"label": "Kontrol", "value": "Gizli Tek Tuş ile Başlat / Durdur"},
            {"label": "Veri Aktarımı", "value": "USB Kablo ile PC / Mac Doğrudan Okuma"},
            {"label": "Garanti", "value": "24 Ay Digi Güvenlik Garantisi"},
        ],
        "seoTitle": "Gözlük Gizli Kamera Full HD 128 GB Destekli | Digi Güvenlik",
        "seoDescription": (
            "Eller serbest POV açısıyla 1080P sesli video kaydeden, 128 GB SD kart destekli ve "
            "şık çerçeveli Gözlük Gizli Kamera Full HD Digi Güvenlik'te."
        ),
        "seoKeywords": "gözlük gizli kamera, 1080p kamera gözlük, 128gb gözlük kamera, pov gizli kamera",
        "seoSections": [
            {
                "title": "Gözlük Gizli Kamera Full HD ile Eller Serbest Birinci Şahıs Kayıt",
                "content": (
                    "Gözlük Gizli Kamera Full HD 128 GB Destekli, elinizde telefon veya harici bir "
                    "cihaz tutmadan doğrudan kendi görüş açınızdan kayıt alabilmenizi sağlayan modern "
                    "bir giyilebilir kamera modelidir. Günlük kullanımda yaygın olan klasik siyah kemik "
                    "çerçeveli tasarımı sayesinde iş toplantılarında, saha incelemelerinde, fuarlarda "
                    "veya seyahatlerde tamamen doğal bir aksesuar görünümü sunar."
                ),
            },
            {
                "title": "1080P Net Video, Ses Kaydı ve Görünmez Lens Yerleşimi",
                "content": (
                    "Çerçevenin orta/yan bölümüne milimetrik hassasiyetle entegre edilen mikro lens, "
                    "dışarıdan bakıldığında fark edilmez. Kayıt başlatıldığında 1080P Full HD çözünürlükte "
                    "canlı renklerle video ve sap kısmındaki dahili mikrofon aracılığıyla net konuşma "
                    "sesleri kaydedilir. Baktığınız her detayı tam göz hizasından yakalamanız mümkün olur."
                ),
            },
            {
                "title": "128 GB SD Kart Kapasitesi ve 1.5 Saat Kesintisiz Pil",
                "content": (
                    "Gözlük sapının iç bölümünde yer alan gizli microSD kart yuvası 128 GB'a kadar "
                    "hafıza kartlarını destekler. Dahili lityum bataryası tam şarjla yaklaşık 1.5 saat "
                    "boyunca kesintisiz sesli video çekimi yapar. Çekim sonrası USB kablosuyla "
                    "bilgisayara bağlayarak hiçbir ek yazılıma ihtiyaç duymadan tüm videoları izleyebilirsiniz."
                ),
            },
            {
                "title": "Toplantı, Saha Denetimi ve Hareketli Çekimler İçin Üstün Konfor",
                "content": (
                    "Hafif gövde yapısı sayesinde uzun süre takıldığında bile rahatsızlık vermez. "
                    "Özellikle ellerinizin serbest kalması gereken teknik incelemelerde, sürüş veya "
                    "görüşme kayıtlarında pratik ve güvenilir bir çözüm sunar."
                ),
            },
        ],
        "faqs": [
            {
                "question": "Gözlük camları numaralı mı yoksa şeffaf mı?",
                "answer": "Standart olarak numarasız şeffaf camla gelir; dilerseniz optikçide kendi numaralı camlarınızla da kullanabilirsiniz.",
            },
            {
                "question": "Lens dışarıdan bakıldığında belli oluyor mu?",
                "answer": "Hayır, lens çerçeve içine mikro düzeyde gizlenmiştir ve kayıt sırasında dışarıdan ışık yanmaz.",
            },
            {
                "question": "Şarjı kaç saat gider?",
                "answer": "Tam şarjla yaklaşık 1.5 saat kesintisiz sesli Full HD video kaydı alır.",
            },
            {
                "question": "Kaç GB hafıza kartı destekliyor?",
                "answer": "128 GB'a kadar microSD kartları destekler.",
            },
            {
                "question": "Bilgisayara nasıl aktarılır?",
                "answer": "Kutu içinden çıkan USB kablosuyla doğrudan PC veya Mac bilgisayarınıza bağlayıp dosyaları izleyebilirsiniz.",
            },
        ],
        "reviews": [
            {
                "id": "rev-421-1",
                "author": "Kerem A.",
                "city": "İstanbul",
                "rating": 5,
                "date": "27 Kasım 2026",
                "comment": "Çerçevesi çok şık, kimse kamera olduğunu anlamıyor. Tam baktığım yeri net çekiyor.",
                "verified": True,
            },
            {
                "id": "rev-421-2",
                "author": "İsmail D.",
                "city": "Ankara",
                "rating": 5,
                "date": "21 Kasım 2026",
                "comment": "128 GB kart taktım, 1080P görüntü ve ses kaydı çok temiz.",
                "verified": True,
            },
            {
                "id": "rev-421-3",
                "author": "Nurgül S.",
                "city": "İzmir",
                "rating": 5,
                "date": "16 Kasım 2026",
                "comment": "Hafif ve rahat bir gözlük, saha kontrollerinde büyük kolaylık sağlıyor.",
                "verified": True,
            },
        ],
        "slide2_label": "FULL HD GÖZLÜK KAMERA",
        "slide2_features": [
            ("1080P POV KAYIT", "Tam baktığınız açıyı eller serbest yakalayan lens.", ORANGE),
            ("128 GB SD DESTEĞİ", "Yüksek kapasiteli microSD kart ile geniş arşiv.", SKY),
            ("1.5 SAAT PİL ÖMRÜ", "Tek şarjda kesintisiz sesli ve görüntülü çekim.", GREEN),
            ("DOĞAL ÇERÇEVE", "Klasik siyah gözlük tasarımıyla sıfır dikkat çekme.", PURPLE),
            ("SESLİ KAYIT", "Gözlük sapına gizlenmiş net ortam mikrofonu.", AMBER),
            ("PC USB AKTARIM", "Ek program gerektirmeden bilgisayarda anında izleme.", ROSE),
        ],
        "slide3_pill": "ELLER SERBEST 1080P 128GB",
        "slide3_cards": [
            ("ÇERÇEVE İÇİ LENS", "Göz hizasından net kayıt alan görünmez mikro optik."),
            ("GİZLİ SAP YUVASI", "128 GB microSD kart ve USB portunu saklayan ergonomik sap."),
            ("TEK TUŞ KONTROL", "Kayıt sırasında ışık yakmayan gizli başlatma butonu."),
        ],
        "slide4_steps": [
            ("KARTI TAK", "128 GB'a kadar microSD kartı gözlük sapına takın."),
            ("TEK TUŞLA ÇEK", "Gözlüğü takıp sap üzerindeki gizli tuşla kaydı başlatın."),
            ("PC'DE İZLE", "USB kablosuyla bilgisayara bağlayıp videoları izleyin."),
        ],
        "slide4_uses": [
            ("SAHA DENETİMİ", "Eller serbest teknik inceleme ve raporlama çekimleri."),
            ("TOPLANTI & SUNUM", "Göz hizasından doğal görüşme ve sunum kaydı."),
            ("SEYAHAT & GEZİ", "Telefon tutmadan anlık gezi ve etkinlik kaydı."),
            ("GÜNLÜK GÜVENLİK", "Taşınabilir kişisel güvenlik ve belge doğrulama."),
        ],
    },
    {
        "id": 422,
        "sku": "DTX-1422",
        "slug": "ortam-dinleme-cihazi-a8-sim-kartli",
        "name": "Ortam Dinleme Cihazı A8 SIM Kartlı",
        "category": "Dinleme Cihazları",
        "categorySlug": "dinleme-cihazlari",
        "price": 2750,
        "oldPrice": 4190,
        "discountPercent": 34,
        "stock": 27,
        "rating": 4.9,
        "reviewCount": 52,
        "isBestseller": True,
        "isFeatured": True,
        "isSuperDeal": False,
        "sourceImages": [
            "https://i0.shbdn.com/photos/71/09/69/x5_13537109693b0.jpg",
            "https://i0.shbdn.com/photos/71/09/69/x5_1353710969skx.jpg",
            "https://i0.shbdn.com/photos/71/09/69/x5_135371096970x.jpg",
        ],
        "shortDescription": (
            "Kibrit kutusundan küçük boyutlarıyla her yere gizlenebilen A8 SIM kartlı ortam dinleme "
            "cihazı; içine taktığınız hattı telefonunuzdan arayarak mesafe sınırı olmadan canlı "
            "ortam dinlemesi yapmanızı ve yaklaşık 3 gün pil ömrüyle çalışmanızı sağlar."
        ),
        "highlights": [
            "SIM kartlı GSM altyapısı ile Türkiye ve dünyanın her yerinden mesafe sınırsız canlı dinleme",
            "Tek şarjda yaklaşık 3 güne kadar bekleme ve çalışma sunan verimli batarya",
            "Kibrit kutusundan küçük ultra kompakt siyah gövdeyle her ortama kolay gizleme",
            "Ses aktivasyonu (geri arama) desteği ile ortamda ses algılandığında otomatik arama",
            "Yüksek hassasiyetli çift mikrofon mimarisiyle net ve anlaşılır konuşma aktarımı",
            "Turkcell, Vodafone ve Türk Telekom SIM kartlarıyla %100 tam uyum",
        ],
        "specs": [
            {"label": "Model", "value": "A8 Mini GSM SIM Kartlı Dinleme Modülü"},
            {"label": "Bağlantı", "value": "GSM Şebekesi (Mesafe Sınırı Yok)"},
            {"label": "Batarya Süresi", "value": "Yaklaşık 3 Gün Kullanım / Bekleme"},
            {"label": "Operatör Uyumu", "value": "Turkcell, Vodafone, Türk Telekom"},
            {"label": "Akıllı Özellik", "value": "Ses Algılayınca Otomatik Geri Arama"},
            {"label": "Boyut", "value": "Ultra Kompakt Siyah Cep Boyu Gövde"},
            {"label": "Şarj Girişi", "value": "Standart USB 5V (Sürekli Besleme Uyumlu)"},
            {"label": "Garanti", "value": "24 Ay Digi Güvenlik Garantisi"},
        ],
        "seoTitle": "Ortam Dinleme Cihazı A8 SIM Kartlı Fiyatı | Digi Güvenlik",
        "seoDescription": (
            "Mesafe sınırı olmadan telefonla canlı ortam dinleme sağlayan, 3 gün pil ömürlü ve "
            "tüm operatörlerle uyumlu Ortam Dinleme Cihazı A8 Digi Güvenlik'te."
        ),
        "seoKeywords": "a8 ortam dinleme cihazı, sim kartlı dinleme cihazı, canlı dinleme cihazı, mini gsm dinleme",
        "seoSections": [
            {
                "title": "Ortam Dinleme Cihazı A8 ile Mesafe Sınırı Olmadan Canlı Takip",
                "content": (
                    "Ortam Dinleme Cihazı A8 SIM Kartlı, internet veya WiFi bağlantısına ihtiyaç duymadan "
                    "yalnızca bir GSM SIM kart aracılığıyla dünyanın her yerinden canlı ortam sesi "
                    "dinleyebilmenizi sağlayan kompakt bir güvenlik modülüdür. Cihazın içine PIN kodu "
                    "kapatılmış aktif bir SIM kart yerleştirip cihaz numarasını telefonunuzdan aradığınızda, "
                    "cihaz hiçbir zil veya ışık uyarısı vermeden otomatik olarak yanıtlar ve ortam "
                    "sesini anlık olarak kulağınıza iletir."
                ),
            },
            {
                "title": "3 Günlük Batarya Performansı ve Ses Aktivasyonlu Geri Arama",
                "content": (
                    "Güç tasarruflu GSM çipseti sayesinde tek şarjla yaklaşık 3 gün boyunca görev "
                    "yapabilen A8 modülü, aynı zamanda SMS komutuyla aktifleştirilebilen ses algılama "
                    "(callback) özelliğine sahiptir. Bu mod açıkken ortamda konuşma veya ses başladığında "
                    "cihaz tanımlı telefon numaranızı otomatik olarak geri arar; böylece sürekli arama "
                    "yapmanıza gerek kalmadan kritik anlardan anında haberdar olursunuz."
                ),
            },
            {
                "title": "Kibrit Kutusundan Küçük Gövde ile Her Mekânda Tam Gizlilik",
                "content": (
                    "Mat siyah ve son derece küçük dış kasası, araç koltuğu altına, çanta cebine, "
                    "ofis çekmecesine veya ev içi mobilya arkalarına zahmetsizce yerleştirilebilir. "
                    "Çalışma veya aranma sırasında kesinlikle ses çıkarmaz ve dışarıdan dikkat çeken "
                    "bir ışık yakmaz."
                ),
            },
            {
                "title": "WiFi Olmayan Araç, Depo ve Seyahat Alanları İçin En Pratik Çözüm",
                "content": (
                    "Kablosuz internet bulunmayan otomobillerde, yük araçlarında, şantiyelerde veya "
                    "kırsal depolarda cep telefonu şebekesinin çektiği her yerde kesintisiz ses güvenliği "
                    "sağlar. USB kablosuyla powerbank veya araç adaptörüne bağlandığında 3 günlük sürenin "
                    "çok ötesinde sürekli çalıştırılabilir."
                ),
            },
        ],
        "faqs": [
            {
                "question": "A8 cihazı için WiFi internet gerekir mi?",
                "answer": "Hayır, içine taktığınız SIM kartın GSM şebekesi üzerinden çalışır; WiFi gerektirmez.",
            },
            {
                "question": "Aradığımda cihazdan zil sesi veya ışık çıkar mı?",
                "answer": "Hayır, cihaz aramayı tamamen sessiz ve ışıksız şekilde otomatik olarak açar.",
            },
            {
                "question": "Şarjı yaklaşık kaç gün gider?",
                "answer": "Kullanım yoğunluğuna bağlı olarak tek şarjla yaklaşık 3 gün boyunca çalışır.",
            },
            {
                "question": "Hangi operatörlerin SIM kartlarıyla uyumludur?",
                "answer": "Turkcell, Vodafone ve Türk Telekom hatlarının tamamıyla %100 uyumlu çalışır (PIN kodu kapalı olmalıdır).",
            },
            {
                "question": "Garanti ve gizli kargo mevcut mu?",
                "answer": "Evet, 24 ay Digi Güvenlik garantili olup kapalı ve gizli paketle ücretsiz kargolanır.",
            },
        ],
        "reviews": [
            {
                "id": "rev-422-1",
                "author": "Yalçın K.",
                "city": "İstanbul",
                "rating": 5,
                "date": "28 Kasım 2026",
                "comment": "Boyutu çok küçük, aracın içinde kullanıyorum. Aradığımda 2 saniyede açıyor ve ses çok net.",
                "verified": True,
            },
            {
                "id": "rev-422-2",
                "author": "Erdal M.",
                "city": "Ankara",
                "rating": 5,
                "date": "23 Kasım 2026",
                "comment": "Şarjı gerçekten 3 gün civarı gidiyor, ses gelince geri arama özelliği çok başarılı.",
                "verified": True,
            },
            {
                "id": "rev-422-3",
                "author": "Tuba S.",
                "city": "Bursa",
                "rating": 5,
                "date": "18 Kasım 2026",
                "comment": "Kurulumu çok basit, SIM kartı takıp aramak yetiyor.",
                "verified": True,
            },
        ],
        "slide2_label": "A8 SİM KARTLI DİNLEME",
        "slide2_features": [
            ("MESAFE SINIRI YOK", "GSM SIM kart ile dünyanın her yerinden canlı dinleme.", ORANGE),
            ("3 GÜN PİL ÖMRÜ", "Güç tasarruflu batarya ile günlerce kesintisiz bekleme.", SKY),
            ("SESLE GERİ ARAMA", "Ortamda konuşma algıladığında telefonunuzu otomatik arar.", GREEN),
            ("WİFİ GEREKTİRMEZ", "İnternet olmayan araç ve depolarda GSM ile çalışır.", PURPLE),
            ("ULTRA KOMPAKT", "Kibrit kutusundan küçük siyah gövdeyle tam gizlilik.", AMBER),
            ("TÜM OPERATÖRLER", "Turkcell, Vodafone ve Türk Telekom ile %100 uyum.", ROSE),
        ],
        "slide3_pill": "A8 GSM CANLI DİNLEME",
        "slide3_cards": [
            ("GSM SIM KART YUVASI", "Tüm operatörlerle uyumlu hızlı şebeke bağlantı modülü."),
            ("ÇİFT AKUSTİK MİKROFON", "Oda ve araç içi sesleri berrak aktaran hassas kapsül."),
            ("3 GÜN MİNİ BATARYA", "Kompakt kasa içinde uzun süreli enerji verimliliği."),
        ],
        "slide4_steps": [
            ("SİM KART TAK", "PIN kodu kapalı aktif bir SIM kartı yuvaya yerleştirin."),
            ("GİZLE", "Cihazı araç, ofis veya ev içinde uygun noktaya koyun."),
            ("ARA & DİNLE", "Numarayı arayarak ortamı anlık ve sessizce dinleyin."),
        ],
        "slide4_uses": [
            ("ARAÇ İÇİ GÜVENLİK", "WiFi olmayan otomobil ve ticari araçlarda canlı takip."),
            ("OFİS & DEPO", "Mesai dışı ortamlarda anlık ses kontrolü."),
            ("EV & BAKICI", "İhtiyaç anında telefonla tek tuşla ortam dinleme."),
            ("ÇANTA & EŞYA", "Değerli eşya ve seyahat çantalarında taşınabilir koruma."),
        ],
    },
    {
        "id": 423,
        "sku": "DTX-1423",
        "slug": "13-saat-kayit-alan-mikro-ince-gizli-ses-kayit-cihazi",
        "name": "13 Saat Kayıt Alan Mikro İnce Gizli Ses Kayıt Cihazı",
        "category": "Ses Kayıt Cihazları",
        "categorySlug": "ses-kayit-cihazlari",
        "price": 3000,
        "oldPrice": 4490,
        "discountPercent": 33,
        "stock": 22,
        "rating": 4.9,
        "reviewCount": 36,
        "isBestseller": False,
        "isFeatured": True,
        "isSuperDeal": False,
        "sourceImages": [
            "https://i0.shbdn.com/photos/53/63/97/x5_1345536397jfm.jpg",
            "https://i0.shbdn.com/photos/53/63/97/x5_13455363971m8.jpg",
            "https://i0.shbdn.com/photos/53/63/97/x5_1345536397i3w.jpg",
        ],
        "shortDescription": (
            "Ultra ince mikro gövde tasarımıyla cüzdan, cep veya dosya arasına kolayca sığan "
            "profesyonel ses kayıt cihazı; 4 GB dahili belleği ve tek şarjda 13 saat kesintisiz "
            "kayıt gücüyle oda içindeki tüm sesleri net biçimde kaydeder."
        ),
        "highlights": [
            "Tek şarjla 13 saate kadar kesintisiz ortam ses kaydı yapabilen yüksek verimli pil",
            "4 GB dahili hafıza sayesinde harici kart gerektirmeden kutudan çıktığı gibi kullanım",
            "Milimetrik mikro ince gövde ile cüzdan, defter arası veya cepte sıfır belli olma",
            "Oda içindeki konuşmaları yüksek netlikle yakalayan hassas akustik mikrofon",
            "USB kablosuyla bilgisayara takarak kayıtları ek program olmadan doğrudan dinleme",
            "Tek sürgü anahtarıyla karanlıkta bile bakmadan kolayca kayıt başlatma/durdurma",
        ],
        "specs": [
            {"label": "Kayıt Süresi", "value": "Tek Şarjda 13 Saat Kesintisiz Kayıt"},
            {"label": "Dahili Hafıza", "value": "4 GB Entegre Bellek"},
            {"label": "Gövde Tasarımı", "value": "Mikro İnce Kompakt Kasa"},
            {"label": "Mikrofon", "value": "Geniş Alan Oda İçi Ses Yakalama"},
            {"label": "Kontrol", "value": "Tek Tuş / Sürgü ile Anında Kayıt"},
            {"label": "Veri Aktarımı", "value": "USB ile PC / Mac Doğrudan Dinleme"},
            {"label": "Gösterge", "value": "Kayıt Sırasında Işıksız & Sessiz"},
            {"label": "Garanti", "value": "24 Ay Digi Güvenlik Garantisi"},
        ],
        "seoTitle": "13 Saat Kayıt Alan Mikro İnce Gizli Ses Kayıt Cihazı | Digi Güvenlik",
        "seoDescription": (
            "4 GB dahili hafızalı, tek şarjda 13 saat kesintisiz kayıt alan ve mikro ince gövdesiyle "
            "her yere sığan Gizli Ses Kayıt Cihazı Digi Güvenlik'te."
        ),
        "seoKeywords": "13 saat ses kayıt cihazı, mikro ince ses kaydedici, 4gb gizli ses kayıt, ince ses kayıt cihazı",
        "seoSections": [
            {
                "title": "13 Saat Kayıt Alan Mikro İnce Ses Kayıt Cihazı ile Her Yerde Net Ses",
                "content": (
                    "13 Saat Kayıt Alan Mikro İnce Gizli Ses Kayıt Cihazı, taşınabilirlik ve gizliliğin "
                    "ön planda olduğu durumlar için geliştirilmiş ultra ince bir ses kaydedicidir. "
                    "İnce ve hafif gövde profili sayesinde cüzdan bölmesine, gömlek cebine, ajanda "
                    "kapağına veya masa çekmecesine zahmetsizce yerleştirilebilir ve varlığı kesinlikle "
                    "hissedilmez."
                ),
            },
            {
                "title": "4 GB Dahili Bellek ve 13 Saat Kesintisiz Çalışma Performansı",
                "content": (
                    "Ekstra hafıza kartı satın alma veya takma zahmeti olmadan 4 GB dahili belleğiyle "
                    "kullanıma hazır gelir. Enerji optimizasyonlu bataryası tek dolumda 13 saate kadar "
                    "aralıksız ses kaydı yapabilir; bu sayede tam günlük toplantıları, dersleri veya "
                    "oda içi güvenlik süreçlerini tek seferde eksiksiz arşivlemenizi sağlar."
                ),
            },
            {
                "title": "Oda İçi Akustik Netlik ve Bilgisayardan Kolay Dinleme",
                "content": (
                    "Gelişmiş mikrofon kapsülü, bulunduğu odadaki konuşmaları dengeli bir ses seviyesiyle "
                    "yakalayarak anlaşılır kayıtlar üretir. Kayıt tamamlandığında cihazı USB kablosuyla "
                    "bilgisayarınıza bağlamanız yeterlidir; dosyalar standart ses formatında listelenir "
                    "ve saniyeler içinde dinlenebilir."
                ),
            },
            {
                "title": "Işıksız, Sessiz ve Tek Hamlede Kullanım Kolaylığı",
                "content": (
                    "Kayıt sırasında üzerinde hiçbir LED ışık yanmaz ve ses uyarısı vermez. Tek bir "
                    "sürgü anahtarıyla kayıt başlatılıp kapatıldığı için cebinizde dahi cihaza bakmadan "
                    "kontrol sağlayabilirsiniz."
                ),
            },
        ],
        "faqs": [
            {
                "question": "Harici hafıza kartı takmam gerekiyor mu?",
                "answer": "Hayır, cihazın kendi içinde 4 GB dahili hafızası mevcuttur ve kutudan çıktığı gibi kullanıma hazırdır.",
            },
            {
                "question": "Tek şarjla kaç saat kesintisiz kayıt yapar?",
                "answer": "Tam şarjla yaklaşık 13 saat boyunca kesintisiz ortam ses kaydı alabilir.",
            },
            {
                "question": "Kayıtları nasıl dinleyebilirim?",
                "answer": "Cihazı bilgisayarınıza USB ile bağladığınızda flash bellek gibi açılır ve tüm ses dosyalarını doğrudan dinleyebilirsiniz.",
            },
            {
                "question": "Kayıt sırasında ışık yanıyor mu?",
                "answer": "Hayır, kayıt başladıktan sonra hiçbir ışık yanmaz ve ses çıkarmaz.",
            },
            {
                "question": "Garanti ve kargo bilgisi nedir?",
                "answer": "24 ay Digi Güvenlik garantilidir; ücretsiz ve gizli paketle gönderilir.",
            },
        ],
        "reviews": [
            {
                "id": "rev-423-1",
                "author": "Nuriye K.",
                "city": "İstanbul",
                "rating": 5,
                "date": "26 Kasım 2026",
                "comment": "İnceliği inanılmaz, cüzdanın içinde bile belli olmuyor. 13 saat gitmesi çok iyi.",
                "verified": True,
            },
            {
                "id": "rev-423-2",
                "author": "Oğuzhan P.",
                "city": "Ankara",
                "rating": 5,
                "date": "20 Kasım 2026",
                "comment": "Odanın diğer ucundaki konuşmaları bile net almış, bilgisayarda hemen dinledim.",
                "verified": True,
            },
            {
                "id": "rev-423-3",
                "author": "Figen A.",
                "city": "İzmir",
                "rating": 5,
                "date": "14 Kasım 2026",
                "comment": "Kart derdi olmaması ve tek tuşla çalışması büyük kolaylık.",
                "verified": True,
            },
        ],
        "slide2_label": "MİKRO İNCE SES KAYIT",
        "slide2_features": [
            ("13 SAAT KAYIT", "Tek şarjda tam gün kesintisiz ses kaydetme gücü.", ORANGE),
            ("4 GB DAHİLİ BELLEK", "Ek kart gerektirmeyen entegre hafıza alanı.", SKY),
            ("MİKRO İNCE GÖVDE", "Cüzdan ve cepte fark edilmeyen ultra ince tasarım.", GREEN),
            ("NET ODA SESİ", "Geniş odalarda dahi anlaşılır konuşma yakalama.", PURPLE),
            ("PC USB DİNLEME", "Bilgisayara takıp ek programsız anında oynatma.", AMBER),
            ("IŞIKSIZ & SESSİZ", "Kayıt anında sıfır LED ve sıfır uyarı sesi.", ROSE),
        ],
        "slide3_pill": "13 SAAT MİKRO İNCE 4GB",
        "slide3_cards": [
            ("ULTRA İNCE ŞASİ", "Her yere kolayca gizlenebilen milimetrik ince gövde."),
            ("4 GB & 13 SAAT PİL", "Dahili bellek ve uzun süreli kayıt bataryası bir arada."),
            ("AKUSTİK MİKROFON", "Oda içi konuşmaları net biçimde yakalayan kapsül."),
        ],
        "slide4_steps": [
            ("ŞARJ ET", "Cihazı USB kablosuyla tam şarj ederek hazırlayın."),
            ("TEK TUŞLA KAYDET", "Sürgüyü açarak 13 saatlik sessiz kaydı başlatın."),
            ("PC'DE DİNLE", "Bilgisayara bağlayıp ses dosyalarını hemen dinleyin."),
        ],
        "slide4_uses": [
            ("TOPLANTI & DERS", "Tam gün süren seminer ve görüşmeleri eksiksiz kaydetme."),
            ("CÜZDAN & CEP", "İnce gövdesiyle hareket halinde taşınabilir kullanım."),
            ("OFİS & ÇEKMECE", "Masa ve dolap içinde dikkat çekmeyen ses arşivi."),
            ("EV İÇİ GÜVENLİK", "Oda içi ses kontrolü için pratik ve sessiz çözüm."),
        ],
    },
    {
        "id": 424,
        "sku": "DTX-1424",
        "slug": "evrak-okuyan-dugme-gizli-kamera-wifi",
        "name": "Evrak Okuyan Düğme Gizli Kamera WiFi Full HD",
        "category": "Wifi Gizli Kameralar",
        "categorySlug": "wifi-gizli-kameralar",
        "price": 2850,
        "oldPrice": 4290,
        "discountPercent": 34,
        "stock": 20,
        "rating": 4.9,
        "reviewCount": 39,
        "isBestseller": False,
        "isFeatured": True,
        "isSuperDeal": False,
        "sourceImages": [
            "https://i0.shbdn.com/photos/70/95/96/x5_1353709596j9w.jpg",
            "https://i0.shbdn.com/photos/70/95/96/x5_1353709596uoj.jpg",
            "https://i0.shbdn.com/photos/70/95/96/x5_135370959613n.jpg",
        ],
        "shortDescription": (
            "Yakın odak (makro) lens optimizasyonuyla kağıt ve ekran üzerindeki yazıları dahi net "
            "okuyabilen WiFi düğme gizli kamera; mobil uygulama üzerinden uzaktan canlı izleme ve "
            "tek şarjda yaklaşık 3 saat çalışma süresi sunar."
        ),
        "highlights": [
            "Evrak, belge, sözleşme ve ekran yazılarını net okuyabilen özel yakın odak lensi",
            "WiFi bağlantısı sayesinde mobil uygulamadan mesafe sınırı olmadan canlı izleme",
            "Kıyafet düğmesi formunda mikro lens tasarımı ile gömlek veya cekette %100 gizlilik",
            "Dahili bataryası ile tek şarjda yaklaşık 3 saat kesintisiz kablosuz çalışma",
            "Esnek şerit kablo yapısı sayesinde istenilen açıya kolayca yönlendirme",
            "Powerbank veya USB bağlantısıyla 3 saatin ötesinde uzun süreli kullanım imkânı",
        ],
        "specs": [
            {"label": "Lens Özelliği", "value": "Yakın Odak / Evrak Okuyan Makro Düğme Lens"},
            {"label": "Bağlantı", "value": "WiFi Uzaktan Canlı İzleme (iOS/Android)"},
            {"label": "Batarya Süresi", "value": "Yaklaşık 3 Saat Kablosuz Çalışma"},
            {"label": "Görüntü Kalitesi", "value": "Yüksek Metin Netlikli Full HD"},
            {"label": "Tasarım", "value": "Kıyafet & Aksesuar Uyumlu Mikro Düğme"},
            {"label": "Harici Güç", "value": "USB Powerbank / 5V Adaptör Uyumlu"},
            {"label": "Ses Özelliği", "value": "Dahili Mikrofon Desteği"},
            {"label": "Garanti", "value": "24 Ay Digi Güvenlik Garantisi"},
        ],
        "seoTitle": "Evrak Okuyan Düğme Gizli Kamera WiFi Full HD | Digi Güvenlik",
        "seoDescription": (
            "Kağıt ve ekran yazılarını net okuyabilen yakın odak lensli, WiFi canlı izlemeli ve "
            "3 saat pil ömürlü Evrak Okuyan Düğme Gizli Kamera Digi Güvenlik'te."
        ),
        "seoKeywords": "evrak okuyan gizli kamera, yazı okuyan düğme kamera, makro düğme kamera, wifi evrak kamera",
        "seoSections": [
            {
                "title": "Evrak Okuyan Düğme Gizli Kamera ile Yakın Mesafede Keskin Metin Netliği",
                "content": (
                    "Evrak Okuyan Düğme Gizli Kamera WiFi Full HD, standart geniş açılı kameraların "
                    "yakın mesafede bulanıklaştırdığı belge, fatura, sözleşme veya bilgisayar ekranı "
                    "yazılarını net biçimde okuyabilmek için özel yakın odak (makro) optik lensle "
                    "donatılmıştır. Bu sayede masa üzerindeki dokümanları veya elinizdeki notları "
                    "karşı taraftan canlı olarak rahatlıkla okunabilir kalitede aktarır."
                ),
            },
            {
                "title": "WiFi Canlı İzleme ve 3 Saatlik Taşınabilir Batarya Gücü",
                "content": (
                    "Cihazın WiFi modülü sayesinde başka bir şehirde veya odada bulunan kişi, mobil "
                    "uygulama üzerinden anlık olarak canlı görüntüyü izleyebilir. Dahili şarjlı "
                    "bataryası yaklaşık 3 saat boyunca kablosuz olarak kesintisiz yayın yapabilir; "
                    "daha uzun süreli görevlerde ise USB üzerinden powerbank bağlanarak süre kolayca "
                    "uzatılabilir."
                ),
            },
            {
                "title": "Kıyafet ve Masa Düzeneklerine Uyumlu Mikro Düğme Tasarımı",
                "content": (
                    "İnce şerit kablo ucundaki minyatür düğme kamera başlığı, gömlek düğmesi, ceket "
                    "yakası, kravat veya masa üstü aksesuarların içine doğal biçimde yerleştirilir. "
                    "Dışarıdan bakıldığında sıradan bir düğmeden ayırt edilmez."
                ),
            },
            {
                "title": "Belge Doğrulama, Envanter Sayımı ve Uzaktan Teknik Destek İçin İdeal",
                "content": (
                    "Uzaktan teknik destek veren ekipler, barkod/seri numarası kontrolü yapan saha "
                    "personeli veya belge arşivleme süreçlerinde anlık görsel doğrulama ihtiyacı "
                    "duyan profesyoneller için yüksek netlikli pratik bir çözümdür."
                ),
            },
        ],
        "faqs": [
            {
                "question": "Kağıt üzerindeki küçük yazıları gerçekten okur mu?",
                "answer": "Evet, standart kameralardan farklı olarak yakın odak (makro) lens ayarına sahip olduğu için belge ve ekran yazılarını net şekilde gösterir.",
            },
            {
                "question": "Canlı izleme mesafesi ne kadardır?",
                "answer": "Cihaz WiFi veya telefon hotspot internetine bağlandığında mesafe sınırı olmadan dünyanın her yerinden canlı izlenebilir.",
            },
            {
                "question": "Şarjı kaç saat gider?",
                "answer": "Kendi dahili bataryasıyla yaklaşık 3 saat çalışır; powerbank ile bu süre çok daha uzatılabilir.",
            },
            {
                "question": "Gömlek veya ceket düğmesi olarak takılabilir mi?",
                "answer": "Evet, mikro düğme başlığı kıyafetlere ve aksesuarlara kolayca adapte edilir.",
            },
            {
                "question": "Kargo ve garanti şartları nelerdir?",
                "answer": "24 ay Digi Güvenlik garantili olup ücretsiz ve gizli paketlemeyle gönderilir.",
            },
        ],
        "reviews": [
            {
                "id": "rev-424-1",
                "author": "Cihan Ö.",
                "city": "İstanbul",
                "rating": 5,
                "date": "27 Kasım 2026",
                "comment": "Yakın odak özelliği gerçekten fark yaratıyor, kağıttaki yazıları bile net okuyor.",
                "verified": True,
            },
            {
                "id": "rev-424-2",
                "author": "Serap T.",
                "city": "Ankara",
                "rating": 5,
                "date": "22 Kasım 2026",
                "comment": "3 saat pil ömrü gayet yeterli, telefondan canlı izleme akıcı.",
                "verified": True,
            },
            {
                "id": "rev-424-3",
                "author": "Uğur M.",
                "city": "Bursa",
                "rating": 5,
                "date": "16 Kasım 2026",
                "comment": "Düğme başlığı çok küçük ve doğal duruyor. Paketleme çok özenliydi.",
                "verified": True,
            },
        ],
        "slide2_label": "EVRAK OKUYAN WİFİ DÜĞME",
        "slide2_features": [
            ("YAKIN ODAK LENS", "Evrak, kağıt ve ekran yazılarını net okuyan optik.", ORANGE),
            ("WİFİ CANLI İZLEME", "Mobil uygulamadan mesafe sınırı olmadan canlı yayın.", SKY),
            ("3 SAAT PİL ÖMRÜ", "Dahili bataryasıyla yaklaşık 3 saat kablosuz çekim.", GREEN),
            ("MİKRO DÜĞME BAŞLIK", "Gömlek ve aksesuarlara tam gizlenen kompakt lens.", PURPLE),
            ("POWERBANK UYUMLU", "USB girişiyle harici bataryadan kesintisiz destek.", AMBER),
            ("SESLİ AKTARIM", "Görüntüyle senkronize ortam ses iletimi.", ROSE),
        ],
        "slide3_pill": "MAKRO EVRAK OKUYAN WİFİ",
        "slide3_cards": [
            ("MAKRO DÜĞME OPTİK", "Yakın mesafe metinleri keskinleştiren özel lens."),
            ("3 SAAT DAHİLİ PİL", "Taşınabilir kullanım için optimize edilmiş batarya."),
            ("WİFİ P2P MODÜL", "Akıllı telefondan anlık canlı görüntü ve kontrol."),
        ],
        "slide4_steps": [
            ("ŞARJ ET", "Dahili bataryayı USB üzerinden tam doldurun."),
            ("GİZLE", "Düğme lensi kıyafet veya masa düzenine yerleştirin."),
            ("CANLI OKU", "WiFi uygulamasına bağlanıp net görüntüyü izleyin."),
        ],
        "slide4_uses": [
            ("BELGE DOĞRULAMA", "Sözleşme ve fatura detaylarını uzaktan net görme."),
            ("TEKNİK DESTEK", "Seri no ve etiket okumada eller serbest canlı yayın."),
            ("TOPLANTI & OFİS", "Masa başı görüşmelerde yüksek netlikte izleme."),
            ("SAHA KONTROLÜ", "3 saatlik pil gücüyle mobil denetim süreçleri."),
        ],
    },
    {
        "id": 425,
        "sku": "DTX-1425",
        "slug": "kablolu-priz-sim-kartli-ortam-dinleme-cihazi",
        "name": "Kablolu Priz SIM Kartlı Ortam Dinleme Cihazı",
        "category": "Dinleme Cihazları",
        "categorySlug": "dinleme-cihazlari",
        "price": 5000,
        "oldPrice": 7450,
        "discountPercent": 33,
        "stock": 15,
        "rating": 5,
        "reviewCount": 31,
        "isBestseller": False,
        "isFeatured": True,
        "isSuperDeal": False,
        "sourceImages": [
            "https://i0.shbdn.com/photos/81/24/39/x5_1332812439pmo.jpg",
        ],
        "shortDescription": (
            "Kablolu seyyar çoklu priz formunda üretilen SIM kartlı canlı ortam dinleme cihazı; "
            "220V şebeke elektriğiyle 7/24 kesintisiz beslenir ve içine takılan SIM kartı arayarak "
            "mesafe sınırı olmadan telefonunuzdan canlı ortam dinlemesi yapmanızı sağlar."
        ),
        "highlights": [
            "Gerçek kablolu çoklu uzatma prizi tasarımı ile ev ve ofiste %100 doğal görünüm",
            "SIM kartlı GSM altyapısı sayesinde WiFi olmadan dünyanın her yerinden canlı dinleme",
            "220V elektrik hattından kesintisiz enerji ile şarj bitme derdi olmadan 7/24 çalışma",
            "Turkcell, Vodafone ve Türk Telekom hatlarıyla tam uyumlu sessiz otomatik cevaplama",
            "Akustik gürültü filtreli hassas mikrofon ile geniş alanlarda net konuşma aktarımı",
            "Günlük elektronik cihazlarınızı çalıştırmaya devam eden aktif priz yuvaları",
        ],
        "specs": [
            {"label": "Form Faktörü", "value": "Kablolu Seyyar Çoklu Uzatma Prizi"},
            {"label": "Çalışma Sistemi", "value": "GSM SIM Kartlı Canlı Ortam Dinleme"},
            {"label": "Güç Beslemesi", "value": "220V Şebeke Elektriği (7/24 Kesintisiz)"},
            {"label": "Mesafe Sınırı", "value": "Yok (GSM Çeken Her Yerden)"},
            {"label": "Operatör Uyumu", "value": "Turkcell, Vodafone, Türk Telekom"},
            {"label": "Priz İşlevi", "value": "Aktif Çoklu Priz Kullanımı"},
            {"label": "Çalışma Göstergesi", "value": "Sıfır Işık, Sıfır Zil Sesi"},
            {"label": "Garanti", "value": "24 Ay Digi Güvenlik Garantisi"},
        ],
        "seoTitle": "Kablolu Priz SIM Kartlı Ortam Dinleme Cihazı | Digi Güvenlik",
        "seoDescription": (
            "220V kablolu priz formunda, WiFi gerektirmeden SIM kartla mesafe sınırsız canlı ortam "
            "dinleme sunan Kablolu Priz Dinleme Cihazı Digi Güvenlik'te."
        ),
        "seoKeywords": "kablolu priz dinleme cihazı, sim kartlı priz dinleme, 220v ortam dinleme, gsm priz dinleme",
        "seoSections": [
            {
                "title": "Kablolu Priz SIM Kartlı Ortam Dinleme Cihazı ile 7/24 Kesintisiz Ses Takibi",
                "content": (
                    "Kablolu Priz SIM Kartlı Ortam Dinleme Cihazı, pilli dinleme modüllerinin birkaç "
                    "günlük şarj sınırını tamamen ortadan kaldıran profesyonel bir 220V GSM ses takip "
                    "sistemidir. Dışarıdan bakıldığında her evde ve iş yerinde bulunan standart bir "
                    "kablolu seyyar priz görünümünde olup, üzerindeki priz yuvaları aktif olarak "
                    "kullanılmaya devam ederken içindeki GSM modülü 7 gün 24 saat beklemede kalır."
                ),
            },
            {
                "title": "WiFi Gerektirmeyen GSM Altyapısı ile Mesafe Sınırı Yok",
                "content": (
                    "Ortamda internet veya WiFi modemi bulunmasa bile içine yerleştirdiğiniz PIN kodu "
                    "kapalı SIM kart sayesinde cihaz cep telefonu şebekesi üzerinden çalışır. Cep "
                    "telefonunuzdan cihazın numarasını aradığınızda priz hiçbir ses veya ışık uyarısı "
                    "vermeden aramayı otomatik açar ve ortamdaki konuşmaları anlık olarak size iletir."
                ),
            },
            {
                "title": "Yüksek Akustik Hassasiyet ve 220V Sürekli Besleme",
                "content": (
                    "Elektrik parazitlerinden arındırılmış özel mikrofon devresi, oda veya ofis içindeki "
                    "konuşmaları berrak biçimde yakalar. 220V şebeke beslemesi sayesinde elektrik "
                    "kesilse dahi dahili yedek piliyle bir süre daha çalışmayı sürdürür ve elektrik "
                    "geldiğinde otomatik olarak şarj olup 7/24 görevine devam eder."
                ),
            },
            {
                "title": "Ofis, Depo, Mağaza ve Yazlıklar İçin Üstün Güvenilirlik",
                "content": (
                    "Özellikle WiFi ağının bulunmadığı depolarda, şantiye ofislerinde veya sürekli "
                    "canlı kontrol gerektiren iş yerlerinde tek bir arama ile ortamı dinleyebilme "
                    "özelliği büyük bir güven ve pratiklik sağlar."
                ),
            },
        ],
        "faqs": [
            {
                "question": "Bu cihazı kullanmak için ortamda WiFi olması gerekir mi?",
                "answer": "Hayır, cihaz GSM SIM kart ile çalışır; cep telefonu şebekesinin çektiği her yerde internetsiz olarak canlı dinleme yapabilirsiniz.",
            },
            {
                "question": "Priz yuvalarına bilgisayar veya TV takılabilir mi?",
                "answer": "Evet, priz yuvaları aktiftir ve günlük cihazlarınızı normal şekilde çalıştırır.",
            },
            {
                "question": "Aradığımda prizden ses veya ışık çıkar mı?",
                "answer": "Hayır, cihaz tamamen sessiz ve ışıksız şekilde otomatik olarak yanıt verir.",
            },
            {
                "question": "Şarj etmek gerekir mi?",
                "answer": "Hayır, 220V fişe takılı olduğu sürece kesintisiz olarak sürekli çalışır.",
            },
            {
                "question": "Garanti ve kargo koşulları nelerdir?",
                "answer": "24 ay Digi Güvenlik garantili olup ücretsiz ve gizli paketlemeyle gönderilir.",
            },
        ],
        "reviews": [
            {
                "id": "rev-425-1",
                "author": "Halil İ.",
                "city": "İstanbul",
                "rating": 5,
                "date": "27 Kasım 2026",
                "comment": "İnternet olmayan depomuz için aldık, SIM kartla her an arayıp dinleyebiliyoruz. Ses çok net.",
                "verified": True,
            },
            {
                "id": "rev-425-2",
                "author": "Tamer G.",
                "city": "Ankara",
                "rating": 5,
                "date": "22 Kasım 2026",
                "comment": "Şarj bitme derdi olmaması harika, masanın altında normal priz gibi duruyor.",
                "verified": True,
            },
            {
                "id": "rev-425-3",
                "author": "Aslı Y.",
                "city": "İzmir",
                "rating": 5,
                "date": "17 Kasım 2026",
                "comment": "Kurulumu çok kolay, kargo da gizli paketle 1 günde ulaştı.",
                "verified": True,
            },
        ],
        "slide2_label": "SİM KARTLI PRİZ DİNLEME",
        "slide2_features": [
            ("GSM CANLI DİNLEME", "SIM kartla mesafe sınırı olmadan anlık dinleme.", ORANGE),
            ("220V KESİNTİSİZ", "Şebeke elektriğiyle şarj bitmeden 7/24 çalışma.", SKY),
            ("WİFİ GEREKTİRMEZ", "İnternet olmayan alanlarda GSM şebekesiyle erişim.", GREEN),
            ("AKTİF ÇOKLU PRİZ", "Günlük cihazları çalıştırırken gizli dinleme devam eder.", PURPLE),
            ("SIFIR SES & IŞIK", "Arandığında zil veya ışık vermeden otomatik açılır.", AMBER),
            ("NET AKUSTİK", "Parazit filtreli mikrofon ile berrak konuşma aktarımı.", ROSE),
        ],
        "slide3_pill": "220V GSM SİM KARTLI PRİZ",
        "slide3_cards": [
            ("GSM SİM MODÜLÜ", "Tüm operatörlerle uyumlu kesintisiz canlı ses aktarımı."),
            ("220V GÜÇ DÖNÜŞTÜRÜCÜ", "Priz elektriğinden 7/24 stabil besleme sağlayan devre."),
            ("PARAZİT FİLTRELİ MİKROFON", "Elektrik gürültüsünü süzerek insan sesini öne çıkaran kapsül."),
        ],
        "slide4_steps": [
            ("SİM KART TAK", "PIN kodu kapalı SIM kartı priz içi yuvaya yerleştirin."),
            ("FİŞE TAK", "Kablolu prizi 220V duvar prizine bağlayıp aktif edin."),
            ("ARA & DİNLE", "Telefonunuzdan numarayı arayarak 7/24 canlı dinleyin."),
        ],
        "slide4_uses": [
            ("İNT. OLMAYAN DEPO", "WiFi bulunmayan stok ve iş alanlarında canlı ses takibi."),
            ("OFİS & MAĞAZA", "Masa ve tezgâh altında doğal priz kamuflajı."),
            ("YAZLIK & ŞANTİYE", "Uzaktaki mülklerde tek arama ile ortam kontrolü."),
            ("EV İÇİ GÜVENLİK", "220V sürekliliği ile kesintisiz aile ve mülk güvenliği."),
        ],
    },
    {
        "id": 426,
        "sku": "DTX-1426",
        "slug": "hareket-sensorlu-24-saat-araba-anahtari-gizli-kamera",
        "name": "Hareket Sensörlü 24 Saat Araba Anahtarı Gizli Kamera Full HD",
        "category": "Anahtarlık Gizli Kameralar",
        "categorySlug": "anahtarlik-gizli-kameralar",
        "price": 3750,
        "oldPrice": 5590,
        "discountPercent": 33,
        "stock": 18,
        "rating": 4.9,
        "reviewCount": 34,
        "isBestseller": False,
        "isFeatured": True,
        "isSuperDeal": False,
        "sourceImages": [
            "https://i0.shbdn.com/photos/76/38/00/x5_1318763800xpr.jpg",
            "https://i0.shbdn.com/photos/76/38/00/x5_1318763800e7s.jpg",
            "https://i0.shbdn.com/photos/76/38/00/x5_1318763800afc.jpg",
        ],
        "shortDescription": (
            "Hareket sensörü sayesinde bekleme ve kayıt modunda yaklaşık 24 saate, kesintisiz "
            "sürekli çekimde ise 5 saate kadar çalışan Full HD araba anahtarı gizli kamera; "
            "64 GB hafıza kartı desteği ve sesli video kaydı sunar."
        ),
        "highlights": [
            "Hareket sensörlü modda yaklaşık 24 saate varan uzun bekleme ve akıllı kayıt süresi",
            "Kesintisiz sürekli çekim modunda tek şarjla yaklaşık 5 saat yüksek pil performansı",
            "Gerçekçi otomobil kumandası tasarımıyla masa üstünde ve araçta %100 doğal duruş",
            "Full HD 1080P netliğinde video ve dahili mikrofonla senkronize ortam ses kaydı",
            "64 GB'a kadar microSD hafıza kartı desteği ile uzun süreli video arşivi",
            "Gelişmiş güç yönetimi sayesinde standart anahtarlık kameralara göre 2.5 kat uzun ömür",
        ],
        "specs": [
            {"label": "Form Faktörü", "value": "Oto Kumandası / Araba Anahtarı"},
            {"label": "Hareket Sensörlü Süre", "value": "Yaklaşık 24 Saat Pil Ömrü"},
            {"label": "Sürekli Kayıt Süresi", "value": "Yaklaşık 5 Saat Full HD Çekim"},
            {"label": "Video Çözünürlüğü", "value": "Full HD 1080P Sesli Video"},
            {"label": "Hafıza Desteği", "value": "64 GB'a Kadar microSD Kart"},
            {"label": "Ses Özelliği", "value": "Dahili Yüksek Hassasiyetli Mikrofon"},
            {"label": "Veri Aktarımı", "value": "USB ile PC / Mac Doğrudan Okuma"},
            {"label": "Garanti", "value": "24 Ay Digi Güvenlik Garantisi"},
        ],
        "seoTitle": "Hareket Sensörlü 24 Saat Araba Anahtarı Gizli Kamera | Digi Güvenlik",
        "seoDescription": (
            "Hareket sensöründe 24 saat, sürekli kayıtta 5 saat çalışan, 64 GB SD kart destekli "
            "Full HD Araba Anahtarı Gizli Kamera Digi Güvenlik'te."
        ),
        "seoKeywords": "24 saat araba anahtarı kamera, hareket sensörlü anahtarlık kamera, 5 saat kayıt anahtar kamera, full hd oto anahtar kamera",
        "seoSections": [
            {
                "title": "Hareket Sensörlü 24 Saat Araba Anahtarı Gizli Kamera ile Üstün Pil Gücü",
                "content": (
                    "Hareket Sensörlü 24 Saat Araba Anahtarı Gizli Kamera Full HD, standart anahtarlık "
                    "kameraların 1–2 saatlik kısa pil ömrünü aşmak isteyen kullanıcılar için yüksek "
                    "kapasiteli batarya ve akıllı hareket sensörüyle geliştirilmiştir. Hareket algılama "
                    "modunda ortamda hareket yokken uyku pozisyonunda bekleyerek yaklaşık 24 saat "
                    "boyunca nöbet tutar; sürekli çekim modunda ise tek şarjla 5 saate kadar kayıt yapar."
                ),
            },
            {
                "title": "Full HD 1080P Görüntü, Ses Kaydı ve 64 GB Hafıza Desteği",
                "content": (
                    "Anahtar gövdesinin ön kısmına gizlenmiş mikro lens 1080P Full HD kalitesinde "
                    "net görüntüler kaydederken dahili mikrofonu ortamdaki konuşmaları berrak biçimde "
                    "yakalar. 64 GB'a kadar microSD kart desteği sayesinde tüm gün süren hareket "
                    "algılamalı kayıtlar güvenle saklanır ve USB bağlantısıyla bilgisayara aktarılır."
                ),
            },
            {
                "title": "Gerçekçi Kumanda Tasarımı ile Ofis Masası ve Araçta Tam Kamuflaj",
                "content": (
                    "Ergonomik siyah gövdesi ve metalik detaylarıyla sıradan bir otomobil anahtarından "
                    "farkı yoktur. İş yerindeki masanızda bıraktığınızda veya aracınızın konsoluna "
                    "koyduğunuzda tam 24 saat boyunca kimsenin dikkatini çekmeden güvenlik sağlar."
                ),
            },
            {
                "title": "Hem Taşınabilir Toplantı Kamerası Hem Sabit Masa Üstü Güvenliği",
                "content": (
                    "5 saatlik kesintisiz çekim gücü en uzun toplantı ve saha ziyaretlerini dahi "
                    "tek şarjla tamamlamanıza imkân tanırken, 24 saatlik hareket sensörü modu ofis "
                    "veya araç içi gece-gündüz takibinde benzersiz bir esneklik sunar."
                ),
            },
        ],
        "faqs": [
            {
                "question": "24 saat ve 5 saat süreleri arasındaki fark nedir?",
                "answer": "Hareket sensörlü modda cihaz sadece hareket gördüğünde kayda geçtiği için yaklaşık 24 saat dayanır; sürekli kesintisiz çekimde ise yaklaşık 5 saat kayıt yapar.",
            },
            {
                "question": "Kayıt sırasında ışık yanıyor mu?",
                "answer": "Hayır, kayıt başladıktan sonra dışarıdan görünen herhangi bir ışık yanmaz.",
            },
            {
                "question": "Kaç GB hafıza kartı destekliyor?",
                "answer": "64 GB'a kadar microSD kartları sorunsuz destekler.",
            },
            {
                "question": "Ses kaydı yapıyor mu?",
                "answer": "Evet, video kaydıyla senkronize olarak ortam seslerini de net biçimde kaydeder.",
            },
            {
                "question": "Garanti süresi nedir?",
                "answer": "Ürün 24 ay resmi Digi Güvenlik garantisi kapsamındadır.",
            },
        ],
        "reviews": [
            {
                "id": "rev-426-1",
                "author": "Altan B.",
                "city": "İstanbul",
                "rating": 5,
                "date": "28 Kasım 2026",
                "comment": "Diğer anahtar kameralar 1-2 saat giderken bunun sürekli 5 saat, sensörlü 24 saat gitmesi harika.",
                "verified": True,
            },
            {
                "id": "rev-426-2",
                "author": "Sezgin Y.",
                "city": "Bursa",
                "rating": 5,
                "date": "22 Kasım 2026",
                "comment": "Masanın üstünde 1 gün boyunca bırakıyorum, sadece hareket olunca çekiyor. Görüntü süper.",
                "verified": True,
            },
            {
                "id": "rev-426-3",
                "author": "Demet K.",
                "city": "Ankara",
                "rating": 5,
                "date": "17 Kasım 2026",
                "comment": "Çok gerçekçi duruyor, ses kalitesi de beklediğimden iyi çıktı.",
                "verified": True,
            },
        ],
        "slide2_label": "24 SAAT ANAHTAR KAMERA",
        "slide2_features": [
            ("24 SAAT SENSÖR MODU", "Hareket algılamalı modda tam 1 gün bekleme ve kayıt.", ORANGE),
            ("5 SAAT SÜREKLİ ÇEKİM", "Kesintisiz videoda yüksek kapasiteli batarya gücü.", SKY),
            ("FULL HD 1080P", "Net video ve yüksek hassasiyetli ortam ses kaydı.", GREEN),
            ("64 GB SD DESTEĞİ", "Uzun süreli kayıtlar için geniş hafıza kartı yuvası.", PURPLE),
            ("OTO KUMANDA FORMU", "Gerçekçi araba anahtarı görünümüyle sıfır şüphe.", AMBER),
            ("USB KOLAY AKTARIM", "Bilgisayara takıp ek yazılımsız anında izleme.", ROSE),
        ],
        "slide3_pill": "24 SAAT HAREKET SENSÖRLÜ",
        "slide3_cards": [
            ("AKILLI HAREKET SENSÖRÜ", "Sadece hareket anlarında kayda geçip 24 saat pil ömrü sunar."),
            ("5 SAAT YÜKSEK BATARYA", "Kesintisiz çekimlerde dahi yarı yolda bırakmayan güç."),
            ("64 GB & MİKRO LENS", "Gizli kart yuvası ve net Full HD ön optik."),
        ],
        "slide4_steps": [
            ("KARTI TAK", "64 GB'a kadar microSD kartı gizli yuvaya yerleştirin."),
            ("MODU SEÇ", "Hareket sensörlü (24 saat) veya sürekli (5 saat) başlatın."),
            ("PC'DE İZLE", "USB kablosuyla bağlanıp kayıtları hemen izleyin."),
        ],
        "slide4_uses": [
            ("OFİS MASASI", "Mesai boyunca veya gece masada 24 saatlik koruma."),
            ("ARAÇ İÇİ GÜVENLİK", "Park halindeki araçta hareket anlarını yakalama."),
            ("UZUN TOPLANTILAR", "5 saatlik kesintisiz çekimle tam gün görüşme kaydı."),
            ("GÜNLÜK TAŞIMA", "Anahtarlıkta her an hazır taşınabilir güvenlik."),
        ],
    },
    {
        "id": 427,
        "sku": "DTX-1427",
        "slug": "ikili-anahtar-komutator-gizli-kamera-wifi",
        "name": "İkili Anahtar Komütatör Gizli Kamera WiFi Full HD",
        "category": "Wifi Gizli Kameralar",
        "categorySlug": "wifi-gizli-kameralar",
        "price": 3000,
        "oldPrice": 4490,
        "discountPercent": 33,
        "stock": 21,
        "rating": 4.9,
        "reviewCount": 28,
        "isBestseller": False,
        "isFeatured": True,
        "isSuperDeal": False,
        "sourceImages": [
            "https://i0.shbdn.com/photos/29/41/14/x5_1352294114wc9.jpg",
        ],
        "shortDescription": (
            "İkili duvar ışık anahtarı (komütatör) formunda üretilen 220V WiFi Full HD gizli kamera; "
            "mobil uygulama üzerinden canlı uzaktan izleme, sesli kayıt ve 128 GB'a kadar microSD "
            "kart desteğiyle göz hizasında görünmez güvenlik sunar."
        ),
        "highlights": [
            "Çift tuşlu standart ikili duvar anahtarı (komütatör) tasarımıyla %100 doğal uyum",
            "220V duvar tesisatından kesintisiz besleme ile şarj bitme derdi olmadan 7/24 çalışma",
            "WiFi bağlantısı üzerinden mobil uygulamayla dünyanın her yerinden canlı izleme",
            "Full HD 1080P net video ve dahili mikrofon ile senkronize ses kaydı",
            "128 GB'a kadar microSD hafıza kartı desteği ve otomatik döngüsel kayıt",
            "Kablo karmaşası yaratmayan standart sıva altı duvar kasası uyumluluğu",
        ],
        "specs": [
            {"label": "Form Faktörü", "value": "Sıva Altı İkili Duvar Komütatör Anahtarı"},
            {"label": "Video Çözünürlüğü", "value": "Full HD 1080P Sesli Video"},
            {"label": "Bağlantı", "value": "WiFi P2P Canlı Uzaktan İzleme"},
            {"label": "Güç Beslemesi", "value": "220V Şebeke Tesisatı"},
            {"label": "Hafıza Desteği", "value": "128 GB'a Kadar microSD Kart"},
            {"label": "Ses Özelliği", "value": "Dahili Yüksek Hassasiyetli Mikrofon"},
            {"label": "Uygulama", "value": "iOS & Android Ücretsiz Mobil Uygulama"},
            {"label": "Garanti", "value": "24 Ay Digi Güvenlik Garantisi"},
        ],
        "seoTitle": "İkili Anahtar Komütatör Gizli Kamera WiFi Full HD | Digi Güvenlik",
        "seoDescription": (
            "İkili duvar komütatör anahtarı görünümlü, 220V kesintisiz çalışan, WiFi canlı izlemeli "
            "ve 128 GB SD kart destekli Gizli Kamera Digi Güvenlik'te."
        ),
        "seoKeywords": "ikili anahtar gizli kamera, komütatör gizli kamera, duvar anahtarı wifi kamera, 220v anahtar kamera",
        "seoSections": [
            {
                "title": "İkili Anahtar Komütatör Gizli Kamera ile Oda Girişlerinde Kusursuz Kamuflaj",
                "content": (
                    "İkili Anahtar Komütatör Gizli Kamera WiFi Full HD, salonlarda, ofislerde, bekleme "
                    "odalarında ve koridorlarda çift aydınlatma kontrolü için kullanılan standart ikili "
                    "duvar komütatör anahtarı formunda tasarlanmıştır. Mevcut ikili anahtarların yerine "
                    "monte edildiğinde hem görsel bütünlüğü korur hem de duvar hizasından net bir "
                    "izleme açısı sunar."
                ),
            },
            {
                "title": "220V Sürekli Güç ve WiFi Üzerinden Canlı Takip",
                "content": (
                    "Duvar içindeki 220V tesisattan doğrudan enerji aldığı için pil değiştirme veya şarj "
                    "etme gereksinimi yoktur. WiFi ağına bağlandığında iOS ve Android telefonunuzdaki "
                    "uygulama üzerinden dilediğiniz yerden canlı yayını açabilir, ortamdaki sesleri "
                    "görüntüyle birlikte anlık olarak takip edebilirsiniz."
                ),
            },
            {
                "title": "1080P Full HD Kayıt ve 128 GB SD Kart Kapasitesi",
                "content": (
                    "Yüksek çözünürlüklü pinhole kamera modülü Full HD 1080P netliğinde kayıt alır. "
                    "128 GB'a kadar microSD kart desteği sayesinde haftalarca geriye dönük arşiv "
                    "oluşturabilir, döngüsel kayıt özelliğiyle kart dolduğunda bile kesintisiz kayıt "
                    "almaya devam edebilirsiniz."
                ),
            },
            {
                "title": "Kablo Göstermeyen Estetik ve Kalıcı Güvenlik",
                "content": (
                    "Sıva altı kasaya tam oturan gövdesi sayesinde dışarıda hiçbir adaptör veya kablo "
                    "görünmez. Ev ve iş yerlerinde estetikten ödün vermeden 7/24 güvenlik sağlar. "
                    "Çift anahtar tuşunun doğal görünümü oda girişlerinde, çalışma alanlarında ve "
                    "koridorlarda dikkat çekmeyen uzun ömürlü bir gözetim noktası oluşturur."
                ),
            },
        ],
        "faqs": [
            {
                "question": "Standart sıva altı ikili anahtar kasasına uyar mı?",
                "answer": "Evet, standart duvar buat kasalarına tam uyumlu ölçülerde üretilmiştir.",
            },
            {
                "question": "Uzaktan telefonla canlı izlerken ses de gelir mi?",
                "answer": "Evet, dahili mikrofon sayesinde canlı izleme sırasında ortam sesini net biçimde duyabilirsiniz.",
            },
            {
                "question": "Kaç GB hafıza kartı destekliyor?",
                "answer": "128 GB'a kadar microSD kartları destekler.",
            },
            {
                "question": "Dışarıdan lens belli oluyor mu?",
                "answer": "Hayır, mikro lens çerçeveye gizlenmiştir ve çalışma sırasında ışık yakmaz.",
            },
            {
                "question": "Garanti ve kargo koşulları nelerdir?",
                "answer": "24 ay Digi Güvenlik garantili olup ücretsiz ve gizli paketlemeyle gönderilir.",
            },
        ],
        "reviews": [
            {
                "id": "rev-427-1",
                "author": "Metin A.",
                "city": "İstanbul",
                "rating": 5,
                "date": "26 Kasım 2026",
                "comment": "Salondaki ikili anahtarın yerine taktık, diğer anahtarlarla birebir aynı görünüyor.",
                "verified": True,
            },
            {
                "id": "rev-427-2",
                "author": "Gökhan S.",
                "city": "Bursa",
                "rating": 5,
                "date": "20 Kasım 2026",
                "comment": "220V bağlantısı çok pratik, görüntü kalitesi ve WiFi hızı gayet iyi.",
                "verified": True,
            },
            {
                "id": "rev-427-3",
                "author": "Dilek Ö.",
                "city": "Ankara",
                "rating": 5,
                "date": "15 Kasım 2026",
                "comment": "Kablo görünmeden 7/24 kayıt alması harika. Destek ekibi kurulumda yardımcı oldu.",
                "verified": True,
            },
        ],
        "slide2_label": "İKİLİ ANAHTAR WİFİ KAMERA",
        "slide2_features": [
            ("İKİLİ KOMÜTATÖR", "Standart çift tuşlu duvar anahtarıyla %100 uyum.", ORANGE),
            ("WİFİ CANLI İZLEME", "Mobil uygulamadan her yerden canlı görüntü ve ses.", SKY),
            ("220V KESİNTİSİZ", "Şarj derdi olmadan duvar hattından 7/24 besleme.", GREEN),
            ("128 GB SD DESTEĞİ", "Uzun süreli yerel arşiv ve döngüsel kayıt.", PURPLE),
            ("FULL HD 1080P", "Göz hizasında net yüz ve ortam detayı yakalama.", AMBER),
            ("SIFIR KABLO İZİ", "Sıva altı montajla tamamen estetik görünüm.", ROSE),
        ],
        "slide3_pill": "İKİLİ KOMÜTATÖR 220V WİFİ",
        "slide3_cards": [
            ("GİZLİ PİNHOLE LENS", "Komütatör çerçevesine entegre fark edilmez 1080P göz."),
            ("220V DUVAR BESLEMESİ", "Kesintisiz 7/24 güç sağlayan güvenli dahili devre."),
            ("WİFİ & 128 GB KART", "Anlık telefon yayını ve geniş yerel depolama."),
        ],
        "slide4_steps": [
            ("KARTI TAK", "128 GB'a kadar microSD kartı cihaz yuvasına yerleştirin."),
            ("MONTE ET", "220V tesisata bağlayıp sıva altı kasaya sabitleyin."),
            ("CANLI İZLE", "WiFi kurulumunu tamamlayıp telefondan takip edin."),
        ],
        "slide4_uses": [
            ("SALON & KORİDOR", "Çift tuşlu anahtar olan her noktada doğal kamuflaj."),
            ("OFİS & TOPLANTI", "Giriş kapısı karşısında net yatay izleme açısı."),
            ("MAĞAZA & KASA", "Estetiği bozmadan 7/24 iş yeri güvenliği."),
            ("EV & ANTRE", "Kablo karmaşası olmadan kalıcı konut koruması."),
        ],
    },
    {
        "id": 428,
        "sku": "DTX-1428",
        "slug": "siyah-siva-alti-priz-gizli-kamera-wifi",
        "name": "Siyah Sıva Altı Priz Gizli Kamera WiFi Full HD",
        "category": "Wifi Gizli Kameralar",
        "categorySlug": "wifi-gizli-kameralar",
        "price": 3000,
        "oldPrice": 4490,
        "discountPercent": 33,
        "stock": 20,
        "rating": 4.9,
        "reviewCount": 32,
        "isBestseller": False,
        "isFeatured": True,
        "isSuperDeal": False,
        "sourceImages": [
            "https://i0.shbdn.com/photos/01/34/12/x5_1343013412m8p.jpg",
        ],
        "shortDescription": (
            "Modern koyu ve antrasit duvar dekorasyonlarına tam uyum sağlayan Siyah Sıva Altı Priz "
            "Gizli Kamera; 220V elektrikle 7/24 çalışır, WiFi canlı izleme, sesli Full HD kayıt ve "
            "128 GB SD kart desteği sunar."
        ),
        "highlights": [
            "Şık mat siyah / koyu renk tasarımıyla modern ofis ve ev dekorasyonlarına tam uyum",
            "Siyah gövde üzerinde tamamen kaybolan görünmez mikro pinhole kamera lensi",
            "220V duvar tesisatından kesintisiz enerji ile sıfır şarj ihtiyacı",
            "WiFi bağlantısı üzerinden mobil uygulamadan dünyanın her yerinden canlı izleme",
            "Full HD 1080P netliğinde video ve yüksek hassasiyetli ortam ses kaydı",
            "128 GB'a kadar microSD hafıza kartı desteği ve döngüsel üzerine yazma",
        ],
        "specs": [
            {"label": "Form Faktörü", "value": "Siyah Sıva Altı Duvar Prizi"},
            {"label": "Video Çözünürlüğü", "value": "Full HD 1080P Sesli Video"},
            {"label": "Bağlantı", "value": "WiFi P2P Canlı Uzaktan İzleme"},
            {"label": "Güç Beslemesi", "value": "220V Duvar Tesisatı (7/24)"},
            {"label": "Hafıza Desteği", "value": "128 GB'a Kadar microSD Kart"},
            {"label": "Renk / Estetik", "value": "Mat Siyah Modern Çerçeve"},
            {"label": "Ses Özelliği", "value": "Dahili Ortam Mikrofonu"},
            {"label": "Garanti", "value": "24 Ay Digi Güvenlik Garantisi"},
        ],
        "seoTitle": "Siyah Sıva Altı Priz Gizli Kamera WiFi Full HD | Digi Güvenlik",
        "seoDescription": (
            "Modern siyah duvar prizi görünümlü, 220V kesintisiz çalışan, WiFi canlı izlemeli ve "
            "128 GB SD kart destekli Siyah Sıva Altı Priz Gizli Kamera Digi Güvenlik'te."
        ),
        "seoKeywords": "siyah priz gizli kamera, siyah sıva altı kamera, antrasit priz kamera, wifi siyah priz kamera",
        "seoSections": [
            {
                "title": "Siyah Sıva Altı Priz Gizli Kamera ile Koyu Dekorasyonlarda Maksimum Gizlilik",
                "content": (
                    "Siyah Sıva Altı Priz Gizli Kamera WiFi Full HD, son yıllarda modern ofislerde, "
                    "yönetici odalarında, mağazalarda ve yeni nesil konutlarda sıkça tercih edilen siyah "
                    "ve antrasit elektrik aksesuarlarıyla birebir uyum sağlaması için geliştirilmiştir. "
                    "Siyah yüzeyin koyu tonu, mikro pinhole lens açıklığını tamamen kamufle ederek "
                    "yakından bakıldığında dahi kamera izlenimi oluşmasını önler."
                ),
            },
            {
                "title": "220V Sürekli Güç ve Full HD 1080P Sesli Video",
                "content": (
                    "Standart duvar buat kasasına monte edilip 220V tesisattan beslendiği için pil "
                    "bitmesi veya şarj kesintisi yaşanmaz. Full HD 1080P çözünürlüklü sensörü keskin "
                    "görüntüler üretirken dahili mikrofonu ortamdaki tüm konuşmaları videoyla senkronize "
                    "biçimde kaydeder."
                ),
            },
            {
                "title": "WiFi Uzaktan Canlı İzleme ve 128 GB Hafıza Desteği",
                "content": (
                    "Kablosuz ağa bağlandığında iOS ve Android telefonunuzdaki uygulama üzerinden anlık "
                    "canlı yayına bağlanabilirsiniz. 128 GB'a kadar microSD kart desteği ile geçmişe "
                    "dönük kayıtlar yerel olarak arşivlenir ve uygulama üzerinden geriye sarılıp izlenebilir."
                ),
            },
            {
                "title": "Lüks Konutlar, Ofisler, Kafeler ve Butikler İçin Estetik Çözüm",
                "content": (
                    "Beyaz prizlerin sırıtacağı koyu duvarlarda, mermer kaplamalarda veya modern iş "
                    "yerlerinde dekorasyonu bozmadan 7/24 profesyonel güvenlik sağlar. Mat siyah "
                    "çerçevesi ve görünmez lens yerleşimi sayesinde hem şık iç mimariyi korur hem de "
                    "yüksek çözünürlüklü sesli video kaydıyla tam kontrol sunar."
                ),
            },
        ],
        "faqs": [
            {
                "question": "Siyah yüzeyde lens deliği belli oluyor mu?",
                "answer": "Hayır, siyah renkli gövde lensi doğal olarak gizlediği için yakından bakıldığında bile fark edilmez.",
            },
            {
                "question": "Standart duvar kasasına uyumlu mudur?",
                "answer": "Evet, standart sıva altı priz kasalarına birebir uyum sağlar.",
            },
            {
                "question": "Telefondan canlı izleme yapılabiliyor mu?",
                "answer": "Evet, WiFi üzerinden ücretsiz mobil uygulamayla dünyanın her yerinden canlı izleyebilirsiniz.",
            },
            {
                "question": "Kaç GB SD kart destekler?",
                "answer": "128 GB'a kadar microSD hafıza kartlarını destekler.",
            },
            {
                "question": "Garanti ve kargo koşulları nelerdir?",
                "answer": "24 ay Digi Güvenlik garantili olup ücretsiz ve gizli paketle gönderilir.",
            },
        ],
        "reviews": [
            {
                "id": "rev-428-1",
                "author": "Kaan R.",
                "city": "İstanbul",
                "rating": 5,
                "date": "27 Kasım 2026",
                "comment": "Ofisimizdeki tüm prizler siyah/antrasit olduğu için bunu aldık, sıfır sırıtma var.",
                "verified": True,
            },
            {
                "id": "rev-428-2",
                "author": "Bora T.",
                "city": "İzmir",
                "rating": 5,
                "date": "21 Kasım 2026",
                "comment": "Siyah zeminde lens kesinlikle belli olmuyor. Görüntü kalitesi çok net.",
                "verified": True,
            },
            {
                "id": "rev-428-3",
                "author": "Ebru N.",
                "city": "Ankara",
                "rating": 5,
                "date": "16 Kasım 2026",
                "comment": "220V kesintisiz çalışması ve 128 GB desteği çok iyi.",
                "verified": True,
            },
        ],
        "slide2_label": "SİYAH PRİZ WİFİ KAMERA",
        "slide2_features": [
            ("MAT SİYAH TASARIM", "Modern koyu dekorasyonlara %100 estetik uyum.", ORANGE),
            ("GÖRÜNMEZ LENS", "Siyah gövde üzerinde tamamen kaybolan mikro optik.", SKY),
            ("WİFİ CANLI İZLEME", "Mobil uygulamadan her yerden anlık sesli takip.", GREEN),
            ("128 GB SD DESTEĞİ", "Uzun süreli yerel arşiv ve döngüsel kayıt.", PURPLE),
            ("220V KESİNTİSİZ", "Şarj derdi olmadan duvar hattından 7/24 güç.", AMBER),
            ("FULL HD 1080P", "Net video kalitesi ve yüksek hassasiyetli ses.", ROSE),
        ],
        "slide3_pill": "MAT SİYAH WİFİ 1080P",
        "slide3_cards": [
            ("SİYAH KAMUFLAJ LENS", "Koyu yüzeyde sıfır iz bırakan mikro pinhole kamera."),
            ("220V SIVA ALTI GÜÇ", "Şebeke tesisatıyla 7/24 kesintisiz besleme."),
            ("128 GB & WİFİ P2P", "Hem yerel kart arşivi hem canlı telefon bağlantısı."),
        ],
        "slide4_steps": [
            ("KARTI TAK", "128 GB'a kadar microSD kartı cihaz yuvasına takın."),
            ("DUVARA MONTE ET", "220V bağlantıyı yapıp sıva altı kasaya yerleştirin."),
            ("CANLI İZLE", "WiFi eşleştirmesini yapıp telefondan takip edin."),
        ],
        "slide4_uses": [
            ("MODERN OFİS", "Antrasit ve siyah duvarlarda kusursuz uyum."),
            ("BUTİK & MAĞAZA", "Şık mekânlarda estetiği bozmayan kasa takibi."),
            ("YÖNETİCİ ODASI", "Kablo görünmeden kalıcı ve gizli güvenlik."),
            ("KONUT & SALON", "Koyu dekorasyonlu evlerde 7/24 koruma."),
        ],
    },
    {
        "id": 429,
        "sku": "DTX-1429",
        "slug": "220v-wifi-modul-gizli-kamera-full-hd",
        "name": "220V WiFi Modül Gizli Kamera Full HD",
        "category": "Wifi Gizli Kameralar",
        "categorySlug": "wifi-gizli-kameralar",
        "price": 2700,
        "oldPrice": 4050,
        "discountPercent": 33,
        "stock": 24,
        "rating": 4.9,
        "reviewCount": 43,
        "isBestseller": True,
        "isFeatured": True,
        "isSuperDeal": False,
        "sourceImages": [
            "https://i0.shbdn.com/photos/14/53/75/x5_1309145375mln.jpg",
            "https://i0.shbdn.com/photos/14/53/75/x5_1309145375e39.jpg",
            "https://i0.shbdn.com/photos/14/53/75/x5_130914537527y.jpg",
        ],
        "shortDescription": (
            "Özel projeler ve istediğiniz eşya/mobilya içine kolayca gizleyebilmeniz için üretilen "
            "220V WiFi Modül Gizli Kamera; şebeke elektriğiyle 7/24 kesintisiz çalışır, mobil "
            "uygulamadan canlı izleme, ses kaydı ve 128 GB SD kart desteği sunar."
        ),
        "highlights": [
            "İstediğiniz herhangi bir eşya, mobilya, pano veya cihaza uyarlanabilen modül tasarım",
            "220V elektrik hattına doğrudan bağlanarak pil bitme derdi olmadan 7/24 çalışma",
            "WiFi üzerinden mobil uygulamayla dünyanın her yerinden canlı sesli ve görüntülü izleme",
            "Full HD 1080P yüksek çözünürlüklü video ve dahili mikrofonla net ses kaydı",
            "128 GB'a kadar microSD hafıza kartı desteği ile haftalarca yerel depolama",
            "Esnek lens kablosu sayesinde dar boşluklardan yalnızca milimetrik kamera gözünü çıkarma",
        ],
        "specs": [
            {"label": "Form Faktörü", "value": "220V Özelleştirilebilir WiFi Kamera Modülü"},
            {"label": "Video Çözünürlüğü", "value": "Full HD 1080P Sesli Video"},
            {"label": "Bağlantı", "value": "WiFi P2P Canlı Uzaktan İzleme"},
            {"label": "Güç Beslemesi", "value": "220V Şebeke Elektriği (Kesintisiz)"},
            {"label": "Hafıza Desteği", "value": "128 GB'a Kadar microSD Kart"},
            {"label": "Ses Özelliği", "value": "Dahili Yüksek Hassasiyetli Mikrofon"},
            {"label": "Esneklik", "value": "Her Eşya / Elektrik Kutusu İçine Uygun"},
            {"label": "Garanti", "value": "24 Ay Digi Güvenlik Garantisi"},
        ],
        "seoTitle": "220V WiFi Modül Gizli Kamera Full HD Fiyatı | Digi Güvenlik",
        "seoDescription": (
            "Her eşya ve elektrik hattına uyarlanabilen, 220V kesintisiz çalışan, WiFi canlı izlemeli "
            "ve 128 GB SD kart destekli 220V WiFi Modül Gizli Kamera Digi Güvenlik'te."
        ),
        "seoKeywords": "220v wifi modül kamera, gizli modül kamera, kendin yap gizli kamera, 1080p 220v modül kamera",
        "seoSections": [
            {
                "title": "220V WiFi Modül Gizli Kamera ile Sınırsız Gizleme Özgürlüğü",
                "content": (
                    "220V WiFi Modül Gizli Kamera Full HD, hazır bir eşya formuna bağlı kalmadan "
                    "kamerayı kendi belirlediğiniz bir mobilyanın, elektrik panosunun, klimanın, "
                    "avizenin veya dekoratif kutunun içine yerleştirmek isteyen kullanıcılar için "
                    "tasarlanmıştır. İnce şerit kablo ucundaki mikro lensi küçük bir delikten dışarı "
                    "yönlendirip ana modülü arka kısımda tamamen gizleyebilirsiniz."
                ),
            },
            {
                "title": "220V Şebeke Beslemesiyle 7/24 Kesintisiz Çalışma",
                "content": (
                    "Modül üzerindeki 220V güç dönüştürücü sayesinde doğrudan şehir elektriğine "
                    "bağlanır. Pilli modüllerin aksine şarj etme veya pil değiştirme zahmeti olmadan "
                    "yıl boyunca aralıksız çalışır; böylece ulaşılamayan yüksek tavan veya pano içi "
                    "noktalarda dahi güvenle kullanılabilir."
                ),
            },
            {
                "title": "WiFi Canlı İzleme, Sesli Full HD Kayıt ve 128 GB SD Kart",
                "content": (
                    "WiFi modülünü ortamdaki kablosuz internete tanımladığınızda iOS veya Android "
                    "telefonunuzdan her an canlı yayına bağlanabilirsiniz. Full HD 1080P netliğinde "
                    "görüntü ve dahili mikrofonla ses kaydı alırken, 128 GB'a kadar microSD kart "
                    "desteği sayesinde geçmiş kayıtları da dilediğiniz zaman inceleyebilirsiniz."
                ),
            },
            {
                "title": "Özel Güvenlik Projeleri ve Teknik Uygulamalar İçin En Esnek Seçenek",
                "content": (
                    "Asma tavan araları, mağaza vitrinleri, makine daireleri, elektrik panoları veya "
                    "özel tasarım mobilyalar gibi standart kameraların uymadığı her alanda profesyonel "
                    "ve görünmez bir çözüm sunar."
                ),
            },
        ],
        "faqs": [
            {
                "question": "Bu modülü doğrudan 220V elektriğe bağlayabilir miyim?",
                "answer": "Evet, üzerinde 220V güç dönüştürücüsü hazır halde gelir; doğrudan 220V hatta bağlayabilirsiniz.",
            },
            {
                "question": "Telefondan canlı izleme ve ses dinleme var mı?",
                "answer": "Evet, WiFi üzerinden ücretsiz mobil uygulamayla hem canlı görüntü hem de ortam sesini alabilirsiniz.",
            },
            {
                "question": "Kaç GB hafıza kartı destekler?",
                "answer": "128 GB'a kadar microSD kartları sorunsuz destekler.",
            },
            {
                "question": "İnternet olmadan da kayıt yapar mı?",
                "answer": "Evet, WiFi olmayan ortamlarda bile içine takılan microSD karta sesli Full HD kayıt almaya devam eder.",
            },
            {
                "question": "Garanti ve teknik destek sağlanıyor mu?",
                "answer": "Evet, 24 ay Digi Güvenlik garantili olup telefon ve WhatsApp üzerinden ücretsiz teknik destek verilir.",
            },
        ],
        "reviews": [
            {
                "id": "rev-429-1",
                "author": "Salih Ö.",
                "city": "İstanbul",
                "rating": 5,
                "date": "28 Kasım 2026",
                "comment": "Asma tavan spotunun yanına gizledik, 220V hazır olması çok pratik. Görüntüsü net.",
                "verified": True,
            },
            {
                "id": "rev-429-2",
                "author": "Rıza K.",
                "city": "Bursa",
                "rating": 5,
                "date": "23 Kasım 2026",
                "comment": "İstediğim kutunun içine yerleştirdim, 128 GB kartla sorunsuz çalışıyor.",
                "verified": True,
            },
            {
                "id": "rev-429-3",
                "author": "Emin Y.",
                "city": "Ankara",
                "rating": 5,
                "date": "18 Kasım 2026",
                "comment": "Özel proje için en esnek ve uygun fiyatlı 220V WiFi modül kamera.",
                "verified": True,
            },
        ],
        "slide2_label": "220V WİFİ MODÜL KAMERA",
        "slide2_features": [
            ("220V DİREKT BESLEME", "Şebeke elektriğiyle şarj bitmeden 7/24 çalışma.", ORANGE),
            ("HER EŞYAYA UYUM", "Mobilya, pano veya kutu içine kolay gizleme.", SKY),
            ("WİFİ CANLI İZLEME", "Mobil uygulamadan her yerden anlık görüntü ve ses.", GREEN),
            ("128 GB SD DESTEĞİ", "Uzun süreli yerel arşiv ve döngüsel kayıt.", PURPLE),
            ("FULL HD 1080P", "Net video kalitesi ve dahili ortam mikrofonu.", AMBER),
            ("MİKRO ESNEK LENS", "Dar boşluklardan milimetrik lens çıkışı.", ROSE),
        ],
        "slide3_pill": "220V ÖZEL PROJE MODÜLÜ",
        "slide3_cards": [
            ("ESNEK MİKRO LENS", "Şerit kablo ucunda her yüzeye gizlenebilen 1080P göz."),
            ("220V GÜÇ MODÜLÜ", "Doğrudan şehir elektriğine bağlanan güvenli dönüştürücü."),
            ("WİFİ & 128 GB SD", "Hem canlı telefon izleme hem yerel hafıza kaydı."),
        ],
        "slide4_steps": [
            ("KARTI TAK", "128 GB'a kadar microSD kartı modül yuvasına takın."),
            ("220V & GİZLE", "İstediğiniz eşya veya alana gizleyip 220V gücü bağlayın."),
            ("CANLI İZLE", "WiFi üzerinden telefona bağlayıp 7/24 takip edin."),
        ],
        "slide4_uses": [
            ("ASMA TAVAN & AVİZE", "Aydınlatma aralarına görünmez tavan kamerası kurulumu."),
            ("ELEKTRİK PANOSU", "Teknik alanlarda 220V hattan doğrudan besleme."),
            ("MOBİLYA & DEKOR", "Kitaplık, saat veya kutu içine özel uyarlama."),
            ("DEPO & MAĞAZA", "Ulaşılamayan noktalarda kesintisiz 7/24 güvenlik."),
        ],
    },
]


def process_product_images(client: Any, text_model: str, p: Dict[str, Any]) -> Dict[str, Any]:
    """Bir ürün için kaynak görselleri indirir, 2 aşamalı stüdyo çekimiyle temizler ve 5 WebP slaytı üretir."""
    slug = p["slug"]
    src_urls: List[str] = p["sourceImages"]
    cache_dir = CLEAN_CACHE_DIR / slug
    cache_dir.mkdir(parents=True, exist_ok=True)

    # 2 farklı temiz stüdyo açısı üret (view_0: ana ön görünüm, view_1: detay/alternatif açı)
    cleaned_views: List[Image.Image] = []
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
    build_slide_3_detay(pick(2 if len(cleaned_views) > 2 else 1), p["name"], p["slide3_pill"], p["slide3_cards"], out_dir / "3-teknik-v2.webp")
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

    seo_sections = p["seoSections"] + make_common_tail_sections(p["name"], p["category"])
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
    all_items = list(PAGE1_PRODUCTS) + list(NEW_PRODUCTS_DATA)
    print(f"Toplam {len(all_items)} ürün (14 Sayfa-1 + 11 Sayfa-2..11) işlenecek... (text_model={text_model})")

    records_by_id: Dict[int, Dict[str, Any]] = {}
    errors: List[str] = []

    with ThreadPoolExecutor(max_workers=4) as pool:
        futs = {pool.submit(process_product_images, client, text_model, p): p for p in all_items}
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

    # Kategori sayılarını güncelle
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
