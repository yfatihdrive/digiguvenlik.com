import type { Metadata, Viewport } from "next";
import "./globals.css";
import { getCategories, getSettings } from "@/lib/db";
import { SITE_CONFIG } from "@/config/site";
import { ShopProvider } from "@/context/ShopContext";
import Header from "@/components/Header";
import Footer from "@/components/Footer";
import GlobalWidgets from "@/components/GlobalWidgets";

export const viewport: Viewport = {
  themeColor: "#FF6000",
  width: "device-width",
  initialScale: 1,
};

const isStagingNoindex =
  process.env.ALLOW_INDEXING === "false" ||
  (Boolean(process.env.VERCEL_ENV) && process.env.VERCEL_ENV !== "production");

export const metadata: Metadata = {
  robots: isStagingNoindex
    ? { index: false, follow: false }
    : {
        index: true,
        follow: true,
        googleBot: {
          index: true,
          follow: true,
          "max-image-preview": "large",
          "max-snippet": -1,
          "max-video-preview": -1,
        },
      },
  verification: {
    google:
      process.env.GOOGLE_SITE_VERIFICATION ||
      "HDCYOJYBFZPcO11fkN-aiSCqyZmZT6uamxLnNTP_A1o",
    yandex: process.env.YANDEX_SITE_VERIFICATION || undefined,
    other: process.env.BING_SITE_VERIFICATION
      ? { "msvalidate.01": process.env.BING_SITE_VERIFICATION }
      : undefined,
  },
  title: {
    default: "Akıllı Güvenlik Kamerası ve GPS Sistemleri | Novassistek",
    template: "%s | Novassistek",
  },
  description:
    "Novassistek ile Wi-Fi güvenlik kameraları, dijital ses kayıt cihazları ve araç GPS takip sistemlerini keşfedin. 81 ile ücretsiz kargo ve kapıda ödeme.",
  keywords: [
    "akıllı güvenlik kamerası",
    "mini wifi güvenlik kamerası",
    "dijital ses kayıt cihazı",
    "gps takip cihazı",
    "motosiklet gps takip cihazı",
    "evcil hayvan gps takip cihazı",
    "novassistek",
  ],
  icons: {
    icon: [
      { url: "/favicon.ico", sizes: "any" },
      { url: "/novasis-icon.svg", type: "image/svg+xml" },
    ],
    shortcut: "/favicon.ico",
    apple: "/apple-touch-icon.png",
  },
  metadataBase: new URL(SITE_CONFIG.url),
  alternates: {
    canonical: SITE_CONFIG.url,
  },
  twitter: {
    card: "summary_large_image",
    title: "Akıllı Güvenlik Kamerası ve GPS Sistemleri | Novassistek",
    description:
      "Wi-Fi güvenlik kameraları, dijital ses kayıt cihazları ve GPS takip sistemleri. Ücretsiz kargo, 24 ay garanti ve kapıda ödeme imkanı.",
    images: ["/novasis-logo.png"],
  },
  openGraph: {
    type: "website",
    locale: "tr_TR",
    url: SITE_CONFIG.url,
    siteName: "Novassistek",
    title: "Akıllı Güvenlik Kamerası ve GPS Sistemleri | Novassistek",
    description:
      "Ev ve ofis güvenliği için Wi-Fi kameralar, toplantı ve ders kayıtları için dijital ses kaydediciler ve GPS konum çözümleri.",
    images: [
      {
        url: "/novasis-logo.png",
        width: 680,
        height: 160,
        alt: "Novassistek Logo",
      },
    ],
  },
};

export default function RootLayout({
  children,
}: {
  children: React.ReactNode;
}) {
  const settings = getSettings();
  const categories = getCategories();

  const orgJsonLd = {
    "@context": "https://schema.org",
    "@graph": [
      {
        "@type": ["Organization", "ElectronicsStore"],
        name: settings.companyName,
        alternateName: settings.siteName,
        url: SITE_CONFIG.url,
        logo: `${SITE_CONFIG.url}/novasis-logo.png`,
        image: `${SITE_CONFIG.url}/novasis-logo.png`,
        telephone: settings.phone,
        email: settings.email,
        priceRange: "₺₺",
        sameAs: [
          "https://www.instagram.com/novassistek",
          "https://www.facebook.com/novassistek/",
          "https://www.tiktok.com/@novassistek",
          "https://www.youtube.com/@novassistek",
        ],
        address: {
          "@type": "PostalAddress",
          streetAddress: "Sultan Orhan, İlyasbey Cd. No:21/C",
          addressLocality: "Gebze",
          addressRegion: "Kocaeli",
          postalCode: "41400",
          addressCountry: "TR",
        },
      },
      {
        "@type": "WebSite",
        name: settings.siteName,
        url: SITE_CONFIG.url,
        inLanguage: "tr-TR",
        potentialAction: {
          "@type": "SearchAction",
          target: {
            "@type": "EntryPoint",
            urlTemplate: `${SITE_CONFIG.url}/urunler?q={search_term_string}`,
          },
          "query-input": "required name=search_term_string",
        },
      },
    ],
  };

  return (
    <html lang="tr">
      <head>
        <link
          rel="preload"
          href="/fonts/inter-latin.woff2"
          as="font"
          type="font/woff2"
          crossOrigin="anonymous"
        />
        <link
          rel="preload"
          href="/fonts/inter-latin-ext.woff2"
          as="font"
          type="font/woff2"
          crossOrigin="anonymous"
        />
        <script
          dangerouslySetInnerHTML={{
            __html: `window.dataLayer = window.dataLayer || [];
function gtag(){dataLayer.push(arguments);}
gtag('consent', 'default', {
  ad_storage: 'denied',
  analytics_storage: 'denied',
  ad_user_data: 'denied',
  ad_personalization: 'denied',
  functionality_storage: 'granted',
  security_storage: 'granted',
  wait_for_update: 500
});
gtag('js', new Date());
gtag('config', 'AW-18418933350');`,
          }}
        />
        <script
          async
          src="https://www.googletagmanager.com/gtm.js?id=GTM-M6S9W9KK"
        />
        <script
          async
          src="https://www.googletagmanager.com/gtm.js?id=AW-18418933350"
        />
      </head>
      <body
        className="flex min-h-screen flex-col bg-[#F5F5F5] text-[16px] leading-[1.45] font-normal text-[#484848] antialiased"
      >
        <script
          type="application/ld+json"
          dangerouslySetInnerHTML={{
            __html: JSON.stringify(orgJsonLd).replace(/</g, "\\u003c"),
          }}
        />
        <a
          href="#main-content"
          className="sr-only focus:not-sr-only focus:fixed focus:top-3 focus:left-3 focus:z-[200] focus:rounded-xl focus:bg-[#FF6000] focus:px-4 focus:py-2.5 focus:text-[15px] focus:font-bold focus:text-white focus:shadow-lg"
        >
          Ana İçeriğe Geç
        </a>
        <ShopProvider>
          <Header settings={settings} categories={categories} />
          <main id="main-content" tabIndex={-1} className="flex-1 outline-none">
            {children}
          </main>
          <Footer settings={settings} categories={categories} />
          <GlobalWidgets settings={settings} />
        </ShopProvider>
      </body>
    </html>
  );
}
