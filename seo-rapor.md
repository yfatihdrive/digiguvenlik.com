# Novassistek (`novassistek.com.tr`) — SEO ve İçerik Yenileme Raporu (Aşama 5)

- **Git Branch:** `seo-icerik-yenileme` *(Canlıya deploy edilmedi)*
- **Standart Marka:** `Novassistek`
- **Alan Adı:** `https://novassistek.com.tr`
- **Hazır FTP Paketi:** `ftp_yukle/` (`npm run build:ftp` ile derlendi, 943 statik sayfa + saf PHP backend)
- **Yerel Canlı Test:** `http://127.0.0.1:8080` (PHP 8.2, veritabanısız)

---

## 1. Otomatik HTML SEO Denetim Sonuçları (483 İndekslenebilir Sayfa)

| Kriter | Sonuç | Durum |
|---|---|---|
| Taranan İndekslenebilir HTML Sayfası | **483** | Tamamlandı |
| Benzersiz `<title>` Sayısı | **483 / 483** (0 yinelenen) | Başarılı |
| `<title>` Uzunluk Uyumu (50–60 kr bandı) | **483 / 483** (0 uyarı) | Başarılı |
| Benzersiz `<meta name="description">` Sayısı | **483 / 483** (0 yinelenen) | Başarılı |
| Tek `<h1>` Kuralı | **483 / 483** (0 eksik / 0 çoklu) | Başarılı |
| `/gorsel/[slug]` (445 ince galeri sayfası) | `noindex, follow` + `/urun/[slug]` canonical | Uygulandı |
| `/kategori/canli-izleme-wifi-kameralari` (0 ürün) | `noindex, follow` + `/kategori/wifi-guvenlik-kameralari` canonical + `sitemap.xml` dışı | Uygulandı |

---

## 2. Eski / Yeni Meta Karşılaştırma Tablosu (Örnekler)

| Sayfa | Eski Title | Yeni Title (`Novassistek`) |
|---|---|---|
| `/` | Novassis Teknoloji — Akıllı Güvenlik Kameraları & Dijital Ses Kayıt Cihazları (77 kr) | **Akıllı Güvenlik Kamerası ve GPS Sistemleri \| Novassistek** (56 kr) |
| `/urunler` | Tüm Ürünler — Akıllı Güvenlik Kameraları, Dijital Ses Kayıt ve GPS Cihazları... (97 kr) | **Güvenlik Elektroniği Ürünleri ve Modelleri \| Novassistek** (56 kr) |
| `/kategori/guvenlik-kameralari` | Mini Güvenlik Kamerası Çeşitleri Modelleri \| Novassis Teknoloji (64 kr) | **Mini Güvenlik Kamerası Modelleri ve Fiyatları \| Novassistek** (59 kr) |
| `/kategori/gps-konum-cihazlari` | Gps Takip Cihazı Modelleri ve Fiyatları \| Novassis Teknoloji (61 kr) | **GPS Takip Cihazı Modelleri ve 4G Sistemler \| Novassistek** (56 kr) |
| `/kategori/ses-kayit-cihazlari` | Ses Kayıt Cihazı Modelleri ve Fiyatları \| Novassis Teknoloji (61 kr) | **Dijital Ses Kayıt Cihazı Modelleri ve Fiyat \| Novassistek** (57 kr) |
| `/blog/motosiklet-gps-guvenlik-sistemi-rehberi` | Motosiklet Takip Cihazı: Seçim ve Kurulum Rehberi (Kategoriyle çakışıyordu) | **Motosiklet GPS Takip Cihazı Nasıl Seçilir? \| Novassistek** (56 kr) |
| `/sss` | Sıkça Sorulan Sorular (SSS) \| Güvenlik Kameraları & Ses Kayıt Cihazları... (93 kr) | **Güvenlik Kamerası ve GPS Sıkça Sorulan Sorular \| Novassistek** (60 kr) |
| `/kurumsal/hakkimizda` | Hakkımızda \| Novassis Teknoloji (31 kr) | **Novassistek Hakkında — Güvenlik ve GPS Çözümleri \| Novassistek** |
| `/urun/[slug]` (445 ürün) | `<Ürün> Fiyatı ve Özellikleri \| %100 Orijinal \| Novassis Teknoloji` (445/445 >60 kr, 5 kopya) | **445/445 benzersiz, 50–60 kr, 0 kopya, 140–160 kr özgün meta açıklama** |

---

## 3. Değişen Başlıca Dosyalar

- **Yapılandırma & Görsel Marka:** `src/config/site.ts`, `public/novasis-logo.svg`, `public/novasis-icon.svg`, `.env.local`, `.env.example`
- **Ana Sayfa & Statik Sayfalar:** `src/app/layout.tsx`, `src/app/page.tsx`, `src/app/urunler/page.tsx`, `src/app/kampanyalar/page.tsx`, `src/app/sss/page.tsx`, `src/app/iletisim/page.tsx`, `src/app/blog/page.tsx`, `src/app/kurumsal/[slug]/page.tsx`, `src/app/not-found.tsx`
- **Teknik SEO & Dinamik Rotalar:** `src/app/gorsel/[slug]/page.tsx`, `src/app/kategori/[slug]/page.tsx`, `src/app/sitemap.ts`, `src/app/indexnow-key.txt/route.ts`
- **Veri ve İçerik Dosyaları:** `data/db.json` (445 ürün + 21 kategori + site ayarları), `data/blog-posts.json` (4 özgün rehber), `content/categories/*.json` (21 kategori rehberi)
- **Saf PHP Backend & FTP:** `php-backend/api/*.php`, `php-backend/.htaccess`, `php-backend/data.htaccess`, `scripts/build-ftp.mjs`, `ftp_yukle/`

---

## 4. `[DOĞRULANACAK]` Listesi (Uydurma Olmaması İçin İşaretlenen Alanlar)

1. **Şirket Yasal Künyesi (`src/config/site.ts` ve `/kurumsal/on-bilgilendirme`):**
   - `[DOĞRULANACAK: Vergi Dairesi]`
   - `[DOĞRULANACAK: Vergi Kimlik Numarası]`
   - `[DOĞRULANACAK: MERSİS Numarası]`
   - `[DOĞRULANACAK: Ticaret Sicil Numarası]`
   - `[DOĞRULANACAK: KEP Adresi]`
   - `[DOĞRULANACAK: ETBİS Kayıt No / Doğrulama Linki]`
2. **Ürün Yorumları ve Puanları (`data/db.json`):** Mevcut ürün kayıtlarında önceden gelen `reviews` ve `rating` değerleri değiştirilmeden korundu; canlıya çıkmadan önce gerçek sipariş kayıtlarıyla doğrulanması önerilir.
3. **Arama Konsolu Doğrulama Kodları (`.env.local` / `src/config/site.ts`):** `GOOGLE_SITE_VERIFICATION`, `BING_SITE_VERIFICATION`, `GA4` (`G-...`) ve `GTM` (`GTM-...`) kodları yeni `novassistek.com.tr` mülküne ait hesaplarla güncellenmelidir (`[DOĞRULANACAK]`).
4. **Kalan Küçük Not:** 5 yasal kurumsal sayfanın meta açıklaması 127–133 karakter aralığındadır (Google için geçerli ve kesintisizdir). 9 kategorideki görsel alt metinlerinde/kayıtlarında kalan tekil eski marka referansları istenirse bir sonraki revizyonda temizlenebilir.
