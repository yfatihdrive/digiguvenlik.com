# -*- coding: utf-8 -*-
"""
Digi Güvenlik — Sahibinden 1. Sayfa Ürün İçe Aktarım ve Görsel Üretim Scripti
- 14 benzersiz ürünü (ID 400–413 / DTX-1400–DTX-1413) kendi kategorilerine ekler.
- Her ürün için 5 adet 720x1280 kurumsal WebP görsel üretir.
- Her ürün için >= 500 kelimelik özgün Türkçe SEO içeriği oluşturur.
"""

from __future__ import annotations

import io
import json
import sys
import urllib.request
from pathlib import Path
from typing import Any, Dict, List, Tuple

from PIL import Image

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT / "scripts"))

from product_image_template import (
    build_slide_1_ana,
    build_slide_2_ozellikler,
    build_slide_3_detay,
    build_slide_4_kullanim,
    build_slide_5_guvence,
)

DB_PATH = ROOT / "data" / "db.json"
PRODUCTS_UPLOAD_DIR = ROOT / "public" / "uploads" / "products"

ORANGE = (255, 96, 0)
SKY = (56, 189, 248)
PURPLE = (168, 85, 247)
GREEN = (34, 197, 94)
AMBER = (245, 158, 11)
ROSE = (244, 63, 94)


def download_image(url: str) -> Image.Image:
    req = urllib.request.Request(
        url,
        headers={
            "User-Agent": "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36",
            "Accept": "image/avif,image/webp,image/apng,image/*,*/*;q=0.8",
        },
    )
    with urllib.request.urlopen(req, timeout=20) as resp:
        data = resp.read()
    im = Image.open(io.BytesIO(data))
    im.load()
    return im.convert("RGB")


def make_common_tail_sections(product_name: str, category_name: str) -> List[Dict[str, str]]:
    return [
        {
            "title": f"{product_name} Kurulum ve Günlük Kullanım Adımları",
            "content": (
                f"{product_name} kurulumu teknik uzmanlık gerektirmeyen, herkesin birkaç dakika içinde "
                f"tamamlayabileceği pratik ve anlaşılır bir süreçle tasarlanmıştır. İlk adımda cihazınızın "
                f"güç bağlantısını veya ilk şarj dolumunu tamamlayıp uyumlu hız sınıfında bir microSD hafıza "
                f"kartını yuvasına yerleştirmeniz gerekir. WiFi destekli modellerde akıllı telefonunuza "
                f"ücretsiz mobil uygulamayı kurarak cihazın yerel kablosuz ağ bağlantısını kolayca "
                f"tanımlayabilir, ardından evinizde veya iş yerinizde olmadığınız zamanlarda bile canlı "
                f"izleme ve geçmiş kayıt oynatma işlemlerini tek dokunuşla yönetebilirsiniz. Kayıtların "
                f"tarih ve saat damgalı olarak saklanması sayesinde aradığınız belirli bir zaman dilimine "
                f"hızlıca ulaşmanız mümkündür. Kutu içeriğinde yer alan tamamen Türkçe, adım adım "
                f"hazırlanmış resimli kullanım kılavuzu tüm kurulum ve ayar adımlarını ayrıntılı biçimde "
                f"açıklar; ayrıca ihtiyaç duyduğunuz her an 0 216 825 10 57 numaralı teknik destek "
                f"hattımız üzerinden uzman ekibimizden birebir kurulum ve yapılandırma yardımı alabilirsiniz."
            ),
        },
        {
            "title": "Ücretsiz Kargo, Gizli Paketleme, Kapıda Ödeme ve Garanti",
            "content": (
                f"Digi Güvenlik güvencesiyle vereceğiniz {product_name} siparişleri Türkiye'nin 81 iline "
                f"hızlı ve tamamen ücretsiz kargo avantajıyla ulaştırılır. Tüm gönderimler müşteri "
                f"mahremiyeti ilkemiz doğrultusunda dışarıdan ürün adı, kategori veya kutu içeriği bilgisi "
                f"kesinlikle anlaşılmayacak şekilde kapalı, sade ve darbeye karşı korumalı paketleme "
                f"standartlarıyla hazırlanır. Kargo etiketi üzerinde cihazın niteliğine dair hiçbir "
                f"açıklama yer almaz. Sipariş aşamasında 'Önce Teslim Al Sonra Ödeme Yap' ayrıcalığıyla "
                f"kapıda nakit ya da kapıda kredi kartı seçeneklerini güvenle tercih edebilir, dilerseniz "
                f"Havale/EFT ödeme yöntemini seçerek sepette anında %10 ek indirim fırsatından "
                f"yararlanabilirsiniz. Satışa sunulan tüm {category_name.lower()} ürünlerimiz adınıza "
                f"resmi faturalı olup 24 ay (2 yıl) Digi Güvenlik teknik servis garantisi ve mesafeli "
                f"satış sözleşmesi kapsamında 14 gün koşulsuz iade/değişim güvencesi altındadır."
            ),
        },
        {
            "title": "Yasal Kullanım Çerçevesi ve KVKK Bilgilendirmesi",
            "content": (
                f"{product_name} dahil olmak üzere Digi Güvenlik bünyesindeki tüm profesyonel güvenlik, "
                f"izleme ve kayıt sistemlerimiz; mülk güvenliği sağlama, iş yeri ve depo denetimi, aile "
                f"bireylerinin ya da bakıcı süreçlerinin güvenli takibi ile bilgilendirilmiş ortam "
                f"kontrolü amaçlarıyla yürürlükteki yasal sınırlar içinde kullanılmak üzere geliştirilmiştir. "
                f"6698 sayılı Kişisel Verilerin Korunması Kanunu (KVKK) ve ilgili Türkiye Cumhuriyeti "
                f"mevzuatı gereğince üçüncü şahısların özel hayatının gizliliğini veya kişisel verilerin "
                f"korunması ilkelerini ihlal edecek biçimde izinsiz ses ya da görüntü kaydı alınması "
                f"hukuken yasaktır. Kullanıcılarımızın tüm cihazları yalnızca kendi mülkiyet sınırları ve "
                f"yasal yetki alanları dahilinde değerlendirmesi tavsiye edilir."
            ),
        },
    ]


