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

# Gemini API Ayarları (Model adları buradan veya .env üzerinden değiştirilebilir)
GEMINI_API_KEY = os.environ.get("GEMINI_API_KEY", "").strip()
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
SITE_URL = os.environ.get("NEXT_PUBLIC_SITE_URL", "https://digiguvenlik.company").rstrip("/")
SITE_NAME = "Digi Güvenlik"
AUTHOR_NAME = os.environ.get("BLOG_AUTHOR_NAME", "Digi Güvenlik Teknik Ekibi").strip()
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
NOTIFY_EMAIL = os.environ.get("BLOG_NOTIFY_EMAIL", "siparis@digiguvenlik.company").strip()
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
    # Dinleme Cihazları & Fiyat/Satın Alma
    {"keyword": "uzaktan ses dinleme cihazı böcek fiyatları", "category_slug": "dinleme-cihazlari", "topic_type": "kategori_rehberi", "secondary": ["uzaktan dinleme cihazı", "sim kartlı dinleme cihazı", "ses dinleme cihazı fiyatları", "anlık ses dinleme"], "product_hint": "uzaktan|dinleme|sim"},
    {"keyword": "uzaktan dinleme cihazı", "category_slug": "dinleme-cihazlari", "topic_type": "nasil_secilir", "secondary": ["uzaktan ses dinleme", "mesafe sınırsız dinleme", "anlık ses dinleme cihazı"], "product_hint": "uzaktan|dinleme"},
    {"keyword": "anlık ses dinleme cihazı", "category_slug": "dinleme-cihazlari", "topic_type": "tek_urun_inceleme", "secondary": ["uzaktan dinleme cihazı", "gsm ses dinleme", "net ses iletimi"], "product_hint": "anlık|uzaktan|ortam"},
    {"keyword": "mini ses dinleme cihazı", "category_slug": "dinleme-cihazlari", "topic_type": "urun_karsilastirma", "secondary": ["mini dinleme cihazları", "kompakt ses dinleme", "uzun pil ömrü"], "product_hint": "mini|casus|bebek"},
    {"keyword": "ses dinleme cihazları", "category_slug": "dinleme-cihazlari", "topic_type": "kategori_rehberi", "secondary": ["ses dinleme cihazı fiyatları", "ortam dinleme cihazı", "dinleme cihazı çeşitleri"], "product_hint": "dinleme"},
    {"keyword": "ses dinleme ve kayıt cihazı", "category_slug": "dinleme-cihazlari", "topic_type": "urun_karsilastirma", "secondary": ["hem dinleme hem kayıt", "ses aktivasyonlu cihaz", "ortam dinleme"], "product_hint": "dinleme|kayıt"},
    {"keyword": "dinleme cihazı kolye", "category_slug": "ses-kayit-cihazlari", "topic_type": "tek_urun_inceleme", "secondary": ["kolye tipi ses kayıt cihazı", "giyilebilir ses kaydedici", "mıknatıslı ses kayıt"], "product_hint": "kolye|rozet"},
    {"keyword": "böcek dinleme cihazı kullanıcı yorumları", "category_slug": "dinleme-cihazlari", "topic_type": "sss_rehberi", "secondary": ["böcek cihazı yorumları", "ses dinleme deneyimleri", "garantili dinleme cihazı"], "product_hint": "dinleme|böcek"},
    {"keyword": "toplu iğne dinleme cihazı nerede satılır", "category_slug": "dinleme-cihazlari", "topic_type": "nasil_secilir", "secondary": ["mini mikrofonlu dinleme cihazı", "orijinal dinleme cihazı nereden alınır", "kapıda ödeme güvenlik"], "product_hint": "mini|uzaktan|elbiseye"},
    {"keyword": "dinleme cihazı çeşitleri", "category_slug": "dinleme-cihazlari", "topic_type": "kategori_rehberi", "secondary": ["sim kartlı dinleme", "ortam dinleme", "araç içi dinleme cihazı"], "product_hint": "dinleme"},
    {"keyword": "ses dinleme cihazı fiyatları", "category_slug": "dinleme-cihazlari", "topic_type": "nasil_secilir", "secondary": ["fiyat performans dinleme cihazı", "uzaktan dinleme fiyatları", "24 ay garantili cihaz"], "product_hint": "dinleme"},
    {"keyword": "gizli ortam dinleme cihazı", "category_slug": "dinleme-cihazlari", "topic_type": "kullanim_ipuclari", "secondary": ["ortam dinleme cihazı kullanımı", "ses netliği ayarları", "uzun bekleme süresi"], "product_hint": "ortam|gizli"},
    # Ses Kayıt Cihazları
    {"keyword": "ses kayıt cihazı", "category_slug": "ses-kayit-cihazlari", "topic_type": "kategori_rehberi", "secondary": ["profesyonel ses kayıt cihazı", "ses aktivasyonlu kayıt", "wav stüdyo ses"], "product_hint": "ses-kayit"},
    {"keyword": "ses kayıt cihazı fiyatları", "category_slug": "ses-kayit-cihazlari", "topic_type": "nasil_secilir", "secondary": ["mini ses kayıt fiyatları", "32 gb 64 gb ses kaydedici", "kapıda ödeme ses kayıt"], "product_hint": "ses-kayit"},
    {"keyword": "ses kayıt cihazı mini", "category_slug": "ses-kayit-cihazlari", "topic_type": "urun_karsilastirma", "secondary": ["ultra ince ses kayıt cihazı", "anahtarlık ses kaydedici", "gizli ses kayıt"], "product_hint": "mini|ince|7mm|flash"},
    {"keyword": "ses kayıt cihazı küçük", "category_slug": "ses-kayit-cihazlari", "topic_type": "tek_urun_inceleme", "secondary": ["cüzdan tipi ses kaydedici", "kompakt dijital ses kayıt", "vox özellikli kaydedici"], "product_hint": "mini|ince|flash|kalem"},
    {"keyword": "ses kayıt cihazı nerede satılır", "category_slug": "ses-kayit-cihazlari", "topic_type": "nasil_secilir", "secondary": ["güvenilir ses kayıt mağazası", "faturalı ses kayıt cihazı", "türkçe kılavuzlu cihaz"], "product_hint": "ses-kayit"},
    {"keyword": "ses kayıt cihazı kaç saat kayıt yapar", "category_slug": "ses-kayit-cihazlari", "topic_type": "kullanim_ipuclari", "secondary": ["30 gün kayıt yapan cihaz", "vad bekleme süresi", "batarya kapasitesi rehberi"], "product_hint": "gun|saat|vad|365"},
    {"keyword": "ses kaydedici cihaz", "category_slug": "ses-kayit-cihazlari", "topic_type": "tek_urun_inceleme", "secondary": ["dijital ses kaydedici", "yapay zeka not alma", "toplantı ses kaydı"], "product_hint": "yapay-zeka|ses"},
    {"keyword": "gizli ses kayıt cihazı", "category_slug": "ses-kayit-cihazlari", "topic_type": "mevsimsel_guncel", "secondary": ["fark edilmeyen ses kaydedici", "powerbank flash ses kayıt", "sesle tetiklenen kayıt"], "product_hint": "gizli|powerbank|flash|kalem"},
    {"keyword": "gizli ses kayıt cihazı fiyatları", "category_slug": "ses-kayit-cihazlari", "topic_type": "urun_karsilastirma", "secondary": ["gizli ses kaydedici modelleri", "uzun kayıt süreli cihazlar", "garantili ses kayıt"], "product_hint": "gizli|kalem|usb"},
    # Böcek / Dinleme Cihazı Bulma & Tespit (Dedektör)
    {"keyword": "dinleme cihazı bulma", "category_slug": "dinleme-cihazlari", "topic_type": "kullanim_ipuclari", "secondary": ["böcek tespit cihazı", "rf sinyal tarama", "gizli kamera bulma"], "product_hint": "tespit|dedektor|bocek|bulucu"},
    {"keyword": "dinleme cihazı nasıl bulunur", "category_slug": "dinleme-cihazlari", "topic_type": "nasil_secilir", "secondary": ["böcek arama yöntemi", "lazer lens tarama", "frekans dedektörü kullanımı"], "product_hint": "tespit|dedektor|bocek|bulucu"},
    {"keyword": "dinleme cihazı tespit cihazı", "category_slug": "dinleme-cihazlari", "topic_type": "tek_urun_inceleme", "secondary": ["rf böcek dedektörü", "manyetik alan tarayıcı", "ofis güvenlik taraması"], "product_hint": "tespit|dedektor|bocek|bulucu"},
    {"keyword": "dinleme cihazı bulma dedektörü", "category_slug": "dinleme-cihazlari", "topic_type": "urun_karsilastirma", "secondary": ["böcek arama dedektörü", "gizli kamera dedektörü", "kızılötesi tarayıcı"], "product_hint": "tespit|dedektor|bocek|bulucu"},
    {"keyword": "dinleme cihazı nasıl tespit edilir", "category_slug": "dinleme-cihazlari", "topic_type": "kullanim_ipuclari", "secondary": ["toplantı odası tarama", "araç içi böcek kontrolü", "sinyal analizi"], "product_hint": "tespit|dedektor|bocek|bulucu"},
    {"keyword": "dinleme cihazı böcek nasıl tespit edilir", "category_slug": "dinleme-cihazlari", "topic_type": "sss_rehberi", "secondary": ["böcek bulma adımları", "rf ve lazer kontrolü", "profesyonel dedektör"], "product_hint": "tespit|dedektor|bocek|bulucu"},
    {"keyword": "dinleme cihazı bulucu fiyatları", "category_slug": "dinleme-cihazlari", "topic_type": "nasil_secilir", "secondary": ["böcek tespit cihazı fiyatı", "rf dedektör modelleri", "garantili sinyal dedektörü"], "product_hint": "tespit|dedektor|bocek|bulucu"},
    {"keyword": "gizli ses kayıt cihazı nasıl bulunur", "category_slug": "dinleme-cihazlari", "topic_type": "kullanim_ipuclari", "secondary": ["manyetik alan sensörü", "fiziksel ortam tarama", "böcek tespit dedektörü"], "product_hint": "tespit|dedektor|bocek|bulucu"},
    {"keyword": "gizli dinleme cihazı nasıl anlaşılır", "category_slug": "dinleme-cihazlari", "topic_type": "sss_rehberi", "secondary": ["şüpheli sinyal belirtileri", "dedektörle kontrol", "oda ve araç güvenliği"], "product_hint": "tespit|dedektor|bocek|bulucu"},
    # Hukuki / KVKK Bilgilendirme (Yüksek Trafikli GEO Rehberleri)
    {"keyword": "gizli ses kaydı almak suç mu", "category_slug": "ses-kayit-cihazlari", "topic_type": "sss_rehberi", "secondary": ["tck haberleşmenin gizliliği", "kvkk kişisel veriler", "yasal ses kayıt sınırları"], "product_hint": "ses-kayit"},
    {"keyword": "gizli ses kaydı mahkemede delil sayılır mı", "category_slug": "ses-kayit-cihazlari", "topic_type": "sss_rehberi", "secondary": ["hukuka uygun delil", "yargıtay ses kaydı kararları", "toplantı ses arşivi"], "product_hint": "ses-kayit"},
    {"keyword": "gizli dinleme cezası", "category_slug": "dinleme-cihazlari", "topic_type": "sss_rehberi", "secondary": ["kvkk ve mahremiyet hakları", "yasal kullanım alanları", "böcek tespit önlemleri"], "product_hint": "tespit|dedektor|bocek"},
    # Site Ana Kategorileri (Dönüşümlü Denge İçin)
    {"keyword": "motosiklet takip cihazı", "category_slug": "motosiklet-takip-cihazlari", "topic_type": "kategori_rehberi", "secondary": ["su geçirmez motor gps", "uzaktan motor blokaj", "4g motosiklet takip"], "product_hint": "motosiklet|moto"},
    {"keyword": "kablosuz mıknatıslı gps takip cihazı", "category_slug": "kablosuz-miknatisli-gps-takip", "topic_type": "nasil_secilir", "secondary": ["uzun pilli araç takip", "sökülme alarmlı gps", "tak çalıştır konum cihazı"], "product_hint": "miknatisli|solar"},
    {"keyword": "hayvan gps takip tasması", "category_slug": "hayvan-gps-takip-cihazlari", "topic_type": "urun_karsilastirma", "secondary": ["köpek kedi gps tasması", "büyükbaş sürü takip", "ip67 su geçirmez tasma"], "product_hint": "hayvan|kopek|kedi|tasma"},
    {"keyword": "hoparlör gizli kamera", "category_slug": "hoparlor-gizli-kameralar", "topic_type": "tek_urun_inceleme", "secondary": ["bluetooth hoparlör kamera", "wifi canlı izleme", "çift yönlü sesli kamera"], "product_hint": "hoparlor"},
    {"keyword": "wifi gizli kamera", "category_slug": "wifi-gizli-kameralar", "topic_type": "mevsimsel_guncel", "secondary": ["telefondan izlenen kamera", "gece görüşlü mini kamera", "hareket algılamalı kayıt"], "product_hint": "wifi"},
]
