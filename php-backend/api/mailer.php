<?php
declare(strict_types=1);

require_once __DIR__ . '/bootstrap.php';

/**
 * Sipariş bildirim e-postası HTML şablonunu üretir.
 */
function novasis_build_order_email_html(array $order, array $settings): string {
    $itemsRows = '';
    foreach ($order['items'] as $item) {
        $lineTotal = novasis_format_price(((float) $item['price']) * ((int) $item['quantity']));
        $itemsRows .= '
      <tr>
        <td style="padding: 12px; border-bottom: 1px solid #eee; font-weight: 600; color: #222;">
          ' . novasis_escape_html((string) $item['name']) . '
        </td>
        <td style="padding: 12px; border-bottom: 1px solid #eee; text-align: center; color: #555;">
          ' . ((int) $item['quantity']) . ' Adet
        </td>
        <td style="padding: 12px; border-bottom: 1px solid #eee; text-align: right; font-weight: 700; color: #FF6000;">
          ' . $lineTotal . ' ₺
        </td>
      </tr>';
    }

    $cleanPhone = preg_replace('/\D/', '', (string) ($order['customerPhone'] ?? ''));
    if (str_starts_with($cleanPhone, '0')) {
        $waPhone = '9' . $cleanPhone;
    } elseif (str_starts_with($cleanPhone, '90')) {
        $waPhone = $cleanPhone;
    } else {
        $waPhone = '90' . $cleanPhone;
    }

    $createdTr = date('d.m.Y H:i', strtotime((string) ($order['createdAt'] ?? 'now')));
    $sourceLabel = (($order['orderType'] ?? '') === 'quick_order') ? 'Hızlı Sipariş Formu' : 'Sepet Siparişi';

    $notesRow = '';
    if (!empty($order['notes'])) {
        $notesRow = '<tr>
          <td style="padding: 8px 0; color: #6b7280;">Sipariş Notu:</td>
          <td style="padding: 8px 0; color: #b91c1c; font-weight: 600;">' . novasis_escape_html((string) $order['notes']) . '</td>
        </tr>';
    }

    $couponRow = '';
    if (!empty($order['couponDiscount']) && (float) $order['couponDiscount'] > 0) {
        $couponRow = '<div style="display: flex; justify-content: space-between; margin-bottom: 6px; color: #16a34a;">
          <span>Kupon / Kampanya (' . novasis_escape_html((string) ($order['couponCode'] ?? '')) . '):</span>
          <strong>-' . novasis_format_price($order['couponDiscount']) . ' ₺</strong>
        </div>';
    }

    $havaleRow = '';
    if (!empty($order['havaleDiscount']) && (float) $order['havaleDiscount'] > 0) {
        $havaleRow = '<div style="display: flex; justify-content: space-between; margin-bottom: 6px; color: #16a34a;">
          <span>Havale / EFT İndirimi:</span>
          <strong>-' . novasis_format_price($order['havaleDiscount']) . ' ₺</strong>
        </div>';
    }

    $siteName = novasis_escape_html((string) ($settings['siteName'] ?? 'Novassistek'));
    $orderId = novasis_escape_html((string) ($order['id'] ?? ''));

    return '<!DOCTYPE html>
<html lang="tr">
<head>
  <meta charset="UTF-8" />
  <title>Yeni Sipariş Bildirimi - ' . $orderId . '</title>
</head>
<body style="margin:0; padding:24px; background-color:#f5f5f5; font-family: -apple-system, BlinkMacSystemFont, \'Segoe UI\', Roboto, Arial, sans-serif;">
  <div style="max-width: 640px; margin: 0 auto; background: #ffffff; border-radius: 12px; overflow: hidden; box-shadow: 0 4px 20px rgba(0,0,0,0.08); border: 1px solid #e5e7eb;">
    <div style="background: linear-gradient(135deg, #FF6000 0%, #e55500 100%); padding: 24px; color: #ffffff;">
      <div style="font-size: 12px; text-transform: uppercase; letter-spacing: 1px; opacity: 0.9; font-weight: 700;">
        ' . $siteName . ' • YENİ SİPARİŞ BİLDİRİMİ
      </div>
      <h1 style="margin: 6px 0 0; font-size: 24px; font-weight: 800;">
        Sipariş No: #' . $orderId . '
      </h1>
      <p style="margin: 6px 0 0; font-size: 14px; opacity: 0.95;">
        Tarih: ' . $createdTr . ' • Kaynak: ' . $sourceLabel . '
      </p>
    </div>

    <div style="padding: 24px;">
      <h2 style="margin: 0 0 12px; font-size: 16px; color: #111827; border-bottom: 2px solid #FF6000; padding-bottom: 6px;">
        Müşteri ve Teslimat Bilgileri
      </h2>
      <table style="width: 100%; border-collapse: collapse; margin-bottom: 24px; font-size: 14px;">
        <tr>
          <td style="padding: 8px 0; color: #6b7280; width: 140px;">Ad Soyad:</td>
          <td style="padding: 8px 0; font-weight: 700; color: #111827;">' . novasis_escape_html((string) $order['customerFirstName'] . ' ' . (string) $order['customerLastName']) . '</td>
        </tr>
        <tr>
          <td style="padding: 8px 0; color: #6b7280;">Telefon:</td>
          <td style="padding: 8px 0; font-weight: 700; color: #111827;">
            <a href="tel:' . novasis_escape_html($cleanPhone) . '" style="color: #FF6000; text-decoration: none;">' . novasis_escape_html((string) $order['customerPhone']) . '</a>
            &nbsp;|&nbsp;
            <a href="https://wa.me/' . novasis_escape_html($waPhone) . '" style="color: #16a34a; text-decoration: none; font-weight: 700;">WhatsApp ile Yaz</a>
          </td>
        </tr>
        <tr>
          <td style="padding: 8px 0; color: #6b7280;">İl / İlçe:</td>
          <td style="padding: 8px 0; font-weight: 700; color: #111827;">' . novasis_escape_html((string) $order['customerCity'] . ' / ' . (string) $order['customerDistrict']) . '</td>
        </tr>
        <tr>
          <td style="padding: 8px 0; color: #6b7280;">Açık Adres:</td>
          <td style="padding: 8px 0; font-weight: 600; color: #111827;">' . novasis_escape_html((string) $order['customerAddress']) . '</td>
        </tr>
        <tr>
          <td style="padding: 8px 0; color: #6b7280;">Ödeme Yöntemi:</td>
          <td style="padding: 8px 0;">
            <span style="background: #fff7ed; color: #c2410c; border: 1px solid #fed7aa; padding: 4px 10px; border-radius: 6px; font-weight: 700;">
              ' . novasis_escape_html((string) $order['paymentMethod']) . '
            </span>
          </td>
        </tr>
        ' . $notesRow . '
      </table>

      <h2 style="margin: 0 0 12px; font-size: 16px; color: #111827; border-bottom: 2px solid #FF6000; padding-bottom: 6px;">
        Sipariş Edilen Ürünler
      </h2>
      <table style="width: 100%; border-collapse: collapse; margin-bottom: 20px; font-size: 14px;">
        <thead>
          <tr style="background: #f9fafb;">
            <th style="padding: 10px 12px; text-align: left; color: #4b5563;">Ürün</th>
            <th style="padding: 10px 12px; text-align: center; color: #4b5563;">Adet</th>
            <th style="padding: 10px 12px; text-align: right; color: #4b5563;">Tutar</th>
          </tr>
        </thead>
        <tbody>
          ' . $itemsRows . '
        </tbody>
      </table>

      <div style="background: #f9fafb; border-radius: 8px; padding: 16px; font-size: 14px;">
        <div style="display: flex; justify-content: space-between; margin-bottom: 6px;">
          <span style="color: #6b7280;">Ara Toplam:</span>
          <strong style="color: #111827;">' . novasis_format_price($order['subtotal']) . ' ₺</strong>
        </div>
        ' . $couponRow . '
        ' . $havaleRow . '
        <div style="display: flex; justify-content: space-between; margin-top: 10px; padding-top: 10px; border-top: 2px solid #e5e7eb; font-size: 18px;">
          <strong style="color: #111827;">GENEL TOPLAM:</strong>
          <strong style="color: #FF6000;">' . novasis_format_price($order['totalAmount']) . ' ₺</strong>
        </div>
      </div>
    </div>
  </div>
</body>
</html>';
}