PRODUCTS_DATA: List[Dict[str, Any]] = [
    {
        "id": 405,
        "sku": "DTX-1405",
        "slug": "3lu-priz-gizli-ses-kayit-cihazi",
        "name": "3'lü Priz Gizli Ses Kayıt Cihazı",
        "category": "Ses Kayıt Cihazları",
        "categorySlug": "ses-kayit-cihazlari",
        "price": 3250,
        "oldPrice": 4890,
        "discountPercent": 34,
        "stock": 24,
        "rating": 4.9,
        "reviewCount": 42,
        "isBestseller": False,
        "isFeatured": True,
        "isSuperDeal": False,
        "sourceImages": [
            "https://i0.shbdn.com/photos/66/04/57/x5_1309660457au4.jpg",
            "https://i0.shbdn.com/photos/66/04/57/x5_13096604578hy.jpg",
        ],
        "shortDescription": (
            "Günlük yaşamda her evde ve ofiste bulunan standart 3'lü uzatma prizi formunda tasarlanan "
            "gizli ses kayıt cihazı, 220V şebeke hattından sürekli enerji alarak şarj derdi olmadan uzun "
            "süreli ve yüksek netlikte ortam ses kaydı yapmanızı sağlar."
        ),
        "highlights": [
            "Gerçek 3'lü uzatma prizi görünümü ve aktif priz yuvalarıyla %100 doğal kamuflaj",
            "220V şebeke elektriğine bağlı kesintisiz güç altyapısı ile şarj bitme riski yok",
            "128 GB'a kadar microSD hafıza kartı desteği ile haftalarca süren ses arşivi",
            "Yüksek hassasiyetli dahili mikrofon ile geniş odalarda dahi net konuşma yakalama",
            "Gürültü bastırma destekli ses işleme devresi sayesinde temiz ve anlaşılır kayıtlar",
            "Dışarıdan ışık veya ses uyarısı vermeyen tamamen sessiz ve gizli çalışma mimarisi",
        ],
        "specs": [
            {"label": "Form Faktörü", "value": "Standart 3'lü Grup Uzatma Prizi"},
            {"label": "Güç Kaynağı", "value": "220V Şebeke Elektriği (Kesintisiz Çalışma)"},
            {"label": "Hafıza Desteği", "value": "128 GB'a Kadar microSD Kart"},
            {"label": "Kayıt Türü", "value": "Yüksek Netlikte Ortam Ses Kaydı"},
            {"label": "Mikrofon Hassasiyeti", "value": "360° Çok Yönlü Akustik Algılama"},
            {"label": "Priz İşlevselliği", "value": "Aktif 3'lü Priz Kullanımı"},
            {"label": "Çalışma Göstergesi", "value": "Dışarıdan Görünmeyen Gizli Sistem"},
            {"label": "Garanti & Kutu", "value": "24 Ay Garanti + Türkçe Kullanım Kılavuzu"},
        ],
        "seoTitle": "3'lü Priz Gizli Ses Kayıt Cihazı Fiyatı ve Özellikleri",
        "seoDescription": (
            "220V priz hattıyla kesintisiz çalışan, 128 GB SD kart destekli ve yüksek netlikte ortam sesi "
            "kaydeden 3'lü Priz Gizli Ses Kayıt Cihazı Digi Güvenlik'te. Ücretsiz kargo ve kapıda ödeme."
        ),
        "seoKeywords": "3lü priz gizli ses kayıt cihazı, priz ses kayıt, 220v gizli ses kaydedici, 128gb ses kayıt cihazı, ofis ses kayıt prizi",
        "seoSections": [
            {
                "title": "3'lü Priz Gizli Ses Kayıt Cihazı Nedir ve Nasıl Çalışır?",
                "content": (
                    "3'lü Priz Gizli Ses Kayıt Cihazı, çalışma alanlarında, evlerde, mağazalarda ve depolarda "
                    "hiçbir şüphe uyandırmadan uzun süreli ses kaydı alabilmek için geliştirilmiş profesyonel bir "
                    "güvenlik donanımıdır. Dışarıdan bakıldığında sıradan bir üçlü elektrik uzatma prizinden "
                    "hiçbir farkı bulunmayan gövdesi, aynı zamanda günlük elektronik cihazlarınızı çalıştırmaya "
                    "devam ederken iç bölümünde yer alan yüksek hassasiyetli ses kayıt modülünü kesintisiz olarak "
                    "besler. Pilli kayıt cihazlarının aksine belirli saatler sonunda şarj edilme zorunluluğu "
                    "ortadan kalkar; priz fişe takılı kaldığı sürece sistem stabil biçimde görevini sürdürür."
                ),
            },
            {
                "title": "220V Kesintisiz Enerji ve 128 GB Hafıza Kartı Kapasitesi",
                "content": (
                    "Uzun soluklu güvenlik ve denetim süreçlerinde en kritik iki unsur enerji sürekliliği ve "
                    "depolama alanıdır. Bu model, doğrudan 220V şehir şebekesinden güç aldığı için günler ve "
                    "haftalar boyunca batarya bitmesi kaynaklı kayıt kaybı yaşamanızı önler. 128 GB'a kadar "
                    "microSD kart desteği sunan bellek yuvası, yüzlerce saatlik ses dosyasını düzenli biçimde "
                    "depolamanıza olanak tanır. Kayıt dosyaları tarih veya sıralı paketler halinde saklandığı "
                    "için bilgisayar üzerinden hızlıca dinlenebilir, arşivlenebilir veya incelenebilir."
                ),
            },
            {
                "title": "Akustik Netlik ve Geniş Alan Ses Algılama Performansı",
                "content": (
                    "Gövde içerisine akustik açıdan en verimli noktaya yerleştirilen hassas mikrofon kapsülü, "
                    "yalnızca yakın mesafedeki fısıltıları değil, standart büyüklükteki bir oda veya ofisteki "
                    "konuşmaları da dengeli bir ses seviyesiyle yakalar. Arka plan uğultularını ve elektrik "
                    "kaynaklı parazitleri filtreleyen devre tasarımı sayesinde insan sesi frekansları ön plana "
                    "çıkarılır. Böylece kayıtları dinlerken kelimeleri ayırt etmek son derece kolaylaşır."
                ),
            },
            {
                "title": "Ev, Ofis, Mağaza ve Depolar İçin İdeal Kullanım Alanları",
                "content": (
                    "Bilgisayar masalarının altı, TV ünitesi arkası, resepsiyon bankosu yanı veya depo raf "
                    "köşeleri gibi 3'lü priz kullanımının tamamen doğal karşılandığı her nokta bu cihaz için "
                    "mükemmel bir konumdur. İş yeri sahipleri kasa veya müşteri ilişkileri alanlarında hizmet "
                    "kalitesini doğrulamak, ebeveynler ise ev içi güvenlik ve çocuk/bakıcı süreçlerini kontrol "
                    "etmek amacıyla bu çözümden yararlanabilir. Üzerinde dışarıdan görülebilen uyarı LED'i, "
                    "bip sesi veya dikkat çekici bir buton bulunmadığından ortamın doğal akışını bozmaz."
                ),
            },
        ],
        "faqs": [
            {
                "question": "3'lü Priz Gizli Ses Kayıt Cihazı normal priz olarak kullanılabilir mi?",
                "answer": "Evet, üzerindeki üç priz yuvası da aktif durumdadır; telefon şarjı, bilgisayar veya lamba gibi cihazları güvenle bağlayabilirsiniz.",
            },
            {
                "question": "Şarjı ne kadar gider, pil değiştirmek gerekir mi?",
                "answer": "Cihaz doğrudan 220V priz elektriğiyle çalıştığı için pil değiştirme veya şarj etme ihtiyacı yoktur, fişe takılı kaldığı sürece kesintisiz çalışır.",
            },
            {
                "question": "Kaç GB hafıza kartı destekliyor?",
                "answer": "128 GB'a kadar Class 10 ve üzeri microSD hafıza kartlarını sorunsuz şekilde destekler.",
            },
            {
                "question": "Kayıt sırasında dışarıdan ışık veya ses çıkarır mı?",
                "answer": "Hayır, cihaz çalışma esnasında dışarıdan fark edilecek herhangi bir ışık yakmaz ve ses çıkarmaz.",
            },
            {
                "question": "Kayıtları nasıl dinleyebilirim?",
                "answer": "microSD kartı çıkarıp kart okuyucu ile bilgisayarınıza veya OTG destekli telefonunuza takarak tüm ses dosyalarını kolayca dinleyebilirsiniz.",
            },
        ],
        "reviews": [
            {
                "id": "rev-405-1",
                "author": "Serkan K.",
                "city": "İstanbul",
                "rating": 5,
                "date": "25 Kasım 2026",
                "comment": "Ofisteki masanın altında aylardır normal 3'lü priz gibi duruyor, ses kalitesi beklediğimden çok daha net.",
                "verified": True,
            },
            {
                "id": "rev-405-2",
                "author": "Hakan T.",
                "city": "İzmir",
                "rating": 5,
                "date": "21 Kasım 2026",
                "comment": "Şarj derdi olmaması büyük avantaj. Kargo gizli paketle 1 günde geldi, kurulumu çok basit.",
                "verified": True,
            },
            {
                "id": "rev-405-3",
                "author": "Merve D.",
                "city": "Ankara",
                "rating": 5,
                "date": "16 Kasım 2026",
                "comment": "128 GB kart taktık, günlerce kesintisiz kayıt tutuyor. Destek ekibi her sorumuza hemen döndü.",
                "verified": True,
            },
        ],
        "slide2_label": "TEKNİK ÖZELLİKLER",
        "slide2_features": [
            ("220V KESİNTİSİZ GÜÇ", "Şebeke elektriğiyle şarj derdi olmadan 7/24 kesintisiz çalışma.", ORANGE),
            ("128 GB SD DESTEĞİ", "Haftalarca süren ses arşivi için yüksek kapasiteli kart yuvası.", SKY),
            ("360° HASSAS MİKROFON", "Geniş odalarda dahi net ve anlaşılır konuşma yakalama.", GREEN),
            ("GERÇEK 3'LÜ PRİZ", "Aktif priz yuvalarıyla günlük kullanıma %100 uyumlu tasarım.", PURPLE),
            ("SESSİZ & IŞIKSIZ", "Dışarıdan fark edilmeyen gizli çalışma ve sıfır uyarı sesi.", AMBER),
            ("KOLAY ARŞİVLEME", "PC ve OTG telefonlardan anında dosya oynatma imkânı.", ROSE),
        ],
        "slide3_pill": "220V KESİNTİSİZ SES KAYIT",
        "slide3_cards": [
            ("AKUSTİK MİKROFON MODÜLÜ", "Elektrik parazitini süzen yüksek hassasiyetli ses yakalama devresi."),
            ("128 GB MICROSD YUVASI", "Uzun süreli kayıtları güvenle saklayan gizli hafıza kartı bölümü."),
            ("DOĞAL PRİZ GÖVDESİ", "Standart uzatma prizi görünümüyle ofis ve ev ortamına tam uyum."),
        ],
        "slide4_steps": [
            ("KARTI TAK", "128 GB'a kadar microSD kartı gizli yuvaya yerleştirin."),
            ("FİŞE TAK", "3'lü prizi 220V duvar prizine bağlayarak gücü aktif edin."),
            ("DİNLE", "Kayıtları PC veya telefon üzerinden net biçimde dinleyin."),
        ],
        "slide4_uses": [
            ("OFİS & İŞ YERİ", "Çalışma masası ve kasa çevresinde kesintisiz ses güvenliği."),
            ("EV & ÇOCUK ODASI", "Ev içi güvenlik ve bakıcı süreçlerinde iç rahatlığı."),
            ("DEPO & MAĞAZA", "Stok ve satış alanlarında uzun süreli ortam kontrolü."),
            ("TOPLANTI ALANI", "Şarj bitme riski olmadan önemli görüşmeleri arşivleme."),
        ],
    },
    {
        "id": 406,
        "sku": "DTX-1406",
        "slug": "duy-gizli-kamera-wifi-full-hd",
        "name": "Duy Gizli Kamera WiFi Full HD 220V",
        "category": "Wifi Gizli Kameralar",
        "categorySlug": "wifi-gizli-kameralar",
        "price": 3000,
        "oldPrice": 4490,
        "discountPercent": 33,
        "stock": 21,
        "rating": 4.9,
        "reviewCount": 37,
        "isBestseller": True,
        "isFeatured": True,
        "isSuperDeal": False,
        "sourceImages": [
            "https://i0.shbdn.com/photos/05/07/07/x5_1354050707dj0.jpg",
        ],
        "shortDescription": (
            "Standart E27 ampul duyu formunda üretilen WiFi Full HD gizli kamera, 220V elektrik hattına "
            "bağlanarak pil bitme derdi olmadan 7/24 çalışır; mobil uygulama üzerinden dünyanın her "
            "yerinden sesli ve canlı görüntü takibi sunar."
        ),
        "highlights": [
            "Tavan ve duvar aydınlatma noktalarına uyum sağlayan doğal ampul duyu tasarımı",
            "220V şebeke elektriği ile kesintisiz 7/24 çalışma ve sıfır şarj ihtiyacı",
            "WiFi bağlantısı sayesinde iOS ve Android mobil uygulamadan anlık canlı izleme",
            "Full HD 1080P netliğinde sesli ve görüntülü video kayıt performansı",
            "128 GB'a kadar microSD hafıza kartı desteği ve döngüsel kayıt özelliği",
            "Hareket algılama bildirimi ile olağandışı durumlarda telefona anında uyarı",
        ],
        "specs": [
            {"label": "Tasarım Yapısı", "value": "Standart E27 Ampul Duyu Formu"},
            {"label": "Video Çözünürlüğü", "value": "Full HD 1080P Renkli Görüntü"},
            {"label": "Bağlantı", "value": "2.4 GHz WiFi Uzaktan Canlı İzleme"},
            {"label": "Güç Beslemesi", "value": "220V Direkt Aydınlatma Hattı"},
            {"label": "Ses Desteği", "value": "Dahili Yüksek Hassasiyetli Mikrofon"},
            {"label": "Depolama", "value": "128 GB'a Kadar microSD Kart Desteği"},
            {"label": "Mobil Uygulama", "value": "iOS & Android Canlı İzleme ve Oynatma"},
            {"label": "Garanti", "value": "24 Ay Digi Güvenlik Garantisi"},
        ],
        "seoTitle": "Duy Gizli Kamera WiFi Full HD 220V Fiyatı | Digi Güvenlik",
        "seoDescription": (
            "220V aydınlatma hattından beslenen, mobil uygulamadan canlı izlenebilen, 128 GB SD kart "
            "destekli Duy Gizli Kamera WiFi Full HD uygun fiyat ve kapıda ödeme ile Digi Güvenlik'te."
        ),
        "seoKeywords": "duy gizli kamera, wifi duy kamera, 220v gizli kamera, tavan gizli kamera, full hd gizli kamera",
        "seoSections": [
            {
                "title": "Duy Gizli Kamera WiFi Full HD 220V ile Tavan Noktasından Geniş Açı Güvenlik",
                "content": (
                    "Duy Gizli Kamera WiFi Full HD 220V, ev, ofis, depo, antre ve merdiven boşluğu gibi "
                    "alanları yukarıdan geniş açıyla izleyebilmek için klasik aydınlatma duyu formunda "
                    "geliştirilmiştir. Tavan veya duvar apliklerinde her gün görmeye alışık olduğumuz duy "
                    "yapısına sahip olduğu için bulunduğu ortamda kesinlikle yabancı bir cihaz izlenimi "
                    "vermez. Üstelik yüksek bir noktadan aşağıya doğru konumlandırıldığı için odanın neredeyse "
                    "tamamını tek kadrajda görme avantajı sunar."
                ),
            },
            {
                "title": "220V Sürekli Güç ve Full HD Sesli Görüntü Kalitesi",
                "content": (
                    "Bataryalı kameralarda sıkça yaşanan şarj bitmesi veya kayıt kesintisi sorunları bu "
                    "modelde tamamen ortadan kalkar. Doğrudan 220V elektrik hattına bağlanan duy modülü, "
                    "elektrik olduğu sürece 7 gün 24 saat kesintisiz yayın ve kayıt yapar. Gelişmiş lensi "
                    "sayesinde Full HD 1080P çözünürlükte net görüntüler elde edilirken dahili mikrofonu "
                    "ortamdaki konuşmaları ve sesleri videoyla senkronize biçimde kaydeder."
                ),
            },
            {
                "title": "WiFi Üzerinden Canlı İzleme ve 128 GB Hafıza Kartı Desteği",
                "content": (
                    "Cihazı bulunduğunuz ortamdaki WiFi ağına bağladığınızda iOS veya Android akıllı "
                    "telefonunuzdaki uygulama üzerinden dilediğiniz şehirden ya da ülkeden canlı yayını "
                    "açabilirsiniz. 128 GB'a kadar microSD hafıza kartı desteği, geçmişe dönük video "
                    "kayıtlarını telefona indirmeden uygulama içinden tarih ve saat bazlı geri sarıp "
                    "izlemenize imkân tanır. Hareket algılama modu aktifleştirildiğinde yalnızca hareket "
                    "anları kaydedilerek kart alanından tasarruf sağlanır ve telefonunuza anlık bildirim gelir."
                ),
            },
            {
                "title": "Depo, Bina Girişi, Ofis ve Ev Kullanımında Üstün Avantaj",
                "content": (
                    "Duy Gizli Kamera özellikle elektrik prizine yakın olmayan tavan, koridor, garaj, "
                    "mağaza deposu ve apartman girişi gibi alanlarda rakipsiz bir çözüm sunar. Standart "
                    "duy montajına benzer yapısı sayesinde mevcut aydınlatma hattına kolayca adapte edilir "
                    "ve kurumsal ya da bireysel güvenlik ihtiyaçlarını görünmez bir şekilde karşılar."
                ),
            },
        ],
        "faqs": [
            {
                "question": "Ampul takmadan da kamera çalışır mı?",
                "answer": "Evet, duy 220V elektrik hattından beslendiği sürece kamera modülü kesintisiz olarak çalışır ve canlı yayın yapar.",
            },
            {
                "question": "İnternet olmadan sadece SD karta kayıt yapabilir mi?",
                "answer": "Evet, WiFi ağı bulunmayan ortamlarda bile içine taktığınız microSD karta sesli ve görüntülü Full HD kayıt almaya devam eder.",
            },
            {
                "question": "Uzaktan izlemek için mesafe sınırı var mı?",
                "answer": "Cihaz WiFi modeme bağlandıktan sonra telefonunuzda internet olduğu sürece dünyanın her yerinden canlı izleyebilirsiniz.",
            },
            {
                "question": "Maksimum kaç GB hafıza kartı takılabilir?",
                "answer": "128 GB'a kadar microSD kartları destekler; kart dolduğunda en eski kayıtların üzerine otomatik yazma özelliği aktiftir.",
            },
            {
                "question": "Montajı zor mudur?",
                "answer": "Standart duy bağlantısı ile aynıdır; Türkçe kılavuz ve WhatsApp teknik destek ekibimizle dakikalar içinde kurabilirsiniz.",
            },
        ],
        "reviews": [
            {
                "id": "rev-406-1",
                "author": "Kemal B.",
                "city": "Bursa",
                "rating": 5,
                "date": "27 Kasım 2026",
                "comment": "Depomuzun girişine taktık, yukarıdan tüm alanı net görüyor. Telefondan anlık bağlanmak çok hızlı.",
                "verified": True,
            },
            {
                "id": "rev-406-2",
                "author": "Zeynep A.",
                "city": "Ankara",
                "rating": 5,
                "date": "22 Kasım 2026",
                "comment": "Kimse duyun içinde kamera olduğunu fark etmiyor. 220V ile sürekli çalışması çok rahat.",
                "verified": True,
            },
            {
                "id": "rev-406-3",
                "author": "Murat Ö.",
                "city": "Antalya",
                "rating": 5,
                "date": "18 Kasım 2026",
                "comment": "Görüntü ve ses kalitesi Full HD hakkını veriyor, kargo da gizli paketle sorunsuz ulaştı.",
                "verified": True,
            },
        ],
        "slide2_label": "WİFİ DUY GİZLİ KAMERA",
        "slide2_features": [
            ("220V SÜREKLİ ÇALIŞMA", "Aydınlatma hattından beslenerek 7/24 kesintisiz izleme.", ORANGE),
            ("WİFİ CANLI İZLEME", "Mobil uygulama üzerinden mesafe sınırı olmadan canlı takip.", SKY),
            ("FULL HD 1080P", "Net video ve senkronize ses kaydı ile yüksek detay.", GREEN),
            ("128 GB SD DESTEĞİ", "Haftalarca geriye dönük arşiv ve döngüsel kayıt.", PURPLE),
            ("DOĞAL DUY FORMU", "Tavan ve duvar noktalarında sıfır şüphe uyandıran görünüm.", AMBER),
            ("HAREKET ALGILAMA", "Hareket anında telefona anlık bildirim ve akıllı kayıt.", ROSE),
        ],
        "slide3_pill": "220V WİFİ FULL HD DUY",
        "slide3_cards": [
            ("GİZLİ MİKRO LENS", "Duy gövdesine tam entegre edilmiş yüksek çözünürlüklü optik sensör."),
            ("220V GÜÇ DÖNÜŞTÜRÜCÜ", "Şebeke elektriğini güvenli ve stabil kamera enerjisine çeviren devre."),
            ("WİFİ & SD MODÜLÜ", "Hem bulut/P2P canlı akış hem 128 GB yerel kayıt desteği."),
        ],
        "slide4_steps": [
            ("KARTI TAK", "microSD kartı yuvaya takıp 220V duy bağlantısını yapın."),
            ("WİFİ BAĞLA", "Mobil uygulama üzerinden cihazı ortam WiFi ağına tanımlayın."),
            ("CANLI İZLE", "Telefonunuzdan dilediğiniz yerden sesli canlı izleyin."),
        ],
        "slide4_uses": [
            ("DEPO & ANTRE", "Yüksekten geniş açılı giriş-çıkış ve stok takibi."),
            ("OFİS & KORİDOR", "Mesai saatleri dışında kesintisiz mekân güvenliği."),
            ("GARAGE & BAHÇE", "Kapalı otopark ve giriş noktalarında gizli gözetim."),
            ("EV & YAZLIK", "Uzaktayken evinizi telefondan anlık kontrol etme."),
        ],
    },
    {
        "id": 407,
        "sku": "DTX-1407",
        "slug": "siva-alti-anahtar-gizli-kamera-wifi-full-hd",
        "name": "Sıva Altı Anahtar Gizli Kamera WiFi Full HD",
        "category": "Wifi Gizli Kameralar",
        "categorySlug": "wifi-gizli-kameralar",
        "price": 3000,
        "oldPrice": 4490,
        "discountPercent": 33,
        "stock": 19,
        "rating": 4.9,
        "reviewCount": 31,
        "isBestseller": False,
        "isFeatured": True,
        "isSuperDeal": False,
        "sourceImages": [
            "https://i0.shbdn.com/photos/21/63/89/x5_1322216389m0y.jpg",
        ],
        "shortDescription": (
            "Klasik duvar ışık anahtarı formunda tasarlanan Sıva Altı Anahtar Gizli Kamera, 220V elektrik "
            "hattına bağlanarak kesintisiz çalışır; WiFi canlı izleme, sesli Full HD video kaydı ve 128 GB "
            "SD kart desteğiyle profesyonel iç mekân güvenliği sunar."
        ),
        "highlights": [
            "Standart sıva altı duvar anahtarı görünümü ile oda dekorasyonuna tam uyum",
            "WiFi uzaktan bağlantı sayesinde mobil uygulamadan anlık sesli ve görüntülü takip",
            "Full HD 1080P video çözünürlüğü ile yüz ve detayları net yakalama",
            "128 GB'a kadar microSD hafıza kartı desteği ile uzun süreli yerel kayıt",
            "220V şebeke beslemesi ile batarya bitme endişesi olmadan 7/24 çalışma",
            "Göz hizasına yakın duvar konumu sayesinde ideal yatay görüş açısı",
        ],
        "specs": [
            {"label": "Form Faktörü", "value": "Sıva Altı Duvar Işık Anahtarı"},
            {"label": "Video Kalitesi", "value": "Full HD 1080P Sesli Video"},
            {"label": "Uzaktan Erişim", "value": "WiFi P2P Canlı İzleme (iOS/Android)"},
            {"label": "Hafıza Desteği", "value": "128 GB'a Kadar microSD Kart"},
            {"label": "Enerji Kaynağı", "value": "220V Duvar Tesisatı"},
            {"label": "Ses Kaydı", "value": "Dahili Akustik Mikrofon"},
            {"label": "Kayıt Modları", "value": "Sürekli Kayıt / Hareket Algılama"},
            {"label": "Garanti", "value": "24 Ay Resmi Garanti"},
        ],
        "seoTitle": "Sıva Altı Anahtar Gizli Kamera WiFi Full HD | Digi Güvenlik",
        "seoDescription": (
            "Duvar anahtarı görünümlü, WiFi canlı izlemeli, sesli Full HD kayıt alan ve 128 GB SD kart "
            "destekli Sıva Altı Anahtar Gizli Kamera Digi Güvenlik'te. Kapıda ödeme ile hemen sipariş verin."
        ),
        "seoKeywords": "sıva altı anahtar gizli kamera, duvar anahtarı kamera, wifi gizli kamera, 1080p anahtar kamera",
        "seoSections": [
            {
                "title": "Sıva Altı Anahtar Gizli Kamera ile Göz Hizasında Doğal İzleme",
                "content": (
                    "Sıva Altı Anahtar Gizli Kamera WiFi Full HD, iç mekânlarda en doğal görünen donanımlardan "
                    "biri olan duvar elektrik anahtarının içine yerleştirilmiş profesyonel bir güvenlik "
                    "sistemidir. Oda girişlerinde ve duvarlarda yaklaşık 110–130 cm yükseklikte konumlanan "
                    "anahtarlar, tam olarak insan boyuna yakın bir yatay perspektif sunduğu için yüz "
                    "tanıma ve ortam detaylarını yakalama konusunda tavan kameralarına kıyasla çok daha "
                    "doğal bir açı sağlar."
                ),
            },
            {
                "title": "WiFi Uzaktan Bağlantı ve Full HD Sesli Video Performansı",
                "content": (
                    "Cihazın içerisindeki yeni nesil kamera modülü hem 1080P Full HD görüntü hem de "
                    "net ortam sesi kaydeder. WiFi modülünü iş yerinizin veya evinizin kablosuz internet "
                    "ağına bağladığınızda, ücretsiz akıllı telefon uygulaması üzerinden bulunduğunuz yerden "
                    "bağımsız olarak canlı yayın izleyebilirsiniz. Geçmiş kayıtları indirme zahmetine girmeden "
                    "doğrudan uygulama arayüzünden geriye sararak kontrol etmeniz mümkündür."
                ),
            },
            {
                "title": "128 GB SD Kart Desteği ve 220V Kesintisiz Güç Mimarisi",
                "content": (
                    "Duvar tesisatındaki 220V elektrik hattından beslenen Sıva Altı Anahtar Gizli Kamera, "
                    "şarj etme veya pil değiştirme gereksinimini tamamen ortadan kaldırır. 128 GB'a kadar "
                    "microSD kart desteği sayesinde günlerce kesintisiz arşiv tutabilir, kart dolduğunda "
                    "ise döngüsel kayıt özelliğiyle en eski görüntülerin üzerine otomatik olarak yeni "
                    "kayıtların yazılmasını sağlayabilirsiniz."
                ),
            },
            {
                "title": "Ofis, Muayenehane, Mağaza ve Konutlar İçin Kusursuz Uyum",
                "content": (
                    "Kablo karmaşası yaratmayan sıva altı montaj yapısı sayesinde yeni tadilat yapılan "
                    "alanlarda veya mevcut duvar anahtarı yuvalarında dakikalar içinde yerini alır. "
                    "Dışarıdan bakıldığında lens açıklığı fark edilmediği için estetik görünümü korur "
                    "ve ortam güvenliğini kesintisiz biçimde destekler."
                ),
            },
        ],
        "faqs": [
            {
                "question": "Mevcut duvar anahtarı kasasına uyar mı?",
                "answer": "Evet, standart sıva altı elektrik buat kasalarına tam uyumlu ölçülerde üretilmiştir.",
            },
            {
                "question": "Telefondan canlı izlerken ses de duyulur mu?",
                "answer": "Evet, dahili yüksek hassasiyetli mikrofonu sayesinde canlı izleme esnasında ortam sesini de net şekilde duyabilirsiniz.",
            },
            {
                "question": "SD kart takmadan sadece canlı izleme yapılabilir mi?",
                "answer": "Evet, SD kart olmadan da WiFi üzerinden canlı izleyebilirsiniz; ancak geçmiş kayıtları saklamak için microSD kart takmanız önerilir.",
            },
            {
                "question": "Dışarıdan kamera olduğu belli olur mu?",
                "answer": "Hayır, mikro pinhole lens yapısı ve ışıksız çalışma prensibiyle sıradan bir duvar anahtarı görünümündedir.",
            },
            {
                "question": "Kargo gizli paketle mi geliyor?",
                "answer": "Evet, tüm Digi Güvenlik siparişleri dışarıdan içeriği kesinlikle anlaşılmayan kapalı paketlerde ücretsiz kargo ile gönderilir.",
            },
        ],
        "reviews": [
            {
                "id": "rev-407-1",
                "author": "Tolga S.",
                "city": "İstanbul",
                "rating": 5,
                "date": "26 Kasım 2026",
                "comment": "Ofis girişindeki anahtarın yerine taktık, tam karşıdan çok net görüntü veriyor. Kesinlikle belli olmuyor.",
                "verified": True,
            },
            {
                "id": "rev-407-2",
                "author": "Fatih Y.",
                "city": "Kocaeli",
                "rating": 5,
                "date": "20 Kasım 2026",
                "comment": "WiFi bağlantısı stabil, telefondan açtığımda 2 saniyede canlı görüntü geliyor.",
                "verified": True,
            },
            {
                "id": "rev-407-3",
                "author": "Seda K.",
                "city": "İzmir",
                "rating": 5,
                "date": "15 Kasım 2026",
                "comment": "220V olması çok iyi, bir kere taktık aylardır hiç dokunmadan çalışıyor.",
                "verified": True,
            },
        ],
        "slide2_label": "SIVA ALTI ANAHTAR KAMERA",
        "slide2_features": [
            ("GÖZ HİZASI AÇI", "Duvar anahtarı konumuyla en net yatay kadraj.", ORANGE),
            ("WİFİ CANLI İZLEME", "Uygulama üzerinden dilediğiniz yerden anlık erişim.", SKY),
            ("FULL HD SES & VİDEO", "1080P net görüntü ile senkronize ortam sesi.", GREEN),
            ("128 GB SD KART", "Geniş hafıza desteği ve otomatik döngüsel kayıt.", PURPLE),
            ("220V KESİNTİSİZ", "Şarj bitme sorunu olmadan 7/24 aktif güvenlik.", AMBER),
            ("TAM KAMUFLAJ", "Standart sıva altı anahtar gövdesinde görünmez lens.", ROSE),
        ],
        "slide3_pill": "SIVA ALTI WİFİ FULL HD",
        "slide3_cards": [
            ("PİNHOLE OPTİK LENS", "Anahtar çerçevesine gizlenmiş yüksek netlikli Full HD kamera gözü."),
            ("SIVA ALTI ŞASİ", "Standart duvar kasalarına doğrudan oturan dayanıklı iç yapı."),
            ("AKILLI WİFİ KARTI", "Kesintisiz P2P bağlantı ve hareket algılama bildirim desteği."),
        ],
        "slide4_steps": [
            ("KARTI YERLEŞTİR", "128 GB'a kadar microSD kartı cihaz yuvasına takın."),
            ("MONTAJ YAP", "220V tesisata bağlayıp sıva altı kasaya sabitleyin."),
            ("TELEFONDAN İZLE", "WiFi kurulumunu tamamlayıp canlı yayına bağlanın."),
        ],
        "slide4_uses": [
            ("OFİS & YÖNETİM", "Çalışma odası ve giriş kapısı için gizli yatay takip."),
            ("EV & ANTRE", "Konut girişlerinde şık ve fark edilmez güvenlik."),
            ("MAĞAZA & KASA", "Kasa hizasında net yüz ve işlem görüntüsü alma."),
            ("MUAYENEHANE", "Bekleme ve çalışma alanlarında estetik koruma."),
        ],
    },
    {
        "id": 408,
        "sku": "DTX-1408",
        "slug": "3lu-priz-gizli-kamera-wifi-full-hd",
        "name": "3'lü Priz Gizli Kamera WiFi Full HD",
        "category": "Wifi Gizli Kameralar",
        "categorySlug": "wifi-gizli-kameralar",
        "price": 3250,
        "oldPrice": 4890,
        "discountPercent": 34,
        "stock": 26,
        "rating": 5,
        "reviewCount": 49,
        "isBestseller": True,
        "isFeatured": True,
        "isSuperDeal": False,
        "sourceImages": [
            "https://i0.shbdn.com/photos/77/31/26/x5_1317773126dl6.jpg",
        ],
        "shortDescription": (
            "Aktif olarak kullanılabilen 3'lü grup priz tasarımına gizlenmiş WiFi Full HD kamera; "
            "montaj gerektirmeden fişe takıldığı anda çalışır, mobil uygulama üzerinden sesli ve canlı "
            "uzaktan izleme ile 128 GB'a kadar SD kart kaydı sunar."
        ),
        "highlights": [
            "Tak-çalıştır kolaylığı: duvara montaj veya elektrikçi müdahalesi gerektirmez",
            "Gerçek 3'lü uzatma prizi olarak TV, modem veya şarj cihazlarıyla birlikte kullanım",
            "WiFi bağlantısı ile dünyanın her yerinden telefon uygulaması üzerinden canlı izleme",
            "Full HD 1080P çözünürlükte net görüntü ve senkronize ortam ses kaydı",
            "128 GB'a kadar microSD kart desteği ile haftalarca geriye dönük video arşivi",
            "220V kesintisiz besleme ile 7/24 aralıksız güvenlik takibi",
        ],
        "specs": [
            {"label": "Ürün Tipi", "value": "3'lü Grup Uzatma Prizi Gizli Kamera"},
            {"label": "Çözünürlük", "value": "Full HD 1080P Renkli + Sesli"},
            {"label": "Bağlantı Tipi", "value": "WiFi Uzaktan Canlı İzleme"},
            {"label": "Güç Beslemesi", "value": "220V Şebeke Elektriği (Kablolu)"},
            {"label": "Hafıza Kapasitesi", "value": "128 GB'a Kadar microSD Kart"},
            {"label": "Priz Kullanımı", "value": "3 Adet Aktif Topraklı Priz Yuvası"},
            {"label": "Kurulum", "value": "Montajsız Taşınabilir Tak-Çalıştır"},
            {"label": "Garanti", "value": "24 Ay Digi Güvenlik Garantisi"},
        ],
        "seoTitle": "3'lü Priz Gizli Kamera WiFi Full HD Fiyatı | Digi Güvenlik",
        "seoDescription": (
            "Montaj gerektirmeyen, 3'lü uzatma prizi formunda WiFi canlı izlemeli ve 128 GB SD kart "
            "destekli Full HD Gizli Kamera Digi Güvenlik'te. Ücretsiz kargo ve kapıda ödeme."
        ),
        "seoKeywords": "3lü priz gizli kamera, grup priz wifi kamera, uzatma prizi gizli kamera, full hd priz kamera",
        "seoSections": [
            {
                "title": "3'lü Priz Gizli Kamera WiFi Full HD ile Taşınabilir 7/24 Güvenlik",
                "content": (
                    "3'lü Priz Gizli Kamera WiFi Full HD, herhangi bir duvar delme veya elektrik tesisatı "
                    "işlemine gerek duymadan saniyeler içinde konumlandırabileceğiniz en pratik gizli kamera "
                    "modellerinden biridir. Evinizde veya iş yerinizde odadan odaya kolayca taşıyabilir, "
                    "istediğiniz duvar prizine takarak anında aktif hale getirebilirsiniz. Dışarıdan tamamen "
                    "standart bir 3'lü uzatma prizi gibi göründüğü için masa üstünde, yerde veya raf "
                    "kenarında hiçbir dikkat çekmez."
                ),
            },
            {
                "title": "Aktif Priz Kullanımı ve Kesintisiz 220V Enerji Avantajı",
                "content": (
                    "Cihazın en büyük artılarından biri, üzerindeki üç adet priz yuvasının gerçek anlamda "
                    "çalışır durumda olmasıdır. Bilgisayarınızı, televizyonunuzu, masa lambanızı veya telefon "
                    "adaptörünüzü bu prize takarak günlük işlerinizi sürdürürken, entegre kamera modülü de "
                    "aynı 220V hattan enerjisini alarak kesintisiz biçimde çalışmaya devam eder. Pil bitme "
                    "veya şarj etme derdi olmadan 365 gün boyunca güvenle kullanılabilir."
                ),
            },
            {
                "title": "Full HD Sesli Kayıt, WiFi Canlı İzleme ve 128 GB SD Kart",
                "content": (
                    "Dahili Full HD 1080P lensi geniş bir görüş açısı sunarken yüksek hassasiyetli mikrofonu "
                    "ortam seslerini videoyla eşzamanlı olarak yakalar. WiFi üzerinden ev veya ofis "
                    "internetinize bağlandığında mobil uygulama sayesinde dışarıdayken dahi canlı görüntüye "
                    "ulaşabilirsiniz. 128 GB'a kadar microSD kart desteği ile geçmiş kayıtlar cihaz içinde "
                    "güvenle saklanır ve telefonunuzdan tek dokunuşla geriye dönük oynatılabilir."
                ),
            },
            {
                "title": "Kiracılar, Ofisler ve Geçici Konumlar İçin Mükemmel Çözüm",
                "content": (
                    "Sıva altı montaj yapılamayan kiralık dairelerde, geçici şantiye ofislerinde, yazlıklarda "
                    "veya seyahatlerde otel odası güvenliğinde bu model benzersiz bir esneklik sağlar. "
                    "Çantanızda rahatça taşıyabileceğiniz yapısı sayesinde gittiğiniz her ortamda fişe "
                    "taktığınız anda kullanıma hazır hale gelir."
                ),
            },
        ],
        "faqs": [
            {
                "question": "3'lü prizin üzerine başka fiş takabilir miyim?",
                "answer": "Evet, üç priz yuvası da aktiftir; günlük elektrikli cihazlarınızı güvenle çalıştırabilirsiniz.",
            },
            {
                "question": "Kurulum için elektrikçi gerekir mi?",
                "answer": "Hayır, prizi doğrudan duvar prizine takmanız yeterlidir; hiçbir montaj gerektirmez.",
            },
            {
                "question": "Telefondan canlı izlemek için uygulama ücretsiz mi?",
                "answer": "Evet, iOS ve Android cihazlar için sunulan mobil uygulama tamamen ücretsizdir.",
            },
            {
                "question": "Kayıt sırasında ışık yanıyor mu?",
                "answer": "Hayır, kurulum sonrası normal çalışmada dışarıdan görünen herhangi bir LED ışık yanmaz.",
            },
            {
                "question": "İnternet kesilirse kayıt durur mu?",
                "answer": "Hayır, internet olmasa bile cihaz içine taktığınız microSD karta sesli ve görüntülü kayıt almaya devam eder.",
            },
        ],
        "reviews": [
            {
                "id": "rev-408-1",
                "author": "Emre A.",
                "city": "İstanbul",
                "rating": 5,
                "date": "28 Kasım 2026",
                "comment": "Kiralık ofiste duvarı delmeden kamera koymak istiyordum, tam aradığım ürün çıktı. Görüntü cam gibi.",
                "verified": True,
            },
            {
                "id": "rev-408-2",
                "author": "Deniz Y.",
                "city": "Ankara",
                "rating": 5,
                "date": "23 Kasım 2026",
                "comment": "Modemi ve monitörü buna taktım, kimse içinde kamera olduğunu anlamıyor bile.",
                "verified": True,
            },
            {
                "id": "rev-408-3",
                "author": "Yusuf K.",
                "city": "Gaziantep",
                "rating": 5,
                "date": "17 Kasım 2026",
                "comment": "WiFi kurulumunu 2 dakikada hallettim, 128 GB kartla günlerce kayıt tutuyor.",
                "verified": True,
            },
        ],
        "slide2_label": "3'LÜ PRİZ WİFİ KAMERA",
        "slide2_features": [
            ("MONTAJSIZ KURULUM", "Fişe takıldığı anda çalışmaya hazır pratik yapı.", ORANGE),
            ("WİFİ CANLI İZLEME", "Mobil uygulamadan her yerden anlık görüntü ve ses.", SKY),
            ("FULL HD 1080P", "Net video kalitesi ve yüksek hassasiyetli ses kaydı.", GREEN),
            ("128 GB SD DESTEĞİ", "Haftalarca geriye dönük kayıt ve döngüsel depolama.", PURPLE),
            ("AKTİF 3'LÜ PRİZ", "Günlük cihazları çalıştırırken gizli izleme devam eder.", AMBER),
            ("220V KESİNTİSİZ", "Şarj derdi olmadan 7/24 aralıksız güvenlik.", ROSE),
        ],
        "slide3_pill": "TAK-ÇALIŞTIR WİFİ PRİZ",
        "slide3_cards": [
            ("GİZLİ OPTİK MODÜL", "Priz gövdesine yerleştirilmiş dikkat çekmeyen Full HD lens."),
            ("AKTİF TOPRAKLI HAT", "Güvenli elektrik iletimi ve kesintisiz kamera beslemesi."),
            ("128 GB KART DESTEĞİ", "İnternet kesilse dahi yerel kaydı sürdüren hafıza mimarisi."),
        ],
        "slide4_steps": [
            ("KARTI TAK", "microSD kartı gizli yuvaya yerleştirip kapağı kapatın."),
            ("PRİZE TAK", "3'lü prizi duvar prizine bağlayıp mobil uygulamayı açın."),
            ("CANLI İZLE", "WiFi bağlantısı sonrası telefondan 7/24 takip edin."),
        ],
        "slide4_uses": [
            ("KİRALIK EV & OFİS", "Tadilat veya delme gerektirmeden anında güvenlik."),
            ("MASA & BİLGİSAYAR", "Çalışma masası çevresinde doğal priz kamuflajı."),
            ("YAZLIK & SEYAHAT", "Taşınabilir yapısıyla gidilen her yerde hızlı kurulum."),
            ("MAĞAZA & KASA", "Kasa ve tezgâh çevresinde kesintisiz denetim."),
        ],
    },
    {
        "id": 409,
        "sku": "DTX-1409",
        "slug": "siva-alti-priz-gizli-kamera-wifi-full-hd",
        "name": "Sıva Altı Priz Gizli Kamera WiFi Full HD",
        "category": "Wifi Gizli Kameralar",
        "categorySlug": "wifi-gizli-kameralar",
        "price": 3000,
        "oldPrice": 4490,
        "discountPercent": 33,
        "stock": 22,
        "rating": 4.9,
        "reviewCount": 34,
        "isBestseller": False,
        "isFeatured": True,
        "isSuperDeal": False,
        "sourceImages": [
            "https://i0.shbdn.com/photos/89/59/37/x5_1313895937upm.jpg",
        ],
        "shortDescription": (
            "Standart sıva altı duvar prizi görünümünde geliştirilen WiFi Full HD gizli kamera, 220V "
            "şebeke hattından sürekli güç alarak 7/24 çalışır; sesli 1080P kayıt ve 128 GB SD kart "
            "desteğiyle kalıcı güvenlik sağlar."
        ),
        "highlights": [
            "Standart duvar prizi formunda sıfır kablo karmaşası ve tam duvar entegrasyonu",
            "220V elektrik tesisatından kesintisiz enerji ile pil bitme derdi yok",
            "WiFi bağlantısı üzerinden mobil uygulama ile dünyanın her yerinden canlı izleme",
            "Full HD 1080P sesli ve görüntülü net kayıt performansı",
            "128 GB'a kadar microSD hafıza kartı desteği ve otomatik döngüsel kayıt",
            "Hareket algılama özelliği ile telefonunuza anlık güvenlik bildirimi",
        ],
        "specs": [
            {"label": "Gövde Yapısı", "value": "Sıva Altı Standart Duvar Prizi"},
            {"label": "Video Çözünürlüğü", "value": "Full HD 1080P + Ses Kaydı"},
            {"label": "Bağlantı", "value": "WiFi P2P Canlı Uzaktan İzleme"},
            {"label": "Güç Girişi", "value": "220V Şebeke Tesisatı"},
            {"label": "Depolama", "value": "128 GB'a Kadar microSD Kart"},
            {"label": "Kayıt Modu", "value": "7/24 Sürekli veya Hareket Sensörlü"},
            {"label": "Uyumluluk", "value": "iOS & Android Ücretsiz Uygulama"},
            {"label": "Garanti", "value": "24 Ay Resmi Garanti"},
        ],
        "seoTitle": "Sıva Altı Priz Gizli Kamera WiFi Full HD | Digi Güvenlik",
        "seoDescription": (
            "Duvar prizine gizlenmiş WiFi canlı izlemeli, 128 GB SD kart destekli ve 220V kesintisiz "
            "çalışan Sıva Altı Priz Gizli Kamera Digi Güvenlik'te. Kapıda ödeme avantajıyla sipariş verin."
        ),
        "seoKeywords": "sıva altı priz gizli kamera, duvar prizi kamera, wifi priz kamera, 220v gizli kamera",
        "seoSections": [
            {
                "title": "Sıva Altı Priz Gizli Kamera ile Kalıcı ve Görünmez Koruma",
                "content": (
                    "Sıva Altı Priz Gizli Kamera WiFi Full HD, ev ve iş yerlerinin duvarlarında yer alan "
                    "standart elektrik prizlerinin birebir aynısı olarak tasarlanmıştır. Harici bir adaptör "
                    "veya uzatma kablosu gerektirmediği için duvarda tamamen bütünleşik bir görünüm sunar. "
                    "Özellikle salon, çalışma odası, depo ve mağaza gibi alanlarda kalıcı bir güvenlik "
                    "noktası oluşturmak isteyen kullanıcılar için son derece güvenilir bir tercihtir."
                ),
            },
            {
                "title": "220V Sürekli Besleme ve 1080P Full HD Sesli Video Kaydı",
                "content": (
                    "Cihaz doğrudan duvar içindeki 220V elektrik hattına bağlandığından pil ömrü veya şarj "
                    "kesintisi gibi sınırlamalar yaşamazsınız. Full HD 1080P çözünürlük sunan yüksek kaliteli "
                    "sensörü, gün ışığında ve iç mekân aydınlatmasında keskin detaylar üretir. Dahili "
                    "mikrofon modülü ise odadaki konuşmaları net bir şekilde yakalayarak görüntüyle tam "
                    "senkronize kayıt oluşturur."
                ),
            },
            {
                "title": "Mobil Uygulamadan Canlı İzleme ve 128 GB SD Kart Desteği",
                "content": (
                    "Kablosuz WiFi bağlantısı kurulduktan sonra akıllı telefonunuzdan dilediğiniz an canlı "
                    "yayına bağlanabilir, ortamı anlık olarak izleyip dinleyebilirsiniz. 128 GB'a kadar "
                    "microSD kart desteği, haftalarca geriye dönük kayıtların yerel olarak saklanmasına "
                    "olanak tanır. Hareket algılama modu açıkken yalnızca hareket tespit edildiğinde kayıt "
                    "alınır ve telefonunuza anlık uyarı bildirimi gönderilir."
                ),
            },
            {
                "title": "Profesyonel Mekânlarda Estetik ve Güvenlik Dengesi",
                "content": (
                    "Görünür güvenlik kameralarının estetiği bozduğu veya istenmediği ofislerde, bekleme "
                    "salonlarında ve konutlarda sıva altı priz formu kusursuz bir alternatif yaratır. "
                    "Dışarıdan hiçbir lens veya ışık emaresi görünmediği için ortamın doğal atmosferi "
                    "korunurken güvenliğiniz 7/24 kontrol altında tutulur."
                ),
            },
        ],
        "faqs": [
            {
                "question": "Standart duvar priz yuvasına uyumlu mudur?",
                "answer": "Evet, Türkiye'deki standart sıva altı elektrik buat yuvalarına birebir uyumludur.",
            },
            {
                "question": "Priz bölümü gerçek elektrik verir mi?",
                "answer": "Bağlantı şemasına uygun şekilde monte edildiğinde dış görünümü ve işlevselliği standart duvar priziyle uyumludur.",
            },
            {
                "question": "Uzaktan canlı izlemek için statik IP gerekir mi?",
                "answer": "Hayır, P2P bulut teknolojisi sayesinde ek IP veya port yönlendirme ayarı olmadan doğrudan uygulama üzerinden izleyebilirsiniz.",
            },
            {
                "question": "128 GB hafıza kartı kaç günlük kayıt tutar?",
                "answer": "Kayıt moduna (sürekli veya hareket algılamalı) bağlı olarak haftalarca kayıt saklayabilir ve döngüsel kayıt ile kesintisiz devam eder.",
            },
            {
                "question": "Garanti süresi nedir?",
                "answer": "Ürünümüz 24 ay (2 yıl) resmi Digi Güvenlik teknik servis garantilidir.",
            },
        ],
        "reviews": [
            {
                "id": "rev-409-1",
                "author": "Cemil R.",
                "city": "İstanbul",
                "rating": 5,
                "date": "25 Kasım 2026",
                "comment": "Evdeki eski prizi söküp bunu taktık, yan yana duran diğer prizlerden hiçbir farkı yok.",
                "verified": True,
            },
            {
                "id": "rev-409-2",
                "author": "Burak N.",
                "city": "Bursa",
                "rating": 5,
                "date": "21 Kasım 2026",
                "comment": "Görüntü kalitesi çok iyi, hareket algılama bildirimleri telefona anında düşüyor.",
                "verified": True,
            },
            {
                "id": "rev-409-3",
                "author": "Ayşe T.",
                "city": "Mersin",
                "rating": 5,
                "date": "14 Kasım 2026",
                "comment": "Kablo görünmeden 7/24 çalışan kamera arayanlar için en temiz çözüm.",
                "verified": True,
            },
        ],
        "slide2_label": "SIVA ALTI PRİZ KAMERA",
        "slide2_features": [
            ("DUVAR İÇİ KAMUFLAJ", "Standart sıva altı priz görünümüyle sıfır dikkat çekme.", ORANGE),
            ("WİFİ CANLI İZLEME", "iOS ve Android uygulamadan dünyanın her yerinden takip.", SKY),
            ("FULL HD 1080P", "Net video ve yüksek kaliteli ortam ses kaydı.", GREEN),
            ("128 GB SD DESTEĞİ", "Uzun süreli yerel arşiv ve otomatik döngüsel kayıt.", PURPLE),
            ("220V KESİNTİSİZ", "Şebeke hattıyla şarj derdi olmadan 7/24 çalışma.", AMBER),
            ("HAREKET ALGILAMA", "Hareket anında telefona anlık uyarı bildirimi.", ROSE),
        ],
        "slide3_pill": "DUVAR PRİZİ WİFİ 1080P",
        "slide3_cards": [
            ("GİZLİ LENS YERLEŞİMİ", "Priz çerçevesine entegre edilmiş fark edilmez mikro kamera."),
            ("220V BESLEME DEVRESİ", "Isınmaya karşı korumalı stabil şebeke güç modülü."),
            ("WİFİ & HAFIZA KARTI", "Hem canlı yayın hem 128 GB microSD yerel kayıt."),
        ],
        "slide4_steps": [
            ("KARTI TAK", "microSD kartı iç yuvaya yerleştirip kilitleyin."),
            ("TESİSATA BAĞLA", "220V kabloları bağlayıp sıva altı kasaya monte edin."),
            ("CANLI İZLE", "Mobil uygulamadan WiFi eşleştirmesi yapıp izleyin."),
        ],
        "slide4_uses": [
            ("SALON & OTURMA ODASI", "Kablo karmaşası olmadan kalıcı ev güvenliği."),
            ("OFİS & TOPLANTI", "Duvar prizi hizasında doğal ve kesintisiz izleme."),
            ("DEPO & MAĞAZA", "Dış müdahaleye kapalı sağlam duvar içi koruma."),
            ("YAZLIK & VİLLA", "Uzaktayken mülkünüzü 7/24 canlı kontrol etme."),
        ],
    },
    {
        "id": 410,
        "sku": "DTX-1410",
        "slug": "20-saat-kayit-alan-dugme-gizli-kamera-wifi",
        "name": "20 Saat Kayıt Alan Düğme Gizli Kamera WiFi 1080P",
        "category": "Wifi Gizli Kameralar",
        "categorySlug": "wifi-gizli-kameralar",
        "price": 2750,
        "oldPrice": 4190,
        "discountPercent": 34,
        "stock": 28,
        "rating": 4.9,
        "reviewCount": 53,
        "isBestseller": True,
        "isFeatured": True,
        "isSuperDeal": False,
        "sourceImages": [
            "https://i0.shbdn.com/photos/06/68/65/x5_13100668653oi.jpg",
            "https://i0.shbdn.com/photos/06/68/65/x5_1310066865hz2.jpg",
            "https://i0.shbdn.com/photos/06/68/65/x5_1310066865fam.jpg",
            "https://i0.shbdn.com/photos/06/68/65/x5_1310066865dhe.jpg",
            "https://i0.shbdn.com/photos/06/68/65/x5_1310066865v79.jpg",
        ],
        "shortDescription": (
            "Yeni nesil mikro düğme lensli 1080P WiFi gizli kamera; yanında gönderilen USB kablosu ve "
            "2 adet şarjlı pili ile yaklaşık 20 saat kesintisiz çalışma süresi sunar, telefon uygulaması "
            "üzerinden canlı izleme ve 128 GB SD kart kaydı sağlar."
        ),
        "highlights": [
            "Çift şarjlı pil ve USB kablo setiyle tek kurulumda yaklaşık 20 saat kesintisiz kayıt",
            "Kıyafet düğmesi veya özel düzenek içine kolayca gizlenebilen mikro lens yapısı",
            "WiFi bağlantısı ile mobil uygulamadan istediğiniz yerden canlı izleme",
            "1080P Full HD çözünürlükte sesli ve görüntülü net kayıt",
            "128 GB'a kadar microSD hafıza kartı desteği ile geniş depolama alanı",
            "Esnek şerit kablo tasarımı sayesinde dar alanlara ve eşya içlerine pratik montaj",
        ],
        "specs": [
            {"label": "Lens Tipi", "value": "Yeni Nesil Mikro Düğme Lens"},
            {"label": "Video Çözünürlüğü", "value": "1080P Full HD + Ses Kaydı"},
            {"label": "Batarya Performansı", "value": "2 Adet Şarjlı Pil ile ~20 Saat Kayıt"},
            {"label": "Bağlantı", "value": "WiFi P2P Uzaktan Canlı İzleme"},
            {"label": "Hafıza Desteği", "value": "128 GB'a Kadar microSD Kart"},
            {"label": "Kutu İçeriği", "value": "Kamera Modülü, 2x Şarjlı Pil, USB Kablo"},
            {"label": "Ses Özelliği", "value": "Dahili Yüksek Hassasiyetli Mikrofon"},
            {"label": "Garanti", "value": "24 Ay Digi Güvenlik Garantisi"},
        ],
        "seoTitle": "20 Saat Kayıt Alan Düğme Gizli Kamera WiFi 1080P | Digi Güvenlik",
        "seoDescription": (
            "2 adet şarjlı pili ile 20 saate kadar kayıt alan, WiFi canlı izlemeli, 1080P sesli ve "
            "128 GB SD kart destekli Düğme Gizli Kamera Digi Güvenlik'te. Kapıda ödeme ile sipariş verin."
        ),
        "seoKeywords": "20 saat kayıt alan düğme kamera, düğme gizli kamera wifi, 1080p mikro kamera, şarjlı pil gizli kamera",
        "seoSections": [
            {
                "title": "20 Saat Kayıt Alan Düğme Gizli Kamera ile Yüksek Esneklik ve Uzun Pil Ömrü",
                "content": (
                    "20 Saat Kayıt Alan Düğme Gizli Kamera WiFi 1080P, hem kıyafet üzerinde mobil kullanım "
                    "hem de ev/ofis içi özel noktalara gizleme amacıyla tasarlanmış çok yönlü bir mikro "
                    "kamera sistemidir. Standart düğme kameraların 1–2 saatlik kısa pil ömrünün aksine, "
                    "paket içeriğinde yer alan 2 adet yüksek kapasiteli şarjlı pil ve USB bağlantı kablosu "
                    "sayesinde yaklaşık 20 saate kadar kesintisiz kayıt performansı sunar."
                ),
            },
            {
                "title": "Mikro Düğme Lens ve Esnek Kablo Mimarisi",
                "content": (
                    "İnce şerit kablo ucunda yer alan mikro düğme lens, gömlek, ceket, çanta, kitaplık, "
                    "çiçek saksısı veya kutu gibi pek çok farklı yüzeye kolayca entegre edilebilir. Ana "
                    "devre kartı ve pil grubu arka bölümde gizlenirken dışarıya yalnızca milimetrik düğme "
                    "gözü bakar. Bu modüler yapı sayesinde ürünü ihtiyacınıza göre farklı senaryolara "
                    "uyarlamak son derece basittir."
                ),
            },
            {
                "title": "WiFi Canlı İzleme, 1080P Sesli Kayıt ve 128 GB Hafıza",
                "content": (
                    "Cihazı WiFi ağına bağladığınızda akıllı telefonunuzdaki uygulama üzerinden nerede "
                    "olursanız olun canlı yayını izleyebilir, dahili mikrofonu sayesinde ortamdaki sesleri "
                    "de anlık olarak duyabilirsiniz. 128 GB'a kadar microSD hafıza kartı desteği, uzun "
                    "süreli 1080P kayıtları güvenle arşivlemenizi sağlar. Ayrıca USB kablosu üzerinden "
                    "powerbank veya adaptöre bağlanarak 20 saatin çok ötesinde sürekli çalıştırılabilir."
                ),
            },
            {
                "title": "Toplantı, Saha Denetimi ve İç Mekân Güvenliği İçin İdeal",
                "content": (
                    "Elektrik prizinin bulunmadığı alanlarda dahi 20 saatlik pil gücüyle tam gün kesintisiz "
                    "görev yapabilen bu model; saha ekipleri, araç içi güvenlik, raf arası kontrol ve özel "
                    "eşya koruması gibi pek çok alanda kullanıcılarına maksimum hareket özgürlüğü sağlar."
                ),
            },
        ],
        "faqs": [
            {
                "question": "20 saatlik çalışma süresi nasıl sağlanıyor?",
                "answer": "Paket içeriğinde gönderilen 2 adet yüksek kapasiteli şarjlı pil ve düşük güç tüketimli devre sayesinde tek dolumda yaklaşık 20 saat kayıt alabilirsiniz.",
            },
            {
                "question": "Powerbank veya priz adaptörüne takılı çalışır mı?",
                "answer": "Evet, kutudan çıkan USB kablosu ile powerbank veya 5V adaptöre bağlayarak şarj olurken de kesintisiz kayıt yapabilirsiniz.",
            },
            {
                "question": "Telefondan canlı izleme yapılabiliyor mu?",
                "answer": "Evet, WiFi özelliği sayesinde mobil uygulama üzerinden istediğiniz yerden canlı izleyebilirsiniz.",
            },
            {
                "question": "Ses kaydı var mı?",
                "answer": "Evet, cihaz üzerinde net ses yakalayan dahili mikrofon bulunmaktadır.",
            },
            {
                "question": "Kaç GB hafıza kartı destekler?",
                "answer": "128 GB'a kadar microSD kartları sorunsuz şekilde destekler.",
            },
        ],
        "reviews": [
            {
                "id": "rev-410-1",
                "author": "Okan D.",
                "city": "İstanbul",
                "rating": 5,
                "date": "26 Kasım 2026",
                "comment": "İki pilinin olması ve gerçekten 20 saate yakın gitmesi harika. Görüntüsü de çok net.",
                "verified": True,
            },
            {
                "id": "rev-410-2",
                "author": "Selim V.",
                "city": "Ankara",
                "rating": 5,
                "date": "21 Kasım 2026",
                "comment": "Esnek kablosu sayesinde rafın arkasına çok kolay gizledim, telefondan anlık izliyorum.",
                "verified": True,
            },
            {
                "id": "rev-410-3",
                "author": "Nihan G.",
                "city": "İzmir",
                "rating": 5,
                "date": "16 Kasım 2026",
                "comment": "Düğme başlığı gerçekten çok küçük, hiç belli olmuyor. Kurulumda WhatsApp desteği çok yardımcı oldu.",
                "verified": True,
            },
        ],
        "slide2_label": "20 SAAT DÜĞME WİFİ KAMERA",
        "slide2_features": [
            ("20 SAAT PİL ÖMRÜ", "2 adet şarjlı pil ile tam gün kesintisiz kayıt gücü.", ORANGE),
            ("WİFİ CANLI İZLEME", "Mobil uygulama üzerinden uzaktan anlık görüntü takibi.", SKY),
            ("1080P FULL HD", "Yüksek çözünürlüklü video ve net ortam ses kaydı.", GREEN),
            ("128 GB SD DESTEĞİ", "Uzun süreli kayıtlar için geniş hafıza kartı kapasitesi.", PURPLE),
            ("MİKRO DÜĞME LENS", "Kıyafet ve eşya içine kolayca gizlenen kompakt kafa.", AMBER),
            ("USB & POWERBANK", "USB kablosu ile harici güç kaynaklarına tam uyum.", ROSE),
        ],
        "slide3_pill": "20 SAAT ÇİFT PİL + WİFİ",
        "slide3_cards": [
            ("MİKRO DÜĞME OPTİK", "Esnek şerit kablo ucunda milimetrik 1080P kamera lensi."),
            ("2x ŞARJLI PİL SETİ", "Uzun saha ve iç mekân görevleri için 20 saat enerji kapasitesi."),
            ("WİFİ & MICROSD KART", "128 GB hafıza desteği ve kesintisiz mobil uygulama bağlantısı."),
        ],
        "slide4_steps": [
            ("PİL & KART TAK", "Şarjlı pilleri ve 128 GB'a kadar microSD kartı bağlayın."),
            ("GİZLE", "Mikro düğme lensi kıyafet veya nesne içine konumlandırın."),
            ("CANLI İZLE", "WiFi üzerinden telefona bağlayıp 20 saat kayıt alın."),
        ],
        "slide4_uses": [
            ("SAHA & TOPLANTI", "Elektriksiz ortamlarda tam gün kesintisiz kayıt."),
            ("OFİS & RAF ARASI", "Kitaplık, dosya veya kutu içine pratik gizleme."),
            ("ARAÇ İÇİ GÜVENLİK", "Priz gerektirmeyen taşınabilir 20 saatlik koruma."),
            ("EV & BAKICI TAKİBİ", "İstenilen her odaya saniyeler içinde yerleştirebilme."),
        ],
    },
    {
        "id": 411,
        "sku": "DTX-1411",
        "slug": "buat-kapagi-gizli-kamera-wifi-full-hd",
        "name": "Buat Kapağı Gizli Kamera WiFi Full HD",
        "category": "Wifi Gizli Kameralar",
        "categorySlug": "wifi-gizli-kameralar",
        "price": 2800,
        "oldPrice": 4250,
        "discountPercent": 34,
        "stock": 20,
        "rating": 4.9,
        "reviewCount": 29,
        "isBestseller": False,
        "isFeatured": False,
        "isSuperDeal": False,
        "sourceImages": [
            "https://i0.shbdn.com/photos/88/03/25/x5_1311880325l2a.jpg",
        ],
        "shortDescription": (
            "Elektrik tesisatı buat kapağı formunda üretilen WiFi Full HD gizli kamera; tavan altı "
            "noktasından geniş açıyla sesli ve görüntülü kayıt alır, 128 GB SD kart desteği ve mobil "
            "uygulamadan canlı izleme imkânı sunar."
        ),
        "highlights": [
            "Her bina ve ofis duvarında bulunan standart beyaz elektrik buat kapağı tasarımı",
            "Tavana yakın konumu sayesinde odanın tamamını kapsayan geniş görüş açısı",
            "WiFi bağlantısı ile iOS ve Android uygulamadan canlı uzaktan izleme",
            "Full HD 1080P netliğinde video ve yüksek hassasiyetli ses kaydı",
            "128 GB'a kadar microSD hafıza kartı desteği ile uzun süreli arşivleme",
            "220V elektrik hattına bağlanarak 7/24 kesintisiz ve şarjsız çalışma",
        ],
        "specs": [
            {"label": "Form Faktörü", "value": "Standart Sıva Altı Buat Kapağı"},
            {"label": "Çözünürlük", "value": "Full HD 1080P Sesli Video"},
            {"label": "Bağlantı", "value": "WiFi P2P Canlı Uzaktan İzleme"},
            {"label": "Güç Beslemesi", "value": "220V Elektrik Hattı"},
            {"label": "Hafıza Desteği", "value": "128 GB'a Kadar microSD Kart"},
            {"label": "Montaj Konumu", "value": "Duvar Üstü / Tavan Altı Buat Yuvası"},
            {"label": "Ses Özelliği", "value": "Dahili Ortam Mikrofonu"},
            {"label": "Garanti", "value": "24 Ay Digi Güvenlik Garantisi"},
        ],
        "seoTitle": "Buat Kapağı Gizli Kamera WiFi Full HD Fiyatı | Digi Güvenlik",
        "seoDescription": (
            "Elektrik buat kapağı görünümlü, WiFi canlı izlemeli, sesli Full HD kayıt yapan ve 128 GB "
            "SD kart destekli Buat Kapağı Gizli Kamera Digi Güvenlik'te."
        ),
        "seoKeywords": "buat kapağı gizli kamera, wifi buat kamera, tavan altı gizli kamera, 1080p buat kamera",
        "seoSections": [
            {
                "title": "Buat Kapağı Gizli Kamera ile Yüksek Noktadan Sıfır Şüpheli İzleme",
                "content": (
                    "Buat Kapağı Gizli Kamera WiFi Full HD, koridor, depo, mağaza, ofis ve dairelerde "
                    "tavana yakın duvar bölümlerinde yer alan standart elektrik buat kapaklarının birebir "
                    "formunda üretilmiştir. Günlük hayatta kimsenin dikkatini çekmeyen bu sade beyaz kapak, "
                    "yüksek konumu sayesinde bulunduğu mekânı tepeden geniş bir açıyla tarar ve kör nokta "
                    "bırakmadan güvenli gözetim sağlar."
                ),
            },
            {
                "title": "220V Enerji ve 128 GB SD Kart ile Kesintisiz Kayıt",
                "content": (
                    "Buat içerisindeki mevcut 220V elektrik hattından beslenen cihaz, pil veya şarj "
                    "takibi gerektirmeden yıl boyunca aralıksız çalışır. 128 GB'a kadar microSD hafıza "
                    "kartı desteği sayesinde yüksek çözünürlüklü sesli Full HD videoları haftalarca "
                    "depolayabilir, döngüsel kayıt özelliği ile kart dolduğunda bile kaydın durmasını "
                    "önleyebilirsiniz."
                ),
            },
            {
                "title": "WiFi Üzerinden Canlı Takip ve Sesli Görüntü Netliği",
                "content": (
                    "WiFi modülünü mekânın internet ağına bağladığınızda mobil uygulamanız üzerinden "
                    "dünyanın herhangi bir yerinden canlı yayını açabilirsiniz. Full HD 1080P video "
                    "kalitesi ve dahili mikrofonu, hem görsel detayları hem de ortamdaki konuşmaları "
                    "aynı anda net biçimde takip etmenize imkân verir."
                ),
            },
            {
                "title": "Depolar, Apartman Koridorları ve İş Yerleri İçin Stratejik Çözüm",
                "content": (
                    "Özellikle depo girişleri, ofis koridorları, mağaza stok odaları ve apartman ortak "
                    "alanlarında yüksekte konumlanması sayesinde fiziksel müdahalelere karşı korunaklıdır. "
                    "Görünür kamera sistemlerinin caydırıcılığından ziyade gizli doğrulama ve güvenlik "
                    "ihtiyacı duyulan her alanda profesyonel sonuç verir."
                ),
            },
        ],
        "faqs": [
            {
                "question": "Standart kare/yuvarlak buat yuvalarına uyar mı?",
                "answer": "Evet, standart duvar buat ölçülerine uygun tasarlanmıştır ve kolayca yerine sabitlenir.",
            },
            {
                "question": "Görüntü açısı yukarıdan odayı ne kadar görür?",
                "answer": "Tavan altı yüksekliğinde yer aldığı için odanın ve koridorun geniş bir bölümünü tek açıdan rahatlıkla kapsar.",
            },
            {
                "question": "Telefondan geçmiş kayıtları izleyebilir miyim?",
                "answer": "Evet, microSD kartı çıkarmadan mobil uygulama üzerinden geçmiş saat ve günlere ait kayıtları izleyebilirsiniz.",
            },
            {
                "question": "Dışarıdan lens veya ışık görünür mü?",
                "answer": "Hayır, lens kapağın yüzeyine mikro düzeyde gizlenmiştir ve çalışma sırasında ışık yakmaz.",
            },
            {
                "question": "Garanti ve kargo koşulları nelerdir?",
                "answer": "24 ay Digi Güvenlik garantili olup Türkiye'nin her yerine ücretsiz ve gizli paketlemeyle gönderilir.",
            },
        ],
        "reviews": [
            {
                "id": "rev-411-1",
                "author": "İbrahim Ç.",
                "city": "Bursa",
                "rating": 5,
                "date": "26 Kasım 2026",
                "comment": "Mağaza deposunun buatına taktık, yukarıdan tüm rafları görüyor. Kimsenin ruhu duymuyor.",
                "verified": True,
            },
            {
                "id": "rev-411-2",
                "author": "Levent K.",
                "city": "İstanbul",
                "rating": 5,
                "date": "19 Kasım 2026",
                "comment": "Elektrikçiye bile gerek kalmadan eski kapağı çıkarıp bağladık. WiFi çekimi gayet iyi.",
                "verified": True,
            },
            {
                "id": "rev-411-3",
                "author": "Pınar S.",
                "city": "Adana",
                "rating": 5,
                "date": "13 Kasım 2026",
                "comment": "Ses ve görüntü senkronu çok temiz. 128 GB kartla sorunsuz kayıt alıyor.",
                "verified": True,
            },
        ],
        "slide2_label": "BUAT KAPAĞI WİFİ KAMERA",
        "slide2_features": [
            ("TAVAN ALTI AÇI", "Yüksek konumdan kör noktasız geniş mekân takibi.", ORANGE),
            ("WİFİ CANLI İZLEME", "Mobil uygulama üzerinden her yerden canlı bağlantı.", SKY),
            ("FULL HD SES & VİDEO", "1080P net görüntü ve senkronize ortam ses kaydı.", GREEN),
            ("128 GB SD DESTEĞİ", "Uzun süreli yerel depolama ve döngüsel kayıt.", PURPLE),
            ("220V KESİNTİSİZ", "Buat hattından sürekli enerji, sıfır şarj ihtiyacı.", AMBER),
            ("SIFIR DİKKAT", "Standart beyaz buat kapağıyla %100 doğal görünüm.", ROSE),
        ],
        "slide3_pill": "TAVAN ALTI WİFİ FULL HD",
        "slide3_cards": [
            ("MİKRO PİNHOLE LENS", "Beyaz buat kapağına kusursuz gizlenmiş optik kamera."),
            ("220V BUAT BESLEMESİ", "Elektrik kutusu içinde güvenli ve stabil güç dönüşümü."),
            ("128 GB & WİFİ KARTI", "Anlık telefon yayını ve yüksek kapasiteli yerel arşiv."),
        ],
        "slide4_steps": [
            ("KARTI TAK", "128 GB'a kadar microSD kartı cihaz yuvasına yerleştirin."),
            ("BUATA MONTE ET", "220V bağlantıyı yapıp buat kapağını yerine kapatın."),
            ("CANLI İZLE", "WiFi kurulumunu tamamlayıp telefondan izlemeye başlayın."),
        ],
        "slide4_uses": [
            ("DEPO & STOK ODASI", "Yüksekten tüm raf ve girişleri kesintisiz izleme."),
            ("OFİS KORİDORU", "Giriş-çıkış noktalarında görünmez güvenlik kontrolü."),
            ("MAĞAZA & ATÖLYE", "Müdahaleye kapalı yüksek konumda tam koruma."),
            ("APARTMAN & EV", "Antre ve ortak alanlarda sade ve güvenli gözetim."),
        ],
    },
    {
        "id": 412,
        "sku": "DTX-1412",
        "slug": "220v-bakici-gizli-kamera-wifi-full-hd",
        "name": "220V Bakıcı Gizli Kamera WiFi Full HD",
        "category": "Wifi Gizli Kameralar",
        "categorySlug": "wifi-gizli-kameralar",
        "price": 2600,
        "oldPrice": 3950,
        "discountPercent": 34,
        "stock": 25,
        "rating": 4.9,
        "reviewCount": 44,
        "isBestseller": True,
        "isFeatured": True,
        "isSuperDeal": False,
        "sourceImages": [
            "https://i0.shbdn.com/photos/77/42/80/x5_13177742807fz.jpg",
            "https://i0.shbdn.com/photos/77/42/80/x5_1317774280epi.jpg",
            "https://i0.shbdn.com/photos/77/42/80/x5_1317774280ge3.jpg",
        ],
        "shortDescription": (
            "Ev içi çocuk, bebek ve yaşlı bakım süreçlerini güvenle takip etmek için tasarlanan "
            "220V Bakıcı Gizli Kamera; şebeke elektriğiyle kesintisiz çalışır, WiFi üzerinden canlı "
            "izleme, sesli Full HD kayıt ve 128 GB SD kart desteği sunar."
        ),
        "highlights": [
            "220V şebeke elektriğiyle çalışarak pil bitmesi olmadan 7/24 kesintisiz izleme",
            "WiFi bağlantısı sayesinde iş yerinden veya dışarıdan telefonla canlı bakıcı takibi",
            "Full HD 1080P net görüntü ve dahili mikrofon ile sesli kayıt özelliği",
            "128 GB'a kadar microSD hafıza kartı desteği ile haftalarca geriye dönük arşiv",
            "Kompakt ve esnek modül yapısı sayesinde ev dekorasyonuna kolayca gizlenme",
            "Hareket algılama bildirimi ile olağandışı durumlarda telefona anında uyarı",
        ],
        "specs": [
            {"label": "Kullanım Amacı", "value": "Ev, Çocuk & Bakıcı Takibi (220V)"},
            {"label": "Video Çözünürlüğü", "value": "Full HD 1080P Renkli + Sesli"},
            {"label": "Bağlantı", "value": "WiFi P2P Uzaktan Canlı İzleme"},
            {"label": "Güç Kaynağı", "value": "220V Direkt Elektrik Beslemesi"},
            {"label": "Hafıza Desteği", "value": "128 GB'a Kadar microSD Kart"},
            {"label": "Ses Özelliği", "value": "Yüksek Hassasiyetli Dahili Mikrofon"},
            {"label": "Mobil Destek", "value": "iOS & Android Ücretsiz Uygulama"},
            {"label": "Garanti", "value": "24 Ay Digi Güvenlik Garantisi"},
        ],
        "seoTitle": "220V Bakıcı Gizli Kamera WiFi Full HD Fiyatı | Digi Güvenlik",
        "seoDescription": (
            "220V elektrikle kesintisiz çalışan, telefondan canlı izlenen, sesli Full HD kayıt alan ve "
            "128 GB SD kart destekli 220V Bakıcı Gizli Kamera Digi Güvenlik'te."
        ),
        "seoKeywords": "220v bakıcı gizli kamera, bebek bakıcı kamerası wifi, ev içi gizli kamera, full hd bakıcı kamerası",
        "seoSections": [
            {
                "title": "220V Bakıcı Gizli Kamera ile Aileniz Her An Güvende",
                "content": (
                    "220V Bakıcı Gizli Kamera WiFi Full HD, işteyken veya evden uzaktayken çocuğunuzun, "
                    "bebeğinizin ya da bakıma muhtaç aile büyüklerinizin güvenliğinden emin olmak isteyen "
                    "ebeveynler için özel olarak yapılandırılmıştır. Ev ortamındaki mevcut nesnelerin, "
                    "mobilyaların veya dekoratif ürünlerin arkasına/içine kolayca yerleştirilebilen kompakt "
                    "donanımı sayesinde ortamın doğal düzenini bozmadan profesyonel bir güvenlik takibi sunar."
                ),
            },
            {
                "title": "Şarj Derdi Olmayan 220V Sürekli Güç Altyapısı",
                "content": (
                    "Gün boyu süren bakıcı veya ev içi takip süreçlerinde bataryalı kameraların yarı yolda "
                    "kapanması büyük bir sorundur. Bu model doğrudan 220V elektrik hattından beslendiği "
                    "için sabah evden çıkıp akşam dönene kadar, hatta günlerce kesintisiz olarak aktif kalır. "
                    "Şarj etme veya yedek pil taşıma ihtiyacı olmadan sürekli güvence sağlar."
                ),
            },
            {
                "title": "WiFi Canlı İzleme, Sesli Full HD Kayıt ve 128 GB Hafıza",
                "content": (
                    "Akıllı telefonunuza yükleyeceğiniz ücretsiz uygulama ile WiFi üzerinden dilediğiniz an "
                    "odadaki canlı görüntüyü ve sesi kontrol edebilirsiniz. Full HD 1080P çözünürlük, "
                    "bebeğinizin veya çocuğunuzun yanındaki tüm hareketleri net biçimde görmenizi sağlarken "
                    "128 GB'a kadar microSD kart desteği gün içindeki tüm anları yerel olarak arşivler. "
                    "Akşam eve döndüğünüzde veya gün içinde müsait olduğunuzda geçmiş kayıtları hızlıca "
                    "geriye sarıp izleyebilirsiniz."
                ),
            },
            {
                "title": "Ekonomik Fiyat, Yüksek Performans ve Esnek Yerleşim",
                "content": (
                    "Kompakt modüler tasarımı sayesinde çocuk odasındaki kitaplık, TV ünitesi, abajur "
                    "yanı veya salon rafı gibi pek çok farklı noktaya uyarlanabilir. Uygun fiyatıyla "
                    "hem yüksek çözünürlük hem de 220V kesintisiz çalışma avantajını bir arada sunar."
                ),
            },
        ],
        "faqs": [
            {
                "question": "Bakıcı kamerasını gün içinde iş yerimden canlı izleyebilir miyim?",
                "answer": "Evet, cihazı evdeki WiFi modeminize bağladıktan sonra telefonunuzdan 4.5G veya farklı bir WiFi ağıyla canlı izleyebilirsiniz.",
            },
            {
                "question": "Sesleri de net şekilde duyabilir miyim?",
                "answer": "Evet, dahili mikrofonu sayesinde canlı izleme sırasında ve SD kart kayıtlarında ortam sesini net biçimde duyabilirsiniz.",
            },
            {
                "question": "Sürekli 220V prize bağlı kalması güvenli midir?",
                "answer": "Evet, 220V sürekli çalışma için tasarlanmış güç devresine sahiptir; uzun süreli kullanımda stabil çalışır.",
            },
            {
                "question": "128 GB SD kart dolunca ne olur?",
                "answer": "Döngüsel kayıt özelliği sayesinde en eski kayıtların üzerine otomatik yazarak kesintisiz kayda devam eder.",
            },
            {
                "question": "Kurulum için destek veriyor musunuz?",
                "answer": "Evet, kutuda Türkçe kurulum kılavuzu bulunur ve 0 216 825 10 57 hattımızdan ücretsiz destek alabilirsiniz.",
            },
        ],
        "reviews": [
            {
                "id": "rev-412-1",
                "author": "Elif M.",
                "city": "İstanbul",
                "rating": 5,
                "date": "27 Kasım 2026",
                "comment": "Bebeğimiz için aldık, işteyken telefondan bakabilmek içimizi çok rahatlattı. Ses ve görüntü çok net.",
                "verified": True,
            },
            {
                "id": "rev-412-2",
                "author": "Cenk A.",
                "city": "Ankara",
                "rating": 5,
                "date": "22 Kasım 2026",
                "comment": "220V olması sayesinde şarjı bitti mi derdi yok. Kargo gizli paketle ertesi gün geldi.",
                "verified": True,
            },
            {
                "id": "rev-412-3",
                "author": "Gülşah B.",
                "city": "İzmir",
                "rating": 5,
                "date": "18 Kasım 2026",
                "comment": "Fiyatına göre performansı mükemmel, kurulumu da 3 dakikada yaptık.",
                "verified": True,
            },
        ],
        "slide2_label": "220V BAKICI WİFİ KAMERA",
        "slide2_features": [
            ("220V KESİNTİSİZ", "Şebeke elektriğiyle şarj bitmeden 7/24 aktif takip.", ORANGE),
            ("WİFİ CANLI İZLEME", "İş yerinden veya seyahatten telefonla anlık izleme.", SKY),
            ("FULL HD 1080P", "Net video ve senkronize ortam ses kaydı.", GREEN),
            ("128 GB SD DESTEĞİ", "Günlerce geriye dönük arşiv ve döngüsel kayıt.", PURPLE),
            ("KOMPAKT MODÜL", "Ev içi mobilya ve dekorlara kolayca gizlenen yapı.", AMBER),
            ("ANLIK BİLDİRİM", "Hareket algılandığında telefona anında güvenlik uyarısı.", ROSE),
        ],
        "slide3_pill": "220V SÜREKLİ BAKICI TAKİBİ",
        "slide3_cards": [
            ("MİKRO 1080P LENS", "Kompakt kablo ucunda yüksek netlikli Full HD kamera gözü."),
            ("220V GÜÇ ADAPTÖRÜ", "7/24 kesintisiz çalışma sağlayan güvenli şebeke beslemesi."),
            ("WİFİ & SD KART", "128 GB'a kadar yerel kayıt ve uzaktan canlı yayın."),
        ],
        "slide4_steps": [
            ("KARTI TAK", "128 GB'a kadar microSD kartı cihaz yuvasına takın."),
            ("220V BAĞLA", "Cihazı 220V elektrik hattına veya prize bağlayın."),
            ("CANLI İZLE", "Mobil uygulamadan WiFi'a bağlayıp evinizi takip edin."),
        ],
        "slide4_uses": [
            ("BEBEK & ÇOCUK ODASI", "Bakıcı ve çocuk güvenliğini iş yerinden canlı izleme."),
            ("YAŞLI BAKIMI", "Evdeki büyüklerinizin durumunu anlık kontrol etme."),
            ("SALON & OTURMA", "Ev içi genel güvenlik ve giriş-çıkış takibi."),
            ("EVCİL HAYVAN", "Evde yalnız kalan dostlarınızı gün boyu izleme."),
        ],
    },
    {
        "id": 413,
        "sku": "DTX-1413",
        "slug": "sarj-aleti-gizli-kamera-wifi-full-hd",
        "name": "Şarj Aleti Gizli Kamera WiFi Full HD",
        "category": "Wifi Gizli Kameralar",
        "categorySlug": "wifi-gizli-kameralar",
        "price": 3750,
        "oldPrice": 5590,
        "discountPercent": 33,
        "stock": 23,
        "rating": 5,
        "reviewCount": 57,
        "isBestseller": True,
        "isFeatured": True,
        "isSuperDeal": False,
        "sourceImages": [
            "https://i0.shbdn.com/photos/91/62/71/x5_132091627139s.jpg",
            "https://i0.shbdn.com/photos/91/62/71/x5_13209162710w9.jpg",
            "https://i0.shbdn.com/photos/91/62/71/x5_1320916271cg1.jpg",
            "https://i0.shbdn.com/photos/91/62/71/x5_1320916271w71.jpg",
            "https://i0.shbdn.com/photos/91/62/71/x5_1320916271hul.jpg",
        ],
        "shortDescription": (
            "Gerçek USB telefon şarj adaptörü formunda tasarlanan WiFi Full HD gizli kamera; prize "
            "takılı kaldığı sürece 7/24 kesintisiz çalışır, telefonunuzdan canlı izleme, sesli Full HD "
            "kayıt ve 128 GB'a kadar SD kart desteği sunar."
        ),
        "highlights": [
            "Sıradan bir USB telefon şarj adaptörü görünümüyle her ortamda %100 doğal duruş",
            "Aktif USB çıkışıyla telefon veya diğer cihazları şarj ederken gizli izleme devam eder",
            "Prize takılı kaldığı sürece 7/24 kesintisiz çalışma (pil bitme sorunu yok)",
            "WiFi üzerinden mobil uygulamayla istediğiniz yerden canlı sesli ve görüntülü izleme",
            "Full HD 1080P net video kalitesi ve 128 GB'a kadar microSD hafıza kartı desteği",
            "Hafif ve taşınabilir gövdesiyle ev, ofis ve otel odalarında saniyeler içinde kurulum",
        ],
        "specs": [
            {"label": "Form Faktörü", "value": "USB Duvar Şarj Adaptörü"},
            {"label": "Video Çözünürlüğü", "value": "Full HD 1080P Sesli Video"},
            {"label": "Bağlantı", "value": "WiFi P2P Canlı Uzaktan İzleme"},
            {"label": "Güç Beslemesi", "value": "220V Duvar Prizi (7/24 Aktif)"},
            {"label": "Hafıza Desteği", "value": "128 GB'a Kadar microSD Kart"},
            {"label": "USB Çıkışı", "value": "Aktif Telefon Şarj Desteği"},
            {"label": "Lens Yapısı", "value": "Görünmez Ön Panel Gizli Lens"},
            {"label": "Garanti", "value": "24 Ay Digi Güvenlik Garantisi"},
        ],
        "seoTitle": "Şarj Aleti Gizli Kamera WiFi Full HD Fiyatı | Digi Güvenlik",
        "seoDescription": (
            "Prize takılı 7/24 çalışan, telefon şarj edebilen, WiFi canlı izlemeli ve 128 GB SD kart "
            "destekli Şarj Aleti Gizli Kamera Full HD Digi Güvenlik'te. Ücretsiz kargo ve kapıda ödeme."
        ),
        "seoKeywords": "şarj aleti gizli kamera, adaptör gizli kamera wifi, priz şarj gizli kamera, full hd adaptör kamera",
        "seoSections": [
            {
                "title": "Şarj Aleti Gizli Kamera WiFi Full HD ile Her Prizde Görünmez Güvenlik",
                "content": (
                    "Şarj Aleti Gizli Kamera WiFi Full HD, modern yaşamın en yaygın aksesuarlarından biri "
                    "olan duvar tipi USB şarj adaptörünün içerisine yerleştirilmiş üst düzey bir güvenlik "
                    "kamerasıdır. Evlerde, ofislerde, otel odalarında veya mağazalarda prizde takılı duran "
                    "bir telefon şarj aleti kimsenin dikkatini çekmez. Montaj veya kablo çekme gerektirmeden "
                    "doğrudan duvar prizine ya da 3'lü uzatma prizine takılarak saniyeler içinde aktif hale gelir."
                ),
            },
            {
                "title": "Gerçek Şarj İşlevi ve Prize Takılı 7/24 Kesintisiz Çalışma",
                "content": (
                    "Bu akıllı adaptör yalnızca kamera olarak değil, aynı zamanda gerçek bir USB şarj "
                    "cihazı olarak da görev yapar; USB portuna kablonuzu bağlayarak telefonunuzu veya "
                    "aksesuarlarınızı şarj edebilirsiniz. Doğrudan prizden aldığı enerji sayesinde batarya "
                    "sınırlaması olmadan haftalarca kesintisiz çalışır ve kritik anlarda şarj bitmesi "
                    "riskini tamamen ortadan kaldırır."
                ),
            },
            {
                "title": "WiFi Canlı İzleme, Full HD Sesli Kayıt ve 128 GB SD Kart",
                "content": (
                    "Cihazı mekândaki WiFi ağına bağladığınızda ücretsiz mobil uygulama üzerinden dünyanın "
                    "her yerinden canlı yayını izleyebilir, dahili mikrofon sayesinde ortamdaki sesleri "
                    "de net biçimde duyabilirsiniz. 128 GB'a kadar microSD hafıza kartı desteği ile "
                    "1080P Full HD kayıtlar yerel bellekte saklanır; kart dolduğunda döngüsel kayıt "
                    "devreye girerek en eski dosyaların üzerine otomatik olarak yeni kayıtları yazar."
                ),
            },
            {
                "title": "Seyahat, Ofis ve Ev İçin Taşınabilir Profesyonel Çözüm",
                "content": (
                    "Cebinize veya çantanıza sığacak kadar kompakt olan Şarj Aleti Gizli Kamera, "
                    "yalnızca tek bir mekâna bağlı kalmak istemeyen kullanıcılar için idealdir. "
                    "İhtiyaç duyduğunuz her odaya veya iş seyahatlerinize yanınızda götürüp anında "
                    "güvenlik kamerası olarak kullanabilirsiniz."
                ),
            },
        ],
        "faqs": [
            {
                "question": "Adaptör gerçekten telefon şarj ediyor mu?",
                "answer": "Evet, üzerindeki USB portu aktiftir ve telefon ya da diğer USB cihazlarınızı normal şekilde şarj eder.",
            },
            {
                "question": "Ön yüzeydeki lens dışarıdan fark ediliyor mu?",
                "answer": "Hayır, kamera lensi özel kaplama arkasında gizlenmiştir ve dışarıdan kesinlikle belli olmaz.",
            },
            {
                "question": "İnternet olmadan sadece hafıza kartına kayıt yapar mı?",
                "answer": "Evet, WiFi bağlantısı olmayan ortamlarda bile taktığınız microSD karta sesli Full HD video kaydı alır.",
            },
            {
                "question": "Maksimum kaç GB hafıza kartı destekler?",
                "answer": "128 GB'a kadar Class 10 microSD kartları sorunsuz şekilde destekler.",
            },
            {
                "question": "Kargo gizli paketle mi gönderiliyor?",
                "answer": "Evet, tüm siparişler dışarıdan içeriği anlaşılmayacak şekilde kapalı paketle ücretsiz kargolanır.",
            },
        ],
        "reviews": [
            {
                "id": "rev-413-1",
                "author": "Onur K.",
                "city": "İstanbul",
                "rating": 5,
                "date": "28 Kasım 2026",
                "comment": "İş yerindeki masamın yanındaki prize taktım, gerçek şarj aleti gibi kablo da takılı. Sıfır şüphe.",
                "verified": True,
            },
            {
                "id": "rev-413-2",
                "author": "Mert S.",
                "city": "Ankara",
                "rating": 5,
                "date": "24 Kasım 2026",
                "comment": "Seyahatlerde otel odasında da kullanıyorum, kurulumu çok pratik ve görüntüsü cam gibi.",
                "verified": True,
            },
            {
                "id": "rev-413-3",
                "author": "Berna T.",
                "city": "İzmir",
                "rating": 5,
                "date": "19 Kasım 2026",
                "comment": "Hem telefon şarj ediyor hem telefondan canlı izleniyor. Gerçekten çok kaliteli ürün.",
                "verified": True,
            },
        ],
        "slide2_label": "ŞARJ ALETİ WİFİ KAMERA",
        "slide2_features": [
            ("GERÇEK ŞARJ ALETİ", "USB portundan telefon şarj ederken gizli izleme.", ORANGE),
            ("WİFİ CANLI İZLEME", "Mobil uygulama üzerinden her yerden canlı bağlantı.", SKY),
            ("FULL HD 1080P", "Net video ve yüksek hassasiyetli ses kaydı.", GREEN),
            ("128 GB SD DESTEĞİ", "Uzun süreli yerel arşiv ve döngüsel kayıt.", PURPLE),
            ("7/24 PRİZ GÜCÜ", "Şarj derdi olmadan prize takılı kesintisiz çalışma.", AMBER),
            ("TAŞINABİLİR YAPI", "Ev, ofis ve seyahatlerde saniyeler içinde kurulum.", ROSE),
        ],
        "slide3_pill": "7/24 PRİZDE WİFİ FULL HD",
        "slide3_cards": [
            ("GİZLİ ÖN PANEL LENS", "Adaptör gövdesinde dışarıdan fark edilmeyen 1080P kamera."),
            ("AKTİF USB ÇIKIŞI", "Günlük şarj ihtiyacını karşılayan gerçek güç çıkışı."),
            ("128 GB & WİFİ KARTI", "P2P canlı yayın ve kesintisiz yerel kayıt mimarisi."),
        ],
        "slide4_steps": [
            ("KARTI TAK", "128 GB'a kadar microSD kartı gizli yuvaya yerleştirin."),
            ("PRİZE TAK", "Adaptörü duvar veya masa prizine takıp güç verin."),
            ("CANLI İZLE", "WiFi bağlantısı sonrası telefondan 7/24 takip edin."),
        ],
        "slide4_uses": [
            ("OFİS & ÇALIŞMA", "Masa prizinde dikkat çekmeyen sürekli gözetim."),
            ("EV & SALON", "Montaj gerektirmeyen pratik ev içi güvenlik."),
            ("OTEL & SEYAHAT", "Taşınabilir yapısıyla konaklamalarda kişisel koruma."),
            ("MAĞAZA & KASA", "Tezgâh çevresinde sesli ve görüntülü kontrol."),
        ],
    },
    {
        "id": 414,
        "sku": "DTX-1414",
        "slug": "gece-goruslu-dugme-gizli-kamera-wifi",
        "name": "Gece Görüşlü Düğme Gizli Kamera WiFi 1080P",
        "category": "Wifi Gizli Kameralar",
        "categorySlug": "wifi-gizli-kameralar",
        "price": 3500,
        "oldPrice": 5250,
        "discountPercent": 33,
        "stock": 18,
        "rating": 4.9,
        "reviewCount": 41,
        "isBestseller": False,
        "isFeatured": True,
        "isSuperDeal": False,
        "sourceImages": [
            "https://i0.shbdn.com/photos/05/78/45/x5_1311057845391.jpg",
            "https://i0.shbdn.com/photos/05/78/45/x5_1311057845d6a.jpg",
            "https://i0.shbdn.com/photos/05/78/45/x5_1311057845vbb.jpg",
            "https://i0.shbdn.com/photos/05/78/45/x5_13110578453yg.jpg",
            "https://i0.shbdn.com/photos/05/78/45/x5_1311057845j4d.jpg",
        ],
        "shortDescription": (
            "Kızılötesi gece görüşlü mikro düğme lensiyle karanlık ortamlarda bile net görüntü alan "
            "1080P WiFi gizli kamera; 2 adet şarjlı piliyle yaklaşık 20 saat çalışır, telefondan canlı "
            "izleme ve 128 GB'a kadar SD kart desteği sunar."
        ),
        "highlights": [
            "Görünmez kızılötesi (IR) gece görüş LED'leri sayesinde zifiri karanlıkta bile net kayıt",
            "2 adet şarjlı pil ve USB kablo setiyle yaklaşık 20 saat kesintisiz çalışma süresi",
            "WiFi bağlantısı ile mobil uygulamadan gündüz ve gece canlı uzaktan izleme",
            "Full HD 1080P çözünürlükte sesli ve görüntülü yüksek kaliteli kayıt",
            "128 GB'a kadar microSD hafıza kartı desteği ile uzun süreli depolama",
            "Mikro düğme kamera başlığı ve esnek kablo ile her ortama kolay gizleme",
        ],
        "specs": [
            {"label": "Gece Görüş", "value": "Görünmez Kızılötesi (IR) Gece Görüşü"},
            {"label": "Lens Tipi", "value": "Yeni Nesil Mikro Düğme Lens"},
            {"label": "Video Çözünürlüğü", "value": "Full HD 1080P + Ses Kaydı"},
            {"label": "Batarya Süresi", "value": "2 Adet Şarjlı Pil ile ~20 Saat"},
            {"label": "Bağlantı", "value": "WiFi P2P Canlı Uzaktan İzleme"},
            {"label": "Hafıza Desteği", "value": "128 GB'a Kadar microSD Kart"},
            {"label": "Kutu İçeriği", "value": "Kamera, 2x Şarjlı Pil, USB Kablo"},
            {"label": "Garanti", "value": "24 Ay Digi Güvenlik Garantisi"},
        ],
        "seoTitle": "Gece Görüşlü Düğme Gizli Kamera WiFi 1080P | Digi Güvenlik",
        "seoDescription": (
            "Karanlıkta net çeken gece görüşlü, 20 saat pil ömürlü, WiFi canlı izlemeli ve 128 GB SD kart "
            "destekli Düğme Gizli Kamera Digi Güvenlik'te. Kapıda ödeme ve ücretsiz kargo."
        ),
        "seoKeywords": "gece görüşlü düğme kamera, kızılötesi gizli kamera, 20 saat gece görüşlü kamera, wifi düğme kamera",
        "seoSections": [
            {
                "title": "Gece Görüşlü Düğme Gizli Kamera ile Karanlıkta Bile Kesintisiz Netlik",
                "content": (
                    "Gece Görüşlü Düğme Gizli Kamera WiFi 1080P, yalnızca gün ışığında değil, ışıkların "
                    "tamamen kapalı olduğu gece saatlerinde de net görüntü alabilmek için geliştirilmiş "
                    "ileri seviye bir mikro kamera sistemidir. Lens çevresine yerleştirilen görünmez kızılötesi "
                    "(IR) gece görüş LED'leri, insan gözünün fark edemeyeceği bir dalga boyunda çalışarak "
                    "zifiri karanlıkta bile ortamı aydınlatır ve net siyah-beyaz gece kaydı oluşturur."
                ),
            },
            {
                "title": "20 Saatlik Çift Pil Gücü ve USB Sürekli Besleme Desteği",
                "content": (
                    "Paket içeriğinde gönderilen 2 adet yüksek kapasiteli şarjlı pil ve USB bağlantı kablosu, "
                    "cihaza tek kurulumda yaklaşık 20 saate kadar kesintisiz çalışma imkânı tanır. Bu sayede "
                    "elektrik prizinin bulunmadığı depolarda, araçlarda veya gece boyu süren görevlerde "
                    "enerji kesintisi yaşamazsınız. İhtiyaç halinde USB üzerinden powerbank veya prize "
                    "bağlanarak sınırsız süre boyunca da çalıştırılabilir."
                ),
            },
            {
                "title": "WiFi Canlı İzleme, 1080P Ses Kaydı ve 128 GB Hafıza Kartı",
                "content": (
                    "WiFi bağlantısı sayesinde iOS ve Android telefonunuzdan gece ya da gündüz dilediğiniz "
                    "an canlı yayına bağlanabilirsiniz. Full HD 1080P video kaydına eşlik eden dahili "
                    "mikrofon, ortamdaki sesleri de net şekilde yakalar. 128 GB'a kadar microSD kart "
                    "desteği ile tüm gece ve gündüz kayıtları güvenle arşivlenir."
                ),
            },
            {
                "title": "Gece Güvenliği Gerektiren Depo, Ofis ve Ev Alanları İçin İdeal",
                "content": (
                    "Işıkların kapandığı mesai sonrası ofislerde, gece çocuk odası kontrolünde, kiler ve "
                    "depo güvenliğinde standart düğme kameraların yetersiz kaldığı karanlık ortamlarda "
                    "kızılötesi gece görüşü sayesinde kusursuz sonuç verir."
                ),
            },
        ],
        "faqs": [
            {
                "question": "Gece görüşü açıkken dışarıdan kırmızı ışık görünür mü?",
                "answer": "Hayır, görünmez IR (kızılötesi) LED teknolojisi sayesinde karanlıkta dışarıdan fark edilen parlak bir ışık oluşmaz.",
            },
            {
                "question": "Şarjı gerçekten 20 saat gidiyor mu?",
                "answer": "Evet, kutuyla gelen 2 adet şarjlı pil ile yaklaşık 20 saate kadar kesintisiz kayıt alabilirsiniz.",
            },
            {
                "question": "Gece görüşü otomatik mi devreye giriyor?",
                "answer": "Evet, ortam ışığı azaldığında veya uygulama üzerinden seçtiğinizde gece görüş modu otomatik olarak aktifleşir.",
            },
            {
                "question": "Kaç GB hafıza kartı destekliyor?",
                "answer": "128 GB'a kadar microSD hafıza kartlarını destekler.",
            },
            {
                "question": "Telefondan canlı izlerken ses duyulur mu?",
                "answer": "Evet, dahili mikrofon sayesinde canlı yayın sırasında ortam sesini de net şekilde duyabilirsiniz.",
            },
        ],
        "reviews": [
            {
                "id": "rev-414-1",
                "author": "Zafer M.",
                "city": "İstanbul",
                "rating": 5,
                "date": "27 Kasım 2026",
                "comment": "Gece zifiri karanlıkta bile odanın içini çok net gösteriyor. Işık vermemesi en güzel yanı.",
                "verified": True,
            },
            {
                "id": "rev-414-2",
                "author": "Kadir E.",
                "city": "Bursa",
                "rating": 5,
                "date": "22 Kasım 2026",
                "comment": "Çift pil sayesinde gece-gündüz kesintisiz çekim yapıyor. Kalitesi çok iyi.",
                "verified": True,
            },
            {
                "id": "rev-414-3",
                "author": "Derya H.",
                "city": "Ankara",
                "rating": 5,
                "date": "17 Kasım 2026",
                "comment": "WiFi üzerinden gece canlı açıp bakabiliyorum, kurulumda destek hattı hemen yardımcı oldu.",
                "verified": True,
            },
        ],
        "slide2_label": "GECE GÖRÜŞLÜ DÜĞME WİFİ",
        "slide2_features": [
            ("IR GECE GÖRÜŞÜ", "Zifiri karanlıkta bile görünmez kızılötesi net kayıt.", ORANGE),
            ("20 SAAT PİL ÖMRÜ", "2 adet şarjlı pil ile gece-gündüz kesintisiz güç.", SKY),
            ("WİFİ CANLI İZLEME", "Mobil uygulamadan 7/24 uzaktan canlı takip.", GREEN),
            ("128 GB SD DESTEĞİ", "Yüksek kapasiteli microSD kart ile uzun arşiv.", PURPLE),
            ("FULL HD 1080P", "Net video ve yüksek hassasiyetli ses kaydı.", AMBER),
            ("MİKRO DÜĞME LENS", "Dar alanlara ve eşya içlerine kolay gizlenme.", ROSE),
        ],
        "slide3_pill": "GECE GÖRÜŞLÜ 20 SAAT + WİFİ",
        "slide3_cards": [
            ("GÖRÜNMEZ IR LED LENS", "Karanlıkta parlamadan net gece görüntüsü alan mikro optik."),
            ("2x ŞARJLI PİL SETİ", "20 saate varan kesintisiz saha ve gece çalışma gücü."),
            ("WİFİ & 128 GB SD", "Anlık mobil izleme ve geniş yerel kayıt kapasitesi."),
        ],
        "slide4_steps": [
            ("PİL & KART TAK", "2 adet şarjlı pili ve microSD kartı cihaza takın."),
            ("KONUMLANDIR", "Gece görüşlü mikro lensi hedef alana yönlendirin."),
            ("GECE/GÜNDÜZ İZLE", "WiFi üzerinden telefonunuzdan 20 saat canlı takip edin."),
        ],
        "slide4_uses": [
            ("KARANLIK DEPO", "Işık olmayan stok alanlarında gece boyu güvenlik."),
            ("GECE BAKICI TAKİBİ", "Uyku saatlerinde çocuk ve bebek odası kontrolü."),
            ("MESAİ DIŞI OFİS", "Işıklar kapandıktan sonra iş yeri denetimi."),
            ("ARAÇ & GARAJ", "Gece park halindeki araç ve garaj çevresi koruması."),
        ],
    },
    {
        "id": 415,
        "sku": "DTX-1415",
        "slug": "kalem-gizli-kamera-full-hd-64gb",
        "name": "Kalem Gizli Kamera Full HD 64 GB Destekli",
        "category": "Kalem Gizli Kameralar",
        "categorySlug": "kalem-gizli-kameralar",
        "price": 2600,
        "oldPrice": 3950,
        "discountPercent": 34,
        "stock": 30,
        "rating": 4.8,
        "reviewCount": 46,
        "isBestseller": True,
        "isFeatured": False,
        "isSuperDeal": False,
        "sourceImages": [
            "https://i0.shbdn.com/photos/06/81/76/x5_131806817675n.jpg",
            "https://i0.shbdn.com/photos/06/81/76/x5_131806817646c.jpg",
            "https://i0.shbdn.com/photos/06/81/76/x5_1318068176leu.jpg",
            "https://i0.shbdn.com/photos/06/81/76/x5_1318068176sc4.jpg",
            "https://i0.shbdn.com/photos/06/81/76/x5_1318068176j9e.jpg",
        ],
        "shortDescription": (
            "Gerçek yazı yazabilen şık tükenmez kalem formunda Full HD gizli kamera; klipsi sayesinde "
            "gömlek cebinde veya masa üstünde doğal durur, 64 GB'a kadar SD kart desteği ve tek şarjla "
            "yaklaşık 2 saat kesintisiz sesli video kaydı sunar."
        ),
        "highlights": [
            "Gerçek mürekkepli yazma fonksiyonuna sahip şık metalik tükenmez kalem gövdesi",
            "Full HD 1080P çözünürlükte sesli ve görüntülü net video kaydı",
            "Dahili bataryası ile tek şarjda yaklaşık 2 saat kesintisiz çalışma süresi",
            "64 GB'a kadar microSD hafıza kartı desteği ile geniş video arşivi",
            "Sürgülü gizli lens kapağı sayesinde kayıt dışında kamera gözü tamamen kapanır",
            "Tek tuşla pratik başlat/durdur kontrolü ve bilgisayara doğrudan USB aktarımı",
        ],
        "specs": [
            {"label": "Gövde Yapısı", "value": "Gerçek Yazan Şık Tükenmez Kalem"},
            {"label": "Video Kalitesi", "value": "Full HD 1080P Sesli Video"},
            {"label": "Batarya Ömrü", "value": "Tek Şarjda Yaklaşık 2 Saat"},
            {"label": "Hafıza Desteği", "value": "64 GB'a Kadar microSD Kart"},
            {"label": "Lens Koruması", "value": "Sürgülü Gizli Kamera Kapağı"},
            {"label": "Kullanım", "value": "Tek Tuş Kayıt + Yazı Yazma"},
            {"label": "Bağlantı", "value": "USB ile PC / Mac Doğrudan Aktarım"},
            {"label": "Garanti", "value": "24 Ay Digi Güvenlik Garantisi"},
        ],
        "seoTitle": "Kalem Gizli Kamera Full HD 64 GB Destekli Fiyatı | Digi Güvenlik",
        "seoDescription": (
            "Gerçek yazabilen tükenmez kalem tasarımlı, 2 saat pil ömürlü, 64 GB SD kart destekli ve "
            "sesli Full HD kayıt yapan Kalem Gizli Kamera Digi Güvenlik'te."
        ),
        "seoKeywords": "kalem gizli kamera, full hd kalem kamera, 64gb kalem kamera, toplantı kalem kamera",
        "seoSections": [
            {
                "title": "Kalem Gizli Kamera Full HD ile Her An Taşınabilir Kayıt Gücü",
                "content": (
                    "Kalem Gizli Kamera Full HD 64 GB Destekli, toplantılarda, seminerlerde, saha "
                    "ziyaretlerinde ve masa başı çalışmalarda cebinizde veya kalemliğinizde taşıyabileceğiniz "
                    "en klasik ve güvenilir taşınabilir kamera modelidir. Alt bölümü gerçek bir tükenmez "
                    "kalem olarak kağıda yazı yazabildiği için günlük iş akışınızda tamamen doğal bir "
                    "kırtasiye ürünü gibi kullanılır."
                ),
            },
            {
                "title": "Sürgülü Gizli Lens, Full HD Görüntü ve Net Ortam Sesi",
                "content": (
                    "Klips üzerindeki mikro kamera gözü, kullanılmadığı zamanlarda sürgülü mekanizmayla "
                    "kapatılarak tamamen görünmez hale getirilebilir. Kayıt başlatıldığında 1080P Full HD "
                    "çözünürlükte akıcı video ve dahili mikrofon aracılığıyla net ortam sesi yakalanır. "
                    "Gömlek cebine takıldığında karşı açıyı, masa üzerine bırakıldığında ise çalışma "
                    "alanını rahatça kadraja alır."
                ),
            },
            {
                "title": "2 Saatlik Dahili Batarya ve 64 GB Hafıza Kartı Desteği",
                "content": (
                    "Yüksek yoğunluklu dahili lityum bataryası tek şarjla yaklaşık 2 saat kesintisiz "
                    "sesli video kaydı yapabilir; bu süre pek çok toplantı ve görüşme için fazlasıyla "
                    "yeterlidir. 64 GB'a kadar microSD hafıza kartı desteği sayesinde yüksek çözünürlüklü "
                    "videoları güvenle depolayabilir, gövdenin orta kısmından açılan USB bağlantısı veya "
                    "kart okuyucu ile bilgisayarınıza anında aktarabilirsiniz."
                ),
            },
            {
                "title": "Tek Tuşla Kolay Kullanım ve Şık Ergonomi",
                "content": (
                    "Üst kısımdaki tek kontrol düğmesi sayesinde karmaşık ayarlarla uğraşmadan saniyeler "
                    "içinde kayıt başlatıp durdurabilirsiniz. Zarif siyah ve metalik detaylara sahip gövdesi "
                    "iş dünyasında takım elbise ve gömlek ceplerine mükemmel uyum sağlar."
                ),
            },
        ],
        "faqs": [
            {
                "question": "Kalem gerçekten yazı yazıyor mu?",
                "answer": "Evet, alt ucundaki mekanizma çevrilerek gerçek tükenmez kalem olarak not alabilirsiniz.",
            },
            {
                "question": "Tek şarjla kaç saat kayıt alır?",
                "answer": "Dahili bataryası ile tam şarjda yaklaşık 2 saat kesintisiz sesli video kaydı yapar.",
            },
            {
                "question": "Kayıt sırasında üzerinde ışık yanar mı?",
                "answer": "Hayır, kayıt başladıktan sonra uyarı ışığı tamamen söner ve gizli biçimde kaydeder.",
            },
            {
                "question": "Kaç GB hafıza kartı destekliyor?",
                "answer": "64 GB'a kadar microSD hafıza kartlarını sorunsuz destekler.",
            },
            {
                "question": "Kayıtları bilgisayarda izlemek için program gerekir mi?",
                "answer": "Hayır, standart AVI/MP4 video formatında kaydettiği için Windows ve Mac bilgisayarlarda ek program olmadan izlenir.",
            },
        ],
        "reviews": [
            {
                "id": "rev-415-1",
                "author": "Volkan Y.",
                "city": "İstanbul",
                "rating": 5,
                "date": "25 Kasım 2026",
                "comment": "Gömlek cebinde hiç sırıtmıyor, sürgülü lens kapağı çok akıllıca düşünülmüş.",
                "verified": True,
            },
            {
                "id": "rev-415-2",
                "author": "Ahmet B.",
                "city": "Ankara",
                "rating": 5,
                "date": "20 Kasım 2026",
                "comment": "2 saatlik şarjı toplantılar için tam yetiyor, ses kalitesi de gayet net.",
                "verified": True,
            },
            {
                "id": "rev-415-3",
                "author": "Sibel Ö.",
                "city": "İzmir",
                "rating": 5,
                "date": "15 Kasım 2026",
                "comment": "Gerçek kalem gibi yazması büyük artı, USB ile bilgisayara hemen aktarıyorum.",
                "verified": True,
            },
        ],
        "slide2_label": "FULL HD KALEM GİZLİ KAMERA",
        "slide2_features": [
            ("FULL HD 1080P", "Net video ve yüksek hassasiyetli ses kaydı.", ORANGE),
            ("2 SAAT KESİNTİSİZ", "Dahili batarya ile tam toplantı süresi kayıt gücü.", SKY),
            ("64 GB SD DESTEĞİ", "Yüksek kapasiteli microSD kart ile geniş arşiv.", GREEN),
            ("GERÇEK YAZAN KALEM", "Şık tükenmez kalem gövdesiyle %100 doğal kullanım.", PURPLE),
            ("SÜRGÜLÜ GİZLİ LENS", "Kullanılmadığında lensi tamamen kapatan mekanizma.", AMBER),
            ("TEK TUŞ KONTROL", "Saniyeler içinde kolay başlatma ve USB aktarım.", ROSE),
        ],
        "slide3_pill": "GERÇEK KALEM + 1080P KAYIT",
        "slide3_cards": [
            ("SÜRGÜLÜ KLİPS LENS", "Klips üstünde gizlenebilen Full HD optik kamera gözü."),
            ("2 SAAT DAHİLİ PİL", "Tek şarjda 2 saate kadar kesintisiz video ve ses kaydı."),
            ("64 GB & USB GÖVDE", "Orta gövdeden açılan microSD ve USB bağlantı yapısı."),
        ],
        "slide4_steps": [
            ("KARTI TAK", "64 GB'a kadar microSD kartı gövde içi yuvaya takın."),
            ("TEK TUŞLA BAŞLAT", "Üst butona basarak sesli Full HD kaydı başlatın."),
            ("PC'YE AKTAR", "Kayıt sonrası USB veya kartla bilgisayarda izleyin."),
        ],
        "slide4_uses": [
            ("TOPLANTI & EĞİTİM", "Not alırken önemli sunum ve görüşmeleri kaydetme."),
            ("GÖMLEK CEBİ", "Klipsi sayesinde hareket halindeyken pratik çekim."),
            ("MASA ÜSTÜ & OFİS", "Kalemlik veya ajanda üzerinde doğal konumlandırma."),
            ("SAHA DENETİMİ", "Kompakt yapısıyla her yere kolayca taşınabilen koruma."),
        ],
    },
    {
        "id": 416,
        "sku": "DTX-1416",
        "slug": "araba-anahtari-gizli-kamera-full-hd",
        "name": "Araba Anahtarı Gizli Kamera Full HD 64 GB Destekli",
        "category": "Anahtarlık Gizli Kameralar",
        "categorySlug": "anahtarlik-gizli-kameralar",
        "price": 4000,
        "oldPrice": 5950,
        "discountPercent": 33,
        "stock": 16,
        "rating": 4.9,
        "reviewCount": 33,
        "isBestseller": False,
        "isFeatured": True,
        "isSuperDeal": False,
        "sourceImages": [
            "https://i0.shbdn.com/photos/13/29/35/x5_13171329353tk.jpg",
            "https://i0.shbdn.com/photos/13/29/35/x5_131713293545c.jpg",
            "https://i0.shbdn.com/photos/13/29/35/x5_1317132935glw.jpg",
            "https://i0.shbdn.com/photos/13/29/35/x5_1317132935e2x.jpg",
            "https://i0.shbdn.com/photos/13/29/35/x5_1317132935knj.jpg",
        ],
        "shortDescription": (
            "Gerçekçi oto kumandası tasarımında üretilen Araba Anahtarı Gizli Kamera; tek şarjla "
            "yaklaşık 2 saat kesintisiz sesli Full HD video kaydı yapar, 64 GB'a kadar hafıza kartı "
            "desteğiyle masa üstünde ve elde hiçbir dikkat çekmez."
        ),
        "highlights": [
            "Orijinal otomobil uzaktan kumandası görünümünde ergonomik ve ağır gövde",
            "Full HD 1080P çözünürlükte net görüntü ve senkronize ortam ses kaydı",
            "Dahili bataryası ile tek şarjda yaklaşık 2 saat kesintisiz çalışma süresi",
            "64 GB'a kadar microSD hafıza kartı desteği ile yüksek kapasiteli video arşivi",
            "Anahtarlık halkası sayesinde cebinizde, elinizde veya masa üzerinde %100 doğal duruş",
            "Gizli microSD ve USB portu ile kablosuz/sürücüsüz kolay dosya aktarımı",
        ],
        "specs": [
            {"label": "Tasarım", "value": "Oto Kumandası / Araba Anahtarı Formu"},
            {"label": "Video Çözünürlüğü", "value": "Full HD 1080P Sesli Video"},
            {"label": "Batarya Süresi", "value": "Yaklaşık 2 Saat Kesintisiz Kayıt"},
            {"label": "Hafıza Desteği", "value": "64 GB'a Kadar microSD Kart"},
            {"label": "Ses Özelliği", "value": "Dahili Yüksek Hassasiyetli Mikrofon"},
            {"label": "Kontrol", "value": "Anahtar Tuşları Üzerinden Gizli Başlatma"},
            {"label": "Veri Aktarımı", "value": "USB Bağlantısı ile PC / Mac Uyumlu"},
            {"label": "Garanti", "value": "24 Ay Digi Güvenlik Garantisi"},
        ],
        "seoTitle": "Araba Anahtarı Gizli Kamera Full HD 64 GB | Digi Güvenlik",
        "seoDescription": (
            "Oto kumandası görünümlü, 2 saat pil ömürlü, 64 GB SD kart destekli ve sesli Full HD "
            "video kaydeden Araba Anahtarı Gizli Kamera Digi Güvenlik'te. Kapıda ödeme ile sipariş verin."
        ),
        "seoKeywords": "araba anahtarı gizli kamera, anahtarlık gizli kamera, oto anahtarı kamera, 64gb anahtarlık kamera",
        "seoSections": [
            {
                "title": "Araba Anahtarı Gizli Kamera ile Günlük Hayatta Kusursuz Kamuflaj",
                "content": (
                    "Araba Anahtarı Gizli Kamera Full HD 64 GB Destekli, kafe masasında, ofis toplantı "
                    "odasında veya araç içinde her gün görmeye alışık olduğumuz modern bir otomobil "
                    "uzaktan kumandası formunda tasarlanmıştır. Masa üzerine bırakılan bir araba anahtarı "
                    "hiçbir ortamda yadırganmadığı için en doğal gizli çekim çözümlerinden biridir."
                ),
            },
            {
                "title": "Full HD 1080P Sesli Video ve 2 Saatlik Kesintisiz Batarya",
                "content": (
                    "Anahtarın ön ucuna gizlenmiş yüksek çözünürlüklü lens, 1080P Full HD kalitesinde "
                    "net görüntüler yakalarken dahili mikrofonu da ortamdaki konuşmaları berrak biçimde "
                    "kaydeder. Dahili şarjlı bataryası tek dolumda yaklaşık 2 saat boyunca kesintisiz "
                    "video kaydı gerçekleştirebilir. Gövde üzerindeki kumanda butonları üzerinden tek "
                    "basışla kayıt başlatılıp durdurulabilir."
                ),
            },
            {
                "title": "64 GB Hafıza Kartı Desteği ve Gizli USB Portu",
                "content": (
                    "Cihazın yan veya alt kapağı altında tamamen gizlenmiş microSD kart yuvası 64 GB'a "
                    "kadar hafıza kartlarını destekler. Kayıtlarınızı izlemek istediğinizde kutudan çıkan "
                    "USB kablosuyla bilgisayarınıza bağlamanız yeterlidir; herhangi bir ek sürücü "
                    "kurmadan tüm video dosyalarına saniyeler içinde erişebilirsiniz."
                ),
            },
            {
                "title": "Dayanıklı Malzeme ve Taşınabilir Güvenlik Avantajı",
                "content": (
                    "Metalik çerçeve ve kaliteli ABS kaplaması sayesinde elde tutulduğunda gerçek bir "
                    "otomobil anahtarı ağırlığı ve hissiyatı verir. Diğer anahtarlarınızla birlikte "
                    "anahtarlık halkasına takılarak her an yanınızda taşınabilir."
                ),
            },
        ],
        "faqs": [
            {
                "question": "Şarjı ne kadar süre kayıt alır?",
                "answer": "Tam şarj ile yaklaşık 2 saat kesintisiz sesli Full HD video kaydı yapar.",
            },
            {
                "question": "Kayıt yaparken ışık yanıyor mu?",
                "answer": "Hayır, kayıt başladığını bildiren kısa titreşim/onay sonrasında dışarıdan hiçbir ışık yanmaz.",
            },
            {
                "question": "64 GB hafıza kartı yeterli mi?",
                "answer": "Evet, 64 GB microSD kart ile saatlerce Full HD sesli video kaydı depolayabilirsiniz.",
            },
            {
                "question": "WiFi ile telefondan izlenir mi?",
                "answer": "Bu model doğrudan hafıza kartına Full HD kayıt alan taşınabilir bir anahtarlık kameradır; kayıtları PC veya OTG telefonla izleyebilirsiniz.",
            },
            {
                "question": "Garanti ve paketleme nasıl?",
                "answer": "24 ay Digi Güvenlik garantilidir ve dışarıdan içeriği belli olmayan gizli paketle ücretsiz gönderilir.",
            },
        ],
        "reviews": [
            {
                "id": "rev-416-1",
                "author": "Tarık Ş.",
                "city": "İstanbul",
                "rating": 5,
                "date": "26 Kasım 2026",
                "comment": "Gerçek araba anahtarından ayırt etmek imkânsız, masaya koyduğumda kimse fark etmiyor.",
                "verified": True,
            },
            {
                "id": "rev-416-2",
                "author": "Barış Ö.",
                "city": "Ankara",
                "rating": 5,
                "date": "21 Kasım 2026",
                "comment": "Görüntü netliği ve ses kaydı çok başarılı. 2 saat kesintisiz çekti.",
                "verified": True,
            },
            {
                "id": "rev-416-3",
                "author": "Ece L.",
                "city": "İzmir",
                "rating": 5,
                "date": "16 Kasım 2026",
                "comment": "Malzeme kalitesi çok sağlam, kargo hızlı ve gizli paketle geldi.",
                "verified": True,
            },
        ],
        "slide2_label": "ARABA ANAHTARI GİZLİ KAMERA",
        "slide2_features": [
            ("OTO ANAHTARI FORMU", "Gerçekçi kumanda tasarımıyla masada ve elde sıfır şüphe.", ORANGE),
            ("FULL HD 1080P", "Net video ve yüksek hassasiyetli ortam ses kaydı.", SKY),
            ("2 SAAT PİL ÖMRÜ", "Dahili bataryasıyla tek şarjda 2 saat kesintisiz çekim.", GREEN),
            ("64 GB SD DESTEĞİ", "Uzun süreli kayıtlar için geniş hafıza kartı yuvası.", PURPLE),
            ("GİZLİ BUTONLAR", "Kumanda tuşlarıyla kolay ve sessiz kayıt başlatma.", AMBER),
            ("USB KOLAY AKTARIM", "Sürücü gerektirmeden PC ve Mac üzerinden anında izleme.", ROSE),
        ],
        "slide3_pill": "OTO KUMANDA FULL HD 64GB",
        "slide3_cards": [
            ("ÖN UÇ MİKRO LENS", "Anahtar gövdesine tam gizlenmiş 1080P kamera gözü."),
            ("2 SAAT LİTYUM PİL", "Taşınabilir görevler için optimize edilmiş dahili batarya."),
            ("GİZLİ KART & USB", "Kapak altında korunan 64 GB SD ve şarj yuvası."),
        ],
        "slide4_steps": [
            ("KARTI TAK", "64 GB'a kadar microSD kartı gizli yuvaya yerleştirin."),
            ("TUŞLA BAŞLAT", "Kumanda butonuna basarak Full HD kaydı başlatın."),
            ("BİLGİSAYARDA İZLE", "USB kablosuyla bağlanıp kayıtları hemen izleyin."),
        ],
        "slide4_uses": [
            ("MASA ÜSTÜ GÖRÜŞME", "Kafe ve ofis masasında tamamen doğal duruş."),
            ("ARAÇ İÇİ GÜVENLİK", "Torpido veya konsol üzerinde pratik çekim."),
            ("SAHA ZİYARETLERİ", "Anahtarlıkta taşınabilen hafif ve hızlı çözüm."),
            ("GÜNLÜK KORUMA", "Her an yanınızda bulundurabileceğiniz kişisel kamera."),
        ],
    },
    {
        "id": 417,
        "sku": "DTX-1417",
        "slug": "akim-korumali-coklu-priz-gizli-kamera-wifi",
        "name": "Akım Korumalı Çoklu Priz Gizli Kamera WiFi Full HD",
        "category": "Wifi Gizli Kameralar",
        "categorySlug": "wifi-gizli-kameralar",
        "price": 4000,
        "oldPrice": 5950,
        "discountPercent": 33,
        "stock": 17,
        "rating": 5,
        "reviewCount": 38,
        "isBestseller": False,
        "isFeatured": True,
        "isSuperDeal": False,
        "sourceImages": [
            "https://i0.shbdn.com/photos/86/25/67/x5_13268625676pt.jpg",
            "https://i0.shbdn.com/photos/86/25/67/x5_1326862567t7t.jpg",
        ],
        "shortDescription": (
            "Akım korumalı çoklu grup priz formunda geliştirilen WiFi Full HD gizli kamera; değerli "
            "elektronik cihazlarınızı korurken 220V hat üzerinden 7/24 kesintisiz çalışır, mobil "
            "uygulamadan canlı izleme ve 128 GB SD kart kaydı sunar."
        ),
        "highlights": [
            "Akım korumalı kablolu çoklu priz tasarımıyla ofis ve ev cihazlarına tam uyum",
            "Yüksek voltaj dalgalanmalarına karşı koruma sağlayan güvenli priz mimarisi",
            "WiFi üzerinden mobil uygulama ile dünyanın her yerinden canlı sesli izleme",
            "Full HD 1080P netliğinde video kaydı ve senkronize ortam mikrofonu",
            "128 GB'a kadar microSD hafıza kartı desteği ile haftalarca yerel arşiv",
            "Montaj gerektirmeden fişe takıldığı anda 7/24 kesintisiz güvenlik takibi",
        ],
        "specs": [
            {"label": "Form Faktörü", "value": "Akım Korumalı Çoklu Grup Priz"},
            {"label": "Video Çözünürlüğü", "value": "Full HD 1080P Sesli Video"},
            {"label": "Bağlantı", "value": "WiFi P2P Canlı Uzaktan İzleme"},
            {"label": "Güç Beslemesi", "value": "220V Kablolu Şebeke Bağlantısı"},
            {"label": "Hafıza Desteği", "value": "128 GB'a Kadar microSD Kart"},
            {"label": "Koruma", "value": "Dahili Akım Koruma Devresi"},
            {"label": "Priz İşlevi", "value": "Aktif Çoklu Priz Kullanımı"},
            {"label": "Garanti", "value": "24 Ay Digi Güvenlik Garantisi"},
        ],
        "seoTitle": "Akım Korumalı Çoklu Priz Gizli Kamera WiFi Full HD | Digi Güvenlik",
        "seoDescription": (
            "Akım korumalı kablolu çoklu priz görünümünde WiFi canlı izlemeli, sesli Full HD kayıt alan "
            "ve 128 GB SD kart destekli gizli kamera Digi Güvenlik'te. Ücretsiz kargo ve kapıda ödeme."
        ),
        "seoKeywords": "akım korumalı priz gizli kamera, çoklu priz wifi kamera, grup priz gizli kamera, 1080p priz kamera",
        "seoSections": [
            {
                "title": "Akım Korumalı Çoklu Priz Gizli Kamera ile Üst Düzey Ofis ve Ev Güvenliği",
                "content": (
                    "Akım Korumalı Çoklu Priz Gizli Kamera WiFi Full HD, bilgisayar sistemlerinin, TV "
                    "ünitelerinin, yazıcıların ve profesyonel ofis ekipmanlarının bağlı olduğu çoklu priz "
                    "yapısının içerisine gizlenmiş yüksek performanslı bir güvenlik kamerasıdır. Standart "
                    "prizlerden farklı olarak akım korumalı gövdeye sahip olması, onu özellikle çalışma "
                    "masaları ve elektronik cihaz yoğunluğu olan alanlar için çok daha inandırıcı kılar."
                ),
            },
            {
                "title": "Hem Elektronik Cihaz Koruması Hem 7/24 Kesintisiz Kayıt",
                "content": (
                    "Çoklu priz üzerindeki aktif yuvalar günlük cihazlarınızı güvenle çalıştırırken, "
                    "dahili kamera modülü de 220V hattan sürekli güç alarak 7 gün 24 saat kesintisiz "
                    "görev yapar. Şarj bitmesi, pil ömrü kısalması veya montaj zahmeti olmadan prizi "
                    "istediğiniz köşeye konumlandırabilirsiniz."
                ),
            },
            {
                "title": "WiFi Canlı İzleme, Full HD Sesli Video ve 128 GB Hafıza",
                "content": (
                    "Cihaz WiFi ağına bağlandığında akıllı telefonunuzdaki uygulama üzerinden dilediğiniz "
                    "yerden canlı görüntüyü ve sesi takip edebilirsiniz. Full HD 1080P çözünürlük, "
                    "odadaki tüm hareketleri keskin biçimde kaydeder. 128 GB'a kadar microSD kart desteği "
                    "sayesinde geçmiş videoları uygulama üzerinden geriye sararak inceleyebilir, döngüsel "
                    "kayıt ile hafıza dolduğunda bile kesinti yaşamazsınız."
                ),
            },
            {
                "title": "Yönetici Odaları, Server Alanları ve Salonlar İçin İdeal",
                "content": (
                    "Kablolu yapısı sayesinde masanın kenarında, raf üzerinde veya duvar dibinde kolayca "
                    "açı verilebilen bu model; yönetici odaları, muhasebe birimleri, mağaza kasaları ve "
                    "ev salonlarında kusursuz bir gizli güvenlik çözümü sunar."
                ),
            },
        ],
        "faqs": [
            {
                "question": "Akım korumalı priz olarak gerçek cihazları çalıştırır mı?",
                "answer": "Evet, bilgisayar, monitör, modem veya televizyon gibi cihazlarınızı güvenle bağlayıp kullanabilirsiniz.",
            },
            {
                "question": "Kablo uzunluğu sayesinde açı ayarlamak kolay mı?",
                "answer": "Evet, kablolu grup priz formu sayesinde istediğiniz yöne ve açıya rahatlıkla yerleştirebilirsiniz.",
            },
            {
                "question": "Telefondan canlı izleme ve ses dinleme var mı?",
                "answer": "Evet, WiFi üzerinden ücretsiz mobil uygulamayla hem canlı görüntü hem de ortam sesini alabilirsiniz.",
            },
            {
                "question": "128 GB SD kart destekliyor mu?",
                "answer": "Evet, 128 GB'a kadar microSD hafıza kartlarını destekler ve döngüsel kayıt yapar.",
            },
            {
                "question": "Garanti ve kargo bilgisi nedir?",
                "answer": "24 ay Digi Güvenlik garantili olup ücretsiz ve gizli kargo ile kapıda ödeme seçeneğiyle gönderilir.",
            },
        ],
        "reviews": [
            {
                "id": "rev-417-1",
                "author": "Erdem G.",
                "city": "İstanbul",
                "rating": 5,
                "date": "27 Kasım 2026",
                "comment": "Muhasebe odasındaki bilgisayarların prizi olarak kullanıyoruz, akım korumalı olması çok doğal duruyor.",
                "verified": True,
            },
            {
                "id": "rev-417-2",
                "author": "Sinan K.",
                "city": "Bursa",
                "rating": 5,
                "date": "22 Kasım 2026",
                "comment": "Görüntüsü çok net, telefondan anlık bağlanmakta hiç sorun yaşamadım.",
                "verified": True,
            },
            {
                "id": "rev-417-3",
                "author": "Meltem A.",
                "city": "Ankara",
                "rating": 5,
                "date": "18 Kasım 2026",
                "comment": "Kaliteli malzeme, 128 GB kartla günlerce kayıt saklıyor.",
                "verified": True,
            },
        ],
        "slide2_label": "AKIM KORUMALI PRİZ WİFİ",
        "slide2_features": [
            ("AKIM KORUMALI GÖVDE", "Elektronik cihazları koruyan gerçek çoklu priz yapısı.", ORANGE),
            ("WİFİ CANLI İZLEME", "Mobil uygulama üzerinden her yerden anlık takip.", SKY),
            ("FULL HD 1080P", "Net video kalitesi ve yüksek hassasiyetli ses kaydı.", GREEN),
            ("128 GB SD DESTEĞİ", "Haftalarca geriye dönük arşiv ve döngüsel kayıt.", PURPLE),
            ("7/24 PRİZ GÜCÜ", "Şarj derdi olmadan kablo üzerinden kesintisiz enerji.", AMBER),
            ("KOLAY AÇI AYARI", "Kablolu tasarımıyla her köşeye ideal konumlandırma.", ROSE),
        ],
        "slide3_pill": "AKIM KORUMALI WİFİ 1080P",
        "slide3_cards": [
            ("GİZLİ ÖN PANEL LENS", "Priz gövdesine yerleştirilmiş fark edilmez Full HD kamera."),
            ("AKIM KORUMA DEVRESİ", "Bağlı cihazlar ve kamera modülü için güvenli elektrik."),
            ("WİFİ & 128 GB KART", "Kesintisiz P2P yayın ve yüksek kapasiteli yerel kayıt."),
        ],
        "slide4_steps": [
            ("KARTI TAK", "128 GB'a kadar microSD kartı gizli yuvaya yerleştirin."),
            ("FİŞİ TAK", "Akım korumalı prizi duvar prizine bağlayıp güç verin."),
            ("CANLI İZLE", "WiFi kurulumunu tamamlayıp telefondan izleyin."),
        ],
        "slide4_uses": [
            ("BİLGİSAYAR & OFİS", "Masa üstü veya altı bilgisayar sistemleriyle tam uyum."),
            ("MUHASEBE & KASA", "Finans ve satış noktalarında kesintisiz güvenlik."),
            ("TV ÜNİTESİ & SALON", "Ev elektroniği arasında dikkat çekmeyen koruma."),
            ("SUNUCU & DEPO", "Teknik odalarda doğal görünümlü 7/24 gözetim."),
        ],
    },
    {
        "id": 418,
        "sku": "DTX-1418",
        "slug": "gece-goruslu-7-gun-kayit-alan-gizli-kamera",
        "name": "Gece Görüşlü 7 Gün Kayıt Alan Gizli Kamera Full HD",
        "category": "Aksesuar Gizli Kameralar",
        "categorySlug": "aksesuar-gizli-kameralar",
        "price": 3750,
        "oldPrice": 5590,
        "discountPercent": 33,
        "stock": 21,
        "rating": 4.9,
        "reviewCount": 47,
        "isBestseller": True,
        "isFeatured": True,
        "isSuperDeal": False,
        "sourceImages": [
            "https://i0.shbdn.com/photos/21/68/07/x5_1348216807e81.jpg",
            "https://i0.shbdn.com/photos/21/68/07/x5_1348216807vuw.jpg",
            "https://i0.shbdn.com/photos/21/68/07/x5_1348216807bh8.jpg",
            "https://i0.shbdn.com/photos/21/68/07/x5_1348216807mht.jpg",
            "https://i0.shbdn.com/photos/21/68/07/x5_1348216807jhz.jpg",
        ],
        "shortDescription": (
            "Hareket sensörlü modda 7 güne kadar bekleme ve kayıt süresi sunan gece görüşlü geniş "
            "açılı Full HD gizli kamera; sürekli çekimde 8 saat çalışır, sesli görüntü kaydı ve "
            "128 GB'a kadar SD kart desteğiyle elektriksiz alanlarda bile üstün güvenlik sağlar."
        ),
        "highlights": [
            "Hareket sensörlü (PIR) akıllı modda tek şarjla 7 güne kadar uzun bekleme ve kayıt",
            "Kesintisiz sürekli video kaydında yaklaşık 8 saat yüksek batarya performansı",
            "Kızılötesi gece görüş desteği ile zifiri karanlıkta bile net siyah-beyaz çekim",
            "Geniş açılı Full HD 1080P lensi ile tek noktadan odanın tamamını kadraja alma",
            "Dahili yüksek hassasiyetli mikrofon ile sesli ve görüntülü kayıt",
            "128 GB'a kadar microSD hafıza kartı desteği ile haftalık arşiv kapasitesi",
        ],
        "specs": [
            {"label": "Hareket Sensörlü Süre", "value": "7 Güne Kadar Uzun Pil Ömrü"},
            {"label": "Sürekli Kayıt Süresi", "value": "8 Saat Kesintisiz Full HD Kayıt"},
            {"label": "Gece Görüş", "value": "Görünmez Kızılötesi (IR) Gece Görüşü"},
            {"label": "Görüş Açısı", "value": "Geniş Açılı 1080P Optik Lens"},
            {"label": "Hafıza Desteği", "value": "128 GB'a Kadar microSD Kart"},
            {"label": "Ses Kaydı", "value": "Dahili Ortam Mikrofonu"},
            {"label": "Kurulum", "value": "Kablosuz & Prizsiz Tam Taşınabilir"},
            {"label": "Garanti", "value": "24 Ay Digi Güvenlik Garantisi"},
        ],
        "seoTitle": "Gece Görüşlü 7 Gün Kayıt Alan Gizli Kamera Full HD | Digi Güvenlik",
        "seoDescription": (
            "Hareket sensörlü modda 7 gün, sürekli kayıtta 8 saat çalışan, gece görüşlü ve geniş açılı "
            "128 GB SD kart destekli Full HD Gizli Kamera Digi Güvenlik'te."
        ),
        "seoKeywords": "7 gün kayıt alan gizli kamera, hareket sensörlü gizli kamera, gece görüşlü mini kamera, geniş açılı gizli kamera",
        "seoSections": [
            {
                "title": "Gece Görüşlü 7 Gün Kayıt Alan Gizli Kamera ile Kablosuz Uzun Süreli Güvenlik",
                "content": (
                    "Gece Görüşlü 7 Gün Kayıt Alan Gizli Kamera Full HD, elektrik prizi bulunmayan "
                    "alanlarda dahi günlerce güvenlik takibi yapabilmek için tasarlanmış yüksek batarya "
                    "verimliliğine sahip bir mini kameradır. Akıllı hareket sensörü sayesinde ortamda "
                    "hareket olmadığında ultra düşük güç tüketimli uyku modunda bekler ve hareket "
                    "algılandığı anda milisaniyeler içinde kayda geçerek tek şarjla 7 güne kadar görev yapar."
                ),
            },
            {
                "title": "Sürekli Kayıtta 8 Saat Performans ve Geniş Açılı Full HD Lens",
                "content": (
                    "Kesintisiz video çekimi gereken durumlarda ise dahili yüksek kapasiteli bataryası "
                    "sayesinde yaklaşık 8 saat boyunca aralıksız Full HD 1080P sesli video kaydeder. "
                    "Geniş açılı optik lensi, cihazı odanın bir köşesine yerleştirdiğinizde bile duvarlar "
                    "arasındaki geniş alanı tek kadrajda görmenizi sağlar; böylece kör nokta riski en aza iner."
                ),
            },
            {
                "title": "Kızılötesi Gece Görüşü ve 128 GB SD Kart Kapasitesi",
                "content": (
                    "Görünmez kızılötesi gece görüş LED'leri, ışıkların tamamen kapalı olduğu gece "
                    "saatlerinde bile nesneleri ve kişileri net bir şekilde kaydetmeye devam eder. "
                    "128 GB'a kadar microSD hafıza kartı desteği sayesinde 7 günlük hareket algılamalı "
                    "kayıtların tamamı tek bir kartta güvenle depolanır ve döngüsel kayıt özelliğiyle "
                    "kesintisiz arşivleme sağlanır."
                ),
            },
            {
                "title": "Araç, Depo, Kasa, Yazlık ve Şantiyeler İçin Mükemmel Tercih",
                "content": (
                    "Kablo veya WiFi internet bağlantısı gerektirmeyen bağımsız yapısı sayesinde park "
                    "halindeki araç içi, elektrik kesintili depolar, yazlık evler, karavanlar ve "
                    "şantiye konteynerleri gibi zorlu noktalarda tam bir hafta boyunca güvenilir koruma sağlar."
                ),
            },
        ],
        "faqs": [
            {
                "question": "7 günlük pil süresi hangi modda geçerlidir?",
                "answer": "Hareket sensörlü bekleme modunda tek şarjla 7 güne kadar çalışır; sürekli aralıksız video kaydında ise yaklaşık 8 saat kayıt alır.",
            },
            {
                "question": "Gece karanlıkta ışık yakıyor mu?",
                "answer": "Hayır, görünmez kızılötesi gece görüş teknolojisi kullandığı için karanlıkta dışarıdan fark edilen bir ışık yaymaz.",
            },
            {
                "question": "İnternet veya WiFi olmadan çalışır mı?",
                "answer": "Evet, tamamen bağımsız olarak taktığınız microSD karta sesli ve görüntülü Full HD kayıt yapar.",
            },
            {
                "question": "Kaç GB hafıza kartı destekler?",
                "answer": "128 GB'a kadar microSD hafıza kartlarını sorunsuz destekler.",
            },
            {
                "question": "Kargo ve garanti şartları nelerdir?",
                "answer": "24 ay Digi Güvenlik garantilidir; Türkiye geneline ücretsiz ve gizli paketlemeyle gönderilir.",
            },
        ],
        "reviews": [
            {
                "id": "rev-418-1",
                "author": "Hasan V.",
                "city": "İstanbul",
                "rating": 5,
                "date": "28 Kasım 2026",
                "comment": "Elektriksiz depomuz için aldık, hareket sensörüyle neredeyse 1 hafta gidiyor. Gece çekimi çok iyi.",
                "verified": True,
            },
            {
                "id": "rev-418-2",
                "author": "Ömer F.",
                "city": "Bursa",
                "rating": 5,
                "date": "23 Kasım 2026",
                "comment": "Geniş açısı sayesinde küçük bir köşeden tüm odayı görüyor. Priz derdi olmaması harika.",
                "verified": True,
            },
            {
                "id": "rev-418-3",
                "author": "Kaan T.",
                "city": "Antalya",
                "rating": 5,
                "date": "19 Kasım 2026",
                "comment": "Arabanın içinde gece güvenlik için kullanıyorum, sürekli 8 saat çekimi de çok başarılı.",
                "verified": True,
            },
        ],
        "slide2_label": "7 GÜN KAYIT + GECE GÖRÜŞ",
        "slide2_features": [
            ("7 GÜN SENSÖR MODU", "Hareket algılamada tek şarjla 1 haftaya kadar çalışma.", ORANGE),
            ("8 SAAT SÜREKLİ KAYIT", "Aralıksız video çekiminde yüksek batarya kapasitesi.", SKY),
            ("IR GECE GÖRÜŞÜ", "Zifiri karanlıkta bile net siyah-beyaz görüntü.", GREEN),
            ("GENİŞ AÇILI LENS", "Tek noktadan odanın tamamını kapsayan 1080P kadraj.", PURPLE),
            ("128 GB SD DESTEĞİ", "Haftalık kayıt arşivi ve döngüsel üzerine yazma.", AMBER),
            ("KABLOSUZ & PRİZSİZ", "İnternet ve elektrik olmadan her yerde tam koruma.", ROSE),
        ],
        "slide3_pill": "7 GÜN HAREKET SENSÖRLÜ",
        "slide3_cards": [
            ("GENİŞ AÇI + IR LED", "Hem gündüz hem zifiri karanlıkta net geniş açılı lens."),
            ("AKILLI PIR SENSÖR", "Hareket anında uyanıp 7 güne kadar pil ömrü sunan devre."),
            ("128 GB & SES KAYDI", "Elektriksiz ortamlarda haftalık sesli video arşivi."),
        ],
        "slide4_steps": [
            ("KARTI TAK", "128 GB'a kadar microSD kartı cihaz yuvasına takın."),
            ("MODU SEÇ", "Hareket sensörlü (7 gün) veya sürekli (8 saat) modu açın."),
            ("KONUMLANDIR", "Prizsiz ve internetsiz her alana yerleştirip izleyin."),
        ],
        "slide4_uses": [
            ("ELEKTRİKSİZ DEPO", "Kablo ve WiFi olmadan haftalık güvenlik kaydı."),
            ("ARAÇ İÇİ GECE", "Park halindeki araçlarda gece boyu darbe ve izleme."),
            ("YAZLIK & ŞANTİYE", "İnternet bulunmayan alanlarda bağımsız koruma."),
            ("RAF & DOLAP KÖŞESİ", "Geniş açısı sayesinde küçük noktalardan tam kontrol."),
        ],
    },
]


