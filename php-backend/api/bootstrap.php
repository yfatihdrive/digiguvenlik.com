<?php
declare(strict_types=1);

/**
 * Novassistek — Veritabanısız (JSON) PHP Backend Bootstrap
 * PHP 7.4 / 8.0 / 8.1 / 8.2 / 8.3 Linux Hosting Uyumlu (Sıfır Bağımlılık)
 */

if (!defined('NOVASIS_ROOT')) {
    define('NOVASIS_ROOT', dirname(__DIR__));
}
if (!defined('NOVASIS_DATA_DIR')) {
    define('NOVASIS_DATA_DIR', NOVASIS_ROOT . DIRECTORY_SEPARATOR . 'data');
}
if (!defined('NOVASIS_DB_PATH')) {
    define('NOVASIS_DB_PATH', NOVASIS_DATA_DIR . DIRECTORY_SEPARATOR . 'db.json');
}
if (!defined('NOVASIS_COOKIE_NAME')) {
    define('NOVASIS_COOKIE_NAME', 'novasis_session');
}

/**
 * Sıfır bağımlılıklı .env yükleyici (sunucu env değişkenlerini ezmez).
 */
function novasis_load_env(): void {
    static $loaded = false;
    if ($loaded) {
        return;
    }
    $loaded = true;
    $candidates = [
        NOVASIS_DATA_DIR . DIRECTORY_SEPARATOR . '.env',
        NOVASIS_ROOT . DIRECTORY_SEPARATOR . '.env.local',
        NOVASIS_ROOT . DIRECTORY_SEPARATOR . '.env',
    ];
    foreach ($candidates as $file) {
        if (!is_file($file) || !is_readable($file)) {
            continue;
        }
        $lines = @file($file, FILE_IGNORE_NEW_LINES | FILE_SKIP_EMPTY_LINES);
        if (!is_array($lines)) {
            continue;
        }
        foreach ($lines as $line) {
            $trimmed = trim($line);
            if ($trimmed === '' || $trimmed[0] === '#') {
                continue;
            }
            $eqPos = strpos($trimmed, '=');
            if ($eqPos === false || $eqPos < 1) {
                continue;
            }
            $key = trim(substr($trimmed, 0, $eqPos));
            if ($key === '' || !preg_match('/^[A-Z0-9_]+$/i', $key)) {
                continue;
            }
            $val = trim(substr($trimmed, $eqPos + 1));
            $len = strlen($val);
            if ($len >= 2 && (($val[0] === '"' && $val[$len - 1] === '"') || ($val[0] === "'" && $val[$len - 1] === "'"))) {
                $val = substr($val, 1, -1);
            }
            $existing = getenv($key);
            if ($existing === false || $existing === '') {
                @putenv($key . '=' . $val);
                $_ENV[$key] = $val;
            }
        }
    }
}

novasis_load_env();

if (!defined('NOVASIS_SITE_URL')) {
    $envUrl = getenv('NEXT_PUBLIC_SITE_URL');
    define('NOVASIS_SITE_URL', $envUrl ? rtrim($envUrl, '/') : 'https://novassistek.com.tr');
}

date_default_timezone_set('Europe/Istanbul');

// PHP 7.4 uyumluluk yardımcıları (PHP 8+ üzerinde yerleşiktir)
if (!function_exists('str_starts_with')) {
    function str_starts_with(string $haystack, string $needle): bool {
        return $needle === '' || strncmp($haystack, $needle, strlen($needle)) === 0;
    }
}
if (!function_exists('str_ends_with')) {
    function str_ends_with(string $haystack, string $needle): bool {
        return $needle === '' || substr($haystack, -strlen($needle)) === $needle;
    }
}
if (!function_exists('str_contains')) {
    function str_contains(string $haystack, string $needle): bool {
        return $needle === '' || strpos($haystack, $needle) !== false;
    }
}

/**
 * Oturum imzalama anahtarı (ilk kurulumda data/.secret dosyasına otomatik üretilir).
 */
