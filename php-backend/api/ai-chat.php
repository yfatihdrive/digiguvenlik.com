<?php
declare(strict_types=1);

require_once __DIR__ . '/bootstrap.php';

if (strtoupper((string) ($_SERVER['REQUEST_METHOD'] ?? 'GET')) !== 'POST') {
    novasis_json_response(['error' => 'Method Not Allowed'], 405);
}

$body = novasis_read_json_body();
$rawMsg = trim((string) ($body['message'] ?? ''));
$currentSlug = trim((string) ($body['currentSlug'] ?? ''));

if ($rawMsg === '') {
    novasis_json_response(['error' => 'Mesaj boş olamaz.'], 400);
}

$db = novasis_read_db();
$products = $db['products'];
$settings = $db['settings'];
$norm = novasis_normalize_tr($rawMsg);

$toCard = function (array $p): array {
    return [
        'id' => (int) $p['id'],
        'slug' => (string) $p['slug'],
        'name' => (string) $p['name'],
        'category' => (string) ($p['category'] ?? ''),
        'price' => (float) ($p['price'] ?? 0),
        'oldPrice' => (float) ($p['oldPrice'] ?? 0),
        'image' => (string) ($p['image'] ?? ''),
    ];
};

$currentProduct = null;
if ($currentSlug !== '') {
    foreach ($products as $p) {
        if (($p['slug'] ?? '') === $currentSlug) {
            $currentProduct = $p;
            break;
        }
    }
}

$wantsHandoff = (bool) preg_match('/\b(siparis|satin al|almak ist|temsilci|canli destek|musteri hizmet|yetkili|baglan|whatsapp|ara|telefon|numara|kapida odeme ile al)\b/', $norm);
$asksShipping = (bool) preg_match('/\b(kargo|teslimat|kac gun|ne zaman gelir|ucretsiz|paketleme|paket)\b/', $norm);
$asksPayment = (bool) preg_match('/\b(kapida|odeme|kredi kart|nakit|havale|eft|taksit|iban)\b/', $norm);
$asksCoupon = (bool) preg_match('/\b(kupon|indirim|kampanya|cek|kod)\b/', $norm);
$asksWarranty = (bool) preg_match('/\b(garanti|iade|degisim|bozuk|ariza|kilavuz|kurulum|nasil calisir|sim kart|operator)\b/', $norm);
$asksBestsellers = (bool) preg_match('/\b(en cok satan|populer|oner|tavsiye|en iyi|ne alayim|ucuz|uygun fiyat)\b/', $norm);
$asksPrice = (bool) preg_match('/\b(fiyat|kac tl|ne kadar|ucret)\b/', $norm);

$stopWords = array_flip([
    've', 'ile', 'icin', 'bir', 'bu', 'su', 'var', 'mi', 'mu', 'ne', 'kadar',
    'fiyat', 'fiyati', 'nedir', 'nasil', 'istiyorum', 'almak', 'siparis', 'vermek',
    'merhaba', 'selam', 'iyi', 'gunler', 'urun', 'cihaz', 'cihazi', 'kamera',
    'kamerasi', 'bilgi', 'hakkinda',
]);

$rawTokens = preg_split('/[^a-z0-9]+/', $norm) ?: [];
$tokens = array_values(array_filter($rawTokens, fn($t) => strlen($t) >= 2 && !isset($stopWords[$t])));

$matchedProducts = [];
if (count($tokens) > 0) {
    $scored = [];
    foreach ($products as $p) {
        $pName = novasis_normalize_tr((string) ($p['name'] ?? ''));
        $pCat = novasis_normalize_tr((string) ($p['category'] ?? ''));
        $hay = novasis_normalize_tr(
            ((string) ($p['name'] ?? '')) . ' ' .
            ((string) ($p['category'] ?? '')) . ' ' .
            ((string) ($p['sku'] ?? '')) . ' ' .
            ((string) ($p['shortDescription'] ?? ''))
        );
        $score = 0;
        foreach ($tokens as $tk) {
            if (str_contains($pName, $tk)) $score += 5;
            elseif (str_contains($pCat, $tk)) $score += 3;
            elseif (str_contains($hay, $tk)) $score += 1;
        }
        if (!empty($p['isBestseller']) && $score > 0) $score += 1;
        if ($score > 0) {
            $scored[] = ['p' => $p, 'score' => $score];
        }
    }
    usort($scored, fn($a, $b) => $b['score'] <=> $a['score']);
    foreach (array_slice($scored, 0, 3) as $x) {
        $matchedProducts[] = $x['p'];
    }
}

$havaleRate = (int) ($settings['havaleDiscountRate'] ?? 10);
$reply = '';
$showWhatsAppCta = false;
$cards = [];
$waPrefill = 'Merhaba, sitenizdeki WhatsApp asistanından ulaşıyorum. Konu: ' . $rawMsg;

