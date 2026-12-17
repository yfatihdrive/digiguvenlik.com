<?php
declare(strict_types=1);

require_once __DIR__ . '/bootstrap.php';
require_once __DIR__ . '/mailer.php';
require_once __DIR__ . '/whatsapp.php';

$method = strtoupper((string) ($_SERVER['REQUEST_METHOD'] ?? 'GET'));
$db = novasis_read_db();
$user = novasis_current_user($db);

if (!$user || ($user['role'] ?? '') !== 'admin') {
    novasis_json_response(['error' => 'Yetkisiz erişim.'], 403);
}

function novasis_read_contact_messages(): array {
    $dir = NOVASIS_DATA_DIR . DIRECTORY_SEPARATOR . 'contact-logs';
    if (!is_dir($dir)) {
        return [];
    }
    $files = glob($dir . DIRECTORY_SEPARATOR . '*.json') ?: [];
    $items = [];
    foreach ($files as $f) {
        $raw = @file_get_contents($f);
        $decoded = is_string($raw) ? json_decode($raw, true) : null;
        if (is_array($decoded) && !empty($decoded['id'])) {
            $items[] = $decoded;
        }
    }
    usort($items, function ($a, $b) {
        return strtotime((string) ($b['createdAt'] ?? '0')) <=> strtotime((string) ($a['createdAt'] ?? '0'));
    });
    return $items;
}

function novasis_mask_admin_settings(array $settings): array {
    if (isset($settings['smtp']) && is_array($settings['smtp'])) {
        $settings['smtp']['pass'] = '';
    }
    if (isset($settings['whatsappApi']) && is_array($settings['whatsappApi'])) {
        $settings['whatsappApi']['apiTokenInstance'] = '';
    }
    return $settings;
}

if ($method === 'GET') {
    $safeUsers = array_map('novasis_safe_user', $db['users']);
    $ordersWithPreview = array_map(function ($o) use ($db) {
        if (empty($o['mailTo'])) {
            $o['mailTo'] = $db['settings']['notificationEmail'] ?? $db['settings']['email'] ?? '';
        }
        if (empty($o['mailPreviewHtml'])) {
            $o['mailPreviewHtml'] = novasis_build_order_email_html($o, $db['settings']);
        }
        return $o;
    }, $db['orders']);
    novasis_json_response([
        'settings' => novasis_mask_admin_settings($db['settings']),
        'orders' => $ordersWithPreview,
        'contactMessages' => novasis_read_contact_messages(),
        'products' => $db['products'],
        'categories' => $db['categories'],
        'coupons' => $db['coupons'],
        'users' => $safeUsers,
    ]);
}

