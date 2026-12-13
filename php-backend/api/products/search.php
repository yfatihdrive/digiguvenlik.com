<?php
declare(strict_types=1);

require_once dirname(__DIR__) . '/bootstrap.php';

$raw = novasis_str_slice(trim((string) ($_GET['q'] ?? '')), 100);
$q = novasis_normalize_tr($raw);
if ($q === '') {
    novasis_json_response(['results' => []]);
}

$tokens = array_values(array_filter(explode(' ', $q), fn($t) => $t !== ''));
$db = novasis_read_db();
$matched = [];

foreach ($db['products'] as $p) {
    $hay = novasis_normalize_tr(
        ((string) ($p['name'] ?? '')) . ' ' .
        ((string) ($p['category'] ?? '')) . ' ' .
        ((string) ($p['sku'] ?? ''))
    );
    $ok = true;
    foreach ($tokens as $t) {
        if (!str_contains($hay, $t)) {
            $ok = false;
            break;
        }
    }
    if ($ok) {
        $matched[] = [
            'id' => (int) $p['id'],
            'slug' => (string) $p['slug'],
            'name' => (string) $p['name'],
            'category' => (string) ($p['category'] ?? ''),
            'price' => (float) ($p['price'] ?? 0),
            'oldPrice' => (float) ($p['oldPrice'] ?? 0),
            'image' => (string) ($p['image'] ?? ''),
        ];
        if (count($matched) >= 8) {
            break;
        }
    }
}

novasis_json_response(['results' => $matched]);
