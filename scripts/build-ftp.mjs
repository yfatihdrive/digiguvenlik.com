import fs from "fs";
import path from "path";
import { execSync } from "child_process";

const ROOT = process.cwd();
const SRC_API = path.join(ROOT, "src", "app", "api");
const TEMP_API = path.join(ROOT, ".tmp_api_backup");
const NEXT_OUT = path.join(ROOT, "out");
const FTP_DIR = path.join(ROOT, "ftp_yukle");
const PHP_BACKEND = path.join(ROOT, "php-backend");
const DATA_DIR = path.join(ROOT, "data");

function copyRecursive(src, dest) {
  if (!fs.existsSync(src)) return;
  const stat = fs.statSync(src);
  if (stat.isDirectory()) {
    fs.mkdirSync(dest, { recursive: true });
    for (const entry of fs.readdirSync(src)) {
      copyRecursive(path.join(src, entry), path.join(dest, entry));
    }
  } else {
    fs.mkdirSync(path.dirname(dest), { recursive: true });
    fs.copyFileSync(src, dest);
  }
}

function safeRm(target) {
  if (fs.existsSync(target)) {
    try {
      fs.rmSync(target, { recursive: true, force: true });
    } catch {
      // Folder may be open in Explorer/FileZilla; clean children where possible and overwrite in place
      if (fs.statSync(target).isDirectory()) {
        for (const entry of fs.readdirSync(target)) {
          try {
            fs.rmSync(path.join(target, entry), { recursive: true, force: true });
          } catch {
            // ignore locked entry
          }
        }
      }
    }
  }
}

async function main() {
  console.log("=== Novassistek — PHP + HTML FTP Paketi Oluşturuluyor ===\n");

  // 1) Clean previous out/ and ftp_yukle/
  safeRm(NEXT_OUT);
  safeRm(FTP_DIR);

  // 2) Temporarily move src/app/api out of the way so Next.js output:'export' succeeds
  let movedApi = false;
  if (fs.existsSync(SRC_API)) {
    safeRm(TEMP_API);
    fs.renameSync(SRC_API, TEMP_API);
    movedApi = true;
    console.log("[1/5] Node API rotaları geçici olarak ayrıldı (yerine saf PHP backend eklenecek).");
  }

  try {
    // 3) Run Next.js static HTML export
    console.log("[2/5] Statik HTML + CSS + JS dosyaları derleniyor (STATIC_EXPORT=true next build)...");
    execSync("npx next build", {
      cwd: ROOT,
      stdio: "inherit",
      env: {
        ...process.env,
        STATIC_EXPORT: "true",
      },
    });
  } finally {
    // Always restore src/app/api
    if (movedApi && fs.existsSync(TEMP_API)) {
      fs.renameSync(TEMP_API, SRC_API);
      console.log("[3/5] Kaynak src/app/api klasörü geri yüklendi.");
    }
  }

  if (!fs.existsSync(NEXT_OUT)) {
    throw new Error("Next.js static export 'out/' klasörü oluşturulamadı!");
  }

  // 4) Move or copy out/ -> ftp_yukle/
  console.log("[4/5] Statik HTML ve saf PHP backend ftp_yukle/ klasöründe birleştiriliyor...");
  if (fs.existsSync(FTP_DIR)) {
    copyRecursive(NEXT_OUT, FTP_DIR);
    safeRm(NEXT_OUT);
  } else {
    fs.renameSync(NEXT_OUT, FTP_DIR);
  }

  // Copy PHP backend API
  copyRecursive(path.join(PHP_BACKEND, "api"), path.join(FTP_DIR, "api"));

  // Copy root .htaccess
  fs.copyFileSync(path.join(PHP_BACKEND, ".htaccess"), path.join(FTP_DIR, ".htaccess"));

  // Copy data/db.json and protect data/ with .htaccess
  const ftpDataDir = path.join(FTP_DIR, "data");
  fs.mkdirSync(ftpDataDir, { recursive: true });
  fs.copyFileSync(path.join(DATA_DIR, "db.json"), path.join(ftpDataDir, "db.json"));
  fs.copyFileSync(path.join(PHP_BACKEND, "data.htaccess"), path.join(ftpDataDir, ".htaccess"));
  fs.mkdirSync(path.join(ftpDataDir, "contact-logs"), { recursive: true });
  fs.mkdirSync(path.join(ftpDataDir, "mail-logs"), { recursive: true });

  // Write FTP installation guide
  const guide = `======================================================================
NOVASSİSTEK — VERİTABANISIZ PHP + HTML FTP KURULUM REHBERİ
======================================================================

Bu klasörün (ftp_yukle/) İÇİNDEKİ TÜM DOSYA VE KLASÖRLERİ doğrudan
Linux hosting hesabınızın public_html/ (veya httpdocs/) dizinine
FTP (FileZilla vb.) ile yüklemeniz yeterlidir.

1. GEREKSİNİMLER:
   - Linux Hosting (cPanel / Plesk / DirectAdmin / LiteSpeed / Apache)
   - PHP 8.0, 8.1, 8.2 veya 8.3 (MySQL / Veritabanı GEREKMEZ!)
   - Apache mod_rewrite (tüm standart Linux hostinglerde açıktır)

2. TEK SEFERDE KURULUM ADIMLARI:
   a) FileZilla ile sunucunuza bağlanın ve public_html/ klasörüne girin.
   b) ftp_yukle/ içindeki TÜM dosya ve klasörleri (.htaccess dahil!)
      public_html/ içine yükleyin.
   c) data/ klasörünün ve data/db.json dosyasının yazılabilir olduğundan
      emin olun (genellikle otomatik 755 / 644 çalışır; gerekirse data/
      klasörüne 755 veya 775 izin verin).

3. ÇALIŞAN TÜM ÖZELLİKLER (VERİTABANISIZ):
   - Hızlı Sipariş Formu & Sepet Satın Alma (Kapıda Nakit / Kart / Havale-EFT)
   - Kupon Kodu & Çarkıfelek İndirimi + 2. Üründe %20 İndirim
   - Sipariş Takip Ekranı (KVKK maskelemeli güvenli sorgu)
   - Üyelik (Kayıt Ol / Giriş Yap / Hesabım / Profil Güncelleme)
   - Yönetici Paneli (/admin) — Sipariş, Ürün, Kupon, Site & SMTP Ayarları
   - Canlı Ürün Arama & WhatsApp Yapay Zeka Asistanı
   - İletişim Formu (Spam korumalı)
   - XML Ürün Beslemeleri (/api/feeds/google-merchant.xml, akakce.xml, cimri.xml, epey.xml)

4. E-POSTA BİLDİRİMLERİ:
   - /admin paneline girip Ayarlar sekmesinden SMTP bilgilerinizi (Gmail,
     Yandex veya hosting mail sunucusu) girerek anında sipariş bildirim
     e-postası alabilirsiniz. SMTP girilmezse sunucunun PHP mail()
     fonksiyonu otomatik olarak denenir.

5. GÜVENLİK:
   - data/ klasörü .htaccess ile dışarıdan erişime tamamen kapalıdır.
   - Tüm fiyat, stok ve indirim hesaplamaları sunucu tarafında (PHP) doğrulanır.
`;
  fs.writeFileSync(path.join(FTP_DIR, "FTP-KURULUM.txt"), guide, "utf-8");

  console.log("[5/5] TAMAMLANDI! FTP'ye yüklenecek hazır klasör: " + FTP_DIR);
}

main().catch((err) => {
  console.error("\nHATA:", err);
  process.exit(1);
});