if ($method === 'POST') {
    $body = novasis_read_json_body();
    $action = (string) ($body['action'] ?? '');

    if ($action === 'update_order_status') {
        $orderId = (string) ($body['orderId'] ?? '');
        $idx = -1;
        foreach ($db['orders'] as $i => $o) {
            if (($o['id'] ?? '') === $orderId) {
                $idx = $i;
                break;
            }
        }
        if ($idx === -1) {
            novasis_json_response(['error' => 'Sipariş bulunamadı.'], 404);
        }
        if (!empty($body['status'])) {
            $db['orders'][$idx]['status'] = (string) $body['status'];
        }
        if (array_key_exists('trackingNumber', $body)) {
            $db['orders'][$idx]['trackingNumber'] = (string) $body['trackingNumber'];
        }
        novasis_write_db($db);
        novasis_json_response(['success' => true, 'order' => $db['orders'][$idx]]);
    }

    if ($action === 'delete_order') {
        $orderId = (string) ($body['orderId'] ?? '');
        $db['orders'] = array_values(array_filter($db['orders'], fn($o) => ($o['id'] ?? '') !== $orderId));
        novasis_write_db($db);
        novasis_json_response(['success' => true]);
    }

    if ($action === 'save_product') {
        $prod = is_array($body['product'] ?? null) ? $body['product'] : [];
        if (empty($prod['name'])) {
            novasis_json_response(['error' => 'Ürün adı zorunludur.'], 400);
        }
        $price = (float) ($prod['price'] ?? 0);
        $oldPrice = (float) ($prod['oldPrice'] ?? ($price + 1500));
        if ($oldPrice <= 0) $oldPrice = $price + 1500;
        $discountPercent = max(5, min(80, (int) round((($oldPrice - $price) / $oldPrice) * 100)));

        if (!empty($prod['id'])) {
            $pid = (int) $prod['id'];
            foreach ($db['products'] as $i => $p) {
                if ((int) ($p['id'] ?? 0) === $pid) {
                    $db['products'][$i] = array_merge($p, [
                        'name' => (string) $prod['name'],
                        'price' => $price,
                        'oldPrice' => $oldPrice,
                        'discountPercent' => $discountPercent,
                        'stock' => (int) ($prod['stock'] ?? $p['stock']),
                        'category' => (string) ($prod['category'] ?? $p['category']),
                        'categorySlug' => (string) ($prod['categorySlug'] ?? $p['categorySlug']),
                        'image' => (string) ($prod['image'] ?? $p['image']),
                        'shortDescription' => (string) ($prod['shortDescription'] ?? $p['shortDescription']),
                        'isBestseller' => !empty($prod['isBestseller']),
                        'isSuperDeal' => !empty($prod['isSuperDeal']),
                    ]);
                    novasis_write_db($db);
                    novasis_json_response(['success' => true, 'product' => $db['products'][$i]]);
                }
            }
        }

        $maxId = 0;
        foreach ($db['products'] as $p) {
            $maxId = max($maxId, (int) ($p['id'] ?? 0));
        }
        $newId = $maxId + 1;
        $rawSlug = !empty($prod['slug'])
            ? (string) $prod['slug']
            : preg_replace('/[^a-z0-9]+/', '-', novasis_normalize_tr((string) $prod['name']));
        $slug = trim((string) $rawSlug, '-') . (empty($prod['slug']) ? ('-' . $newId) : '');
        $img = (string) ($prod['image'] ?? '/novasis-logo.png');

        $newProduct = [
            'id' => $newId,
            'sku' => 'NVS-' . (1000 + $newId),
            'slug' => $slug,
            'name' => (string) $prod['name'],
            'category' => (string) ($prod['category'] ?? 'Mini Güvenlik Kameraları'),
            'categorySlug' => (string) ($prod['categorySlug'] ?? 'guvenlik-kameralari'),
            'price' => $price,
            'oldPrice' => $oldPrice,
            'discountPercent' => $discountPercent,
            'stock' => (int) ($prod['stock'] ?? 25),
            'rating' => 4.9,
            'reviewCount' => 12,
            'image' => $img,
            'images' => [$img],
            'isBestseller' => !empty($prod['isBestseller']),
            'isFeatured' => true,
            'isSuperDeal' => !empty($prod['isSuperDeal']),
            'shortDescription' => (string) ($prod['shortDescription'] ?? ($prod['name'] . ', yüksek performanslı ve kullanımı kolay akıllı güvenlik çözümüdür.')),
            'highlights' => [
                'Yüksek çözünürlüklü sensör ve net ses/görüntü kalitesi',
                'Kolay kurulum ve Türkçe kullanım kılavuzu',
                '2 Yıl Novassistek Garantisi ve Ücretsiz Kargo',
                'Kapıda Nakit veya Kredi Kartı ile Ödeme Kolaylığı',
            ],
            'specs' => [
                ['label' => 'Ürün Kodu', 'value' => 'NVS-' . (1000 + $newId)],
                ['label' => 'Kategori', 'value' => (string) ($prod['category'] ?? 'Mini Güvenlik Kameraları')],
                ['label' => 'Garanti Süresi', 'value' => '24 Ay Novassistek Garantili'],
            ],
            'seoTitle' => $prod['name'] . ' Fiyatı ve Özellikleri',
            'seoDescription' => $prod['name'] . " ücretsiz kargo ve kapıda ödeme imkanıyla Novassistek'te.",
            'seoKeywords' => strtolower((string) $prod['name']) . ', novassistek',
            'seoSections' => [[
                'title' => $prod['name'] . ' Nedir?',
                'content' => (string) ($prod['shortDescription'] ?? ($prod['name'] . ', bireysel ve kurumsal güvenlik ihtiyaçları için geliştirilmiş yeni nesil bir cihazdır.')),
            ]],
            'faqs' => [[
                'question' => 'Kargo ücretsiz mi, kapıda ödeme var mı?',
                'answer' => "Evet, tüm Türkiye'ye ücretsiz kargo ve kapıda ödeme imkanı mevcuttur.",
            ]],
            'reviews' => [],
        ];

        array_unshift($db['products'], $newProduct);
        novasis_write_db($db);
        novasis_json_response(['success' => true, 'product' => $newProduct]);
    }

    if ($action === 'delete_product') {
        $pid = (int) ($body['productId'] ?? 0);
        $db['products'] = array_values(array_filter($db['products'], fn($p) => (int) ($p['id'] ?? 0) !== $pid));
        novasis_write_db($db);
        novasis_json_response(['success' => true]);
    }

    if ($action === 'save_coupon') {
        $c = is_array($body['coupon'] ?? null) ? $body['coupon'] : [];
        $cleanCode = strtoupper(trim((string) ($c['code'] ?? '')));
        if ($cleanCode === '') {
            novasis_json_response(['error' => 'Kupon kodu gerekli.'], 400);
        }
        $db['coupons'] = array_values(array_filter($db['coupons'], fn($x) => strtoupper((string) ($x['code'] ?? '')) !== $cleanCode));
        array_unshift($db['coupons'], [
            'code' => $cleanCode,
            'type' => (($c['type'] ?? '') === 'percent') ? 'percent' : 'fixed',
            'value' => (float) ($c['value'] ?? 100),
            'minOrder' => (float) ($c['minOrder'] ?? 0),
            'active' => true,
            'description' => (string) ($c['description'] ?? (($c['value'] ?? 100) . ' İndirim Kuponu')),
        ]);
        novasis_write_db($db);
        novasis_json_response(['success' => true, 'coupons' => $db['coupons']]);
    }

    if ($action === 'delete_coupon') {
        $code = (string) ($body['code'] ?? '');
        $db['coupons'] = array_values(array_filter($db['coupons'], fn($c) => ($c['code'] ?? '') !== $code));
        novasis_write_db($db);
        novasis_json_response(['success' => true, 'coupons' => $db['coupons']]);
    }

    if ($action === 'save_settings') {
        $newSettings = is_array($body['settings'] ?? null) ? $body['settings'] : [];
        $newSmtp = is_array($newSettings['smtp'] ?? null) ? $newSettings['smtp'] : [];
        $newWa = is_array($newSettings['whatsappApi'] ?? null) ? $newSettings['whatsappApi'] : [];
        unset($newSettings['smtp'], $newSettings['whatsappApi']);
        if (!isset($newSmtp['pass']) || trim((string) $newSmtp['pass']) === '') {
            unset($newSmtp['pass']);
        }
        if (!isset($newWa['apiTokenInstance']) || trim((string) $newWa['apiTokenInstance']) === '') {
            unset($newWa['apiTokenInstance']);
        }
        $db['settings'] = array_merge($db['settings'], $newSettings);
        $db['settings']['smtp'] = array_merge($db['settings']['smtp'] ?? [], $newSmtp);
        $db['settings']['whatsappApi'] = array_merge($db['settings']['whatsappApi'] ?? [], $newWa);
        novasis_write_db($db);
        novasis_json_response(['success' => true, 'settings' => novasis_mask_admin_settings($db['settings'])]);
    }

    if ($action === 'test_whatsapp') {
        $wa = novasis_resolve_whatsapp_config($db['settings']);
        $targetPhone = trim((string) ($body['phone'] ?? $wa['adminPhone'] ?? $db['settings']['whatsapp'] ?? ''));
        if ($wa['apiUrl'] === '' || $wa['idInstance'] === '' || $wa['apiTokenInstance'] === '') {
            novasis_json_response(['success' => false, 'message' => 'Green-API bilgileri eksik.'], 400);
        }
        $res = novasis_send_green_api_message(
            $wa['apiUrl'],
            $wa['idInstance'],
            $wa['apiTokenInstance'],
            $targetPhone,
            "✅ *Novassistek Test Mesajı*\n\nOtomatik WhatsApp sipariş bildirim sistemi başarıyla bağlandı! (" . date('d.m.Y H:i') . ")"
        );
        novasis_json_response([
            'success' => !empty($res['sent']),
            'message' => !empty($res['sent'])
                ? 'Test WhatsApp mesajı ' . $targetPhone . ' numarasına gönderildi!'
                : ($res['error'] ?: 'WhatsApp mesajı gönderilemedi (QR kod bağlantısını kontrol edin).'),
        ]);
    }

    if ($action === 'resend_order_email') {
        $orderId = (string) ($body['orderId'] ?? '');
        $idx = -1;
        foreach ($db['orders'] as $i => $o) {
            if (($o['id'] ?? '') === $orderId) {
                $idx = $i;
                break;
            }
        }
        if ($idx === -1) {
            novasis_json_response(['error' => 'Sipariş bulunamadı.'], 404);
        }
        $res = novasis_send_order_email($db['orders'][$idx], $db['settings']);
        $db['orders'][$idx]['mailSent'] = !empty($res['sent']);
        $db['orders'][$idx]['mailTo'] = $res['to'] ?? ($db['settings']['notificationEmail'] ?? '');
        $db['orders'][$idx]['mailError'] = (string) ($res['error'] ?? '');
        $db['orders'][$idx]['mailPreviewHtml'] = $res['html'] ?? '';
        novasis_write_db($db);
        novasis_json_response([
            'success' => !empty($res['sent']),
            'order' => $db['orders'][$idx],
            'message' => !empty($res['sent'])
                ? 'Sipariş #' . $orderId . ' maili ' . ($res['to'] ?? '') . ' adresine gönderildi!'
                : ($res['error'] ?: 'E-posta gönderilemedi.'),
        ]);
    }

    if ($action === 'delete_contact_message') {
        $msgId = trim((string) ($body['messageId'] ?? ''));
        if (!preg_match('/^MSG-\d+$/', $msgId)) {
            novasis_json_response(['error' => 'Geçersiz mesaj ID.'], 400);
        }
        $filePath = NOVASIS_DATA_DIR . DIRECTORY_SEPARATOR . 'contact-logs' . DIRECTORY_SEPARATOR . $msgId . '.json';
        if (is_file($filePath)) {
            @unlink($filePath);
        }
        novasis_json_response(['success' => true]);
    }

    if ($action === 'test_smtp') {
        $dummyOrder = $db['orders'][0] ?? null;
        if (!$dummyOrder) {
            novasis_json_response(['error' => 'Örnek sipariş bulunamadı.'], 400);
        }
        $res = novasis_send_order_email($dummyOrder, $db['settings']);
        novasis_json_response([
            'success' => !empty($res['sent']),
            'message' => !empty($res['sent'])
                ? 'Test e-postası ' . ($db['settings']['notificationEmail'] ?? '') . ' adresine başarıyla gönderildi!'
                : ($res['error'] ?: 'E-posta gönderilemedi.'),
        ]);
    }

    novasis_json_response(['error' => 'Geçersiz işlem.'], 400);
}

novasis_json_response(['error' => 'Method Not Allowed'], 405);