function novasis_auth_secret(): string {
    $envSecret = getenv('AUTH_SECRET');
    if (is_string($envSecret) && strlen($envSecret) >= 16) {
        return $envSecret;
    }
    $secretFile = NOVASIS_DATA_DIR . DIRECTORY_SEPARATOR . '.secret';
    if (is_file($secretFile)) {
        $s = trim((string) @file_get_contents($secretFile));
        if (strlen($s) >= 16) {
            return $s;
        }
    }
    if (!is_dir(NOVASIS_DATA_DIR)) {
        @mkdir(NOVASIS_DATA_DIR, 0755, true);
    }
    try {
        $generated = bin2hex(random_bytes(32));
    } catch (Throwable $e) {
        throw new RuntimeException('Kriptografik oturum anahtarı üretilemedi.', 0, $e);
    }
    @file_put_contents($secretFile, $generated, LOCK_EX);
    return $generated;
}

function novasis_json_response(array $data, int $status = 200, array $extraHeaders = []): void {
    http_response_code($status);
    header('Content-Type: application/json; charset=utf-8');
    header('Cache-Control: no-store, no-cache, must-revalidate');
    foreach ($extraHeaders as $k => $v) {
        header($k . ': ' . $v);
    }
    echo json_encode($data, JSON_UNESCAPED_UNICODE | JSON_UNESCAPED_SLASHES);
    exit;
}

function novasis_read_json_body(): array {
    $raw = file_get_contents('php://input');
    if (!is_string($raw) || trim($raw) === '') {
        return [];
    }
    $decoded = json_decode($raw, true);
    return is_array($decoded) ? $decoded : [];
}

function novasis_client_ip(): string {
    if (!empty($_SERVER['HTTP_X_FORWARDED_FOR'])) {
        $parts = explode(',', (string) $_SERVER['HTTP_X_FORWARDED_FOR']);
        $ip = trim($parts[0]);
        if ($ip !== '') {
            return $ip;
        }
    }
    return (string) ($_SERVER['REMOTE_ADDR'] ?? '127.0.0.1');
}

function novasis_is_https(): bool {
    if (!empty($_SERVER['HTTPS']) && strtolower((string) $_SERVER['HTTPS']) !== 'off') {
        return true;
    }
    if (!empty($_SERVER['HTTP_X_FORWARDED_PROTO']) && strtolower((string) $_SERVER['HTTP_X_FORWARDED_PROTO']) === 'https') {
        return true;
    }
    if (isset($_SERVER['SERVER_PORT']) && (int) $_SERVER['SERVER_PORT'] === 443) {
        return true;
    }
    return false;
}

function novasis_default_db(): array {
    return [
        'settings' => [
            'siteName' => 'Novassistek',
            'siteSlogan' => 'Akıllı Güvenlik Kameraları, Dijital Ses Kayıt & GPS Çözümleri',
            'phone' => '0 216 825 10 57',
            'whatsapp' => '902168251087',
            'whatsappDisplay' => '0 216 825 10 87',
            'supportPhone' => '0 216 825 10 57',
            'email' => 'siparis@novassistek.com.tr',
            'notificationEmail' => 'siparis@novassistek.com.tr',
            'address' => 'Sultan Orhan, İlyasbey Cd. No:21/C, 41400 Gebze / Kocaeli',
            'companyName' => 'Novassis Teknoloji A.Ş.',
            'havaleDiscountRate' => 10,
            'bankAccountHolder' => 'Novassis Teknoloji A.Ş.',
            'bankIban' => 'TR43 0011 1000 0000 0089 5849 57',
            'bankName' => 'QNB Finansbank',
            'freeShippingText' => 'TÜM ÜRÜNLERDE ÜCRETSİZ KARGO',
            'codBannerTitle' => 'ÖNCE TESLİM AL SONRA ÖDEME YAP',
            'codBannerSub' => 'TÜM ÜRÜNLERDE KAPIDA ÖDEME KOLAYLIĞI',
            'smtp' => [
                'host' => 'smtp.gmail.com',
                'port' => 587,
                'secure' => false,
                'user' => '',
                'pass' => '',
                'from' => 'Novassistek Sipariş <siparis@novassistek.com.tr>',
            ],
        ],
        'categories' => [],
        'products' => [],
        'coupons' => [],
        'users' => [],
        'orders' => [],
    ];
}

