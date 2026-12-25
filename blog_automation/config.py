# -*- coding: utf-8 -*-
"""Otomatik günlük blog üretim ve yayın sistemi yapılandırması."""

import os
from pathlib import Path

BASE_DIR = Path(__file__).resolve().parent
REPO_ROOT = BASE_DIR.parent

def _load_env_file(path: Path) -> None:
    """Basit .env/.env.local okuyucu (yalnızca ortamda tanımlı olmayanları yükler)."""
    if not path.exists():
        return
    for raw in path.read_text(encoding="utf-8").splitlines():
        line = raw.strip()
        if not line or line.startswith("#") or "=" not in line:
            continue
        k, v = line.split("=", 1)
        k = k.strip()
        v = v.strip().strip('"').strip("'")
        if k and k not in os.environ:
            os.environ[k] = v

# Ortam değişkenlerini sırayla yükle (sistem ortamı önceliklidir)
_load_env_file(REPO_ROOT / ".env.local")
_load_env_file(REPO_ROOT / ".env")

# Ücretsiz LLM (Groq / OpenRouter :free) ve Gemini API Ayarları
GEMINI_API_KEY = os.environ.get("GEMINI_API_KEY", "").strip()
FORCE_LOCAL = os.environ.get("BLOG_FORCE_LOCAL", "false").strip().lower() in ("1", "true", "yes")

GROQ_API_KEY = os.environ.get("GROQ_API_KEY", "").strip()
GROQ_BASE_URL = os.environ.get("GROQ_BASE_URL", "https://api.groq.com/openai/v1").rstrip("/")
USE_GROQ = bool(GROQ_API_KEY)
GROQ_TEXT_MODELS = [
    m for m in dict.fromkeys([
        os.environ.get("GROQ_TEXT_MODEL", "llama-3.3-70b-versatile").strip(),
        "llama-3.3-70b-versatile",
        "qwen/qwen3-32b",
        "llama-3.1-8b-instant",
    ]) if m
]

OPENROUTER_API_KEY = os.environ.get("OPENROUTER_API_KEY", "").strip()
OPENROUTER_BASE_URL = os.environ.get("OPENROUTER_BASE_URL", "https://openrouter.ai/api/v1").rstrip("/")
ACTIVE_OPENROUTER_KEY = OPENROUTER_API_KEY or (GEMINI_API_KEY if GEMINI_API_KEY.startswith("sk-or-") else "")
USE_OPENROUTER = bool(ACTIVE_OPENROUTER_KEY)
OPENROUTER_TEXT_MODELS = [
    m for m in dict.fromkeys([
        os.environ.get("OPENROUTER_TEXT_MODEL", "openrouter/free").strip(),
        "openrouter/free",
        "meta-llama/llama-3.3-70b-instruct:free",
        "google/gemma-3-27b-it:free",
        "mistralai/mistral-small-3.1-24b-instruct:free",
    ]) if m
]
_or_img_model = os.environ.get("OPENROUTER_IMAGE_MODEL", "").strip()
OPENROUTER_IMAGE_MODELS = [_or_img_model] if _or_img_model else []

TEXT_MODEL = os.environ.get("GEMINI_TEXT_MODEL", "gemini-3.5-flash-lite").strip()
TEXT_MODEL_FALLBACKS = [
    m for m in dict.fromkeys([
        TEXT_MODEL,
        "gemini-3.5-flash-lite",
        "gemini-3.1-flash-lite",
        "gemini-4-argon",
        "gemini-4-hydrogen",
        "gemini-4-neon",
    ]) if m
]
IMAGE_MODEL = os.environ.get("GEMINI_IMAGE_MODEL", "gemini-nano-banana-2.1").strip()

# Site ve Yayın Ayarları
SITE_URL = os.environ.get("NEXT_PUBLIC_SITE_URL", "https://novassistek.com.tr").rstrip("/")
SITE_NAME = "Novassistek"
AUTHOR_NAME = os.environ.get("BLOG_AUTHOR_NAME", "Novassistek Teknik Ekibi").strip()
PUBLISH_HOUR_TR = int(os.environ.get("BLOG_PUBLISH_HOUR_TR", "10"))

# Dosya Yolları
SITE_DB_JSON = REPO_ROOT / "data" / "db.json"
BLOG_POSTS_JSON = REPO_ROOT / "data" / "blog-posts.json"
SQLITE_DB_PATH = BASE_DIR / "blog.db"
PROMPTS_DIR = BASE_DIR / "prompts"
PUBLIC_BLOG_UPLOAD_DIR = REPO_ROOT / "public" / "uploads" / "blog"
DRY_RUN_DIR = BASE_DIR / "dry_run_previews"
LOGS_DIR = BASE_DIR / "logs"

