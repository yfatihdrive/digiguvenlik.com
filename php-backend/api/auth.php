<?php
declare(strict_types=1);

require_once __DIR__ . '/bootstrap.php';

$method = strtoupper((string) ($_SERVER['REQUEST_METHOD'] ?? 'GET'));

if ($method === 'GET') {
    $user = novasis_current_user();
    if (!$user) {
        novasis_json_response(['user' => null]);
    }
    novasis_json_response(['user' => novasis_safe_user($user)]);
}

if ($method === 'POST') {
    $body = novasis_read_json_body();
    $action = is_string($body['action'] ?? null) ? $body['action'] : '';
    $db = novasis_read_db();

    if ($action === 'logout') {
        novasis_clear_session_cookie();
        novasis_json_response(['success' => true]);
    }

    if ($action === 'login') {
        $email = strtolower(novasis_str_slice(trim((string) ($body['email'] ?? '')), 120));
        $password = novasis_str_slice((string) ($body['password'] ?? ''), 128);
        $rateKey = novasis_client_ip() . ':' . $email;

        if (!novasis_rate_limit_check('login', $rateKey, 10, 900, false)) {
            novasis_json_response(
                ['error' => 'Çok fazla başarısız giriş denemesi. Lütfen 15 dakika sonra tekrar deneyin.'],
                429
            );
        }

        if ($email === '' || $password === '') {
            novasis_json_response(['error' => 'E-posta adresi ve şifre zorunludur.'], 400);
        }

        $matchedUser = null;
        foreach ($db['users'] as $u) {
            if (strtolower((string) ($u['email'] ?? '')) === $email && novasis_verify_password($password, (string) ($u['passwordHash'] ?? ''))) {
                $matchedUser = $u;
                break;
            }
        }

        if (!$matchedUser) {
            novasis_rate_limit_record('login', $rateKey, 900);
            novasis_json_response(['error' => 'E-posta adresi veya şifre hatalı.'], 401);
        }

        novasis_rate_limit_clear('login', $rateKey);
        $token = novasis_create_session_token($matchedUser);
        novasis_set_session_cookie($token);
        novasis_json_response(['success' => true, 'user' => novasis_safe_user($matchedUser)]);
    }

    if ($action === 'register') {
        $firstName = novasis_str_slice(trim((string) ($body['firstName'] ?? '')), 80);
        $lastName = novasis_str_slice(trim((string) ($body['lastName'] ?? '')), 80);
        $email = strtolower(novasis_str_slice(trim((string) ($body['email'] ?? '')), 120));
        $phone = novasis_str_slice(trim((string) ($body['phone'] ?? '')), 30);
        $password = (string) ($body['password'] ?? '');
        $city = novasis_str_slice(trim((string) ($body['city'] ?? '')), 60);
        $district = novasis_str_slice(trim((string) ($body['district'] ?? '')), 60);
        $address = novasis_str_slice(trim((string) ($body['address'] ?? '')), 400);

        if ($firstName === '' || $lastName === '' || $email === '' || $password === '') {
            novasis_json_response(['error' => 'Lütfen zorunlu alanları doldurun.'], 400);
        }
        if (!filter_var($email, FILTER_VALIDATE_EMAIL)) {
            novasis_json_response(['error' => 'Lütfen geçerli bir e-posta adresi girin.'], 400);
        }
        if (strlen($password) < 6 || strlen($password) > 128) {
            novasis_json_response(['error' => 'Şifreniz en az 6 karakter olmalıdır.'], 400);
        }

        foreach ($db['users'] as $u) {
            if (strtolower((string) ($u['email'] ?? '')) === $email) {
                novasis_json_response(['error' => 'Bu e-posta adresi ile kayıtlı bir üyelik zaten mevcut.'], 409);
            }
        }

        $newUser = [
            'id' => 'usr-' . (int) round(microtime(true) * 1000),
            'firstName' => $firstName,
            'lastName' => $lastName,
            'email' => $email,
            'phone' => $phone,
            'passwordHash' => novasis_hash_password($password),
            'role' => 'member',
            'city' => $city,
            'district' => $district,
            'address' => $address,
            'createdAt' => gmdate('Y-m-d\TH:i:s.000\Z'),
        ];

        $db['users'][] = $newUser;
        if (!novasis_write_db($db)) {
            novasis_json_response(['error' => 'Üyelik kaydedilemedi.'], 500);
        }

        $token = novasis_create_session_token($newUser);
        novasis_set_session_cookie($token);
        novasis_json_response(['success' => true, 'user' => novasis_safe_user($newUser)], 201);
    }

    if ($action === 'update_profile') {
        $current = novasis_current_user($db);
        if (!$current) {
            novasis_json_response(['error' => 'Oturum açmanız gerekiyor.'], 401);
        }
        $idx = -1;
        foreach ($db['users'] as $i => $u) {
            if (($u['id'] ?? '') === $current['id']) {
                $idx = $i;
                break;
            }
        }
        if ($idx === -1) {
            novasis_json_response(['error' => 'Kullanıcı bulunamadı.'], 404);
        }

        if (isset($body['firstName']) && is_string($body['firstName']) && trim($body['firstName']) !== '') {
            $db['users'][$idx]['firstName'] = novasis_str_slice(trim($body['firstName']), 80);
        }
        if (isset($body['lastName']) && is_string($body['lastName']) && trim($body['lastName']) !== '') {
            $db['users'][$idx]['lastName'] = novasis_str_slice(trim($body['lastName']), 80);
        }
        if (isset($body['phone']) && is_string($body['phone'])) {
            $db['users'][$idx]['phone'] = novasis_str_slice(trim($body['phone']), 30);
        }
        if (isset($body['city']) && is_string($body['city'])) {
            $db['users'][$idx]['city'] = novasis_str_slice(trim($body['city']), 60);
        }
        if (isset($body['district']) && is_string($body['district'])) {
            $db['users'][$idx]['district'] = novasis_str_slice(trim($body['district']), 60);
        }
        if (isset($body['address']) && is_string($body['address'])) {
            $db['users'][$idx]['address'] = novasis_str_slice(trim($body['address']), 400);
        }
        if (isset($body['newPassword']) && is_string($body['newPassword']) && $body['newPassword'] !== '') {
            if (strlen($body['newPassword']) < 6 || strlen($body['newPassword']) > 128) {
                novasis_json_response(['error' => 'Yeni şifre en az 6 karakter olmalıdır.'], 400);
            }
            $db['users'][$idx]['passwordHash'] = novasis_hash_password($body['newPassword']);
        }

        novasis_write_db($db);
        novasis_json_response(['success' => true, 'user' => novasis_safe_user($db['users'][$idx])]);
    }

    novasis_json_response(['error' => 'Geçersiz işlem.'], 400);
}

novasis_json_response(['error' => 'Method Not Allowed'], 405);
