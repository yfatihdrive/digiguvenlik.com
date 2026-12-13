<?php
declare(strict_types=1);

require_once __DIR__ . '/bootstrap.php';
require_once __DIR__ . '/mailer.php';

if (strtoupper((string) ($_SERVER['REQUEST_METHOD'] ?? 'GET')) !== 'POST') {
    novasis_json_response(['error' => 'Method Not Allowed'], 405);
}

$ip = novasis_client_ip();
if (!novasis_rate_limit_check('contact', $ip, 5, 900, false)) {
    novasis_json_response(
        ['error' => 'Çok fazla mesaj gönderdiniz. Lütfen daha sonra tekrar deneyin.'],
        429,
        ['Retry-After' => '900']
    );
}

$body = novasis_read_json_body();

// Invisible honeypot spam trap
if (isset($body['website']) && is_string($body['website']) && trim($body['website']) !== '') {
    novasis_json_response(['success' => true, 'message' => 'Mesajınız alındı.']);
}

$name = novasis_str_slice(trim((string) ($body['name'] ?? '')), 100);
$phone = novasis_str_slice(trim((string) ($body['phone'] ?? '')), 30);
$email = novasis_str_slice(trim((string) ($body['email'] ?? '')), 120);
$message = novasis_str_slice(trim((string) ($body['message'] ?? '')), 1500);

if (strlen($name) < 2 || strlen($message) < 5) {
    novasis_json_response(
        ['error' => 'Lütfen adınızı ve mesajınızı (en az 5 karakter) eksiksiz girin.'],
        400
    );
}
if ($email !== '' && !filter_var($email, FILTER_VALIDATE_EMAIL)) {
    novasis_json_response(['error' => 'Lütfen geçerli bir e-posta adresi girin.'], 400);
}

novasis_rate_limit_record('contact', $ip, 900);

$logDir = NOVASIS_DATA_DIR . DIRECTORY_SEPARATOR . 'contact-logs';
if (!is_dir($logDir)) {
    @mkdir($logDir, 0755, true);
}

$entry = [
    'id' => 'MSG-' . (int) round(microtime(true) * 1000),
    'name' => $name,
    'phone' => $phone,
    'email' => $email,
    'message' => $message,
    'createdAt' => gmdate('Y-m-d\TH:i:s.000\Z'),
];

$db = novasis_read_db();
$mailRes = novasis_send_contact_email($entry, $db['settings']);
$entry['mailSent'] = !empty($mailRes['sent']);
$entry['mailTo'] = $mailRes['to'] ?? ($db['settings']['notificationEmail'] ?? '');
$entry['mailError'] = (string) ($mailRes['error'] ?? '');
$entry['mailPreviewHtml'] = $mailRes['html'] ?? '';

@file_put_contents(
    $logDir . DIRECTORY_SEPARATOR . $entry['id'] . '.json',
    json_encode($entry, JSON_UNESCAPED_UNICODE | JSON_PRETTY_PRINT),
    LOCK_EX
);

novasis_json_response([
    'success' => true,
    'id' => $entry['id'],
    'message' => 'Mesajınız başarıyla iletildi. En kısa sürede dönüş yapılacaktır.',
], 201);