# E-posta & Bildirim Ayarları
NOTIFY_EMAIL = os.environ.get("BLOG_NOTIFY_EMAIL", "siparis@novassistek.com.tr").strip()
SMTP_HOST = os.environ.get("SMTP_HOST", "").strip()
SMTP_PORT = int(os.environ.get("SMTP_PORT", "587") or "587")
SMTP_USER = os.environ.get("SMTP_USER", "").strip()
SMTP_PASS = os.environ.get("SMTP_PASS", "").strip()

# Kalite Kontrol Eşikleri
MIN_WORDS = 950
MAX_WORDS = 1100
TARGET_WORDS = 1000
MAX_SIMILARITY = 0.20
MAX_RETRIES = 3
MAX_IMAGE_KB = 150

# Konu Türleri (dönüşümlü kullanılır)
TOPIC_TYPES = [
    "kategori_rehberi",
    "tek_urun_inceleme",
    "urun_karsilastirma",
    "nasil_secilir",
    "kullanim_ipuclari",
    "sss_rehberi",
    "mevsimsel_guncel",
]

# Yasaklı yapay zekâ klişeleri
FORBIDDEN_CLICHES = [
    "sonuç olarak",
    "günümüz dünyasında",
    "bu makalede",
    "özetle günümüzde",
    "teknolojinin gelişmesiyle",
    "hızla gelişen teknoloji",
    "gelin yakından bakalım",
    "merak edilen tüm detaylar",
    "buraya tıklayın",
    "burada bulabilirsiniz",
]

# Otoriter ve doğrulanmış dış kaynak havuzu (asla rakip e-ticaret sitesi içermez)
TRUSTED_EXTERNAL_SOURCES = [
    {
        "title": "Kişisel Verileri Koruma Kurumu (KVKK)",
        "url": "https://www.kvkk.gov.tr/",
        "topic": "Görüntü ve ses kayıtlarında kişisel verilerin korunması mevzuatı",
    },
    {
        "title": "Bilgi Teknolojileri ve İletişim Kurumu (BTK)",
        "url": "https://www.btk.gov.tr/",
        "topic": "Elektronik haberleşme, IMEI ve SIM kartlı cihaz regülasyonları",
    },
    {
        "title": "Türk Standardları Enstitüsü (TSE)",
        "url": "https://www.tse.org.tr/",
        "topic": "Elektronik cihaz güvenlik, elektromanyetik uyumluluk ve kalite standartları",
    },
    {
        "title": "T.C. Ticaret Bakanlığı",
        "url": "https://ticaret.gov.tr/",
        "topic": "Tüketici hakları, mesafeli satış ve 14 gün cayma hakkı düzenlemeleri",
    },
    {
        "title": "Küresel Konumlandırma Sistemi (GPS) — Vikipedi",
        "url": "https://tr.wikipedia.org/wiki/K%C3%BCresel_Konumland%C4%B1rma_Sistemi",
        "topic": "Uydu tabanlı GPS ve Beidou konumlandırma çalışma prensibi",
    },
    {
        "title": "IP Koruma Sınıfı Standartları — Vikipedi",
        "url": "https://tr.wikipedia.org/wiki/IP_kodu",
        "topic": "IP65, IP67 ve IP68 su/toz geçirmezlik standartları açıklaması",
    },
    {
        "title": "Wi-Fi Kablosuz Ağ Standardı — Vikipedi",
        "url": "https://tr.wikipedia.org/wiki/Wi-Fi",
        "topic": "IEEE 802.11 kablosuz bağlantı ve uzaktan IP izleme altyapısı",
    },
    {
        "title": "Kapalı Devre Televizyon (CCTV) Sistemleri — Vikipedi",
        "url": "https://tr.wikipedia.org/wiki/Kapal%C4%B1_devre_televizyon",
        "topic": "Güvenlik kamerası kayıt sistemleri ve lens teknolojileri",
    },
]