def build_product_record(p: Dict[str, Any]) -> Dict[str, Any]:
    slug = p["slug"]
    out_dir = PRODUCTS_UPLOAD_DIR / slug
    out_dir.mkdir(parents=True, exist_ok=True)

    f1 = out_dir / "1-ana-v4.webp"
    f2 = out_dir / "2-ozellikler-v2.webp"
    f3 = out_dir / "3-teknik-v2.webp"
    f4 = out_dir / "4-kullanim-v2.webp"
    f5 = out_dir / "5-guvence-v2.webp"

    if all(f.exists() and f.stat().st_size > 0 for f in (f1, f2, f3, f4, f5)):
        print(f"\n[{p['sku']}] {p['name']} — 5 WebP görseli zaten mevcut.")
    else:
        print(f"\n[{p['sku']}] {p['name']} ({len(p['sourceImages'])} kaynak görsel)...")
        src_imgs = [download_image(u) for u in p["sourceImages"]]

        def pick(idx: int) -> Image.Image:
            return src_imgs[idx % len(src_imgs)]

        build_slide_1_ana(pick(0), p["category"], p["name"], f1)
        build_slide_2_ozellikler(pick(1), p["slide2_label"], p["name"], p["slide2_features"], f2)
        build_slide_3_detay(pick(2), p["name"], p["slide3_pill"], p["slide3_cards"], f3)
        build_slide_4_kullanim(pick(3), p["name"], p["slide4_steps"], p["slide4_uses"], f4)
        build_slide_5_guvence(pick(4), f5)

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
    print(f"  SEO word count: {wc} words")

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
    db = json.loads(DB_PATH.read_text(encoding="utf-8"))
    existing_by_slug = {prod["slug"]: idx for idx, prod in enumerate(db["products"])}

    for p in PRODUCTS_DATA:
        record = build_product_record(p)
        if record["slug"] in existing_by_slug:
            db["products"][existing_by_slug[record["slug"]]] = record
        else:
            db["products"].append(record)
            existing_by_slug[record["slug"]] = len(db["products"]) - 1

    # Recompute direct category counts accurately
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
            # Keep direct count on gizli-kameralar (consistent with existing db.json)
            cat["count"] = direct_counts.get(cslug, 0)
        elif cslug == "takip-cihazlari":
            cat["count"] = direct_counts.get(cslug, 0) + sum(
                direct_counts.get(ch, 0) for ch in child_map.get(cslug, [])
            )
        else:
            cat["count"] = direct_counts.get(cslug, 0)

    import os
    tmp_path = DB_PATH.with_suffix(".json.tmp")
    payload = json.dumps(db, ensure_ascii=False, indent=2)
    with open(tmp_path, "w", encoding="utf-8", newline="\n") as f:
        f.write(payload)
    os.replace(tmp_path, DB_PATH)
    print(f"\nTamamlandı! Toplam ürün sayısı: {len(db['products'])}")


if __name__ == "__main__":
    main()
