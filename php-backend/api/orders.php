<?php
declare(strict_types=1);

require_once __DIR__ . '/bootstrap.php';
require_once __DIR__ . '/mailer.php';
require_once __DIR__ . '/whatsapp.php';

$method = strtoupper((string) ($_SERVER['REQUEST_METHOD'] ?? 'GET'));

function novasis_mask_name(string $name): string {
    $clean = trim($name);
    if ($clean === '') return '*';
    $first = function_exists('mb_substr') ? mb_substr($clean, 0, 1, 'UTF-8') : substr($clean, 0, 1);
    $len = function_exists('mb_strlen') ? mb_strlen($clean, 'UTF-8') : strlen($clean);
    if ($len <= 1) return '*';
    return $first . str_repeat('*', min(5, $len - 1));
}

function novasis_sanitize_public_order(array $o): array {
    return [
        'id' => $o['id'] ?? '',
        'orderType' => $o['orderType'] ?? 'quick_order',
        'customerFirstName' => novasis_mask_name((string) ($o['customerFirstName'] ?? '')),
        'customerLastName' => novasis_mask_name((string) ($o['customerLastName'] ?? '')),
        'customerPhone' => '',
        'customerEmail' => '',
        'customerCity' => $o['customerCity'] ?? '',
        'customerDistrict' => $o['customerDistrict'] ?? '',
        'customerAddress' => 'Güvenlik nedeniyle maskelenmiştir',
        'items' => $o['items'] ?? [],
        'subtotal' => $o['subtotal'] ?? 0,
        'couponCode' => $o['couponCode'] ?? '',
        'couponDiscount' => $o['couponDiscount'] ?? 0,
        'havaleDiscount' => $o['havaleDiscount'] ?? 0,
        'totalAmount' => $o['totalAmount'] ?? 0,
        'paymentMethod' => $o['paymentMethod'] ?? 'Kapıda Nakit',
        'notes' => '',
        'status' => $o['status'] ?? 'Yeni Sipariş',
        'trackingNumber' => $o['trackingNumber'] ?? '',
        'mailSent' => !empty($o['mailSent']),
        'createdAt' => $o['createdAt'] ?? '',
    ];
}

if ($method === 'GET') {
    $orderId = trim((string) ($_GET['id'] ?? ''));
    $phone = preg_replace('/\D/', '', (string) ($_GET['phone'] ?? ''));

    $db = novasis_read_db();
    $user = novasis_current_user($db);

    if ($orderId !== '' || $phone !== '') {
        $matches = [];
        foreach ($db['orders'] as $o) {
            $matched = false;
            if ($orderId !== '' && strtolower((string) ($o['id'] ?? '')) === strtolower($orderId)) {
                $matched = true;
            }
            if (!$matched && strlen($phone) >= 10) {
                $oPhone = preg_replace('/\D/', '', (string) ($o['customerPhone'] ?? ''));
                if (str_ends_with($oPhone, substr($phone, -10))) {
                    $matched = true;
                }
            }
            if ($matched) {
                $isOwnerOrAdmin = $user !== null && (
                    ($user['role'] ?? '') === 'admin' ||
                    (($o['userId'] ?? null) !== null && $o['userId'] === $user['id']) ||
                    (!empty($o['customerEmail']) && strtolower((string) $o['customerEmail']) === strtolower((string) $user['email']))
                );
                $matches[] = $isOwnerOrAdmin ? $o : novasis_sanitize_public_order($o);
            }
        }
        novasis_json_response(['orders' => $matches]);
    }

    if (!$user) {
        novasis_json_response(['error' => 'Yetkisiz erişim'], 401);
    }

    if (($user['role'] ?? '') === 'admin') {
        novasis_json_response(['orders' => $db['orders']]);
    }

    $myOrders = [];
    foreach ($db['orders'] as $o) {
        if (($o['userId'] ?? null) === $user['id'] || (!empty($o['customerEmail']) && strtolower((string) $o['customerEmail']) === strtolower((string) $user['email']))) {
            unset($o['mailPreviewHtml']);
            $myOrders[] = $o;
        }
    }
    novasis_json_response(['orders' => $myOrders]);
}