/**
 * Sıfır bağımlılıklı saf PHP SMTP istemcisi (SSL / STARTTLS + AUTH LOGIN).
 */
function novasis_smtp_send(array $smtp, string $to, string $subject, string $htmlBody): array {
    $host = trim((string) ($smtp['host'] ?? ''));
    $port = (int) ($smtp['port'] ?? 587);
    $secure = !empty($smtp['secure']) || $port === 465;
    $user = trim((string) ($smtp['user'] ?? ''));
    $pass = (string) ($smtp['pass'] ?? '');
    $fromHeader = trim((string) ($smtp['from'] ?? $user));

    if ($host === '' || $user === '' || $pass === '') {
        return ['sent' => false, 'error' => 'SMTP bilgileri eksik'];
    }

    $fromEmail = $user;
    if (preg_match('/<([^>]+)>/', $fromHeader, $m)) {
        $fromEmail = trim($m[1]);
    }

    $remote = ($secure ? 'ssl://' : 'tcp://') . $host . ':' . $port;
    $ctx = stream_context_create([
        'ssl' => [
            'verify_peer' => false,
            'verify_peer_name' => false,
            'allow_self_signed' => true,
        ],
    ]);

    $fp = @stream_socket_client($remote, $errno, $errstr, 8, STREAM_CLIENT_CONNECT, $ctx);
    if (!$fp) {
        return ['sent' => false, 'error' => "SMTP bağlantı hatası: $errstr ($errno)"];
    }
    stream_set_timeout($fp, 8);

    $read = function () use ($fp): string {
        $resp = '';
        while (!feof($fp)) {
            $line = fgets($fp, 515);
            if ($line === false) break;
            $resp .= $line;
            if (strlen($line) >= 4 && $line[3] === ' ') break;
        }
        return $resp;
    };

    $cmd = function (string $line) use ($fp, $read): string {
        fwrite($fp, $line . "\r\n");
        return $read();
    };

    try {
        $banner = $read();
        if (!str_starts_with($banner, '220')) {
            fclose($fp);
            return ['sent' => false, 'error' => 'SMTP banner reddedildi'];
        }

        $ehlo = $cmd('EHLO ' . ($_SERVER['SERVER_NAME'] ?? 'localhost'));
        if (!$secure && stripos($ehlo, 'STARTTLS') !== false) {
            $tlsResp = $cmd('STARTTLS');
            if (str_starts_with($tlsResp, '220')) {
                $crypto = @stream_socket_enable_crypto($fp, true, STREAM_CRYPTO_METHOD_TLS_CLIENT);
                if (!$crypto) {
                    fclose($fp);
                    return ['sent' => false, 'error' => 'STARTTLS başlatılamadı'];
                }
                $cmd('EHLO ' . ($_SERVER['SERVER_NAME'] ?? 'localhost'));
            }
        }

        $authResp = $cmd('AUTH LOGIN');
        if (!str_starts_with($authResp, '334')) {
            fclose($fp);
            return ['sent' => false, 'error' => 'SMTP AUTH LOGIN desteklenmiyor'];
        }
        $cmd(base64_encode($user));
        $passResp = $cmd(base64_encode($pass));
        if (!str_starts_with($passResp, '235')) {
            fclose($fp);
            return ['sent' => false, 'error' => 'SMTP kullanıcı adı veya şifre hatalı'];
        }

        $cmd('MAIL FROM:<' . $fromEmail . '>');
        $rcptResp = $cmd('RCPT TO:<' . $to . '>');
        if (!str_starts_with($rcptResp, '250') && !str_starts_with($rcptResp, '251')) {
            fclose($fp);
            return ['sent' => false, 'error' => 'Alıcı adresi reddedildi'];
        }

        $dataResp = $cmd('DATA');
        if (!str_starts_with($dataResp, '354')) {
            fclose($fp);
            return ['sent' => false, 'error' => 'SMTP DATA reddedildi'];
        }

        $encodedSubject = '=?UTF-8?B?' . base64_encode($subject) . '?=';
        $headers = [
            'Date: ' . date('r'),
            'From: ' . $fromHeader,
            'To: <' . $to . '>',
            'Subject: ' . $encodedSubject,
            'MIME-Version: 1.0',
            'Content-Type: text/html; charset=UTF-8',
            'Content-Transfer-Encoding: base64',
        ];
        $payload = implode("\r\n", $headers) . "\r\n\r\n" . chunk_split(base64_encode($htmlBody)) . "\r\n.";
        $sendResp = $cmd($payload);
        $cmd('QUIT');
        fclose($fp);

        if (str_starts_with($sendResp, '250')) {
            return ['sent' => true, 'error' => null];
        }
        return ['sent' => false, 'error' => 'SMTP gönderim yanıtı başarısız'];
    } catch (Throwable $e) {
        @fclose($fp);
        return ['sent' => false, 'error' => $e->getMessage()];
    }
}