function novasis_read_db(): array {
    if (!is_file(NOVASIS_DB_PATH)) {
        return novasis_default_db();
    }
    $fp = @fopen(NOVASIS_DB_PATH, 'rb');
    if (!$fp) {
        return novasis_default_db();
    }
    @flock($fp, LOCK_SH);
    $raw = stream_get_contents($fp);
    @flock($fp, LOCK_UN);
    fclose($fp);

    if (!is_string($raw) || $raw === '') {
        return novasis_default_db();
    }
    $decoded = json_decode($raw, true);
    if (!is_array($decoded)) {
        return novasis_default_db();
    }
    return array_merge(novasis_default_db(), $decoded);
}

/**
 * Atomik ve kilitli JSON yazma (eş zamanlı siparişlerde veri bozulmasını önler).
 */
function novasis_write_db(array $data): bool {
    if (!is_dir(NOVASIS_DATA_DIR)) {
        @mkdir(NOVASIS_DATA_DIR, 0755, true);
    }
    $json = json_encode($data, JSON_UNESCAPED_UNICODE | JSON_UNESCAPED_SLASHES | JSON_PRETTY_PRINT);
    if ($json === false) {
        return false;
    }

    $lockPath = NOVASIS_DATA_DIR . DIRECTORY_SEPARATOR . '.db.lock';
    $lockFp = @fopen($lockPath, 'c');
    if ($lockFp) {
        @flock($lockFp, LOCK_EX);
    }

    $tmpPath = NOVASIS_DB_PATH . '.tmp.' . getmypid() . '.' . mt_rand(1000, 9999);
    $written = @file_put_contents($tmpPath, $json, LOCK_EX);
    $ok = false;
    if ($written !== false) {
        if (@rename($tmpPath, NOVASIS_DB_PATH)) {
            $ok = true;
        } else {
            // Windows / bazı FTP dosya sistemleri fallback
            $ok = (@file_put_contents(NOVASIS_DB_PATH, $json, LOCK_EX) !== false);
            @unlink($tmpPath);
        }
    } else {
        @unlink($tmpPath);
    }

    if ($lockFp) {
        @flock($lockFp, LOCK_UN);
        fclose($lockFp);
    }
    return $ok;
}

/**
 * Dosya tabanlı hız sınırlayıcı (rate limiter).
 */
function novasis_rate_limit_check(string $bucket, string $key, int $maxHits, int $windowSeconds, bool $increment = true): bool {
    $dir = NOVASIS_DATA_DIR . DIRECTORY_SEPARATOR . '.ratelimit';
    if (!is_dir($dir)) {
        @mkdir($dir, 0755, true);
    }
    $file = $dir . DIRECTORY_SEPARATOR . preg_replace('/[^a-z0-9_-]/i', '', $bucket) . '_' . sha1($key) . '.json';
    $now = time();
    $rec = ['count' => 0, 'resetAt' => $now + $windowSeconds];

    if (is_file($file)) {
        $raw = @file_get_contents($file);
        $decoded = is_string($raw) ? json_decode($raw, true) : null;
        if (is_array($decoded) && isset($decoded['resetAt'], $decoded['count']) && (int) $decoded['resetAt'] > $now) {
            $rec = ['count' => (int) $decoded['count'], 'resetAt' => (int) $decoded['resetAt']];
        }
    }

    if ($rec['count'] >= $maxHits) {
        return false;
    }

    if ($increment) {
        $rec['count']++;
        @file_put_contents($file, json_encode($rec), LOCK_EX);
    }
    return true;
}

