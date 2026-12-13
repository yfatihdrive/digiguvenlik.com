# Digi Güvenlik — Sosyal Medya API Kurulum Rehberi

HyperFrames günlük video otomasyonu (`scripts/daily-youtube-upload.mjs`) şu anda her konu için **hem 9:16 dikey hem 16:9 yatay** olmak üzere 2 adet 60 saniyelik özgün video üretmektedir. Aşağıdaki API bilgilerini **GitHub -> Repository Settings -> Secrets and variables -> Actions** ve yerel `.env.local` içine eklediğiniz anda günlük otomasyon aynı videoları otomatik olarak **YouTube, Facebook, Instagram Reels, TikTok, Pinterest, X (Twitter) ve LinkedIn** hesaplarınıza da yüklemeye başlar.

> API bilgisi henüz eklenmeyen platformlar otomasyonu durdurmadan otomatik atlanır (`skipped`), YouTube yüklemeleri kesintisiz devam eder. Yerel bağlantıları test etmek için `node scripts/check-social-connections.mjs` komutunu çalıştırabilirsiniz.

---

## 1. Instagram & Facebook (Meta Graph API — Tek Uygulamadan Alınır)

Instagram (`https://www.instagram.com/digiguvenlik`) ve Facebook Sayfanız (`https://www.facebook.com/digiguvenlik/`) tek bir Meta Developer uygulaması üzerinden çalışır.

### Ön Şart
- Instagram hesabınız **Profesyonel / İşletme (Business)** hesabı olmalı ve **Digi Güvenlik Facebook Sayfasına bağlı** olmalıdır (`Instagram Ayarları -> İşletme araçları -> Bağlı Hesaplar`).

### Adım Adım Kurulum
1. https://developers.facebook.com/apps adresine gidin ve **Uygulama Oluştur (Create App)** deyin.
2. Kullanım senaryosu olarak **Diğer (Other) -> İşletme (Business)** türünü seçip uygulamanızı oluşturun.
3. Uygulama panelinden **Instagram** ve **Pages (Sayfalar)** izinlerini ekleyin.
4. https://developers.facebook.com/tools/explorer (Graph API Explorer) sayfasını açın:
   - Sağ taraftan oluşturduğunuz uygulamayı seçin.
   - **Get Token -> Get Page Access Token** seçip Digi Güvenlik sayfanızı ve Instagram hesabınızı işaretleyin.
   - Gerekli izinler (Permissions):
     - `pages_show_list`
     - `pages_read_engagement`
     - `pages_manage_posts`
     - `instagram_basic`
     - `instagram_content_publish`