/**
 * Ortam değişkenlerini önceliklendirerek SMTP ayarlarını çözümler.
 */
function novasis_resolve_smtp_config(array $settings): array {
    $smtp = is_array($settings['smtp'] ?? null) ? $settings['smtp'] : [];
    $envHost = getenv('SMTP_HOST');
    $envPort = getenv('SMTP_PORT');
    $envUser = getenv('SMTP_USER');
    $envPass = getenv('SMTP_PASS');

    $host = (is_string($envHost) && trim($envHost) !== '') ? trim($envHost) : trim((string) ($smtp['host'] ?? ''));
    $port = (is_string($envPort) && trim($envPort) !== '') ? (int) trim($envPort) : (int) ($smtp['port'] ?? 587);
    $user = (is_string($envUser) && trim($envUser) !== '') ? trim($envUser) : trim((string) ($smtp['user'] ?? ''));
    $pass = (is_string($envPass) && trim($envPass) !== '') ? trim($envPass) : (string) ($smtp['pass'] ?? '');
    $secure = ($port === 465) || !empty($smtp['secure']);
    $from = !empty($smtp['from']) ? (string) $smtp['from'] : (($settings['siteName'] ?? 'Novassistek') . ' Sipariş <' . ($user !== '' ? $user : ($settings['email'] ?? 'siparis@novassistek.com.tr')) . '>');

    return [
        'host' => $host,
        'port' => $port,
        'user' => $user,
        'pass' => $pass,
        'secure' => $secure,
        'from' => $from,
    ];
}