function novasis_rate_limit_record(string $bucket, string $key, int $windowSeconds): void {
    $dir = NOVASIS_DATA_DIR . DIRECTORY_SEPARATOR . '.ratelimit';
    if (!is_dir($dir)) {
        @mkdir($dir, 0755, true);
    }
    $file = $dir . DIRECTORY_SEPARATOR . preg_replace('/[^a-z0-9_-]/i', '', $bucket) . '_' . sha1($key) . '.json';
    $now = time();
    $rec = ['count' => 1, 'resetAt' => $now + $windowSeconds];
    if (is_file($file)) {
        $raw = @file_get_contents($file);
        $decoded = is_string($raw) ? json_decode($raw, true) : null;
        if (is_array($decoded) && isset($decoded['resetAt'], $decoded['count']) && (int) $decoded['resetAt'] > $now) {
            $rec = ['count' => ((int) $decoded['count']) + 1, 'resetAt' => (int) $decoded['resetAt']];
        }
    }
    @file_put_contents($file, json_encode($rec), LOCK_EX);
}

function novasis_rate_limit_clear(string $bucket, string $key): void {
    $file = NOVASIS_DATA_DIR . DIRECTORY_SEPARATOR . '.ratelimit' . DIRECTORY_SEPARATOR .
        preg_replace('/[^a-z0-9_-]/i', '', $bucket) . '_' . sha1($key) . '.json';
    if (is_file($file)) {
        @unlink($file);
    }
}

/* ==================== AUTH & PASSWORD HELPERS ==================== */

function novasis_base64url_encode(string $data): string {
    return rtrim(strtr(base64_encode($data), '+/', '-_'), '=');
}

function novasis_base64url_decode(string $data): string {
    $remainder = strlen($data) % 4;
    if ($remainder) {
        $data .= str_repeat('=', 4 - $remainder);
    }
    $decoded = base64_decode(strtr($data, '-_', '+/'), true);
    return $decoded === false ? '' : $decoded;
}

function novasis_hash_password(string $password): string {
    $salt = bin2hex(random_bytes(16));
    $derived = hash_pbkdf2('sha256', $password, $salt, 210000, 64, false);
    return "pbkdf2_sha256:210000:{$salt}:{$derived}";
}

function novasis_verify_password(string $password, string $storedHash): bool {
    if ($password === '' || $storedHash === '') {
        return false;
    }
    // PBKDF2-HMAC-SHA256 (Node & PHP ortak format)
    if (str_starts_with($storedHash, 'pbkdf2_sha256:')) {
        $parts = explode(':', $storedHash);
        if (count($parts) !== 4) {
            return false;
        }
        [, $iterStr, $salt, $hexHash] = $parts;
        if (!ctype_digit($iterStr) || $salt === '' || $hexHash === '') {
            return false;
        }
        $iter = (int) $iterStr;
        if ($iter < 100000 || $iter > 2000000) {
            return false;
        }
        $derived = hash_pbkdf2('sha256', $password, $salt, $iter, strlen($hexHash), false);
        return hash_equals(strtolower($hexHash), strtolower($derived));
    }
    // Bcrypt / Argon2 (PHP password_hash)
    if (str_starts_with($storedHash, '$2y$') || str_starts_with($storedHash, '$2a$') || str_starts_with($storedHash, '$argon2')) {
        return password_verify($password, $storedHash);
    }
    // Legacy 64-char SHA-256 hex (existing seed accounts in db.json)
    if (strlen($storedHash) === 64 && ctype_xdigit($storedHash)) {
        $legacy = hash('sha256', $password);
        return hash_equals(strtolower($storedHash), strtolower($legacy));
    }
    return false;
}