5. **Kısa Süreli Token'ı Süresiz (Never-Expiring) Sayfa Token'ına Çevirme:**
   - Aldığınız User Token'ı Meta **Access Token Debugger** (`developers.facebook.com/tools/debug/accesstoken`) içine yapıştırıp **Extend Access Token** ile 60 günlük Long-Lived User Token alın.
   - Ardından Graph Explorer'da `GET /me/accounts` çağrısı yapın:
     - Dönen listeden **Digi Güvenlik** sayfasının `id` değeri -> **`FACEBOOK_PAGE_ID`**
     - Dönen `access_token` değeri (süresiz Sayfa Token'ı) -> **`FACEBOOK_PAGE_ACCESS_TOKEN`** (ve `INSTAGRAM_ACCESS_TOKEN` olarak da aynı token veya Long-Lived User Token kullanılabilir).
6. **Instagram Business Account ID Bulma:**
   - Graph Explorer'da `GET /{FACEBOOK_PAGE_ID}?fields=instagram_business_account` çalıştırın.
   - Dönen `instagram_business_account.id` numarası -> **`INSTAGRAM_USER_ID`**

### Eklenecek Meta GitHub Secrets
| Secret Adı | Açıklama |
|---|---|
| `FACEBOOK_PAGE_ID` | Digi Güvenlik Facebook Sayfa ID |
| `FACEBOOK_PAGE_ACCESS_TOKEN` | Süresiz Sayfa Access Token |
| `INSTAGRAM_USER_ID` | `instagram_business_account.id` numarası |
| `INSTAGRAM_ACCESS_TOKEN` | Instagram yayın yetkili Access Token |

---

## 2. TikTok (Content Posting API v2 — `@digiguvenlik`)

1. https://developers.tiktok.com/ adresinden **`digiguvenlik`** hesabıyla giriş yapın ve **Manage Apps -> Connect an app** ile yeni uygulama oluşturun.
2. **Products** bölümünden **Content Posting API** (Direct Post / Upload Video) ürününü ve **`video.publish`**, **`video.upload`** kapsamlarını (scopes) ekleyin.
3. Uygulama ayarlarından alacağınız bilgiler:
   - Client Key -> **`TIKTOK_CLIENT_KEY`**
   - Client Secret -> **`TIKTOK_CLIENT_SECRET`**
4. Tek seferlik OAuth yetkilendirmesi sonrası alınan tokenlar:
   - **`TIKTOK_ACCESS_TOKEN`**
   - **`TIKTOK_REFRESH_TOKEN`** *(Otomasyon süresi doldukça refresh token ile yeni token alır)*

> **Not:** TikTok uygulaması **Sandbox / Unaudited** moddayken yüklenen videolar TikTok kuralı gereği yalnızca hesap sahibine gizli (`SELF_ONLY`) veya test kullanıcısına düşebilir; herkesin görmesi için TikTok Developer panelinden kısa bir uygulama onayı (Audit) talep edilir.

### Eklenecek TikTok GitHub Secrets
| Secret Adı | Açıklama |
|---|---|
| `TIKTOK_CLIENT_KEY` | TikTok App Client Key |
| `TIKTOK_CLIENT_SECRET` | TikTok App Client Secret |
| `TIKTOK_ACCESS_TOKEN` | OAuth Access Token |
| `TIKTOK_REFRESH_TOKEN` | OAuth Refresh Token |

---

## 3. Pinterest (API v5 — Video Pin, 9:16 Dikey)

1. https://developers.pinterest.com/ adresinden Pinterest hesabınızla giriş yapıp **Create App** ile uygulama oluşturun.
2. Uygulama onayından / Sandbox'tan **App ID** (`PINTEREST_APP_ID`) ve **App Secret** (`PINTEREST_APP_SECRET`) değerlerini alın.
3. OAuth kapsamında **`boards:read`**, **`pins:read`**, **`pins:write`** yetkilerini seçerek **Access Token** (`PINTEREST_ACCESS_TOKEN`) ve **Refresh Token** (`PINTEREST_REFRESH_TOKEN`) üretin.
4. Videoların pinleneceği panonun ID'sini (`GET https://api.pinterest.com/v5/boards` yanıtındaki `id`) alın -> **`PINTEREST_BOARD_ID`**.

### Eklenecek Pinterest Secrets
| Secret Adı | Açıklama |
|---|---|
| `PINTEREST_APP_ID` | Pinterest App ID (refresh için) |
| `PINTEREST_APP_SECRET` | Pinterest App Secret (refresh için) |
| `PINTEREST_ACCESS_TOKEN` | OAuth Access Token |
| `PINTEREST_REFRESH_TOKEN` | OAuth Refresh Token |
| `PINTEREST_BOARD_ID` | Video Pin'lerin ekleneceği Pano ID |

---

## 4. X / Twitter (API v2 + Media Upload v1.1 — OAuth 1.0a, 16:9 Yatay)

1. https://developer.x.com/ portalında bir Proje & Uygulama oluşturun.
2. **User authentication settings** bölümünde uygulama izinlerini **Read and write** olarak ayarlayın ve kaydedin.
3. **Keys and tokens** sekmesinden şu 4 değeri alın:
   - API Key (Consumer Key) -> **`X_API_KEY`**
   - API Key Secret (Consumer Secret) -> **`X_API_SECRET`**
   - Access Token (Read and write yetkili, izin değişikliğinden sonra yeniden üretilmiş olmalı) -> **`X_ACCESS_TOKEN`**
   - Access Token Secret -> **`X_ACCESS_TOKEN_SECRET`**

### Eklenecek X (Twitter) Secrets
| Secret Adı | Açıklama |
|---|---|
| `X_API_KEY` | Consumer Key (API Key) |
| `X_API_SECRET` | Consumer Secret (API Key Secret) |
| `X_ACCESS_TOKEN` | Read & Write Access Token |
| `X_ACCESS_TOKEN_SECRET` | Access Token Secret |

---

## 5. LinkedIn (REST Videos + Posts API — 16:9 Yatay)

1. https://www.linkedin.com/developers/apps adresinden şirket sayfanıza bağlı bir uygulama oluşturun.
2. **Products** sekmesinden **Share on LinkedIn** (ve şirket sayfası paylaşımı için **Community Management API** / `w_organization_social`) ürününü ekleyin.
3. OAuth 2.0 Token Generator üzerinden şu kapsamlarla token alın -> **`LINKEDIN_ACCESS_TOKEN`**:
   - Kişisel profil için: `w_member_social` (+ `openid`, `profile`)
   - Şirket sayfası için: `w_organization_social`
4. Paylaşım yapılacak **Author URN** değerini belirleyin -> **`LINKEDIN_AUTHOR_URN`**:
   - Kişisel profil: `urn:li:person:<MEMBER_ID>`
   - Şirket sayfası: `urn:li:organization:<COMPANY_ID>`

### Eklenecek LinkedIn Secrets
| Secret Adı | Açıklama |
|---|---|
| `LINKEDIN_ACCESS_TOKEN` | OAuth 2.0 Bearer Access Token |
| `LINKEDIN_AUTHOR_URN` | `urn:li:organization:...` veya `urn:li:person:...` |

---

## 6. Desteklenen Video Formatları Özeti

| Platform | 9:16 Dikey (1080×1920) | 16:9 Yatay (1920×1080) |
|---|---|---|
| **YouTube** | ✅ Shorts olarak yüklenir | ✅ Ana inceleme videosu olarak yüklenir + siteye eklenir |
| **Facebook** | ⏭️ (16:9 sayfa videosu kullanılıyor) | ✅ Facebook Sayfa Videosu (`/videos`) |
| **Instagram** | ✅ Instagram Reels (Resumable Upload ile doğrudan dosya yükleme) | ⛔ Reels dikey format kullanır |
| **TikTok** | ✅ TikTok Dikey Video (tam ekran akış formatı) | ⛔ Dikey 9:16 standart önerilir |
| **Pinterest** | ✅ Video Pin (`/v5/pins`) | ⛔ Dikey Video Pin önerilir |
| **X (Twitter)** | ⏭️ | ✅ 16:9 Video Tweet (chunked upload + v2 `/tweets`) |
| **LinkedIn** | ⏭️ | ✅ 16:9 Video Gönderisi (`/rest/videos` + `/rest/posts`) |