/**
 * Sipariş e-postasını gönderir: SMTP tanımlıysa SMTP, yoksa Linux PHP mail() kullanır.
 * Ayrıca data/mail-logs/ içine HTML yedeğini kaydeder.
 */
function novasis_send_order_email(array $order, array $settings): array {
    $html = novasis_build_order_email_html($order, $settings);

    // Log HTML backup
    $logDir = NOVASIS_DATA_DIR . DIRECTORY_SEPARATOR . 'mail-logs';
    if (!is_dir($logDir)) {
        @mkdir($logDir, 0755, true);
    }
    @file_put_contents($logDir . DIRECTORY_SEPARATOR . ($order['id'] ?? 'order') . '.html', $html);

    $envNotify = getenv('ORDER_NOTIFICATION_EMAIL');
    $to = trim((string) ((is_string($envNotify) && trim($envNotify) !== '') ? $envNotify : ($settings['notificationEmail'] ?? $settings['email'] ?? '')));
    if ($to === '' || !filter_var($to, FILTER_VALIDATE_EMAIL)) {
        return ['sent' => false, 'html' => $html, 'error' => 'Bildirim e-posta adresi tanımlı değil.'];
    }

    $subject = 'Yeni Sipariş #' . ($order['id'] ?? '') . ' - ' . ($order['customerFirstName'] ?? '') . ' ' . ($order['customerLastName'] ?? '') . ' (' . novasis_format_price($order['totalAmount'] ?? 0) . ' TL)';
    $smtp = novasis_resolve_smtp_config($settings);

    // 1) Try SMTP if configured
    if (!empty($smtp['host']) && !empty($smtp['user']) && !empty($smtp['pass'])) {
        $res = novasis_smtp_send($smtp, $to, $subject, $html);
        return ['sent' => $res['sent'], 'html' => $html, 'to' => $to, 'error' => $res['error']];
    }

    // 2) Fallback to Linux server PHP mail()
    if (function_exists('mail') && PHP_OS_FAMILY !== 'Windows') {
        $from = !empty($smtp['from']) ? (string) $smtp['from'] : 'Novassistek <' . $to . '>';
        $encodedSubject = '=?UTF-8?B?' . base64_encode($subject) . '?=';
        $headers = "MIME-Version: 1.0\r\n" .
            "Content-Type: text/html; charset=UTF-8\r\n" .
            "From: " . $from . "\r\n";
        $ok = @mail($to, $encodedSubject, $html, $headers);
        return [
            'sent' => (bool) $ok,
            'html' => $html,
            'to' => $to,
            'error' => $ok ? null : 'Sunucu mail() gönderimi başarısız (Admin panelinden SMTP ayarlayabilirsiniz).',
        ];
    }

    return [
        'sent' => false,
        'html' => $html,
        'to' => $to,
        'error' => 'Sipariş kaydedildi. Otomatik e-posta için Admin > Ayarlar bölümünden SMTP bilgilerini girebilirsiniz.',
    ];
}