function novasis_create_session_token(array $user): string {
    $payload = json_encode([
        'id' => $user['id'] ?? '',
        'email' => $user['email'] ?? '',
        'role' => $user['role'] ?? 'member',
        'firstName' => $user['firstName'] ?? '',
        'lastName' => $user['lastName'] ?? '',
        'exp' => (int) (microtime(true) * 1000) + (1000 * 60 * 60 * 24 * 14),
    ], JSON_UNESCAPED_UNICODE);

    $b64 = novasis_base64url_encode((string) $payload);
    $sig = novasis_base64url_encode(hash_hmac('sha256', $b64, novasis_auth_secret(), true));
    return $b64 . '.' . $sig;
}

function novasis_verify_session_token(string $token): ?array {
    $parts = explode('.', $token);
    if (count($parts) !== 2) {
        return null;
    }
    [$b64, $sig] = $parts;
    if ($b64 === '' || $sig === '') {
        return null;
    }
    $expected = novasis_base64url_encode(hash_hmac('sha256', $b64, novasis_auth_secret(), true));
    if (!hash_equals($expected, $sig)) {
        return null;
    }
    $json = novasis_base64url_decode($b64);
    $data = json_decode($json, true);
    if (!is_array($data)) {
        return null;
    }
    if (!empty($data['exp']) && (microtime(true) * 1000) > (float) $data['exp']) {
        return null;
    }
    return $data;
}

function novasis_set_session_cookie(string $token): void {
    setcookie(NOVASIS_COOKIE_NAME, $token, [
        'expires' => time() + (60 * 60 * 24 * 14),
        'path' => '/',
        'secure' => novasis_is_https(),
        'httponly' => true,
        'samesite' => 'Lax',
    ]);
}

function novasis_clear_session_cookie(): void {
    setcookie(NOVASIS_COOKIE_NAME, '', [
        'expires' => time() - 3600,
        'path' => '/',
        'secure' => novasis_is_https(),
        'httponly' => true,
        'samesite' => 'Lax',
    ]);
}

function novasis_current_user(?array $db = null): ?array {
    $token = $_COOKIE[NOVASIS_COOKIE_NAME] ?? '';
    if (!is_string($token) || $token === '') {
        return null;
    }
    $decoded = novasis_verify_session_token($token);
    if (!$decoded || empty($decoded['id'])) {
        return null;
    }
    $db = $db ?? novasis_read_db();
    foreach ($db['users'] as $u) {
        if (($u['id'] ?? '') === $decoded['id']) {
            return $u;
        }
    }
    return null;
}

function novasis_safe_user(array $user): array {
    unset($user['passwordHash']);
    return $user;
}

/* ==================== TEXT & PROMO HELPERS ==================== */

function novasis_normalize_tr(string $text): string {
    $map = [
        'İ' => 'i', 'I' => 'i', 'ı' => 'i',
        'Ğ' => 'g', 'ğ' => 'g',
        'Ü' => 'u', 'ü' => 'u',
        'Ş' => 's', 'ş' => 's',
        'Ö' => 'o', 'ö' => 'o',
        'Ç' => 'c', 'ç' => 'c',
    ];
    $str = strtr($text, $map);
    $str = strtolower($str);
    $str = preg_replace('/\s+/', ' ', trim($str));
    return (string) $str;
}

function novasis_format_price($amount): string {
    return number_format((float) round((float) $amount), 0, ',', '.');
}

function novasis_escape_html(string $s): string {
    return htmlspecialchars($s, ENT_QUOTES | ENT_SUBSTITUTE, 'UTF-8');
}

function novasis_second_item_discount(array $items): int {
    $unitPrices = [];
    foreach ($items as $item) {
        $qty = max(0, (int) ($item['quantity'] ?? 0));
        $price = max(0.0, (float) ($item['price'] ?? 0));
        for ($i = 0; $i < $qty; $i++) {
            $unitPrices[] = $price;
        }
    }
    if (count($unitPrices) < 2) {
        return 0;
    }
    sort($unitPrices, SORT_NUMERIC);
    return (int) round($unitPrices[0] * 0.2);
}

function novasis_str_slice(string $s, int $len): string {
    if (function_exists('mb_substr')) {
        return mb_substr($s, 0, $len, 'UTF-8');
    }
    return substr($s, 0, $len);
}
