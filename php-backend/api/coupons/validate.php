<?php
declare(strict_types=1);

require_once dirname(__DIR__) . '/bootstrap.php';

if (strtoupper((string) ($_SERVER['REQUEST_METHOD'] ?? 'GET')) !== 'POST') {
    novasis_json_response(['valid' => false, 'message' => 'Method Not Allowed'], 405);
}

$ip = novasis_client_ip();
if (!novasis_rate_limit_check('coupons', $ip, 25, 600, true)) {
    novasis_json_response(
        ['valid' => false, 'message' => 'Çok fazla kupon denemesi yaptınız. Lütfen biraz bekleyin.'],
        429,
        ['Retry-After' => '60']
    );
}

$body = novasis_read_json_body();
$cleanCode = strtoupper(trim((string) ($body['code'] ?? '')));
if ($cleanCode === '') {
    novasis_json_response(['valid' => false, 'message' => 'Lütfen bir kupon kodu girin.']);
}

$db = novasis_read_db();
$coupon = null;
foreach ($db['coupons'] as $c) {
    if (!empty($c['active']) && strtoupper((string) ($c['code'] ?? '')) === $cleanCode) {
        $coupon = $c;
        break;
    }
}

if (!$coupon) {
    novasis_json_response([
        'valid' => false,
        'message' => 'Geçersiz veya süresi dolmuş indirim kodu.',
    ]);
}

$sub = (float) ($body['subtotal'] ?? 0);
$minOrder = (float) ($coupon['minOrder'] ?? 0);
if ($sub > 0 && $sub < $minOrder) {
    novasis_json_response([
        'valid' => false,
        'message' => 'Bu kupon en az ' . novasis_format_price($minOrder) . ' ₺ tutarındaki siparişlerde geçerlidir.',
    ]);
}

$type = (string) ($coupon['type'] ?? 'fixed');
$value = (float) ($coupon['value'] ?? 0);
$discount = ($type === 'fixed')
    ? (int) round($value)
    : (int) round(($sub * $value) / 100);

novasis_json_response([
    'valid' => true,
    'code' => (string) $coupon['code'],
    'type' => $type,
    'value' => $value,
    'discount' => $discount,
    'description' => (string) ($coupon['description'] ?? ''),
    'message' => (string) ($coupon['description'] ?? 'Kupon') . ' uygulandı!',
]);