if ($method === 'POST') {
    $ip = novasis_client_ip();
    if (!novasis_rate_limit_check('orders', $ip, 15, 900, true)) {
        novasis_json_response(
            ['error' => 'Çok fazla sipariş isteği gönderildi. Lütfen birkaç dakika sonra tekrar deneyin.'],
            429,
            ['Retry-After' => '60']
        );
    }

    $body = novasis_read_json_body();
    $db = novasis_read_db();
    $user = novasis_current_user($db);

    $allowedPayments = ['Kapıda Nakit', 'Kapıda Kredi Kartı', 'Havale - EFT'];

    $firstName = novasis_str_slice(trim((string) ($body['customerFirstName'] ?? '')), 80);
    $lastName = novasis_str_slice(trim((string) ($body['customerLastName'] ?? '')), 80);
    $phone = novasis_str_slice(trim((string) ($body['customerPhone'] ?? '')), 30);
    $email = novasis_str_slice(trim((string) ($body['customerEmail'] ?? ($user['email'] ?? ''))), 120);
    $city = novasis_str_slice(trim((string) ($body['customerCity'] ?? '')), 60);
    $district = novasis_str_slice(trim((string) ($body['customerDistrict'] ?? '')), 60);
    $address = novasis_str_slice(trim((string) ($body['customerAddress'] ?? '')), 400);
    $rawPay = (string) ($body['paymentMethod'] ?? 'Kapıda Nakit');
    $paymentMethod = in_array($rawPay, $allowedPayments, true) ? $rawPay : 'Kapıda Nakit';
    $notes = novasis_str_slice(trim((string) ($body['notes'] ?? '')), 300);
    $couponCode = strtoupper(novasis_str_slice(trim((string) ($body['couponCode'] ?? '')), 40));
    $orderType = (($body['orderType'] ?? '') === 'cart_order') ? 'cart_order' : 'quick_order';

    if ($firstName === '' || $lastName === '' || $phone === '' || $city === '' || $district === '' || $address === '') {
        novasis_json_response(
            ['error' => 'Lütfen ad, soyad, telefon ve teslimat adresi alanlarını eksiksiz doldurun.'],
            400
        );
    }

    $phoneDigits = preg_replace('/\D/', '', $phone);
    if (strlen($phoneDigits) < 10 || strlen($phoneDigits) > 13) {
        novasis_json_response(
            ['error' => 'Lütfen geçerli bir cep telefonu numarası girin (en az 10 hane).'],
            400
        );
    }

    $rawItems = is_array($body['items'] ?? null) ? $body['items'] : [];
    if (count($rawItems) === 0 || count($rawItems) > 30) {
        novasis_json_response(
            ['error' => 'Sipariş için 1 ile 30 arasında geçerli ürün seçilmelidir.'],
            400
        );
    }

    // 100% Server-Side Price & Stock Validation
    $subtotal = 0;
    $validatedItems = [];
    $stockDeductions = [];

    $prodIndexById = [];
    foreach ($db['products'] as $idx => $p) {
        $prodIndexById[(int) ($p['id'] ?? 0)] = $idx;
    }

    foreach ($rawItems as $it) {
        $pid = (int) ($it['productId'] ?? 0);
        if (!isset($prodIndexById[$pid])) {
            novasis_json_response(['error' => 'Geçersiz ürün seçimi (ID: ' . $pid . ').'], 400);
        }
        $prodIdx = $prodIndexById[$pid];
        $dbProd = $db['products'][$prodIdx];
        $qty = (int) floor((float) ($it['quantity'] ?? 0));
        if ($qty < 1 || $qty > 50) {
            novasis_json_response(['error' => ($dbProd['name'] ?? 'Ürün') . ' için geçersiz adet (1-50 arası olmalıdır).'], 400);
        }
        $stock = (int) ($dbProd['stock'] ?? 0);
        if ($stock < $qty) {
            $errMsg = $stock <= 0
                ? ($dbProd['name'] ?? 'Ürün') . ' şu an stokta tükenmiştir.'
                : ($dbProd['name'] ?? 'Ürün') . ' için stok yetersizdir (Kalan stok: ' . $stock . ' adet).';
            novasis_json_response(['error' => $errMsg], 400);
        }

        $unitPrice = (float) ($dbProd['price'] ?? 0);
        $subtotal += (int) round($unitPrice * $qty);
        $validatedItems[] = [
            'productId' => (int) $dbProd['id'],
            'name' => (string) $dbProd['name'],
            'slug' => (string) $dbProd['slug'],
            'price' => $unitPrice,
            'quantity' => $qty,
            'image' => (string) ($dbProd['image'] ?? ''),
        ];
        $stockDeductions[] = ['idx' => $prodIdx, 'qty' => $qty];
    }

    // Server-side coupon validation
    $couponDiscount = 0;
    $appliedCoupon = '';
    if ($couponCode !== '') {
        foreach ($db['coupons'] as $c) {
            if (!empty($c['active']) && strtoupper((string) ($c['code'] ?? '')) === $couponCode) {
                $minOrder = (float) ($c['minOrder'] ?? 0);
                if ($subtotal >= $minOrder) {
                    $appliedCoupon = (string) $c['code'];
                    if (($c['type'] ?? 'fixed') === 'fixed') {
                        $couponDiscount = (int) round((float) ($c['value'] ?? 0));
                    } else {
                        $couponDiscount = (int) round(($subtotal * (float) ($c['value'] ?? 0)) / 100);
                    }
                }
                break;
            }
        }
    }

    $secondItemDiscount = novasis_second_item_discount($validatedItems);
    $totalPromoAndCoupon = min($subtotal, $couponDiscount + $secondItemDiscount);
    $afterCoupon = max(0, $subtotal - $totalPromoAndCoupon);
    $havaleRate = (float) ($db['settings']['havaleDiscountRate'] ?? 10);
    $havaleDiscount = ($paymentMethod === 'Havale - EFT')
        ? (int) round(($afterCoupon * $havaleRate) / 100)
        : 0;
    $totalAmount = max(0, $afterCoupon - $havaleDiscount);

    // 30-second idempotency guard
    $sigParts = array_map(fn($i) => $i['productId'] . ':' . $i['quantity'], $validatedItems);
    sort($sigParts);
    $itemSig = implode(',', $sigParts);
    $nowTs = time();

    foreach ($db['orders'] as $o) {
        $createdTs = strtotime((string) ($o['createdAt'] ?? ''));
        if ($createdTs === false || ($nowTs - $createdTs) < 0 || ($nowTs - $createdTs) > 30) {
            continue;
        }
        $oParts = array_map(fn($i) => ($i['productId'] ?? 0) . ':' . ($i['quantity'] ?? 0), $o['items'] ?? []);
        sort($oParts);
        $oSig = implode(',', $oParts);
        $oPhone = preg_replace('/\D/', '', (string) ($o['customerPhone'] ?? ''));
        if ($oPhone === $phoneDigits && $oSig === $itemSig && (int) ($o['totalAmount'] ?? -1) === $totalAmount) {
            novasis_json_response([
                'success' => true,
                'deduplicated' => true,
                'order' => $o,
                'mailSent' => !empty($o['mailSent']),
            ], 200);
        }
    }

    // Atomic stock deduction
    foreach ($stockDeductions as $d) {
        $db['products'][$d['idx']]['stock'] = max(0, ((int) $db['products'][$d['idx']]['stock']) - $d['qty']);
    }

    $orderId = 'NVS-' . mt_rand(100000, 999999);
    $couponLabel = $secondItemDiscount > 0
        ? ($appliedCoupon !== '' ? ($appliedCoupon . ' + 2.URUN%20') : '2.URUN%20')
        : $appliedCoupon;

    $newOrder = [
        'id' => $orderId,
        'orderType' => $orderType,
        'userId' => $user ? $user['id'] : null,
        'customerFirstName' => $firstName,
        'customerLastName' => $lastName,
        'customerPhone' => $phone,
        'customerEmail' => $email,
        'customerCity' => $city,
        'customerDistrict' => $district,
        'customerAddress' => $address,
        'items' => $validatedItems,
        'subtotal' => $subtotal,
        'couponCode' => $couponLabel,
        'couponDiscount' => $totalPromoAndCoupon,
        'havaleDiscount' => $havaleDiscount,
        'totalAmount' => $totalAmount,
        'paymentMethod' => $paymentMethod,
        'notes' => $notes,
        'status' => 'Yeni Sipariş',
        'trackingNumber' => '',
        'mailSent' => false,
        'createdAt' => gmdate('Y-m-d\TH:i:s.000\Z'),
    ];

    $mailRes = novasis_send_order_email($newOrder, $db['settings']);
    $newOrder['mailSent'] = !empty($mailRes['sent']);
    $newOrder['mailTo'] = $mailRes['to'] ?? ($db['settings']['notificationEmail'] ?? '');
    $newOrder['mailError'] = (string) ($mailRes['error'] ?? '');
    $newOrder['mailPreviewHtml'] = $mailRes['html'] ?? '';

    $waRes = novasis_send_order_whatsapp($newOrder, $db['settings']);
    $newOrder['whatsappSent'] = !empty($waRes['sent']);
    $newOrder['whatsappError'] = (string) ($waRes['error'] ?? '');

    array_unshift($db['orders'], $newOrder);
    if (!novasis_write_db($db)) {
        novasis_json_response(['error' => 'Sipariş dosyası yazılamadı. Lütfen data/ klasörü yazma izinlerini (chmod 755/775) kontrol edin.'], 500);
    }

    novasis_json_response([
        'success' => true,
        'order' => $newOrder,
        'mailSent' => $newOrder['mailSent'],
        'mailInfo' => $mailRes['error'] ?: 'E-posta başarıyla gönderildi.',
    ], 201);
}

novasis_json_response(['error' => 'Method Not Allowed'], 405);