function novasis_build_contact_email_html(array $msg, array $settings): string {
    $cleanPhone = preg_replace('/\D/', '', (string) ($msg['phone'] ?? ''));
    $waPhone = '';
    if ($cleanPhone !== '') {
        $waPhone = str_starts_with($cleanPhone, '0')
            ? '9' . $cleanPhone
            : (str_starts_with($cleanPhone, '90') ? $cleanPhone : '90' . $cleanPhone);
    }
    $siteName = novasis_escape_html((string) ($settings['siteName'] ?? 'Novassistek'));
    $msgId = novasis_escape_html((string) ($msg['id'] ?? ''));
    $createdTr = date('d.m.Y H:i', strtotime((string) ($msg['createdAt'] ?? 'now')));

    $phoneRow = '';
    if (!empty($msg['phone'])) {
        $waLink = $waPhone !== '' ? '&nbsp;|&nbsp;<a href="https://wa.me/' . novasis_escape_html($waPhone) . '" style="color: #16a34a; text-decoration: none;">WhatsApp ile Yaz</a>' : '';
        $phoneRow = '<tr>
          <td style="padding: 8px 0; color: #6b7280;">Telefon:</td>
          <td style="padding: 8px 0; font-weight: 700; color: #111827;">
            <a href="tel:' . novasis_escape_html($cleanPhone) . '" style="color: #FF6000; text-decoration: none;">' . novasis_escape_html((string) $msg['phone']) . '</a>' . $waLink . '
          </td>
        </tr>';
    }

    $emailRow = '';
    if (!empty($msg['email'])) {
        $emailRow = '<tr>
          <td style="padding: 8px 0; color: #6b7280;">E-Posta:</td>
          <td style="padding: 8px 0; font-weight: 600; color: #111827;">' . novasis_escape_html((string) $msg['email']) . '</td>
        </tr>';
    }

    return '<!DOCTYPE html>
<html lang="tr">
<head><meta charset="UTF-8" /><title>Yeni İletişim Mesajı - ' . $msgId . '</title></head>
<body style="margin:0; padding:24px; background-color:#f5f5f5; font-family: -apple-system, BlinkMacSystemFont, \'Segoe UI\', Roboto, Arial, sans-serif;">
  <div style="max-width: 640px; margin: 0 auto; background: #ffffff; border-radius: 12px; overflow: hidden; box-shadow: 0 4px 20px rgba(0,0,0,0.08); border: 1px solid #e5e7eb;">
    <div style="background: linear-gradient(135deg, #1f2937 0%, #111827 100%); padding: 24px; color: #ffffff;">
      <div style="font-size: 12px; text-transform: uppercase; letter-spacing: 1px; opacity: 0.9; font-weight: 700;">' . $siteName . ' • YENİ İLETİŞİM MESAJI</div>
      <h1 style="margin: 6px 0 0; font-size: 22px; font-weight: 800;">Mesaj No: #' . $msgId . '</h1>
      <p style="margin: 6px 0 0; font-size: 13px; opacity: 0.9;">Tarih: ' . $createdTr . '</p>
    </div>
    <div style="padding: 24px;">
      <table style="width: 100%; border-collapse: collapse; margin-bottom: 20px; font-size: 14px;">
        <tr>
          <td style="padding: 8px 0; color: #6b7280; width: 130px;">Ad Soyad:</td>
          <td style="padding: 8px 0; font-weight: 700; color: #111827;">' . novasis_escape_html((string) ($msg['name'] ?? '')) . '</td>
        </tr>
        ' . $phoneRow . $emailRow . '
      </table>
      <div style="background: #f9fafb; border-left: 4px solid #FF6000; border-radius: 8px; padding: 16px; font-size: 14px; color: #111827; white-space: pre-wrap;">' . novasis_escape_html((string) ($msg['message'] ?? '')) . '</div>
    </div>
  </div>
</body>
</html>';
}

