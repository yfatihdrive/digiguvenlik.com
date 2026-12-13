# Digi Güvenlik — HyperFrames 365 Günlük Video Otomasyonu

Bu belge, **Digi Güvenlik** (`https://digiguvenlik.company`) için kurulan **HyperFrames CLI + GSAP 3.15 + edge-tts + FFmpeg** tabanlı çift formatlı (16:9 & 9:16) video üretim, çoklu platform yayın ve site içi gömülü oynatıcı sistemini açıklar.

> **Not:** Eski Python tabanlı `youtube_automation/run_daily.py` sistemi iptal edilmiştir. Tüm video üretimi, YouTube/Sosyal medya paylaşımları ve site içi oynatıcı bağlantıları yeni Node.js + HyperFrames altyapısı üzerinden yürütülür.

---

## 1. Mimari ve Dosya Yapısı

- **`scripts/lib/hyperframes-renderer.mjs`** — 6 sahneli, tam `60.00s` uzunluğunda `1920×1080` (16:9) ve `1080×1920` (9:16) HTML/GSAP 3.15 (`window.__timelines["main"]`) kompozisyonlarını render eder, `edge-tts` + `FFmpeg` ile ses miksajını yapar ve `1280×720` kapak görseli çıkarır.
- **`scripts/lib/stock-media.mjs`** — Ücretsiz stok görsel öncelik zinciri:
  1. Sitenin kendi görselleri (`public/uploads/...`)
  2. `PIXABAY_API_KEY` (alakasız etiket filtresi + yüksek çözünürlük)
  3. `PEXELS_API_KEY`
  4. Wikimedia Commons ücretsiz API (`width >= 900`, bitmap filtresi)
  5. Yerel görsel havuzu (`public/uploads/products/` ve `public/uploads/blog/`)
- **`scripts/lib/content-queue.mjs`** — 365 günlük içerik kuyruğu:
  1. Ürünler (`data/db.json`)
  2. Blog yazıları (`data/blog-posts.json` + gerekirse `https://digiguvenlik.company/blog/rss.xml`)
  3. 365 günlük dönen güvenlik/rehber tema havuzu
- **`scripts/lib/social-video-poster.mjs`** — YouTube (16:9 ana video + thumbnail + 9:16 Shorts), Facebook, Instagram Reels ve TikTok için platforma özel başlık/açıklama/hashtag üretir ve API anahtarı tanımlı olanlara yükler (tanımlı olmayanları hata vermeden `skipped` geçer).
- **`scripts/daily-youtube-upload.mjs`** — Ana CLI ve otomasyon giriş noktası.
- **`src/data/youtube-videos.json`** & **`src/lib/youtube-videos.ts`** — Yüklenen YouTube video ID'lerini saklar ve ürün (`/urun/[slug]`), blog (`/blog/[slug]`) ve kategori (`/kategori/[slug]`) sayfalarındaki gömülü oynatıcılara otomatik bağlar.
- **`.github/workflows/daily-youtube.yml`** — Her gün **14:00 TSİ** (`cron: "0 11 * * *"`) çalışır.

---

## 2. Video Tasarım & Safe-Zone Kuralları

### Çift Format (60.00s, 30fps)
| Format | Çözünürlük | Kullanım Alanı |
|---|---|---|
| **16:9 Yatay** | `1920×1080` | YouTube, Web gömülü oynatıcı, Facebook, LinkedIn |
| **9:16 Dikey** | `1080×1920` | YouTube Shorts, Instagram Reels, TikTok, Facebook Reels |

### 9:16 Dikey Sosyal Medya Güvenli Alanları (Safe-Zone)
- **Üst:** `220px` boşluk (platform başlık/takip arayüzü çakışmasını önler)
- **Alt:** `340px` boşluk (açıklama/CTA/buton alanını korur)
- **Sağ:** `120px` boşluk (beğeni/yorum/paylaşım ikon sütununu korur)

### HUD ve Görsel Kuralları
- Üst marka şeridi ve alt ilerleme çubuğu tek bir tam ekran `#hud-overlay.clip` kapsayıcısı içindedir; iç elemanlara `.clip` sınıfı verilmez.
- Tüm arka plan görselleri köşe filigranlarını kırpmak için `.bg-media-crop` (`scale(1.14)+`) içinde konumlandırılır.

### 6 Sahneli Akış
1. **Kanca & Ana Başlık** (tam ekran görsel + GSAP Ken Burns)
2. **Ana İstatistik / Öne Çıkan Değer** + çerçeveli görsel + 2 etiket
3. **2 Avantaj / Özellik Kartı**
4. **4 Maddeli Sıralı Liste** (`01`–`04` kademeli animasyonlu)
5. **Güven & Resmi Belgeler / Referans Bandı** (24 Ay Garanti, Gizli Kargo, Kapıda Ödeme, 14 Gün İade, Aynı Gün Kargo, 7/24 Destek)
6. **Kapanış CTA** (`https://digiguvenlik.company`, Telefon & WhatsApp: `0 216 825 10 57`)

---

## 3. Seslendirme & Ses Miksajı

1. `edge-tts` (`tr-TR-AhmetNeural` veya `tr-TR-EmelNeural`, `--rate=+8%`) ile 6 sahne ayrı MP3 olarak seslendirilir.
2. `ffprobe` ile süreler ölçülür; toplam konuşma `54.0s`'yi geçerse `FFmpeg atempo` ile güvenli hızda sığdırılır ve sahne zamanlamaları tam **`60.00s`** olacak şekilde hesaplanır.
3. Konuşma `loudnorm=I=-16:TP=-1.5:LRA=11` ile normalize edilir.
4. `aevalsrc + lowpass=f=420 + aecho=0.8:0.88:60:0.4` ile sıcak ambient arka plan müziği sentezlenir, `alimiter=limit=0.95` ile **AAC 192k 48kHz stereo** olarak mikslenir ve videoyla `-c:v copy -movflags +faststart` birleştirilir.

---

## 4. Kullanım & CLI Parametreleri

```bash
# Dry-run: public/videos/automation/ altına 16:9 MP4, 9:16 MP4, thumb.jpg ve manifest.json üretir
node scripts/daily-youtube-upload.mjs --dry-run --limit=1

# Belirli tür ve slug için dry-run
node scripts/daily-youtube-upload.mjs --dry-run --type=product --slug=tracktok-cy02-4g-kablosuz-miknatisli-gps-takip-cihazi
node scripts/daily-youtube-upload.mjs --dry-run --type=blog --limit=1
node scripts/daily-youtube-upload.mjs --dry-run --type=theme --limit=1

# İşçi sayısı belirleyerek canlı üretim ve yükleme
node scripts/daily-youtube-upload.mjs --limit=1 --workers=4
```

---

## 5. Kalite Kontrol (`kino`)

```bash
kino info public/videos/automation/<slug>-16x9.mp4
kino metric-qc public/videos/automation/<slug>-16x9.mp4

kino info public/videos/automation/<slug>-9x16.mp4
kino metric-qc public/videos/automation/<slug>-9x16.mp4
```

Beklenen doğrulama çıktısı: `fails=0`, süre `60.00s`, kare hızı `30fps`, ses `AAC 48kHz stereo`.