# Kullanıcının Google arama önerilerinden derlenen yüksek aranma hacimli Türkçe sorgular ve site içi ana konular
HIGH_DEMAND_KEYWORDS = [
    # akıllı ses kayıt sistemi & Fiyat/Satın Alma
    {"keyword": "uzaktan ses akıllı ses kayıt sistemi kompakt modül fiyatları", "category_slug": "akilli-ses-sistemleri", "topic_type": "kategori_rehberi", "secondary": ["uzaktan akıllı ses kayıt sistemi", "sim kartlı akıllı ses kayıt sistemi", "ses akıllı ses kayıt sistemi fiyatları", "anlık akıllı ses izleme"], "product_hint": "uzaktan|ses izleme|sim"},
    {"keyword": "uzaktan akıllı ses kayıt sistemi", "category_slug": "akilli-ses-sistemleri", "topic_type": "nasil_secilir", "secondary": ["uzaktan akıllı ses izleme", "mesafe sınırsız ses izleme", "anlık ses akıllı ses kayıt sistemi"], "product_hint": "uzaktan|ses izleme"},
    {"keyword": "anlık ses akıllı ses kayıt sistemi", "category_slug": "akilli-ses-sistemleri", "topic_type": "tek_urun_inceleme", "secondary": ["uzaktan akıllı ses kayıt sistemi", "gsm akıllı ses izleme", "net ses iletimi"], "product_hint": "anlık|uzaktan|ortam"},
    {"keyword": "mini ses akıllı ses kayıt sistemi", "category_slug": "akilli-ses-sistemleri", "topic_type": "urun_karsilastirma", "secondary": ["mini akıllı ses kayıt sistemi", "kompakt akıllı ses izleme", "uzun pil ömrü"], "product_hint": "mini|kompakt|bebek"},
    {"keyword": "ses akıllı ses kayıt sistemi", "category_slug": "akilli-ses-sistemleri", "topic_type": "kategori_rehberi", "secondary": ["ses akıllı ses kayıt sistemi fiyatları", "ortam akıllı ses kayıt sistemi", "akıllı ses kayıt sistemi çeşitleri"], "product_hint": "ses izleme"},
    {"keyword": "akıllı ses izleme ve kayıt cihazı", "category_slug": "akilli-ses-sistemleri", "topic_type": "urun_karsilastirma", "secondary": ["hem ses izleme hem kayıt", "ses aktivasyonlu cihaz", "akıllı ses takibi"], "product_hint": "ses izleme|kayıt"},
    {"keyword": "akıllı ses kayıt sistemi kolye", "category_slug": "ses-kayit-cihazlari", "topic_type": "tek_urun_inceleme", "secondary": ["kolye tipi ses kayıt cihazı", "giyilebilir ses kaydedici", "mıknatıslı ses kayıt"], "product_hint": "kolye|rozet"},
    {"keyword": "kompakt modül akıllı ses kayıt sistemi kullanıcı yorumları", "category_slug": "akilli-ses-sistemleri", "topic_type": "sss_rehberi", "secondary": ["kompakt modül cihazı yorumları", "akıllı ses izleme deneyimleri", "garantili akıllı ses kayıt sistemi"], "product_hint": "ses izleme|kompakt modül"},
    {"keyword": "toplu iğne akıllı ses kayıt sistemi nerede satılır", "category_slug": "akilli-ses-sistemleri", "topic_type": "nasil_secilir", "secondary": ["mini mikrofonlu akıllı ses kayıt sistemi", "orijinal akıllı ses kayıt sistemi nereden alınır", "kapıda ödeme güvenlik"], "product_hint": "mini|uzaktan|elbiseye"},
    {"keyword": "akıllı ses kayıt sistemi çeşitleri", "category_slug": "akilli-ses-sistemleri", "topic_type": "kategori_rehberi", "secondary": ["sim kartlı ses izleme", "akıllı ses takibi", "araç içi akıllı ses kayıt sistemi"], "product_hint": "ses izleme"},
    {"keyword": "ses akıllı ses kayıt sistemi fiyatları", "category_slug": "akilli-ses-sistemleri", "topic_type": "nasil_secilir", "secondary": ["fiyat performans akıllı ses kayıt sistemi", "uzaktan ses izleme fiyatları", "24 ay garantili cihaz"], "product_hint": "ses izleme"},
    {"keyword": "kompakt ortam akıllı ses kayıt sistemi", "category_slug": "akilli-ses-sistemleri", "topic_type": "kullanim_ipuclari", "secondary": ["ortam akıllı ses kayıt sistemi kullanımı", "ses netliği ayarları", "uzun bekleme süresi"], "product_hint": "ortam|kompakt"},
    # Ses Kayıt Cihazları
    {"keyword": "ses kayıt cihazı", "category_slug": "ses-kayit-cihazlari", "topic_type": "kategori_rehberi", "secondary": ["profesyonel ses kayıt cihazı", "ses aktivasyonlu kayıt", "wav stüdyo ses"], "product_hint": "ses-kayit"},
    {"keyword": "ses kayıt cihazı fiyatları", "category_slug": "ses-kayit-cihazlari", "topic_type": "nasil_secilir", "secondary": ["mini ses kayıt fiyatları", "32 gb 64 gb ses kaydedici", "kapıda ödeme ses kayıt"], "product_hint": "ses-kayit"},
    {"keyword": "ses kayıt cihazı mini", "category_slug": "ses-kayit-cihazlari", "topic_type": "urun_karsilastirma", "secondary": ["ultra ince ses kayıt cihazı", "anahtarlık ses kaydedici", "kompakt ses kayıt"], "product_hint": "mini|ince|7mm|flash"},
    {"keyword": "ses kayıt cihazı küçük", "category_slug": "ses-kayit-cihazlari", "topic_type": "tek_urun_inceleme", "secondary": ["cüzdan tipi ses kaydedici", "kompakt dijital ses kayıt", "vox özellikli kaydedici"], "product_hint": "mini|ince|flash|kalem"},
    {"keyword": "ses kayıt cihazı nerede satılır", "category_slug": "ses-kayit-cihazlari", "topic_type": "nasil_secilir", "secondary": ["güvenilir ses kayıt mağazası", "faturalı ses kayıt cihazı", "türkçe kılavuzlu cihaz"], "product_hint": "ses-kayit"},
    {"keyword": "ses kayıt cihazı kaç saat kayıt yapar", "category_slug": "ses-kayit-cihazlari", "topic_type": "kullanim_ipuclari", "secondary": ["30 gün kayıt yapan cihaz", "vad bekleme süresi", "batarya kapasitesi rehberi"], "product_hint": "gun|saat|vad|365"},
    {"keyword": "ses kaydedici cihaz", "category_slug": "ses-kayit-cihazlari", "topic_type": "tek_urun_inceleme", "secondary": ["dijital ses kaydedici", "yapay zeka not alma", "toplantı ses kaydı"], "product_hint": "yapay-zeka|ses"},
    {"keyword": "kompakt ses kayıt cihazı", "category_slug": "ses-kayit-cihazlari", "topic_type": "mevsimsel_guncel", "secondary": ["minimalist görünüm ses kaydedici", "powerbank flash ses kayıt", "sesle tetiklenen kayıt"], "product_hint": "kompakt|powerbank|flash|kalem"},
    {"keyword": "kompakt ses kayıt cihazı fiyatları", "category_slug": "ses-kayit-cihazlari", "topic_type": "urun_karsilastirma", "secondary": ["kompakt ses kaydedici modelleri", "uzun kayıt süreli cihazlar", "garantili ses kayıt"], "product_hint": "kompakt|kalem|usb"},
    # kompakt modül / akıllı ses kayıt sistemi Bulma & Tespit (Dedektör)
    {"keyword": "akıllı ses kayıt sistemi bulma", "category_slug": "akilli-ses-sistemleri", "topic_type": "kullanim_ipuclari", "secondary": ["kompakt modül tespit cihazı", "rf sinyal tarama", "mini güvenlik kamerası bulma"], "product_hint": "tespit|dedektor|kompakt modul|bulucu"},
    {"keyword": "akıllı ses kayıt sistemi nasıl bulunur", "category_slug": "akilli-ses-sistemleri", "topic_type": "nasil_secilir", "secondary": ["kompakt modül arama yöntemi", "lazer lens tarama", "frekans dedektörü kullanımı"], "product_hint": "tespit|dedektor|kompakt modul|bulucu"},
    {"keyword": "akıllı ses kayıt sistemi tespit cihazı", "category_slug": "akilli-ses-sistemleri", "topic_type": "tek_urun_inceleme", "secondary": ["rf kompakt modül dedektörü", "manyetik alan tarayıcı", "ofis güvenlik taraması"], "product_hint": "tespit|dedektor|kompakt modul|bulucu"},
    {"keyword": "akıllı ses kayıt sistemi bulma dedektörü", "category_slug": "akilli-ses-sistemleri", "topic_type": "urun_karsilastirma", "secondary": ["kompakt modül arama dedektörü", "mini güvenlik kamerası dedektörü", "kızılötesi tarayıcı"], "product_hint": "tespit|dedektor|kompakt modul|bulucu"},
    {"keyword": "akıllı ses kayıt sistemi nasıl tespit edilir", "category_slug": "akilli-ses-sistemleri", "topic_type": "kullanim_ipuclari", "secondary": ["toplantı odası tarama", "araç içi kompakt modül kontrolü", "sinyal analizi"], "product_hint": "tespit|dedektor|kompakt modul|bulucu"},
    {"keyword": "akıllı ses kayıt sistemi kompakt modül nasıl tespit edilir", "category_slug": "akilli-ses-sistemleri", "topic_type": "sss_rehberi", "secondary": ["kompakt modül bulma adımları", "rf ve lazer kontrolü", "profesyonel dedektör"], "product_hint": "tespit|dedektor|kompakt modul|bulucu"},
    {"keyword": "akıllı ses kayıt sistemi bulucu fiyatları", "category_slug": "akilli-ses-sistemleri", "topic_type": "nasil_secilir", "secondary": ["kompakt modül tespit cihazı fiyatı", "rf dedektör modelleri", "garantili sinyal dedektörü"], "product_hint": "tespit|dedektor|kompakt modul|bulucu"},
    {"keyword": "kompakt ses kayıt cihazı nasıl bulunur", "category_slug": "akilli-ses-sistemleri", "topic_type": "kullanim_ipuclari", "secondary": ["manyetik alan sensörü", "fiziksel ortam tarama", "kompakt modül tespit dedektörü"], "product_hint": "tespit|dedektor|kompakt modul|bulucu"},
    {"keyword": "kompakt akıllı ses kayıt sistemi nasıl anlaşılır", "category_slug": "akilli-ses-sistemleri", "topic_type": "sss_rehberi", "secondary": ["şüpheli sinyal belirtileri", "dedektörle kontrol", "oda ve araç güvenliği"], "product_hint": "tespit|dedektor|kompakt modul|bulucu"},
    # Hukuki / KVKK Bilgilendirme (Yüksek Trafikli GEO Rehberleri)
    {"keyword": "kompakt ses kaydı almak suç mu", "category_slug": "ses-kayit-cihazlari", "topic_type": "sss_rehberi", "secondary": ["tck haberleşmenin gizliliği", "kvkk kişisel veriler", "yasal ses kayıt sınırları"], "product_hint": "ses-kayit"},
    {"keyword": "kompakt ses kaydı mahkemede delil sayılır mı", "category_slug": "ses-kayit-cihazlari", "topic_type": "sss_rehberi", "secondary": ["hukuka uygun delil", "yargıtay ses kaydı kararları", "toplantı ses arşivi"], "product_hint": "ses-kayit"},
    {"keyword": "kompakt ses izleme cezası", "category_slug": "akilli-ses-sistemleri", "topic_type": "sss_rehberi", "secondary": ["kvkk ve mahremiyet hakları", "yasal kullanım alanları", "kompakt modül tespit önlemleri"], "product_hint": "tespit|dedektor|kompakt modul"},
    # Site Ana Kategorileri (Dönüşümlü Denge İçin)
    {"keyword": "motosiklet takip cihazı", "category_slug": "motosiklet-takip-cihazlari", "topic_type": "kategori_rehberi", "secondary": ["su geçirmez motor gps", "uzaktan motor blokaj", "4g motosiklet takip"], "product_hint": "motosiklet|moto"},
    {"keyword": "kablosuz mıknatıslı gps takip cihazı", "category_slug": "kablosuz-miknatisli-gps-takip", "topic_type": "nasil_secilir", "secondary": ["uzun pilli araç takip", "sökülme alarmlı gps", "tak çalıştır konum cihazı"], "product_hint": "miknatisli|solar"},
    {"keyword": "hayvan gps takip tasması", "category_slug": "hayvan-gps-takip-cihazlari", "topic_type": "urun_karsilastirma", "secondary": ["köpek kedi gps tasması", "büyükbaş sürü takip", "ip67 su geçirmez tasma"], "product_hint": "hayvan|kopek|kedi|tasma"},
    {"keyword": "hoparlör mini güvenlik kamerası", "category_slug": "hoparlor-guvenlik-kameralari", "topic_type": "tek_urun_inceleme", "secondary": ["bluetooth hoparlör kamera", "wifi canlı izleme", "çift yönlü sesli kamera"], "product_hint": "hoparlor"},
    {"keyword": "wifi mini güvenlik kamerası", "category_slug": "wifi-guvenlik-kameralari", "topic_type": "mevsimsel_guncel", "secondary": ["telefondan izlenen kamera", "gece görüşlü mini kamera", "hareket algılamalı kayıt"], "product_hint": "wifi"},
    # Google Ads Arama Terimleri (Yüksek Ticari Niyet & Dönüşüm Getiren Long-Tail Sorgular)
    {"keyword": "telefondan dinlenebilen ses kayıt cihazı", "category_slug": "akilli-ses-sistemleri", "topic_type": "tek_urun_inceleme", "secondary": ["uzaktan ses izlemeli ses kayıt", "canlı ses akıllı ses kayıt sistemi", "sim kartlı ses izleme ve kayıt"], "product_hint": "uzaktan|telefondan|ses izleme"},
    {"keyword": "araç içi akıllı ses kayıt sistemi", "category_slug": "akilli-ses-sistemleri", "topic_type": "kategori_rehberi", "secondary": ["arabaya konulan ses akıllı ses kayıt sistemi", "araç akıllı ses kayıt sistemi", "arac içi akıllı ses izleme"], "product_hint": "arac|oto|usb"},
    {"keyword": "arabaya konulan ses akıllı ses kayıt sistemi", "category_slug": "akilli-ses-sistemleri", "topic_type": "nasil_secilir", "secondary": ["araç içi akıllı ses kayıt sistemi", "takip ve akıllı ses kayıt sistemi", "uzun pilli araç içi ses izleme"], "product_hint": "arac|oto|takip"},
    {"keyword": "araç içi ses kayıt cihazı", "category_slug": "ses-kayit-cihazlari", "topic_type": "urun_karsilastirma", "secondary": ["araç ses kayıt cihazı", "sesle aktifleşen araç kayıt", "miknatisli ses kayıt"], "product_hint": "arac|miknatisli|ses"},
    {"keyword": "en iyi ortam akıllı ses kayıt sistemi", "category_slug": "akilli-ses-sistemleri", "topic_type": "urun_karsilastirma", "secondary": ["ortam akıllı ses kayıt sistemi", "net ses veren akıllı ses kayıt sistemi", "uzun bekleme süreli akıllı ses takibi"], "product_hint": "ortam|bebek|uzaktan"},
    {"keyword": "sim kartlı akıllı ses kayıt sistemi", "category_slug": "akilli-ses-sistemleri", "topic_type": "kategori_rehberi", "secondary": ["mesafe sınırı olmayan ses izleme", "gsm akıllı ses takibi", "sim kart uyumlu kompakt modül"], "product_hint": "sim|uzaktan|ses izleme"},
    {"keyword": "sim kartlı ses kayıt cihazı", "category_slug": "akilli-ses-sistemleri", "topic_type": "tek_urun_inceleme", "secondary": ["uzaktan ses izlemeli ses kayıt cihazı", "hafıza kartlı ses izleme", "gsm ses kaydedici"], "product_hint": "sim|kayit|ses izleme"},
    {"keyword": "akıllı ses kayıt sistemi nereden alınır", "category_slug": "akilli-ses-sistemleri", "topic_type": "nasil_secilir", "secondary": ["orijinal akıllı ses kayıt sistemi satın al", "faturalı ses izleme mağazası", "kapıda ödeme akıllı ses kayıt sistemi"], "product_hint": "ses izleme"},
    {"keyword": "akıllı ses kayıt sistemi satın al", "category_slug": "akilli-ses-sistemleri", "topic_type": "nasil_secilir", "secondary": ["24 ay garantili akıllı ses kayıt sistemi", "kompakt kargo ses izleme siparişi", "türkçe destekli ses izleme"], "product_hint": "ses izleme"},
    {"keyword": "uzaktan ortam akıllı ses kayıt sistemi", "category_slug": "akilli-ses-sistemleri", "topic_type": "kullanim_ipuclari", "secondary": ["ortam akıllı ses kayıt sistemi uzaktan", "canlı akıllı ses izleme", "yüksek hassasiyetli mikrofon"], "product_hint": "ortam|uzaktan"},
    {"keyword": "takip ve akıllı ses kayıt sistemi", "category_slug": "kablolu-arac-gps-takip", "topic_type": "urun_karsilastirma", "secondary": ["ses izleme ve takip cihazı", "gps konum ve akıllı ses izleme", "sos destekli takip cihazı"], "product_hint": "ses|mikrofon|ses izleme|takip"},
    {"keyword": "ses kayıt ve takip cihazı", "category_slug": "motosiklet-takip-cihazlari", "topic_type": "tek_urun_inceleme", "secondary": ["4g konum ve ses kayıt", "mıknatıslı sesli gps", "filo ses ve konum takibi"], "product_hint": "ses|kayit|ses izleme"},
    {"keyword": "uzaktan ses izlemeli ses kayıt cihazı", "category_slug": "akilli-ses-sistemleri", "topic_type": "tek_urun_inceleme", "secondary": ["uzaktan ses izlemeli ses kayıt", "wifi ses akıllı ses kayıt sistemi", "bulut ve kart kayıt"], "product_hint": "uzaktan|kayit|ses izleme"},
    {"keyword": "canlı ses akıllı ses kayıt sistemi", "category_slug": "akilli-ses-sistemleri", "topic_type": "kullanim_ipuclari", "secondary": ["canlı akıllı ses kayıt sistemi", "anlık akıllı ses takibi", "gecikmesiz ses aktarımı"], "product_hint": "uzaktan|canli|ses izleme"},
    {"keyword": "wifi ses akıllı ses kayıt sistemi", "category_slug": "akilli-ses-sistemleri", "topic_type": "tek_urun_inceleme", "secondary": ["kablosuz internetli akıllı ses izleme", "mobil uygulamadan canlı ses izleme", "düşük güç tüketimi"], "product_hint": "wifi|ses|ses izleme"},
    {"keyword": "mini ses kayıt cihazı kompakt modül", "category_slug": "ses-kayit-cihazlari", "topic_type": "urun_karsilastirma", "secondary": ["ses kayıt cihazı kompakt modül", "kompakt modül ses izleme mini ses kayıt cihazı", "ses kaydedici kompakt modül"], "product_hint": "mini|kompakt|ses"},
    {"keyword": "ev akıllı ses kayıt sistemi", "category_slug": "akilli-ses-sistemleri", "topic_type": "mevsimsel_guncel", "secondary": ["bebek bakıcı kontrol ses izleme", "ev ve ofis akıllı ses takibi", "priz ve adaptör görünümlü cihaz"], "product_hint": "bebek|ev|ortam"},
    {"keyword": "ortam ses kayıt cihazı", "category_slug": "ses-kayit-cihazlari", "topic_type": "kullanim_ipuclari", "secondary": ["akıllı ses takibi kompakt modül", "akıllı ses sensörlü kayıt", "net toplantı ses kaydı"], "product_hint": "ortam|ses|kayit"},
    {"keyword": "kompakt modül akıllı ses kayıt sistemi fiyatları", "category_slug": "akilli-ses-sistemleri", "topic_type": "nasil_secilir", "secondary": ["akıllı ses kayıt sistemi kompakt modül fiyatları", "kompakt modül cihazı fiyat karşılaştırma", "garantili kompakt modül modelleri"], "product_hint": "ses izleme|kompakt modul"},
    {"keyword": "kompakt modül akıllı ses kayıt sistemi nerede satılır", "category_slug": "akilli-ses-sistemleri", "topic_type": "nasil_secilir", "secondary": ["güvenilir kompakt modül satış sitesi", "garantili akıllı ses kayıt sistemi mağazası", "korunaklı paket teslimat"], "product_hint": "ses izleme|kompakt modul"},
    {"keyword": "küçük akıllı ses kayıt sistemi", "category_slug": "akilli-ses-sistemleri", "topic_type": "urun_karsilastirma", "secondary": ["küçük akıllı ses kayıt sistemi", "taşınabilir mini ses izleme", "hafif kompakt mikrofon"], "product_hint": "mini|kucuk|kompakt"},
    {"keyword": "akıllı ses kayıt sistemi ne kadar", "category_slug": "akilli-ses-sistemleri", "topic_type": "sss_rehberi", "secondary": ["akıllı ses kayıt sistemi fiyat aralıkları", "sim kartlı ses izleme maliyeti", "havale indirimi fırsatları"], "product_hint": "ses izleme"},
    {"keyword": "kompakt akıllı ses kayıt sistemi", "category_slug": "akilli-ses-sistemleri", "topic_type": "kategori_rehberi", "secondary": ["kompakt akıllı ses kayıt sistemi", "kompakt ses kaydedici kompakt modül", "minimalist görünüm akıllı ses takibi"], "product_hint": "kompakt|kompakt|ses izleme"},
    {"keyword": "kompakt ses akıllı ses kayıt sistemi", "category_slug": "akilli-ses-sistemleri", "topic_type": "tek_urun_inceleme", "secondary": ["kompakt ses izleme böceği", "bebek bakıcı güvenlik kontrolü", "net ses alımlı cihaz"], "product_hint": "kompakt|bebek|ses"},
    # Sitenin Tüm Kategorileri İçin Yüksek Hit Getiren Long-Tail SEO Sorguları
    {"keyword": "telefondan izlenen kablosuz mini güvenlik kamerası", "category_slug": "wifi-guvenlik-kameralari", "topic_type": "kategori_rehberi", "secondary": ["wifi ip mini güvenlik kamerası", "uzaktan canlı izlemeli kamera", "gece görüşlü wifi kamera"], "product_hint": "wifi|canli|kamera"},
    {"keyword": "elektriksiz çalışan uzun pilli mini güvenlik kamerası", "category_slug": "guvenlik-kameralari", "topic_type": "urun_karsilastirma", "secondary": ["şarjlı mini güvenlik kamerası modelleri", "powerbank mini güvenlik kamerası", "hareket sensörlü uzun pil"], "product_hint": "sarjli|pilli|hafta|powerbank"},
    {"keyword": "evde bakıcı kontrolü için mini güvenlik kamerası", "category_slug": "masa-saati-guvenlik-kameralari", "topic_type": "nasil_secilir", "secondary": ["bebek odası mini güvenlik kamerası", "çocuk ve bakıcı güvenliği", "masa saati wifi kamera"], "product_hint": "masa-saati|bakici|ev"},
    {"keyword": "çalışan saat görünümlü mini güvenlik kamerası", "category_slug": "kol-saati-guvenlik-kameralari", "topic_type": "tek_urun_inceleme", "secondary": ["mini güvenlik kamerasılı kol saati", "gece görüşlü kamera saat", "full hd saat kamera"], "product_hint": "saat|kol"},
    {"keyword": "duvar saati mini güvenlik kamerası nasıl kurulur", "category_slug": "duvar-saati-guvenlik-kameralari", "topic_type": "kullanim_ipuclari", "secondary": ["ofis duvar saati kamera", "geniş açılı duvar kamerası", "türkçe wifi kurulum"], "product_hint": "duvar-saati|saat"},
    {"keyword": "kalem mini güvenlik kamerası nasıl kullanılır", "category_slug": "kalem-guvenlik-kameralari", "topic_type": "kullanim_ipuclari", "secondary": ["yazı yazan mini güvenlik kamerası kalem", "toplantı ve ders kamera kalemi", "1080p kalem kamera"], "product_hint": "kalem"},
    {"keyword": "anahtarlık mini güvenlik kamerası sesli kayıt", "category_slug": "anahtarlik-guvenlik-kameralari", "topic_type": "tek_urun_inceleme", "secondary": ["araba anahtarı görünümlü kamera", "taşınabilir mini video kayıt", "hareket algılamalı anahtarlık"], "product_hint": "anahtarlik"},
    {"keyword": "aboneliksiz araç takip cihazı fiyatları", "category_slug": "kablosuz-miknatisli-gps-takip", "topic_type": "nasil_secilir", "secondary": ["aylık ücretsiz gps takip", "ücretsiz mobil uygulamalı araç gps", "4g konum takip maliyeti"], "product_hint": "miknatisli|4g|arac"},
    {"keyword": "arabaya gizlenen mıknatıslı gps takip cihazı", "category_slug": "kablosuz-miknatisli-gps-takip", "topic_type": "urun_karsilastirma", "secondary": ["güçlü mıknatıslı araç gps", "20000 mah uzun pilli gps", "sökülme alarmlı konum takip"], "product_hint": "miknatisli|20000|8000"},
    {"keyword": "obd soketine takılan araç takip cihazı", "category_slug": "obd-ve-cakmaklik-gps-takip", "topic_type": "tek_urun_inceleme", "secondary": ["tak çalıştır obd gps", "elektrikçisiz araç takip", "çakmaklık kompakt gps"], "product_hint": "obd|cakmaklik"},
    {"keyword": "motor çalınmasına karşı gps takip cihazı", "category_slug": "motosiklet-takip-cihazlari", "topic_type": "mevsimsel_guncel", "secondary": ["motosiklet alarm ve motor kilitleme", "akü dostu motor gps", "ip67 su geçirmez moto takip"], "product_hint": "motosiklet|moto|alarm|blokaj"},
    {"keyword": "yaşlı ve alzheimer hastaları için gps takip cihazı", "category_slug": "kisisel-ve-personel-gps-takip", "topic_type": "nasil_secilir", "secondary": ["sos acil durum kolyesi", "iki yönlü konuşmalı yaşlı gps", "konum geçmişi izleme"], "product_hint": "yasli|sos|kolye|kisisel"},
    {"keyword": "çocuk takip saati yerine mini gps cihazı", "category_slug": "kisisel-ve-personel-gps-takip", "topic_type": "urun_karsilastirma", "secondary": ["çocuk okul çantası gps takip", "personel ve öğrenci yaka kartı gps", "güvenli bölge ihlal uyarısı"], "product_hint": "cocuk|yaka|sos"},
    {"keyword": "kayıp köpek ve kedi bulucu gps tasması", "category_slug": "hayvan-gps-takip-cihazlari", "topic_type": "kategori_rehberi", "secondary": ["4g canlı köpek takip tasması", "hafif kedi gps konum bulucu", "sesli ve ışıklı hayvan takip"], "product_hint": "kopek|kedi|evcil"},
    {"keyword": "büyükbaş hayvan güneş enerjili gps tasma", "category_slug": "hayvan-gps-takip-cihazlari", "topic_type": "tek_urun_inceleme", "secondary": ["inek ve mera sürü takip gps", "12000 mah solar hayvan tasması", "ip68 su geçirmez çiftlik gps"], "product_hint": "buyukbas|gunes|solar"},
    {"keyword": "yapay zeka destekli toplantı özetleyen ses kayıt cihazı", "category_slug": "ses-kayit-cihazlari", "topic_type": "tek_urun_inceleme", "secondary": ["konuşmayı yazıya çeviren ses kaydedici", "256 dil çeviri yapan ses cihazı", "mıknatıslı kart tipi yapay zeka"], "product_hint": "yapay-zeka|kart|kolye|standli"},
    {"keyword": "type-c telefona takılan flash bellek ses kayıt cihazı", "category_slug": "ses-kayit-cihazlari", "topic_type": "tek_urun_inceleme", "secondary": ["usb flash bellek ses kaydedici", "otg direkt ses izlemeli ses kayıt", "1536 kbps wav ses kaydı"], "product_hint": "type-c|flash|usb"},
    {"keyword": "30 gün kayıt yapan ses kayıt cihazı", "category_slug": "ses-kayit-cihazlari", "topic_type": "urun_karsilastirma", "secondary": ["15 gün ve 30 gün ses kaydediciler", "200 gün beklemeli vad cihaz", "en uzun pil ömürlü ses kayıt"], "product_hint": "30-gun|15-gun|365-gun|vad"},
]
