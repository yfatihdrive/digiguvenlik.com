# Novassistek (`novassistek.com.tr`) — Teknik SEO & İçerik Envanteri (Aşama 1)

- **Branch:** `seo-icerik-yenileme`
- **Marka (Standart):** `Novassistek`
- **Alan Adı:** `https://novassistek.com.tr`
- **Hedef Pazar:** Türkiye, `Google.com.tr`, Türkçe
- **Toplam İndekslenebilir/Statik Sayfa:** 943 sayfa (14 ana/kurumsal sayfa + 21 kategori + 4 blog yazısı + 445 ürün + 445 görsel galerisi + yardımcı/noindex sayfalar)

---

## 1. Sektör, Ürün/Hizmet, Hedef Kitle ve Hizmet Bölgesi Tespiti

- **Sektör:** Akıllı Güvenlik Elektroniği, Dijital Ses Kayıt ve GPS Konum Takip Cihazları E-Ticaret
- **Ana Ürün/Hizmet Grupları:**
  1. **Akıllı ve Mini Güvenlik Kameraları** (Wi-Fi canlı izleme, masaüstü/duvar tipi iç mekan, akıllı ev dekoratif, hoparlör tipi, taşınabilir/ofis, giyilebilir ve yapay zeka destekli akıllı gözlük kameraları — 300+ ürün)
  2. **Dijital Ses Kayıt ve Akıllı Ses Sistemleri** (Toplantı, ders, röportaj için uzun pil ömürlü dijital ses kayıt cihazları ve SIM/GSM tabanlı akıllı ortam ses sistemleri — 90 ürün)
  3. **GPS Konum Takip Cihazları** (Kablolu araç GPS, OBD tak-çalıştır, kablosuz mıknatıslı bataryalı varlık takip, motosiklet GPS, çocuk/yaşlı SOS takip, evcil hayvan tasmalı GPS — 66 ürün)
