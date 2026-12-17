<?php
declare(strict_types=1);

require_once __DIR__ . '/bootstrap.php';

$feed = strtolower(trim((string) ($_GET['feed'] ?? '')));

function novasis_xml_esc($val): string {
    return htmlspecialchars((string) ($val ?? ''), ENT_XML1 | ENT_QUOTES, 'UTF-8');
}

function novasis_feed_text(string $text): string {
    $clean = trim((string) preg_replace('/\s+/', ' ', strip_tags($text)));
    $clean = preg_replace('/orijinal\s+uyumlu/iu', 'birebir uyumlu', $clean);
    $clean = preg_replace('/orijinal\s+kalite/iu', 'yüksek kalite', (string) $clean);
    return (string) $clean;
}

function novasis_abs_img(string $img): string {
    if ($img === '') return NOVASIS_SITE_URL . '/novasis-logo.png';
    if (str_starts_with($img, 'http://') || str_starts_with($img, 'https://')) return $img;
    return NOVASIS_SITE_URL . (str_starts_with($img, '/') ? $img : '/' . $img);
}

function novasis_google_cat(string $slug): string {
    if (str_contains($slug, 'ses') || str_contains($slug, 'akilli-ses')) {
        return 'Electronics > Audio > Audio Components > Voice Recorders';
    }
    if (str_contains($slug, 'gps') || str_contains($slug, 'motosiklet')) {
        return 'Electronics > GPS Tracking Devices';
    }
    return 'Cameras & Optics > Cameras > Surveillance Cameras';
}

$db = novasis_read_db();
$siteName = (string) ($db['settings']['siteName'] ?? 'Novassistek');
$legalName = (string) ($db['settings']['companyName'] ?? 'Novassis Teknoloji A.Ş.');
$slogan = (string) ($db['settings']['siteSlogan'] ?? '');

$products = array_values(array_filter(
    $db['products'],
    fn($p) => ((int) ($p['stock'] ?? 0)) > 0 && ((float) ($p['price'] ?? 0)) > 0
));

header('Content-Type: application/xml; charset=utf-8');
header('Cache-Control: public, max-age=3600');

if ($feed === 'akakce' || $feed === 'akakce.xml') {
    echo "<?xml version=\"1.0\" encoding=\"UTF-8\"?>\n<products>\n";
    foreach ($products as $p) {
        $link = NOVASIS_SITE_URL . '/urun/' . rawurlencode((string) $p['slug']) . '?utm_source=akakce&utm_medium=cpc';
        $desc = novasis_str_slice(novasis_feed_text((string) ($p['shortDescription'] ?? $p['seoDescription'] ?? $p['name'])), 2000);
        $price = number_format((float) $p['price'], 2, '.', '');
        $eft = number_format((float) round(((float) $p['price']) * 0.9), 2, '.', '');
        echo "  <product>\n"
            . "    <sku>" . novasis_xml_esc($p['sku'] ?? ('NVS-' . $p['id'])) . "</sku>\n"
            . "    <name>" . novasis_xml_esc(novasis_feed_text((string) $p['name'])) . "</name>\n"
            . "    <url>" . novasis_xml_esc($link) . "</url>\n"
            . "    <imgUrl>" . novasis_xml_esc(novasis_abs_img((string) ($p['image'] ?? ''))) . "</imgUrl>\n"
            . "    <description>" . novasis_xml_esc($desc) . "</description>\n"
            . "    <distributor>" . novasis_xml_esc($legalName) . "</distributor>\n"
            . "    <price>{$price}</price>\n"
            . "    <eftPrice>{$eft}</eftPrice>\n"
            . "    <currency>TL</currency>\n"
            . "    <quantity>" . novasis_xml_esc($p['stock']) . "</quantity>\n"
            . "    <taxIncluded>1</taxIncluded>\n"
            . "    <shipPrice>0.00</shipPrice>\n"
            . "    <deliveryTime>1</deliveryTime>\n"
            . "    <brand>" . novasis_xml_esc($siteName) . "</brand>\n"
            . "    <category>" . novasis_xml_esc($p['category'] ?? '') . "</category>\n"
            . "  </product>\n";
    }
    echo "</products>";
    exit;
}