if ($wantsHandoff) {
    $showWhatsAppCta = true;
    if ($currentProduct) {
        $priceStr = novasis_format_price($currentProduct['price']);
        $reply = 'Harika! "' . $currentProduct['name'] . '" (' . $priceStr . " TL — Ücretsiz Kargo & Kapıda Ödeme) için siparişinizi hemen oluşturabiliriz. 😊\n\nAşağıdaki butondan doğrudan **0 216 825 10 87** numaralı WhatsApp canlı müşteri temsilcimize bağlanabilir veya site üzerinden Hızlı Sipariş formunu doldurabilirsiniz.";
        $cards = [$toCard($currentProduct)];
        $waPrefill = 'Merhaba, "' . $currentProduct['name'] . '" (' . $priceStr . ' TL) ürününü sipariş vermek istiyorum. Yardımcı olur musunuz?';
    } else {
        $reply = "Memnuniyetle yardımcı olalım! 😊\n\nSipariş vermek veya canlı müşteri temsilcimizle birebir görüşmek için aşağıdaki yeşil butona tıklayarak doğrudan **0 216 825 10 87** WhatsApp hattımıza bağlanabilirsiniz. Ekibimiz size hemen dönüş yapacaktır.";
    }
} elseif (preg_match('/^(merhaba|selam|slm|iyi gunler|iyi aksamlar|gunaydin|hey|hi)\b/', $norm) && count($tokens) === 0) {
    $reply = "Merhaba! 👋 Novassistek WhatsApp Yapay Zeka Asistanına hoş geldiniz.\n\nTüm ürünlerimiz hakkında anında bilgi alabilir, fiyat sorabilir veya kapıda ödemeli sipariş oluşturabilirsiniz. Size nasıl yardımcı olabilirim?\n\n• Örn: *\"Mini Wi-Fi güvenlik kamerası fiyatı nedir?\"*\n• Örn: *\"Toplantı ve ders için uzun pil ömürlü ses kayıt cihazı var mı?\"*\n• Örn: *\"Kapıda ödeme ve kargo nasıl?\"*";
} elseif ($asksCoupon) {
    $reply = "Size özel aktif indirim kuponumuz hazır! 🎁\n\n• **Kupon Kodu:** `4Q4CGNLR` (**200 TL Anında İndirim**)\n• **Ekstra Fırsat:** Havale / EFT ile ödemelerde sepette ayrıca **%{$havaleRate} indirim** uygulanır!\n\nKuponu Hızlı Sipariş formunda veya Sepet ekranında hemen kullanabilirsiniz. Temsilcimizle indirimli sipariş oluşturmak isterseniz WhatsApp'tan bağlanabilirsiniz.";
    $showWhatsAppCta = true;
} elseif ($asksShipping || $asksPayment) {
    $reply = "Sipariş ve teslimat avantajlarımız şu şekildedir: 🚚💳\n\n• **Önce Teslim Al, Sonra Öde:** Kapıda Nakit veya Kapıda Kredi Kartı ile ödeme yapabilirsiniz.\n• **Havale / EFT Avantajı:** %{$havaleRate} anında ekstra indirim!\n• **Ücretsiz & Güvenli Kargo:** Türkiye'nin 81 iline ücretsiz kargo ve darbelere karşı özenli korunaklı ambalajla gönderim yapılır.\n• **Teslimat Süresi:** Genellikle 1–3 iş günü içinde kapınızda.\n\nSipariş vermek isterseniz hemen WhatsApp temsilcimize bağlanabilirsiniz!";
    $showWhatsAppCta = true;
} elseif ($asksWarranty) {
    if ($currentProduct) {
        $specLines = [];
        foreach (array_slice($currentProduct['specs'] ?? [], 0, 4) as $s) {
            $specLines[] = '• **' . ($s['label'] ?? '') . ':** ' . ($s['value'] ?? '');
        }
        $specText = implode("\n", $specLines);
        $reply = '"' . $currentProduct['name'] . "\" teknik ve garanti bilgileri: 🛡️\n\n{$specText}\n• **Kurulum:** Kutu içeriğinde adım adım Türkçe kullanım kılavuzu yer alır, teknik bilgi gerektirmez.\n• **Garanti & İade:** 24 Ay resmi garanti + 14 gün iade/değişim hakkı.\n\nKurulum veya sipariş için 0 216 825 10 87 WhatsApp hattımızdan canlı destek alabilirsiniz!";
        $cards = [$toCard($currentProduct)];
    } else {
        $reply = "Tüm ürünlerimiz **2 Yıl (24 Ay) Novassistek Garantili** ve **Türkçe kullanım kılavuzlu** olarak gönderilir. 🛡️\n\n• SIM kartlı cihazlarımız Turkcell, Vodafone ve Türk Telekom hatlarıyla %100 uyumludur.\n• Kurulumu birkaç dakika sürer; takıldığınız her noktada **0 216 825 10 87** WhatsApp destek hattımızdan canlı yardım alabilirsiniz.\n• 14 gün içerisinde koşulsuz iade ve değişim hakkınız vardır.";
    }
    $showWhatsAppCta = true;
} elseif ($asksBestsellers && count($matchedProducts) === 0) {
    $isCheap = str_contains($norm, 'ucuz') || str_contains($norm, 'uygun');
    if ($isCheap) {
        $sorted = $products;
        usort($sorted, fn($a, $b) => ((float) $a['price']) <=> ((float) $b['price']));
        $top = array_slice($sorted, 0, 3);
    } else {
        $top = array_slice(array_values(array_filter($products, fn($p) => !empty($p['isBestseller']))), 0, 3);
    }
    $cards = array_map($toCard, $top);
    $reply = $isCheap
        ? "En uygun fiyatlı popüler ürünlerimizden öne çıkanlar: 👇\n\nTüm ürünlerde ücretsiz kargo ve kapıda ödeme kolaylığı vardır. İncelemek veya sipariş vermek istediğiniz ürüne tıklayabilirsiniz."
        : "Müşterilerimizin en çok tercih ettiği çok satan modellerimiz: 🔥👇\n\nTümü ücretsiz kargo, kapıda nakit/kredi kartı ödeme ve 2 yıl garantilidir. Hangisi hakkında detaylı bilgi almak istersiniz?";
    $showWhatsAppCta = true;
} elseif (count($matchedProducts) > 0) {
    $cards = array_map($toCard, $matchedProducts);
    $first = $matchedProducts[0];
    $countTxt = count($matchedProducts) === 1 ? 'ürünümüzü' : (count($matchedProducts) . ' ürünümüzü');
    $priceStr = novasis_format_price($first['price']);
    $reply = "Aramanıza en uygun {$countTxt} buldum! 👇\n\nÖne çıkan **{$first['name']}** şu an indirimli **{$priceStr} TL** (Ücretsiz Kargo & Kapıda Ödeme). Ürün kartına tıklayarak detaylarını inceleyebilir veya doğrudan WhatsApp temsilcimizden sipariş verebilirsiniz.";
    $showWhatsAppCta = true;
    $waPrefill = 'Merhaba, "' . $first['name'] . '" (' . $priceStr . ' TL) ürünü hakkında bilgi almak ve sipariş vermek istiyorum.';
} elseif ($currentProduct && ($asksPrice || strlen($norm) > 3)) {
    $cards = [$toCard($currentProduct)];
    $priceStr = novasis_format_price($currentProduct['price']);
    $oldStr = novasis_format_price($currentProduct['oldPrice'] ?? $currentProduct['price']);
    $highlight = $currentProduct['highlights'][0] ?? ($currentProduct['shortDescription'] ?? '');
    $reply = "Şu an incelediğiniz **{$currentProduct['name']}** hakkında özet bilgiler:\n\n• **İndirimli Fiyat:** {$priceStr} TL (Eski fiyat: {$oldStr} TL)\n• **Havale / EFT İle:** %{$havaleRate} ekstra indirimli!\n• **Öne Çıkan Özellik:** {$highlight}\n\nSipariş vermek veya canlı temsilcimize soru sormak için aşağıdaki butondan **0 216 825 10 87** WhatsApp hattımıza bağlanabilirsiniz.";
    $showWhatsAppCta = true;
    $waPrefill = 'Merhaba, "' . $currentProduct['name'] . '" (' . $priceStr . ' TL) ürünü hakkında sorum var.';
} else {
    $top = array_slice(array_values(array_filter($products, fn($p) => !empty($p['isBestseller']))), 0, 2);
    $cards = array_map($toCard, $top);
    $reply = "Sorunuzu aldım! Size en doğru bilgiyi verebilmem için ilgilendiğiniz ürün türünü yazabilirsiniz (ör: *\"ses kayıt cihazı\"*, *\"mini wifi kamera\"*, *\"bebek izleme kamerası\"*, *\"masaüstü kamera\"* veya *\"gps konum cihazı\"*).\n\nDilerseniz doğrudan **0 216 825 10 87** numaralı WhatsApp canlı müşteri temsilcimize bağlanarak anında destek alabilirsiniz. 😊";
    $showWhatsAppCta = true;
}

novasis_json_response([
    'reply' => $reply,
    'cards' => $cards,
    'showWhatsAppCta' => $showWhatsAppCta,
    'whatsappNumber' => '902168251087',
    'whatsappDisplay' => '0 216 825 10 87',
    'waLink' => 'https://wa.me/902168251087?text=' . rawurlencode($waPrefill),
]);
