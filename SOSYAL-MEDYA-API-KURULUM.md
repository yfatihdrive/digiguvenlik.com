# Novasis Teknoloji — Instagram, Facebook ve TikTok API Kurulum Rehberi

YouTube otomasyonu (`youtube_automation/`) şu anda her ürün için **hem 9:16 dikey hem 16:9 yatay** olmak üzere 2 adet 60 saniyelik özgün (fiyatsız) video üretmektedir. Aşağıdaki API bilgilerini **GitHub -> Repository Settings -> Secrets and variables -> Actions** ve yerel `.env.local` içine eklediğiniz anda günlük otomasyon aynı videoları otomatik olarak **Instagram Reels, Facebook (Reels + 16:9) ve TikTok** hesaplarınıza da yüklemeye başlar.

> API bilgisi henüz eklenmeyen platformlar otomasyonu durdurmadan otomatik atlanır (`[ATLANDI]`), YouTube yüklemeleri kesintisiz devam eder.

---

## 1. Instagram & Facebook (Meta Graph API — Tek Uygulamadan Alınır)

Instagram (`https://www.instagram.com/novasisteknoloji`) ve Facebook Sayfanız (`https://www.facebook.com/novasisteknoloji/`) tek bir Meta Developer uygulaması üzerinden çalışır.

### Ön Şart
- Instagram hesabınız **Profesyonel / İşletme (Business)** hesabı olmalı ve **Novasis Teknoloji Facebook Sayfasına bağlı** olmalıdır (`Instagram Ayarları -> İşletme araçları -> Bağlı Hesaplar`).

### Adım Adım Kurulum
1. https://developers.facebook.com/apps adresine gidin ve **Uygulama Oluştur (Create App)** deyin.
2. Kullanım senaryosu olarak **Diğer (Other) -> İşletme (Business)** türünü seçip uygulamanızı oluşturun.
3. Uygulama panelinden **Instagram** ve **Pages (Sayfalar)** izinlerini ekleyin.
4. https://developers.facebook.com/tools/explorer (Graph API Explorer) sayfasını açın:
   - Sağ taraftan oluşturduğunuz uygulamayı seçin.
   - **Get Token -> Get Page Access Token** seçip Novasis Teknoloji sayfanızı ve Instagram hesabınızı işaretleyin.
   - Gerekli izinler (Permissions):
     - `pages_show_list`
     - `pages_read_engagement`
     - `pages_manage_posts`
     - `instagram_basic`
     - `instagram_content_publish`
5. **Kısa Süreli Token'ı Süresiz (Never-Expiring) Sayfa Token'ına Çevirme:**
   - Aldığınız User Token'ı Meta **Access Token Debugger** (`developers.facebook.com/tools/debug/accesstoken`) içine yapıştırıp **Extend Access Token** ile 60 günlük Long-Lived User Token alın.
   - Ardından Graph Explorer'da `GET /me/accounts` çağrısı yapın:
     - Dönen listeden **Novasis Teknoloji** sayfasının `id` değeri -> **`FACEBOOK_PAGE_ID`**
     - Dönen `access_token` değeri (süresiz Sayfa Token'ı) -> **`FACEBOOK_PAGE_ACCESS_TOKEN`** (ve `INSTAGRAM_ACCESS_TOKEN` olarak da aynı token veya Long-Lived User Token kullanılabilir).
6. **Instagram Business Account ID Bulma:**
   - Graph Explorer'da `GET /{FACEBOOK_PAGE_ID}?fields=instagram_business_account` çalıştırın.
   - Dönen `instagram_business_account.id` numarası -> **`INSTAGRAM_USER_ID`**

### Eklenecek Meta GitHub Secrets
| Secret Adı | Açıklama |
|---|---|
| `FACEBOOK_PAGE_ID` | Novasis Teknoloji Facebook Sayfa ID |
| `FACEBOOK_PAGE_ACCESS_TOKEN` | Süresiz Sayfa Access Token |
| `INSTAGRAM_USER_ID` | `instagram_business_account.id` numarası |
| `INSTAGRAM_ACCESS_TOKEN` | Instagram yayın yetkili Access Token |

---

## 2. TikTok (Content Posting API v2 — `@novasisteknoloji`)

1. https://developers.tiktok.com/ adresinden **`novasisteknoloji`** hesabıyla giriş yapın ve **Manage Apps -> Connect an app** ile yeni uygulama oluşturun.
2. **Products** bölümünden **Content Posting API** (Direct Post / Upload Video) ürününü ve **`video.publish`**, **`video.upload`** kapsamlarını (scopes) ekleyin.
3. Uygulama ayarlarından alacağınız bilgiler:
   - Client Key -> **`TIKTOK_CLIENT_KEY`**
   - Client Secret -> **`TIKTOK_CLIENT_SECRET`**
4. Tek seferlik OAuth yetkilendirmesi sonrası alınan tokenlar:
   - **`TIKTOK_ACCESS_TOKEN`**
   - **`TIKTOK_REFRESH_TOKEN`** *(Otomasyon süresi doldukça refresh token ile yeni token alır)*

> **Not:** TikTok uygulaması **Sandbox / Unaudited** moddayken yüklenen videolar TikTok kuralı gereği yalnızca hesap sahibine kompakt (`SELF_ONLY`) veya test kullanıcısına düşebilir; herkesin görmesi için TikTok Developer panelinden kısa bir uygulama onayı (Audit) talep edilir.

### Eklenecek TikTok GitHub Secrets
| Secret Adı | Açıklama |
|---|---|
| `TIKTOK_CLIENT_KEY` | TikTok App Client Key |
| `TIKTOK_CLIENT_SECRET` | TikTok App Client Secret |
| `TIKTOK_ACCESS_TOKEN` | OAuth Access Token |
| `TIKTOK_REFRESH_TOKEN` | OAuth Refresh Token |

---

## 3. Desteklenen Video Formatları Özeti

| Platform | 9:16 Dikey (720×1280) | 16:9 Yatay (1280×720) |
|---|---|---|
| **YouTube** | ✅ Shorts olarak yüklenir + siteye eklenir | ✅ Normal geniş ekran inceleme videosu olarak yüklenir |
| **Facebook** | ✅ Facebook Reels (`/video_reels`) | ✅ Facebook Sayfa Videosu (`/videos`) |
| **Instagram** | ✅ Instagram Reels (desteklenen tek dikey Reels akışı) | ⛔ Reels dikey format kullanır |
| **TikTok** | ✅ TikTok Dikey Video (tam ekran akış formatı) | ⛔ Dikey 9:16 standart önerilir |