- **Satış ve Teslimat Modeli:** 81 ile ücretsiz kargo (16:00'ya kadar aynı gün kargo), kapıda nakit / kapıda kredi kartı ödeme, Havale/EFT'de %10 indirim, 2. üründe %20 indirim, 24 ay garanti ve 14 gün iade/değişim hakkı.
- **Hedef Kitle:**
  - Ev, yazlık, bebek/bakıcı ve yaşlı yakını güvenliği arayan bireysel kullanıcılar
  - Ofis, mağaza, depo ve araç/filo güvenliği isteyen KOBİ ve iş yeri sahipleri
  - Motosiklet, otomobil ve evcil hayvan sahipleri
  - Ders, toplantı ve saha notu alan öğrenciler, akademisyenler ve profesyoneller
- **Hizmet Bölgesi:** Türkiye geneli (81 il online e-ticaret); şirket merkezi Gebze / Kocaeli (`Sultan Orhan, İlyasbey Cd. No:21/C, 41400 Gebze / Kocaeli`). Şablon il/ilçe bölge landing sayfası **bulunmamaktadır** (eklenmesi önerilmez; e-ticaret modeli tüm Türkiye'yi kapsar).

---

## 2. Tespit Edilen Kritik İçerik & Teknik SEO Riskleri

1. **Marka Tutarsızlığı ve Yazım Hataları:**
   - Site genelinde `Novassis Teknoloji`, `NOVASSİS TEKNOLOJİ A.Ş.` ve 1 üründe `Novasis` geçiyor. Tamamı **`Novassistek`** olarak standartlaştırılmalı.
   - Meta açıklamalarda bozuk Türkçe ekler ve kesilmiş cümleler mevcut: `"Novassis Teknoloji'te"`, `"hemen keşfedin!; kapıda ödeme."`, `"2 yıl garanti ve."`, `"kapıda ödeme ve."`.
2. **Title & Meta Description Uzunluk / Kopya Sorunları:**
   - **445/445 ürün** sayfasında title 60 karakterin üzerinde (`| %100 Orijinal | Novassis Teknoloji` şablon dolgusu sebebiyle Google SERP'te kesiliyor).
   - **375/445 ürün** sayfasında meta description 160 karakterin üzerinde, **6 üründe** 140 karakterin altında.
   - **5 grup yinelenen ürün title'ı** (örn. `Full HD Çakmak Mini güvenlik kamerası`, `Mini dijital ses kayıt cihazı` vb.) ve **3 grup yinelenen ürün açıklaması** mevcut.
3. **Anahtar Kelime Çakışması (Keyword Cannibalization):**
   - `/kategori/motosiklet-gps-sistemleri` ile `/blog/motosiklet-gps-guvenlik-sistemi-rehberi` aynı anahtar kelimeyi (`motosiklet takip cihazı`) hedefliyor.
   - `/kategori/akilli-ev-guvenlik-kameralari` ile `/blog/akilli-ev-ic-mekan-guvenlik-kameralari-rehberi` aynı anahtar kelimeyi (`akıllı ev güvenlik kameraları`) hedefliyor.
   - `/kategori/wifi-guvenlik-kameralari` ile `/kategori/canli-izleme-wifi-kameralari` (0 ürün!) birbiriyle çakışıyor.
4. **Boş / Zayıf Sayfalar (Thin Content & Crawl Budget):**
   - `/gorsel/[slug]` (445 sayfa): Sadece görsel galerisi içeren ince sayfalar — **`noindex, follow`** yapılmalı ve `sitemap.xml` dışında kalmalı.
   - `/kategori/canli-izleme-wifi-kameralari`: `actualProdCount: 0` (boş kategori). Ürün atanmalı veya `/kategori/wifi-guvenlik-kameralari` altına `noindex` / içerik ayrıştırması değerlendirilmeli.
5. **`[DOĞRULANACAK]` Eksik / Doğrulanması Gereken Bilgiler:**
   - `src/config/site.ts` ve kurumsal sayfalardaki `Vergi Dairesi`, `VKN`, `MERSİS No`, `Ticaret Sicil No`, `KEP Adresi`, `ETBİS No/Linki` alanları boş (`[DOLDUR: ...]`) — `[DOĞRULANACAK]` olarak işaretlenecek.
   - Ürün verilerindeki mevcut müşteri yorumları (`reviews`), puanlar (`rating`, `reviewCount`) ve `"%100 Orijinal"` iddiaları gerçek sipariş/sertifika kayıtlarıyla doğrulanmalı (`[DOĞRULANACAK]`).
   - Blog yazısındaki `"2024 Profesyonel İncelemesi"` ifadesi güncel yıl ile gözden geçirilmeli.

---

## 3. Ana Sayfa, Bilgi ve İşlem Sayfaları Envanteri

| URL | Mevcut Title (Karakter) | Mevcut Description (Karakter) | Mevcut H1 | Hedef Anahtar Kelime (Tekil) | Arama Niyeti | Kopya / Zayıf Risk | Önerilen İşlem |
|---|---|---|---|---|---|---|---|
| `/` | Novassis Teknoloji — Akıllı Güvenlik Kameraları & Dijital Ses Kayıt Cihazları (77) | Novassis Teknoloji akıllı ev ve ofis güvenlik kameraları, bebek ve bakıcı izleme... (226) | Akıllı Güvenlik Kameraları, Dijital Ses Kayıt & GPS Sistemleri | akıllı güvenlik kamerası ve gps sistemleri | Ticari / Marka | Title >60, Desc >160, eski marka | **Yeniden Yaz (Aşama 2)** — 55 kr title, 152 kr desc, doğal H1/Hero |
| `/urunler` | Tüm Ürünler — Akıllı Güvenlik Kameraları, Dijital Ses Kayıt ve GPS Cihazları \| ... (97) | Novasis Teknoloji ev ve ofis güvenlik kameraları, toplantı ve ders için dijital... (170) | Tüm Ürünler | güvenlik elektroniği ürünleri | Ticari | Title >60, Desc >160, eski marka | **Yeniden Yaz** — 50-60 kr title, 140-160 kr desc |
| `/kampanyalar` | Aktif Kampanyalar ve İndirim Fırsatları \| Novassis Teknoloji (60) | Novassis Teknoloji akıllı güvenlik kameraları, dijital ses kayıt cihazları ve GPS... (183) | Aktif Kampanyalar ve İndirim Fırsatları | novassistek kampanyalar ve indirimler | Ticari | Desc >160, eski marka | **Yeniden Yaz** — net kampanya metni, 150 kr desc |
| `/sss` | Sıkça Sorulan Sorular (SSS) \| Güvenlik Kameraları & Ses Kayıt Cihazları \| ... (93) | Novassis Teknoloji akıllı güvenlik kameraları, dijital ses kayıt cihazları, GPS... (173) | Sıkça Sorulan Sorular | güvenlik kamerası ve gps sıkça sorulan sorular | Bilgilendirici | Title >60, Desc >160, çift pipe | **Yeniden Yaz** — gerçek kullanıcı soruları + FAQPage şeması |
| `/iletisim` | İletişim & Müşteri Hizmetleri Destek Hattı \| Novassis Teknoloji (63) | Novassis Teknoloji müşteri hizmetleri, WhatsApp sipariş hattı (0 216 825 10 87)... (115) | İletişim & Sipariş Destek Merkezi | novassistek iletişim | Navigasyonel | Title >60, Desc <140 | **Yeniden Yaz** — LocalBusiness uyumlu, 145-155 kr desc |
| `/blog` | Akıllı Güvenlik, Ses Kayıt & GPS Teknolojileri Blog Rehberi \| ... (80) | Wi-Fi iç mekan güvenlik kameraları, 4G araç ve evcil hayvan GPS konum cihazları... (174) | Novassis Teknoloji Blog | güvenlik ve gps teknolojileri rehberi | Bilgilendirici | Title >60, Desc >160 | **Yeniden Yaz** — 55 kr title, 150 kr desc |
| `/kurumsal/hakkimizda` | Hakkımızda \| Novassis Teknoloji (31) | Hakkımızda açıklaması | Hakkımızda | novassistek hakkında | Navigasyonel | Title <50, zayıf/kısa içerik | **Yeniden Yaz (Aşama 2/3)** — özgün kurumsal hikaye, uydurma olmadan |
| `/kurumsal/teslimat-kosullari` | Teslimat Koşulları \| ... | Kısa şablon | Teslimat Koşulları | novassistek kargo ve teslimat koşulları | Bilgilendirici | Kısa/şablon metin | **İyileştir** — anlamı koruyarak sadeleştir |
| `/kurumsal/gizlilik-politikasi` | Gizlilik Politikası \| ... | Kısa şablon | Gizlilik Politikası | novassistek gizlilik politikası | Yasal | Yasal taslak | **Marka & Meta Düzelt** — hukuki anlamı koru, eksikleri `[DOĞRULANACAK]` işaretle |
| `/kurumsal/kvkk-veri-koruma` | KVKK Aydınlatma Metni \| ... | Kısa şablon | KVKK ve Veri Koruma Aydınlatma Metni | novassistek kvkk aydınlatma metni | Yasal | `[DOLDUR]` alanları | **Marka & Meta Düzelt** — `[DOĞRULANACAK]` işaretle |
| `/kurumsal/mesafeli-satis` | Mesafeli Satış Sözleşmesi \| ... | Kısa şablon | Mesafeli Satış Sözleşmesi | novassistek mesafeli satış sözleşmesi | Yasal | Yasal taslak | **Marka & Meta Düzelt** — hukuki anlamı koru |
| `/kurumsal/on-bilgilendirme` | Ön Bilgilendirme Formu \| ... | Kısa şablon | Ön Bilgilendirme Formu | novassistek ön bilgilendirme formu | Yasal | `[DOLDUR]` alanları | **Marka & Meta Düzelt** — `[DOĞRULANACAK]` işaretle |
| `/kurumsal/cerez-politikasi` | Çerez Politikası \| ... | Kısa şablon | Çerez Politikası | novassistek çerez politikası | Yasal | Kısa şablon | **Marka & Meta Düzelt** — hukuki anlamı koru |
| `/kurumsal/kullanim-sartlari` | Kullanım Şartları \| ... | Kısa şablon | Kullanım Şartları ve İade | novassistek iade ve garanti koşulları | Yasal | Kısa şablon | **Marka & Meta Düzelt** — hukuki anlamı koru |
| `/sepet`, `/siparis-takip`, `/giris`, `/uye-ol`, `/hesabim`, `/admin` | İşlem sayfaları | `noindex, nofollow` | İşlem başlıkları | — (İndeks dışı) | İşlemsel | Yok (noindex) | **Koru + Marka Adı Güncelle** |
| `/404` (`not-found.tsx`) | Sayfa Bulunamadı | — | Aradığınız sayfa bulunamadı | — (404) | Hata | Eski/genel metin | **Doğal Türkçe ile İyileştir** |

---

## 4. Kategori Sayfaları Envanteri ve Tekil Anahtar Kelime Haritası (21 Kategori)

> Her ana anahtar kelime **yalnızca tek bir kategoriye** atanmıştır (0 çakışma).

| URL | Ürün | Mevcut Title | Hedef Anahtar Kelime (Tekil) | Arama Niyeti | Kopya / Zayıf Risk | Önerilen İşlem |
|---|---|---|---|---|---|---|
| `/kategori/guvenlik-kameralari` | 11 (+alt) | Mini Güvenlik Kamerası Çeşitleri Modelleri | **mini güvenlik kamerası** | Ticari | Bozuk ek (`Teknoloji'te`), eski marka | **Yeniden Yaz (Aşama 2 Örnek 1)** |
| `/kategori/gps-konum-cihazlari` | 65 (alt) | Gps Takip Cihazı Modelleri ve Fiyatları | **gps takip cihazı** | Ticari | `Gps` yazım hatası, eski marka | **Yeniden Yaz (Aşama 2 Örnek 2)** |
| `/kategori/ses-kayit-cihazlari` | 56 | Ses Kayıt Cihazı Modelleri ve Fiyatları | **dijital ses kayıt cihazı** | Ticari | Desc bozuk (`!; kapıda ödeme.`) | **Yeniden Yaz (Aşama 3)** |
| `/kategori/akilli-ses-sistemleri` | 34 | Ortam akıllı ses kayıt sistemi Modelleri | **gsm akıllı ses sistemi** | Ticari | Küçük harf/garip ifade | **Yeniden Yaz (Aşama 3)** |
| `/kategori/indirimli-urunler` | Dinamik | İndirimli Güvenlik Cihazları ve Fırsatlar | **indirimli güvenlik cihazları** | Ticari | Kesilmiş desc (`2 yıl garanti ve.`) | **Yeniden Yaz (Aşama 3)** |
| `/kategori/wifi-guvenlik-kameralari` | 53 | WiFi Mini Güvenlik Kamerası ve Fiyatları | **wifi güvenlik kamerası** | Ticari | `canli-izleme-wifi` ile yakınlık | **Yeniden Yaz (Aşama 3)** |
| `/kategori/canli-izleme-wifi-kameralari` | 0 | Online WiFi Güvenlik Kamerası ve Modelleri | **telefondan canlı izlenen kamera** | Ticari | **0 ürün (boş/zayıf risk)** | **Ürün eşleştir veya `noindex` + Wi-Fi kategorisine iç link öner** |
| `/kategori/akilli-ev-guvenlik-kameralari` | 120 | Dekoratif İç Mekan Güvenlik Kamerası | **akıllı ev güvenlik kamerası** | Ticari | Blog ile kelime çakışması | **Yeniden Yaz — Ticari niyet (Blog bilgilendiriciye ayrılacak)** |
| `/kategori/masaustu-guvenlik-kameralari` | 25 | Masa Saati Güvenlik Kamerası ve Modelleri | **masa saati güvenlik kamerası** | Ticari | Şablon cümleler | **Yeniden Yaz (Aşama 3)** |
| `/kategori/ic-mekan-duvar-kameralari` | 26 | Duvar Saati Güvenlik Kamerası Modelleri | **duvar saati güvenlik kamerası** | Ticari | Şablon cümleler | **Yeniden Yaz (Aşama 3)** |
| `/kategori/giyilebilir-mini-kameralar` | 18 | Kol Saati Kamera Çeşitleri ve Modelleri | **kol saati kamera** | Ticari | Bozuk ek (`Teknoloji'te`) | **Yeniden Yaz (Aşama 3)** |
| `/kategori/mini-tasinabilir-kameralar` | 10 | Anahtarlık Mini Kamera Modelleri Fiyatları | **anahtarlık mini kamera** | Ticari | Şablon cümleler | **Yeniden Yaz (Aşama 3)** |
| `/kategori/kompakt-ofis-kameralari` | 11 | Kalem Kamera Çeşitleri, Modelleri Fiyatları | **kalem kamera** | Ticari | Kesilmiş desc (`ile hemen.`) | **Yeniden Yaz (Aşama 3)** |
| `/kategori/akilli-hoparlor-kameralari` | 2 | Hoparlör Güvenlik Kamerası ve Modelleri | **hoparlör güvenlik kamerası** | Ticari | Az ürün (2), şablon | **Yeniden Yaz (Aşama 3)** |
| `/kategori/akilli-gozluk-kameralari` | 19 | Akıllı gözlük kameraları Fiyatları ve Modelleri | **akıllı gözlük kamerası** | Ticari | Desc >160, küçük harf, bozuk ek | **Yeniden Yaz (Aşama 3)** |
| `/kategori/kablolu-arac-gps-sistemleri` | 6 | Kablolu Araç GPS Takip Cihazı Modelleri | **kablolu araç gps takip cihazı** | Ticari | Şablon cümleler | **Yeniden Yaz (Aşama 3)** |
| `/kategori/obd-arac-gps-sistemleri` | 2 | OBD GPS Takip Cihazı ve Çakmaklık Modelleri | **obd araç gps takip cihazı** | Ticari | `Obd` yazım hatası, az ürün | **Yeniden Yaz (Aşama 3)** |
| `/kategori/kablosuz-varlik-gps-sistemleri` | 14 | Mıknatıslı Gps Takip Cihazı Modelleri | **mıknatıslı gps takip cihazı** | Ticari | `Gps` yazım hatası | **Yeniden Yaz (Aşama 3)** |
| `/kategori/cocuk-ve-yasli-guvenlik-gps` | 7 | Kişisel Gps Takip Cihazı Modelleri | **çocuk ve yaşlı gps takip cihazı** | Ticari | Kesilmiş desc (`kapıda ödeme ve.`) | **Yeniden Yaz (Aşama 3)** |
| `/kategori/evcil-hayvan-gps-cihazlari` | 16 | Hayvan GPS Takip Cihazı Tasmalı Modeller | **evcil hayvan gps takip cihazı** | Ticari | Şablon cümleler | **Yeniden Yaz (Aşama 3)** |
| `/kategori/motosiklet-gps-sistemleri` | 21 | Motosiklet Takip Cihazı ve GPS Modelleri | **motosiklet gps takip cihazı** | Ticari | Blog ile kelime çakışması | **Yeniden Yaz — Ticari niyet** |

---

## 5. Blog Sayfaları Envanteri (4 Makale — Bilgilendirici Niyet)

| URL | Mevcut Title | Mevcut H1 | Hedef Anahtar Kelime (Tekil) | Arama Niyeti | Kopya / Çakışma Riski | Önerilen İşlem |
|---|---|---|---|---|---|---|
| `/blog/motosiklet-gps-guvenlik-sistemi-rehberi` | Motosiklet Takip Cihazı: Seçim ve Kurulum Rehberi | Motosiklet Takip Cihazı Seçim Rehberi: 2024 Profesyonel İncelemesi | **motosiklet gps takip cihazı nasıl seçilir** | Bilgilendirici | Kategoriyle çakışma + eski yıl (2024) | **Yeniden Yaz** — bilgilendirici açı + kategoriye iç link |
| `/blog/kompakt-tasinabilir-dijital-ses-kayit-cihazi-rehberi` | Akıllı ses sistemi Kolye Modelleri ve İnceleme | Akıllı ses sistemi Kolye Modelleri ve Profesyonel İnceleme Rehberi | **kolye tipi dijital ses kayıt cihazı nasıl kullanılır** | Bilgilendirici | Garip büyük/küçük harf, eski marka | **Yeniden Yaz** — doğal Türkçe + teknik rehber |
| `/blog/akilli-ses-algilamali-dijital-kayit-cihazi-rehberi` | Akıllı ses algılamalı takip sistemi Kompakt modül Fiyatları | Akıllı ses algılamalı takip sistemi Kompakt modül Fiyatları ve... | **ses algılamalı kompakt kayıt modülü nedir** | Bilgilendirici | Uzun/yapay anahtar kelime | **Yeniden Yaz** — doğal bilgilendirici rehber |
| `/blog/akilli-ev-ic-mekan-guvenlik-kameralari-rehberi` | Akıllı ev güvenlik kameraları: Teknik İnceleme | Akıllı ev güvenlik kameraları Modelleri ile Profesyonel İç Mekân Analizi | **ev içi güvenlik kamerası seçerken nelere dikkat edilmeli** | Bilgilendirici | Kategoriyle çakışma | **Yeniden Yaz** — satın alma rehberi + kategoriye iç link |

---

## 6. Ürün Sayfaları (`/urun/[slug]`) ve Görsel Galerileri (`/gorsel/[slug]`) Özeti

- **Ürün Sayfaları (445 adet):**
  - **Mevcut Şablon:** `<Ürün Adı> Fiyatı ve Özellikleri | %100 Orijinal | Novassis Teknoloji` (445/445'i 60 karakteri aşıyor).
  - **Hedef:** Her üründe benzersiz, 50–60 karakter aralığında `<Kısa Ürün Adı> | Novassistek` (veya benzersiz SKU/model ayırt edicili) title; 140–160 karakter aralığında ürünün gerçek özelliklerini özetleyen benzersiz meta description; 5 kopya title ve 3 kopya description grubunun tamamen benzersizleştirilmesi; ürün metinlerinde `"Novassistek"` tutarlılığı.
  - **Arama Niyeti:** İşlemsel (Transactional — doğrudan ürün/model bazlı arama).
- **Görsel Galeri Sayfaları (`/gorsel/[slug]` — 445 adet):**
  - **Risk:** İnce/zayıf içerik (sadece fotoğraf galerisi), ürün sayfasıyla kopya meta açıklaması.
  - **Önerilen İşlem:** `robots: { index: false, follow: true }` ve `canonical` olarak ilgili `/urun/[slug]` sayfasına yönlendirme (tarama bütçesi ve indeks kalitesini korur, sayfa işlevi bozulmaz).