if ($feed === 'cimri' || $feed === 'cimri.xml') {
    echo "<?xml version=\"1.0\" encoding=\"UTF-8\"?>\n<MerchantItems xmlns=\"http://www.cimri.com/schema/merchant/upload\">\n";
    foreach ($products as $p) {
        $link = NOVASIS_SITE_URL . '/urun/' . rawurlencode((string) $p['slug']) . '?utm_source=cimri&utm_medium=cpc';
        $desc = novasis_str_slice(novasis_feed_text((string) ($p['shortDescription'] ?? $p['seoDescription'] ?? $p['name'])), 2000);
        $price = number_format((float) $p['price'], 2, '.', '');
        $eft = number_format((float) round(((float) $p['price']) * 0.9), 2, '.', '');
        echo "  <MerchantItem>\n"
            . "    <merchantItemId>" . novasis_xml_esc($p['id']) . "</merchantItemId>\n"
            . "    <merchantItemCategoryId>" . novasis_xml_esc($p['categorySlug'] ?? '') . "</merchantItemCategoryId>\n"
            . "    <merchantItemCategoryName>" . novasis_xml_esc($p['category'] ?? '') . "</merchantItemCategoryName>\n"
            . "    <brand>" . novasis_xml_esc($siteName) . "</brand>\n"
            . "    <model>" . novasis_xml_esc($p['sku'] ?? ('NVS-' . $p['id'])) . "</model>\n"
            . "    <itemTitle>" . novasis_xml_esc(novasis_feed_text((string) $p['name'])) . "</itemTitle>\n"
            . "    <description>" . novasis_xml_esc($desc) . "</description>\n"
            . "    <itemUrl>" . novasis_xml_esc($link) . "</itemUrl>\n"
            . "    <imageUrl>" . novasis_xml_esc(novasis_abs_img((string) ($p['image'] ?? ''))) . "</imageUrl>\n"
            . "    <priceEft>{$eft}</priceEft>\n"
            . "    <pricePlusTax>{$price}</pricePlusTax>\n"
            . "    <currency>TRY</currency>\n"
            . "    <stockStatus>" . novasis_xml_esc($p['stock']) . "</stockStatus>\n"
            . "    <shippingFee>0.00</shippingFee>\n"
            . "    <shippingDay>1</shippingDay>\n"
            . "    <warrantyPeriod>24</warrantyPeriod>\n"
            . "  </MerchantItem>\n";
    }
    echo "</MerchantItems>";
    exit;
}

if ($feed === 'epey' || $feed === 'epey.xml') {
    echo "<?xml version=\"1.0\" encoding=\"UTF-8\"?>\n<urunler>\n";
    foreach ($products as $p) {
        $link = NOVASIS_SITE_URL . '/urun/' . rawurlencode((string) $p['slug']) . '?utm_source=epey&utm_medium=cpc';
        $price = number_format((float) $p['price'], 2, '.', '');
        echo "  <urun>\n"
            . "    <id>" . novasis_xml_esc($p['id']) . "</id>\n"
            . "    <baslik>" . novasis_xml_esc(novasis_feed_text((string) $p['name'])) . "</baslik>\n"
            . "    <marka>" . novasis_xml_esc($siteName) . "</marka>\n"
            . "    <kategori>" . novasis_xml_esc($p['category'] ?? '') . "</kategori>\n"
            . "    <fiyat>{$price}</fiyat>\n"
            . "    <paraBirimi>TRY</paraBirimi>\n"
            . "    <stok>" . novasis_xml_esc($p['stock']) . "</stok>\n"
            . "    <kargoUcreti>0.00</kargoUcreti>\n"
            . "    <url>" . novasis_xml_esc($link) . "</url>\n"
            . "    <resim>" . novasis_xml_esc(novasis_abs_img((string) ($p['image'] ?? ''))) . "</resim>\n"
            . "  </urun>\n";
    }
    echo "</urunler>";
    exit;
}

