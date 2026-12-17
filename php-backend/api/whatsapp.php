<?php
declare(strict_types=1);

require_once __DIR__ . '/bootstrap.php';

function novasis_format_wa_chat_id(string $phone): ?string {
    $digits = preg_replace('/\D/', '', $phone);
    if (!is_string($digits) || strlen($digits) < 10) {
        return null;
    }
    if (str_starts_with($digits, '0')) {
        $digits = '9' . $digits;
    } elseif (!str_starts_with($digits, '90') && strlen($digits) === 10) {
        $digits = '90' . $digits;
    }
    return $digits . '@c.us';
}

function novasis_send_green_api_message(
    string $apiUrl,
    string $idInstance,
    string $apiTokenInstance,
    string $phone,
    string $message
): array {
    $chatId = novasis_format_wa_chat_id($phone);
    if ($chatId === null) {
        return ['sent' => false, 'error' => 'Geçersiz telefon numarası.'];
    }

    $baseUrl = rtrim(trim($apiUrl), '/');
    $endpoint = $baseUrl . '/waInstance' . trim($idInstance) . '/sendMessage/' . trim($apiTokenInstance);
    $payload = json_encode(['chatId' => $chatId, 'message' => $message], JSON_UNESCAPED_UNICODE);

    if (function_exists('curl_init')) {
        $ch = curl_init($endpoint);
        curl_setopt_array($ch, [
            CURLOPT_POST => true,
            CURLOPT_POSTFIELDS => $payload,
            CURLOPT_HTTPHEADER => ['Content-Type: application/json'],
            CURLOPT_RETURNTRANSFER => true,
            CURLOPT_TIMEOUT => 8,
            CURLOPT_CONNECTTIMEOUT => 5,
            CURLOPT_SSL_VERIFYPEER => false,
        ]);
        $resp = curl_exec($ch);
        $httpCode = (int) curl_getinfo($ch, CURLINFO_HTTP_CODE);
        $curlErr = curl_error($ch);
        curl_close($ch);

        if ($curlErr !== '') {
            return ['sent' => false, 'error' => 'WhatsApp bağlantı hatası: ' . $curlErr];
        }
        if ($httpCode >= 200 && $httpCode < 300) {
            return ['sent' => true, 'error' => null];
        }
        return ['sent' => false, 'error' => 'Green-API hata (' . $httpCode . '): ' . substr((string) $resp, 0, 160)];
    }

    $ctx = stream_context_create([
        'http' => [
            'method' => 'POST',
            'header' => "Content-Type: application/json\r\n",
            'content' => $payload,
            'timeout' => 8,
            'ignore_errors' => true,
        ],
        'ssl' => [
            'verify_peer' => false,
            'verify_peer_name' => false,
        ],
    ]);
    $resp = @file_get_contents($endpoint, false, $ctx);
    if ($resp === false) {
        return ['sent' => false, 'error' => 'Green-API sunucusuna ulaşılamadı.'];
    }
    return ['sent' => true, 'error' => null];
}

function novasis_build_customer_wa_text(array $order, array $settings): string {
    $lines = [];
    foreach (($order['items'] ?? []) as $it) {
        $qty = (int) ($it['quantity'] ?? 1);
        $price = (float) ($it['price'] ?? 0);
        $lines[] = '• ' . ($it['name'] ?? '') . ' (' . $qty . ' Adet) - ' . novasis_format_price($price * $qty) . ' TL';
    }
    $itemsText = implode("\n", $lines);
    $siteName = (string) ($settings['siteName'] ?? 'Novassistek');

    return "✅ *Siparişiniz Başarıyla Alındı!*\n\n"
        . "Sayın *" . ($order['customerFirstName'] ?? '') . " " . ($order['customerLastName'] ?? '') . "*,\n"
        . "*{$siteName}* üzerinden verdiğiniz *#" . ($order['id'] ?? '') . "* numaralı siparişiniz sistemimize ulaşmıştır.\n\n"
        . "📦 *Sipariş Özeti:*\n{$itemsText}\n\n"
        . "💳 *Ödeme Yöntemi:* " . ($order['paymentMethod'] ?? '') . "\n"
        . "💰 *Toplam Tutar:* " . novasis_format_price($order['totalAmount'] ?? 0) . " TL (Ücretsiz Kargo)\n"
        . "📍 *Teslimat:* " . ($order['customerCity'] ?? '') . " / " . ($order['customerDistrict'] ?? '') . "\n\n"
        . "Siparişiniz en kısa sürede hazırlanıp kargoya verilecektir. Bizi tercih ettiğiniz için teşekkür ederiz! 🙏";
}

