<?php
/**
 * Yerel PHP Test Sunucusu Yönlendiricisi (Apache .htaccess simülasyonu)
 * Kullanım: php -S 127.0.0.1:8080 -t ftp_yukle scripts/local-php-router.php
 */
$docRoot = $_SERVER['DOCUMENT_ROOT'] ?? (dirname(__DIR__) . DIRECTORY_SEPARATOR . 'ftp_yukle');
$uri = rawurldecode((string) parse_url($_SERVER['REQUEST_URI'] ?? '/', PHP_URL_PATH));

// 1. Güvenlik: /data/ erişimini engelle (sadece turkiye-il-ilce.json hariç)
if (preg_match('#^/data(/|$)#', $uri) && $uri !== '/data/turkiye-il-ilce.json') {
    http_response_code(403);
    echo "403 Forbidden";
    exit;
}

// 2. PHP API rotaları
if (strpos($uri, '/api/') === 0) {
    require $docRoot . DIRECTORY_SEPARATOR . 'api' . DIRECTORY_SEPARATOR . 'router.php';
    exit;
}

// 3. 301 SEO yönlendirmeleri
$redirects = [
    '/hakkimizda' => '/kurumsal/hakkimizda',
    '/kvkk' => '/kurumsal/kvkk-veri-koruma',
    '/gizlilik-politikasi' => '/kurumsal/gizlilik-politikasi',
    '/cerez-politikasi' => '/kurumsal/cerez-politikasi',
    '/mesafeli-satis-sozlesmesi' => '/kurumsal/mesafeli-satis',
    '/on-bilgilendirme-formu' => '/kurumsal/on-bilgilendirme',
    '/iade-ve-garanti-kosullari' => '/kurumsal/kullanim-sartlari',
    '/teslimat-kosullari' => '/kurumsal/teslimat-kosullari',
    '/kargo-takip' => '/siparis-takip',
];
$trimmed = rtrim($uri, '/');
if (isset($redirects[$trimmed])) {
    header('Location: ' . $redirects[$trimmed], true, 301);
    exit;
}

// 4. Mevcut statik dosya ise doğrudan sun
$file = $docRoot . str_replace('/', DIRECTORY_SEPARATOR, $uri);
if ($uri !== '/' && is_file($file)) {
    if (strpos($_SERVER['REQUEST_URI'] ?? '', '%') !== false) {
        $ext = strtolower(pathinfo($file, PATHINFO_EXTENSION));
        $mimeMap = [
            'js' => 'application/javascript; charset=utf-8',
            'css' => 'text/css; charset=utf-8',
            'json' => 'application/json; charset=utf-8',
            'html' => 'text/html; charset=utf-8',
            'txt' => 'text/plain; charset=utf-8',
            'svg' => 'image/svg+xml',
            'png' => 'image/png',
            'jpg' => 'image/jpeg',
            'jpeg' => 'image/jpeg',
            'webp' => 'image/webp',
            'woff2' => 'font/woff2',
        ];
        header('Content-Type: ' . ($mimeMap[$ext] ?? 'application/octet-stream'));
        readfile($file);
        exit;
    }
    return false;
}

// 5. Ana sayfa ve temiz .html URL'leri
if ($uri === '/' && is_file($docRoot . DIRECTORY_SEPARATOR . 'index.html')) {
    header('Content-Type: text/html; charset=utf-8');
    readfile($docRoot . DIRECTORY_SEPARATOR . 'index.html');
    exit;
}

$clean = rtrim($file, DIRECTORY_SEPARATOR);
if (is_file($clean . '.html')) {
    header('Content-Type: text/html; charset=utf-8');
    readfile($clean . '.html');
    exit;
}
if (is_file($clean . DIRECTORY_SEPARATOR . 'index.html')) {
    header('Content-Type: text/html; charset=utf-8');
    readfile($clean . DIRECTORY_SEPARATOR . 'index.html');
    exit;
}

http_response_code(404);
if (is_file($docRoot . DIRECTORY_SEPARATOR . '404.html')) {
    header('Content-Type: text/html; charset=utf-8');
    readfile($docRoot . DIRECTORY_SEPARATOR . '404.html');
}