if ($feed === 'google-merchant' || $feed === 'google-merchant.xml') {
    $includeAll = isset($_GET['includeAll']) && $_GET['includeAll'] === '1';
    $merchantProducts = $includeAll
        ? $products
        : array_values(array_filter($products, fn($p) => !empty($p['googleAdsEligible'])));

    echo "<?xml version=\"1.0\" encoding=\"UTF-8\"?>\n"
        . "<rss version=\"2.0\" xmlns:g=\"http://base.google.com/ns/1.0\">\n"
        . "  <channel>\n"
        . "    <title>" . novasis_xml_esc($siteName . ' — Ürün Kataloğu') . "</title>\n"
        . "    <link>" . novasis_xml_esc(NOVASIS_SITE_URL) . "</link>\n"
        . "    <description>" . novasis_xml_esc($slogan) . "</description>\n";
    foreach ($merchantProducts as $p) {
        $title = novasis_str_slice(novasis_feed_text((string) $p['name']), 150);
        $desc = novasis_str_slice(novasis_feed_text((string) ($p['shortDescription'] ?? $p['seoDescription'] ?? $p['name'])), 4900);
        $link = NOVASIS_SITE_URL . '/urun/' . rawurlencode((string) $p['slug']) . '?utm_source=google_merchant&utm_medium=cpc';
        $img = novasis_abs_img((string) ($p['image'] ?? ''));
        $hasDisc = !empty($p['oldPrice']) && ((float) $p['oldPrice']) > ((float) $p['price']);
        $basePrice = number_format((float) ($hasDisc ? $p['oldPrice'] : $p['price']), 2, '.', '');
        $saleTag = $hasDisc ? "\n      <g:sale_price>" . number_format((float) $p['price'], 2, '.', '') . " TRY</g:sale_price>" : '';
        $addImgs = '';
        $extra = array_slice(array_values(array_filter($p['images'] ?? [], fn($x) => $x && $x !== ($p['image'] ?? ''))), 0, 9);
        foreach ($extra as $ei) {
            $addImgs .= "      <g:additional_image_link>" . novasis_xml_esc(novasis_abs_img((string) $ei)) . "</g:additional_image_link>\n";
        }
        echo "    <item>\n"
            . "      <g:id>" . novasis_xml_esc($p['id']) . "</g:id>\n"
            . "      <g:title>" . novasis_xml_esc($title) . "</g:title>\n"
            . "      <g:description>" . novasis_xml_esc($desc) . "</g:description>\n"
            . "      <g:link>" . novasis_xml_esc($link) . "</g:link>\n"
            . "      <g:image_link>" . novasis_xml_esc($img) . "</g:image_link>\n"
            . $addImgs
            . "      <g:availability>in_stock</g:availability>\n"
            . "      <g:price>{$basePrice} TRY</g:price>{$saleTag}\n"
            . "      <g:brand>" . novasis_xml_esc($siteName) . "</g:brand>\n"
            . "      <g:mpn>" . novasis_xml_esc($p['sku'] ?? ('NVS-' . $p['id'])) . "</g:mpn>\n"
            . "      <g:identifier_exists>no</g:identifier_exists>\n"
            . "      <g:condition>new</g:condition>\n"
            . "      <g:google_product_category>" . novasis_xml_esc(novasis_google_cat((string) ($p['categorySlug'] ?? ''))) . "</g:google_product_category>\n"
            . "      <g:product_type>" . novasis_xml_esc($p['category'] ?? 'Güvenlik ve Ses Sistemleri') . "</g:product_type>\n"
            . "      <g:shipping><g:country>TR</g:country><g:service>Ücretsiz Aynı Gün Kargo</g:service><g:price>0.00 TRY</g:price></g:shipping>\n"
            . "    </item>\n";
    }
    echo "  </channel>\n</rss>";
    exit;
}

http_response_code(404);
echo '<?xml version="1.0" encoding="UTF-8"?><error>Feed bulunamadı</error>';