function novasis_send_contact_email(array $msg, array $settings): array {
    $html = novasis_build_contact_email_html($msg, $settings);

    $logDir = NOVASIS_DATA_DIR . DIRECTORY_SEPARATOR . 'mail-logs';
    if (!is_dir($logDir)) {
        @mkdir($logDir, 0755, true);
    }
    @file_put_contents($logDir . DIRECTORY_SEPARATOR . ($msg['id'] ?? 'msg') . '.html', $html);

    $envNotify = getenv('ORDER_NOTIFICATION_EMAIL');
    $to = trim((string) ((is_string($envNotify) && trim($envNotify) !== '') ? $envNotify : ($settings['notificationEmail'] ?? $settings['email'] ?? 'siparis@novassistek.com.tr')));
    if ($to === '' || !filter_var($to, FILTER_VALIDATE_EMAIL)) {
        return ['sent' => false, 'html' => $html, 'to' => $to, 'error' => 'Bildirim e-posta adresi tanımlı değil.'];
    }

    $subject = 'Yeni İletişim Mesajı #' . ($msg['id'] ?? '') . ' - ' . ($msg['name'] ?? '');
    $smtp = novasis_resolve_smtp_config($settings);

    if (!empty($smtp['host']) && !empty($smtp['user']) && !empty($smtp['pass'])) {
        $res = novasis_smtp_send($smtp, $to, $subject, $html);
        return ['sent' => $res['sent'], 'html' => $html, 'to' => $to, 'error' => $res['error']];
    }

    if (function_exists('mail') && PHP_OS_FAMILY !== 'Windows') {
        $from = !empty($smtp['from']) ? (string) $smtp['from'] : 'Novassistek <' . $to . '>';
        $encodedSubject = '=?UTF-8?B?' . base64_encode($subject) . '?=';
        $headers = "MIME-Version: 1.0\r\n" .
            "Content-Type: text/html; charset=UTF-8\r\n" .
            "From: " . $from . "\r\n";
        $ok = @mail($to, $encodedSubject, $html, $headers);
        return ['sent' => (bool) $ok, 'html' => $html, 'to' => $to, 'error' => $ok ? null : 'Sunucu mail() gönderimi başarısız.'];
    }

    return ['sent' => false, 'html' => $html, 'to' => $to, 'error' => 'Mesaj Admin Paneli Gelen Mailler bölümüne kaydedildi.'];
}