function novasis_build_admin_wa_text(array $order): string {
    $lines = [];
    foreach (($order['items'] ?? []) as $it) {
        $qty = (int) ($it['quantity'] ?? 1);
        $price = (float) ($it['price'] ?? 0);
        $lines[] = '• ' . ($it['name'] ?? '') . ' x ' . $qty . ' (' . novasis_format_price($price * $qty) . ' TL)';
    }
    $itemsText = implode("\n", $lines);
    $notesLine = !empty($order['notes']) ? ("\n📝 *Not:* " . $order['notes']) : '';

    return "🔔 *YENİ SİPARİŞ #" . ($order['id'] ?? '') . "*\n\n"
        . "👤 *Müşteri:* " . ($order['customerFirstName'] ?? '') . " " . ($order['customerLastName'] ?? '') . "\n"
        . "📞 *Telefon:* " . ($order['customerPhone'] ?? '') . "\n"
        . "📍 *İl / İlçe:* " . ($order['customerCity'] ?? '') . " / " . ($order['customerDistrict'] ?? '') . "\n"
        . "🏠 *Adres:* " . ($order['customerAddress'] ?? '') . "\n\n"
        . "📦 *Ürünler:*\n{$itemsText}\n\n"
        . "💳 *Ödeme:* " . ($order['paymentMethod'] ?? '') . "\n"
        . "💰 *Toplam:* " . novasis_format_price($order['totalAmount'] ?? 0) . " TL" . $notesLine;
}

function novasis_resolve_whatsapp_config(array $settings): array {
    $wa = is_array($settings['whatsappApi'] ?? null) ? $settings['whatsappApi'] : [];
    $envUrl = getenv('WHATSAPP_API_URL');
    $envId = getenv('WHATSAPP_API_ID_INSTANCE');
    $envToken = getenv('WHATSAPP_API_TOKEN_INSTANCE');

    return [
        'enabled' => !empty($wa['enabled']),
        'apiUrl' => (is_string($envUrl) && trim($envUrl) !== '') ? trim($envUrl) : trim((string) ($wa['apiUrl'] ?? '')),
        'idInstance' => (is_string($envId) && trim($envId) !== '') ? trim($envId) : trim((string) ($wa['idInstance'] ?? '')),
        'apiTokenInstance' => (is_string($envToken) && trim($envToken) !== '') ? trim($envToken) : trim((string) ($wa['apiTokenInstance'] ?? '')),
        'notifyCustomer' => !array_key_exists('notifyCustomer', $wa) || !empty($wa['notifyCustomer']),
        'notifyAdmin' => !empty($wa['notifyAdmin']),
        'adminPhone' => trim((string) ($wa['adminPhone'] ?? $settings['whatsapp'] ?? '')),
    ];
}

function novasis_send_order_whatsapp(array $order, array $settings): array {
    $wa = novasis_resolve_whatsapp_config($settings);
    if (empty($wa['enabled'])) {
        return ['sent' => false, 'error' => 'Otomatik WhatsApp gönderimi pasif.'];
    }
    $apiUrl = $wa['apiUrl'];
    $idInstance = $wa['idInstance'];
    $apiToken = $wa['apiTokenInstance'];

    if ($apiUrl === '' || $idInstance === '' || $apiToken === '') {
        return ['sent' => false, 'error' => 'Green-API bilgileri eksik.'];
    }

    $customerSent = false;
    $lastError = null;

    if ($wa['notifyCustomer']) {
        $phone = (string) ($order['customerPhone'] ?? '');
        if ($phone !== '') {
            $res = novasis_send_green_api_message(
                $apiUrl,
                $idInstance,
                $apiToken,
                $phone,
                novasis_build_customer_wa_text($order, $settings)
            );
            $customerSent = !empty($res['sent']);
            if (!$customerSent) {
                $lastError = $res['error'] ?? 'WhatsApp mesajı gönderilemedi.';
            }
        }
    }

    if ($wa['notifyAdmin'] && $wa['adminPhone'] !== '') {
        novasis_send_green_api_message(
            $apiUrl,
            $idInstance,
            $apiToken,
            $wa['adminPhone'],
            novasis_build_admin_wa_text($order)
        );
    }

    return ['sent' => $customerSent, 'error' => $lastError];
}
