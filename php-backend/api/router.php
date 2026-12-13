<?php
declare(strict_types=1);

/**
 * Novassistek — Merkezi PHP API Yönlendirici (/api/*)
 */

$uriPath = (string) parse_url($_SERVER['REQUEST_URI'] ?? '/', PHP_URL_PATH);
$uriPath = rtrim($uriPath, '/');

// Support subfolder installations if needed
if (preg_match('#/api/(.+)$#', $uriPath, $m)) {
    $route = $m[1];
} else {
    $route = ltrim((string) ($_GET['route'] ?? ''), '/');
}

switch ($route) {
    case 'orders':
        require __DIR__ . '/orders.php';
        break;
    case 'auth':
        require __DIR__ . '/auth.php';
        break;
    case 'admin':
        require __DIR__ . '/admin.php';
        break;
    case 'contact':
        require __DIR__ . '/contact.php';
        break;
    case 'ai-chat':
        require __DIR__ . '/ai-chat.php';
        break;
    case 'coupons/validate':
        require __DIR__ . '/coupons/validate.php';
        break;
    case 'products/search':
        require __DIR__ . '/products/search.php';
        break;
    case 'feeds/akakce.xml':
        $_GET['feed'] = 'akakce';
        require __DIR__ . '/feeds.php';
        break;
    case 'feeds/cimri.xml':
        $_GET['feed'] = 'cimri';
        require __DIR__ . '/feeds.php';
        break;
    case 'feeds/epey.xml':
        $_GET['feed'] = 'epey';
        require __DIR__ . '/feeds.php';
        break;
    case 'feeds/google-merchant.xml':
        $_GET['feed'] = 'google-merchant';
        require __DIR__ . '/feeds.php';
        break;
    default:
        require_once __DIR__ . '/bootstrap.php';
        novasis_json_response(['error' => 'API endpoint bulunamadı: ' . $route], 404);
}
