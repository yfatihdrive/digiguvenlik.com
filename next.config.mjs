/** @type {import('next').NextConfig} */
const nextConfig = {
  images: {
    formats: ["image/avif", "image/webp"],
    deviceSizes: [360, 480, 640, 750, 828, 1080, 1200],
    imageSizes: [64, 96, 128, 256, 384],
    remotePatterns: [
      { protocol: "https", hostname: "i.ytimg.com" },
      { protocol: "https", hostname: "img.youtube.com" },
    ],
  },
  eslint: {
    ignoreDuringBuilds: true,
  },
  typescript: {
    ignoreBuildErrors: false,
  },
  poweredByHeader: false,
  productionBrowserSourceMaps: false,
  trailingSlash: false,
  async redirects() {
    return [
      { source: "/kategori/guvenlik-kameralar", destination: "/kategori/gizli-kameralar", permanent: true },
      { source: "/kategori/anahtarlik-guvenlik-kameralar", destination: "/kategori/anahtarlik-gizli-kameralar", permanent: true },
      { source: "/kategori/kalem-guvenlik-kameralar", destination: "/kategori/kalem-gizli-kameralar", permanent: true },
      { source: "/kategori/wifi-kameralar", destination: "/kategori/wifi-gizli-kameralar", permanent: true },
      { source: "/kategori/masa-saati-guvenlik-kameralar", destination: "/kategori/masa-saati-gizli-kameralar", permanent: true },
      { source: "/kategori/duvar-saati-guvenlik-kameralar", destination: "/kategori/duvar-saati-gizli-kameralar", permanent: true },
      { source: "/kategori/kol-saati-guvenlik-kameralar", destination: "/kategori/kol-saati-gizli-kameralar", permanent: true },
      { source: "/kategori/online-wifi-kameralar", destination: "/kategori/online-wifi-gizli-kameralar", permanent: true },
      { source: "/kategori/duyma-cihazlari", destination: "/kategori/dinleme-cihazlari", permanent: true },
      { source: "/kategori/aksesuar-guvenlik-kameralar", destination: "/kategori/aksesuar-gizli-kameralar", permanent: true },
      { source: "/urun/uzaktan-ses-duyma-cihazi", destination: "/urun/uzaktan-ses-dinleme-cihazi", permanent: true },
      { source: "/urun/arac-ici-online-duyma-cihazi", destination: "/urun/arac-ici-online-dinleme-cihazi", permanent: true },
      { source: "/urun/elbiseye-takilan-duyma-cihazi", destination: "/urun/elbiseye-takilan-dinleme-cihazi", permanent: true },
      { source: "/urun/powerbank-ortam-duyma-cihazi", destination: "/urun/powerbank-ortam-dinleme-cihazi", permanent: true },
      { source: "/urun/15-gun-gizli-ses-kayit-yapan-power-bank", destination: "/urun/90-gun-gizli-ses-kayit-yapan-power-bank", permanent: true },
      { source: "/urun/15-gun-guvenlik-ses-kayit-yapan-power-bank", destination: "/urun/90-gun-gizli-ses-kayit-yapan-power-bank", permanent: true },
      { source: "/hakkimizda", destination: "/kurumsal/hakkimizda", permanent: true },
      { source: "/kvkk", destination: "/kurumsal/kvkk-veri-koruma", permanent: true },
      { source: "/gizlilik-politikasi", destination: "/kurumsal/gizlilik-politikasi", permanent: true },
      { source: "/cerez-politikasi", destination: "/kurumsal/cerez-politikasi", permanent: true },
      { source: "/mesafeli-satis-sozlesmesi", destination: "/kurumsal/mesafeli-satis", permanent: true },
      { source: "/on-bilgilendirme-formu", destination: "/kurumsal/on-bilgilendirme", permanent: true },
      { source: "/iade-ve-garanti-kosullari", destination: "/kurumsal/kullanim-sartlari", permanent: true },
      { source: "/teslimat-kosullari", destination: "/kurumsal/teslimat-kosullari", permanent: true },
      { source: "/kargo-takip", destination: "/siparis-takip", permanent: true },
    ];
  },
  async headers() {
    return [
      {
        source: "/(.*)",
        headers: [
          { key: "X-Frame-Options", value: "SAMEORIGIN" },
          { key: "X-Content-Type-Options", value: "nosniff" },
          { key: "Referrer-Policy", value: "strict-origin-when-cross-origin" },
          { key: "X-DNS-Prefetch-Control", value: "on" },
          {
            key: "Permissions-Policy",
            value: "camera=(), microphone=(), geolocation=()",
          },
          {
            key: "Strict-Transport-Security",
            value: "max-age=63072000; includeSubDomains; preload",
          },
          {
            key: "Content-Security-Policy",
            value:
              "default-src 'self'; script-src 'self' 'unsafe-inline' 'unsafe-eval' https://www.googletagmanager.com https://www.google-analytics.com https://mc.yandex.ru; style-src 'self' 'unsafe-inline'; img-src 'self' data: blob: https:; font-src 'self' data: https://fonts.gstatic.com; connect-src 'self' https://www.google-analytics.com https://region1.google-analytics.com https://www.googletagmanager.com https://mc.yandex.ru; frame-src 'self' https://www.googletagmanager.com https://www.google.com https://www.youtube.com https://www.youtube-nocookie.com; object-src 'none'; base-uri 'self'; frame-ancestors 'self';",
          },
        ],
      },
      {
        source: "/uploads/(.*)",
        headers: [
          {
            key: "Cache-Control",
            value: "public, max-age=31536000, immutable",
          },
        ],
      },
    ];
  },
};

export default nextConfig;
