# Novasis Teknoloji — Günlük Otomatik YouTube Shorts Video Sistemi Kurulumu

Bu sistem (`youtube_automation/`), sitenizdeki (`data/db.json`) **373 ürünün** yalnızca kendi ürün görsellerini kullanarak her gün otomatik **~15 saniyelik Türkçe sesli ve senkronize alt yazılı YouTube Shorts** videosu üretir ve `UC1gllxZhl-nhveP3txDMHJg` (`novasisteknoloji@gmail.com`) kanalınıza günde **1 adet** yükler.

Her videonun:
- **Başlığında** ürün adı + `#Shorts`,
- **Açıklamasında** `https://novasisteknoloji.com/urun/<slug>` tıklanabilir site ürün linki, güncel fiyat, öne çıkan özellikler ve WhatsApp destek bilgisi,
- **Etiketlerinde** ürünün `seoKeywords` kelimeleri yer alır.

---

## YouTube'a Otomatik Video Yüklemek İçin API Gerekiyor mu?
**Evet**, Google'ın resmi ve ücretsiz **YouTube Data API v3** servisi ve **`OAuth 2.0 Refresh Token`** yetkilendirmesi gerekir.  
*(Normal kullanım kotası ücretsizdir: günlük 10.000 birim kota verilir; 1 video yüklemek ~1.600 birim harcar — günde 1 video yüklemek %100 ücretsiz sınırın içinde kalır.)*

---

## 3 Adımda Kurulum (Bir Kez Yapılır)

### Adım 1: Google Cloud'dan Ücretsiz YouTube API İzni Alın
1. **`novasisteknoloji@gmail.com`** hesabıyla Google Cloud Console'a girin: https://console.cloud.google.com/
2. Üstten yeni bir proje oluşturun (ör. `novasisteknoloji-youtube`).
3. **APIs & Services → Library** bölümünden **"YouTube Data API v3"** aratıp **Enable (Etkinleştir)** deyin.
4. **APIs & Services → OAuth consent screen**:
   - **External** seçin, uygulama adı `Digi Guvenlik Bot` yazın.
   - **Test users (Test kullanıcıları)** kısmına mutlaka `novasisteknoloji@gmail.com` adresini ekleyin. *(Veya uygulamayı yayınlayın — aksi halde token 7 günde bir yenilenme ister; yayınlanan/doğrulanmamış modda test kullanıcısı ile başlamanız gerekir.)*
5. **APIs & Services → Credentials → Create Credentials → OAuth client ID**:
   - **Application type:** `Desktop app`
   - Oluşan **Client ID** (`YOUTUBE_CLIENT_ID`) ve **Client Secret** (`YOUTUBE_CLIENT_SECRET`) değerlerini kopyalayın (veya `client_secret.json` indirin).

### Adım 2: Bilgisayarınızda Tek Seferlik `YOUTUBE_REFRESH_TOKEN` Alın
1. Gerekli YouTube paketlerini bir kez kurun:
   ```bash
   pip install -r youtube_automation/requirements.txt
   ```
2. İndirdiğiniz dosyayı `youtube_automation/client_secret.json` olarak kaydedip çalıştırın:
   ```bash
   python youtube_automation/auth_setup.py
   ```
3. Açılan tarayıcı penceresinde **`novasisteknoloji@gmail.com`** (Kanal: `UC1gllxZhl-nhveP3txDMHJg`) ile giriş yapıp izin verin. Terminal size 3 değer yazdıracaktır:
   - `YOUTUBE_CLIENT_ID`
   - `YOUTUBE_CLIENT_SECRET`
   - `YOUTUBE_REFRESH_TOKEN`

### Adım 3: GitHub Secrets ve Günlük Cron Workflow'unu Ekleyin
1. GitHub'da **Settings → Secrets and variables → Actions** sayfasına (`https://github.com/yfatihdrive/novasisteknoloji.com/settings/secrets/actions`) şu 3 kompakt anahtarı ekleyin:
   - `YOUTUBE_CLIENT_ID`
   - `YOUTUBE_CLIENT_SECRET`
   - `YOUTUBE_REFRESH_TOKEN`
2. https://github.com/yfatihdrive/novasisteknoloji.com/new/main adresinden dosya adını `.github/workflows/daily-youtube.yml` yazıp yerel `.github/workflows/daily-youtube.yml` dosyasının içeriğini yapıştırarak kaydedin.
3. **Actions → Günlük Otomatik YouTube Shorts Video Üretimi ve Yükleme → Run workflow** ile ilk testi başlatın. Bundan sonra her gün **saat 14:00 Türkiye Saati (`11:00 UTC`)** itibarıyla sıradaki ürün için otomatik 1 Shorts videosu üretilip kanalınıza yüklenecektir.
