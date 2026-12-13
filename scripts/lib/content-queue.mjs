import fs from "node:fs";
import path from "node:path";

const REPO_ROOT = process.cwd();
const SITE_DB_PATH = path.join(REPO_ROOT, "data", "db.json");
const BLOG_POSTS_PATH = path.join(REPO_ROOT, "data", "blog-posts.json");
const YOUTUBE_VIDEOS_PATH = path.join(REPO_ROOT, "src", "data", "youtube-videos.json");

const ROTATING_THEMES = [
  {
    slug: "ev-guvenlik-kamerasi-secim-rehberi",
    categorySlug: "wifi-gizli-kameralar",
    categoryName: "Ev Güvenlik Sistemleri",
    title: "Ev Güvenliği İçin Doğru Kamera Seçim Rehberi",
    hook: "EVİNİZİ 7/24 KORUYUN",
    statValue: "4K UHD",
    statLabel: "Gece Görüşlü Canlı Wi-Fi İzleme",
    tags: ["Hareket Algılama", "Mobil Bildirim"],
    advantages: [
      { title: "Kurulum Gerektirmeyen Akıllı İzleme", description: "Mobil uygulama üzerinden dünyanın her yerinden anlık HD görüntü izleyin." },
      { title: "Gece Görüşü ve Akıllı Uyarı", description: "Düşük ışıkta net kayıt ve hareket anında telefona anında bildirim alın." },
    ],
    steps: [
      "İhtiyaca uygun geniş açı veya gizli tasarım modelini seçin",
      "Wi-Fi bağlantısı ile mobil uygulamayı dakikalar içinde eşleştirin",
      "Hareket algılama ve bulut veya hafıza kartı kaydını aktif edin",
      "7/24 uzaktan izleme ile evinizi her an güvende tutun",
    ],
    stockQueries: ["smart home security camera", "modern living room interior", "smartphone security app"],
  },
  {
    slug: "arac-gps-takip-sistemleri-rehberi",
    categorySlug: "kablosuz-miknatisli-gps-takip",
    categoryName: "Araç GPS Takip",
    title: "Araçlarınız İçin Kesintisiz GPS Takip Rehberi",
    hook: "CANLI KONUM TAKİBİ",
    statValue: "300 Gün",
    statLabel: "Uzun Pil Ömürlü Kablosuz Takip",
    tags: ["4G LTE Konum", "Mıknatıslı Gövde"],
    advantages: [
      { title: "Saniyeler İçinde Kablosuz Montaj", description: "Güçlü neodyum mıknatıslı yapı sayesinde tesisat gerektirmeden kolayca yerleşir." },
      { title: "Geçmiş Rota ve Hız Raporları", description: "Harita üzerinde anlık konum, duraklama ve güvenli bölge ihlallerini görün." },
    ],
    steps: [
      "Kullanım süresine uygun batarya kapasiteli GPS cihazını belirleyin",
      "SIM kart kurulumunu yaparak canlı harita uygulamasını açın",
      "Güvenli bölge ve hareket alarmı bildirimlerini tanımlayın",
      "Tüm rota geçmişini telefon ve bilgisayardan kolayca izleyin",
    ],
    stockQueries: ["car gps navigation dashboard", "modern car driving highway", "fleet tracking technology"],
  },
  {
    slug: "ofis-ve-is-yeri-guvenlik-cozumleri",
    categorySlug: "online-wifi-gizli-kameralar",
    categoryName: "Ofis Güvenlik Çözümleri",
    title: "Ofis ve İş Yerleri İçin Akıllı Güvenlik Çözümleri",
    hook: "İŞ YERİ GÜVENLİĞİ",
    statValue: "7/24",
    statLabel: "Kesintisiz Uzaktan Denetim ve Kayıt",
    tags: ["Geniş Açılı Lens", "Şifreli Erişim"],
    advantages: [
      { title: "Masaüstü ve Priz Tasarımlı Modeller", description: "Çalışma ortamının estetiğini bozmadan kesintisiz güvenlik kaydı sağlar." },
      { title: "Çoklu Kullanıcı ve Arşiv Kontrolü", description: "Yetkili cihazlardan anlık izleme ve geçmiş kayıtlara hızlı erişim sunar." },
    ],
    steps: [
      "Ofis girişi, kasa veya depo alanları için uygun modeli belirleyin",
      "Elektrik kesintilerine karşı batarya destekli seçenekleri tercih edin",
      "Döngüsel kayıt özelliği ile hafıza dolma sorununu ortadan kaldırın",
      "Yüksek çözünürlüklü kayıtları mobil uygulama üzerinden yönetin",
    ],
    stockQueries: ["modern office workspace security", "cctv office monitoring", "business technology desk"],
  },
  {
    slug: "profesyonel-ses-kayit-cihazlari-rehberi",
    categorySlug: "ses-kayit-cihazlari",
    categoryName: "Ses Kayıt Cihazları",
    title: "Toplantı ve Notlar İçin Profesyonel Ses Kayıt Çözümleri",
    hook: "KRİSTAL NETLİKTE SES",
    statValue: "60+ Saat",
    statLabel: "Tek Şarjla Kesintisiz Ses Kaydı",
    tags: ["Sese Duyarlı Kayıt", "Gürültü Filtresi"],
    advantages: [
      { title: "DSP Gürültü Azaltma Teknolojisi", description: "Ortam uğultusunu filtreleyerek konuşma seslerini net biçimde kaydeder." },
      { title: "Ses Algılamalı Akıllı Kayıt", description: "Yalnızca ses varken kayıt yaparak batarya ve hafızadan tasarruf sağlar." },
    ],
    steps: [
      "Toplantı, ders veya saha kullanımı için kompakt tasarım seçin",
      "Tek tuşla hızlı kayıt başlatma özelliğini aktif hale getirin",
      "Sese duyarlı mod ile gereksiz sessiz bölümleri atlayın",
      "USB bağlantısıyla kayıtları bilgisayar veya telefona aktarın",
    ],
    stockQueries: ["audio voice recorder studio", "business meeting conference table", "digital microphone technology"],
  },
  {
    slug: "bebek-ve-bakici-guvenlik-kamerasi-rehberi",
    categorySlug: "masa-saati-gizli-kameralar",
    categoryName: "Bebek & Bakıcı Kamerası",
    title: "Bebek ve Bakıcı Takibinde Güvenilir Kamera Seçimi",
    hook: "GÖZÜNÜZ ARKADA KALMASIN",
    statValue: "Full HD",
    statLabel: "Çift Yönlü Ses ve Gece Görüşü",
    tags: ["Görünmez IR LED", "Canlı Mobil İzleme"],
    advantages: [
      { title: "Görünmez Gece Görüş Teknolojisi", description: "Karanlık odada kırmızı ışık yakmadan net görüntü kaydı sağlar." },
      { title: "Anlık Hareket ve Ses Bildirimi", description: "Oda içi hareket veya ses algılandığında telefonunuza anında uyarı gelir." },
    ],
    steps: [
      "Oda dekoruna uyumlu saat veya adaptör görünümlü model seçin",
      "Görünmez kızılötesi gece görüş desteğini kontrol edin",
      "Mobil uygulama üzerinden şifreli canlı yayın bağlantısını kurun",
      "Gün içi geçmiş kayıtları zaman çizelgesinden kolayca inceleyin",
    ],
    stockQueries: ["baby nursery room monitor", "smart home indoor camera", "peaceful bedroom night light"],
  },
  {
    slug: "gizli-kargo-ve-24-ay-garanti-guvencesi",
    categorySlug: "gizli-kameralar",
    categoryName: "Digi Güvenlik Güvencesi",
    title: "Digi Güvenlik İle Gizli Kargo ve 24 Ay Garanti Standartları",
    hook: "KURUMSAL GÜVENCE",
    statValue: "24 Ay",
    statLabel: "Resmi Faturalı Garanti & Kapalı Paket",
    tags: ["Gizli Paketleme", "Kapıda Ödeme"],
    advantages: [
      { title: "Dışarıdan Belli Olmayan Gizli Kargo", description: "Siparişleriniz sade dış ambalaj ile gizlilik ilkelerine uygun şekilde gönderilir." },
      { title: "Satış Sonrası Birebir Teknik Destek", description: "Kurulum ve kullanım aşamalarında uzman teknik ekibimiz telefonla destek sunar." },
    ],
    steps: [
      "Siparişinizi online sepet veya WhatsApp hattı üzerinden oluşturun",
      "Kapıda nakit, kredi kartı veya havale seçeneklerinden birini seçin",
      "Saat 16:00'ya kadar verilen siparişlerde aynı gün kargo avantajı yakalayın",
      "24 ay resmi garanti ve 14 gün kolay iade güvencesiyle güvenle kullanın",
    ],
    stockQueries: ["delivery package privacy box", "customer support engineer", "cyber security shield"],
  },
];

function stripHtml(html = "") {
  return String(html)
    .replace(/\[\[PRODUCT_CARD:[^\]]+\]\]/gi, " ")
    .replace(/<[^>]+>/g, " ")
    .replace(/\s+/g, " ")
    .trim();
}

function stripPrices(text = "") {
  return String(text)
    .replace(/\d[\d.,]*\s*(?:TL|₺|lira)/gi, "")
    .replace(/\s+/g, " ")
    .trim();
}

function pickStatFromProduct(product) {
  const joined = `${product.name} ${(product.highlights || []).join(" ")} ${(product.specs || [])
    .map((s) => `${s.label} ${s.value}`)
    .join(" ")}`;
  if (/4k|ultra hd/i.test(joined)) return { value: "4K UHD", label: "Ultra Net Video & Detay Kalitesi" };
  if (/300\s*gün/i.test(joined)) return { value: "300 Gün", label: "Uzun Süreli Batarya Performansı" };
  if (/90\s*gün/i.test(joined)) return { value: "90 Gün", label: "Kesintisiz Uzun Bekleme Süresi" };
  if (/60\s*gün/i.test(joined)) return { value: "60 Gün", label: "Tek Şarjla Uzun Çalışma Süresi" };
  if (/full hd|1080p/i.test(joined)) return { value: "1080P HD", label: "Net Görüntü & Geniş Açı Kayıt" };
  if (/wifi|wi-fi|4g/i.test(joined)) return { value: "7/24 Canlı", label: "Uzaktan Mobil Uygulama Kontrolü" };
  return { value: "24 Ay", label: "Resmi Garanti & Teknik Destek" };
}

function clampWords(str = "", maxLen = 90) {
  const clean = String(str || "").replace(/\s+/g, " ").trim();
  if (clean.length <= maxLen) return clean;
  const cut = clean.slice(0, maxLen);
  const lastSpace = cut.lastIndexOf(" ");
  return (lastSpace > maxLen * 0.5 ? cut.slice(0, lastSpace) : cut).replace(/[,:;.\-–—]+$/, "").trim();
}

function productToSpec(product) {
  const cleanName = stripPrices(product.name.split("—")[0].trim());
  const stat = pickStatFromProduct(product);
  const highlights = (product.highlights || []).map(stripPrices).filter(Boolean);
  const specs = (product.specs || [])
    .filter((s) => !/ürün kodu|sku/i.test(String(s.label || "")))
    .map((s) => ({
      label: stripPrices(s.label),
      value: stripPrices(s.value),
    }));

  const fourPoints = [
    clampWords(highlights[0] || `${cleanName} ile yüksek performanslı günlük güvenlik kontrolü`, 72),
    clampWords(highlights[1] || "Kompakt ve ergonomik tasarım sayesinde her ortama kolay uyum", 72),
    clampWords(highlights[2] || "Hızlı kurulum ve mobil veya bilgisayar üzerinden pratik erişim", 72),
    clampWords(highlights[3] || "24 ay garanti, kapalı gizli paket ve aynı gün kargo güvencesi", 72),
  ];

  const adv1Desc = clampWords(
    specs[0]
      ? `${specs[0].label}: ${specs[0].value}.`
      : highlights[0] || "Pratik kurulumu ve yüksek kararlılığı ile kesintisiz performans sunar.",
    105
  );
  const adv2Desc = clampWords(
    specs[1]
      ? `${specs[1].label}: ${specs[1].value}.`
      : highlights[1] || "Günlük kullanımda güvenilir kayıt ve kolay yönetim imkanı sağlar.",
    105
  );

  const tag1 = clampWords(specs[0]?.label || "Yüksek Kalite", 22);
  const tag2 = clampWords(specs[1]?.label || "24 Ay Garanti", 22);

  const siteImages = Array.from(
    new Set([product.image, ...(product.images || [])].filter(Boolean))
  );

  const shortClean = clampWords(stripPrices(product.shortDescription || ""), 105);

  return {
    key: `product:${product.slug}`,
    type: "product",
    slug: product.slug,
    categorySlug: product.categorySlug || "gizli-kameralar",
    categoryName: product.category || "Güvenlik Teknolojileri",
    title: cleanName,
    url: `https://digiguvenlik.company/urun/${product.slug}`,
    siteImages,
    stockQueries: [
      `${product.category || "security camera"} technology`,
      "modern surveillance device",
      "smart security protection",
    ],
    keywords: [
      product.slug,
      product.categorySlug,
      ...(Array.isArray(product.seoKeywords)
        ? product.seoKeywords
        : String(product.seoKeywords || "").split(",")),
    ]
      .map((k) => String(k || "").trim())
      .filter(Boolean),
    scenes: [
      {
        hook: "YENİ NESİL GÜVENLİK",
        title: cleanName,
        subtitle: shortClean || `${product.category} kategorisinde profesyonel ve pratik güvenlik çözümü.`,
        narration: `Digi Güvenlik'ten ${clampWords(cleanName, 55)}. Profesyonel güvenlik ve tam kontrol için tasarlanan yeni nesil çözüm.`,
      },
      {
        statValue: stat.value,
        statLabel: stat.label,
        tags: [tag1, tag2],
        narration: `${stat.value} performans standardıyla öne çıkıyor. ${stat.label} sayesinde her an güvenle kontrol sağlayın.`,
      },
      {
        heading: "Öne Çıkan İki Büyük Avantaj",
        cards: [
          { title: "Yüksek Teknik Performans", description: adv1Desc },
          { title: "Kolay Kurulum & Güvenilir Kayıt", description: adv2Desc },
        ],
        narration: `İki büyük avantaj sunar: Yüksek teknik performans ve tesisat gerektirmeyen pratik kurulum kolaylığı.`,
      },
      {
        heading: "4 Adımda Temel Özellikler",
        items: fourPoints,
        narration: `Dört temel özellik: ${clampWords(fourPoints[0], 45)}, ${clampWords(fourPoints[1], 45)}, ${clampWords(fourPoints[2], 45)} ve ${clampWords(fourPoints[3], 45)}.`,
      },
      {
        heading: "Digi Güvenlik Resmi Güvencesi",
        badges: [
          "24 Ay Resmi Garanti",
          "Gizli & Kapalı Kargo",
          "Kapıda Ödeme İmkanı",
          "14 Gün Kolay İade",
          "Aynı Gün Hızlı Kargo",
          "7/24 WhatsApp Destek",
        ],
        referenceText: "Tüm siparişler faturalı, kapalı gizli ambalajlı ve ücretsiz teknik kurulum rehberiyle gönderilir.",
        narration: "Yirmi dört ay resmi garanti, kapalı gizli kargo, kapıda ödeme ve yedi yirmi dört teknik destek güvencesiyle.",
      },
      {
        title: "Hemen Sipariş & Teknik Destek",
        subtitle: "Web sitemizden hemen inceleyin veya telefon ve WhatsApp hattımızdan uzman desteği alın.",
        narration: "Hemen incelemek için digiguvenlik nokta company adresini ziyaret edin veya sıfır iki yüz on altı, sekiz yüz yirmi beş, on, elli yedi numaralı hattımızdan bize ulaşın.",
      },
    ],
  };
}

function blogToSpec(post) {
  const cleanTitle = stripPrices(post.title);
  const tldr = stripPrices(post.tldrSummary || post.metaDescription || "");
  const plainBody = stripPrices(stripHtml(post.contentHtml || ""));
  const sentences = plainBody
    .split(/(?<=[.!?])\s+/)
    .map((s) => s.trim())
    .filter((s) => s.length > 25 && s.length < 160);

  const siteImages = Array.from(
    new Set(
      [
        post.featuredImage?.url,
        ...(post.images || []).map((i) => i?.url),
      ].filter(Boolean)
    )
  );

  const points = [
    sentences[0] || "Doğru cihaz seçimi kullanım alanına ve kayıt süresine göre belirlenmelidir",
    sentences[1] || "Gece görüşü, hareket algılama ve bağlantı kararlılığı verimliliği artırır",
    sentences[2] || "Yasal ve kişisel gizlilik sınırlarına uygun kurulum her zaman önceliklidir",
    sentences[3] || "Garantili ve teknik destekli ürünler uzun vadede sorunsuz kullanım sunar",
  ];

  return {
    key: `blog:${post.slug}`,
    type: "blog",
    slug: post.slug,
    categorySlug: post.categorySlug || "gizli-kameralar",
    categoryName: post.categoryName || "Güvenlik Rehberi",
    title: cleanTitle,
    url: `https://digiguvenlik.company/blog/${post.slug}`,
    siteImages,
    stockQueries: [
      `${post.primaryKeyword || "security camera"} guide`,
      "home office security technology",
      "cctv surveillance monitoring",
    ],
    keywords: [post.slug, post.categorySlug, post.primaryKeyword, ...(post.secondaryKeywords || [])].filter(Boolean),
    scenes: [
      {
        hook: "UZMAN REHBERİ",
        title: cleanTitle,
        subtitle: tldr || "Güvenlik teknolojileri seçiminde bilmeniz gereken kritik noktalar.",
        narration: `Digi Güvenlik rehberinde konumuz: ${cleanTitle}. ${tldr.slice(0, 140)}`,
      },
      {
        statValue: `${post.readingMinutes || 5} Dk`,
        statLabel: "Kapsamlı Uzman İnceleme Özeti",
        tags: [post.categoryName || "Güvenlik", "Pratik Rehber"],
        narration: `Bu rehberde ${post.categoryName || "güvenlik sistemleri"} hakkında en çok sorulan teknik detayları altmış saniyede özetliyoruz.`,
      },
      {
        heading: "Rehberden İki Temel Çıkarım",
        cards: [
          { title: "Doğru İhtiyaç Analizi", description: points[0] },
          { title: "Kesintisiz Teknoloji Seçimi", description: points[1] },
        ],
        narration: `İki kritik nokta var: İlk olarak ${points[0]}. İkinci olarak ${points[1]}.`,
      },
      {
        heading: "4 Maddelik Kontrol Listesi",
        items: points,
        narration: `Karar verirken şu dört adımı izleyin: Bir, ${points[0]}. İki, ${points[1]}. Üç, ${points[2]}. Dört, ${points[3]}.`,
      },
      {
        heading: "Digi Güvenlik Kurumsal Standartları",
        badges: [
          "24 Ay Resmi Garanti",
          "Gizli & Kapalı Kargo",
          "Kapıda Ödeme İmkanı",
          "14 Gün Kolay İade",
          "Aynı Gün Kargo",
          "Uzman Teknik Destek",
        ],
        referenceText: "Tüm rehber içerikleri ve önerilen cihazlar uzman teknik ekibimiz tarafından test edilmektedir.",
        narration: "Digi Güvenlik teknik ekibi yirmi dört ay resmi garanti, gizli kargo ve satış sonrası uzman desteğiyle yanınızda.",
      },
      {
        title: "Rehberin Tamamını Sitede Okuyun",
        subtitle: "Detaylı karşılaştırmalar ve uzman tavsiyesi için web sitemizi veya WhatsApp hattımızı kullanın.",
        narration: `Rehberin tamamını okumak ve uzmanlarımıza danışmak için digiguvenlik nokta company adresini ziyaret edin veya sıfır iki yüz on altı, sekiz yüz yirmi beş, on, elli yedi üzerinden bizimle iletişime geçin.`,
      },
    ],
  };
}

function themeToSpec(theme, dayIndex = 0) {
  return {
    key: `theme:${theme.slug}`,
    type: "theme",
    slug: theme.slug,
    categorySlug: theme.categorySlug,
    categoryName: theme.categoryName,
    title: theme.title,
    url: `https://digiguvenlik.company/kategori/${theme.categorySlug}`,
    siteImages: [],
    stockQueries: theme.stockQueries,
    keywords: [theme.categorySlug, theme.slug, "guvenlik"],
    dayIndex,
    scenes: [
      {
        hook: theme.hook,
        title: theme.title,
        subtitle: `${theme.categoryName} alanında profesyonel çözümler ve pratik kullanım ipuçları.`,
        narration: `Digi Güvenlik günlük rehberinde bugünkü konumuz: ${theme.title}.`,
      },
      {
        statValue: theme.statValue,
        statLabel: theme.statLabel,
        tags: theme.tags,
        narration: `Öne çıkan standart: ${theme.statValue}. ${theme.statLabel} ile her koşulda yüksek güvenilirlik elde edin.`,
      },
      {
        heading: "Öne Çıkan İki Avantaj",
        cards: theme.advantages,
        narration: `${theme.advantages[0].title}: ${theme.advantages[0].description} Ayrıca ${theme.advantages[1].title}: ${theme.advantages[1].description}`,
      },
      {
        heading: "4 Adımda Doğru Uygulama",
        items: theme.steps,
        narration: `Dört adımda ideal kurulum: Bir, ${theme.steps[0]}. İki, ${theme.steps[1]}. Üç, ${theme.steps[2]}. Dört, ${theme.steps[3]}.`,
      },
      {
        heading: "Digi Güvenlik Güvencesi",
        badges: [
          "24 Ay Resmi Garanti",
          "Gizli & Kapalı Kargo",
          "Kapıda Ödeme İmkanı",
          "14 Gün Kolay İade",
          "Aynı Gün Kargo",
          "7/24 Teknik Destek",
        ],
        referenceText: "Ev, ofis ve araç güvenliği çözümlerinde Türkiye geneli hızlı ve gizli teslimat.",
        narration: "Digi Güvenlik ile yirmi dört ay resmi garanti, kapalı gizli paketleme, kapıda ödeme ve yedi yirmi dört teknik destek güvencesine sahip olun.",
      },
      {
        title: "Size Özel Çözümü Keşfedin",
        subtitle: "Online sipariş ve ücretsiz danışmanlık için hemen iletişime geçin.",
        narration: "Tüm ürünleri incelemek ve size en uygun çözümü seçmek için digiguvenlik nokta company adresine girin ya da sıfır iki yüz on altı, sekiz yüz yirmi beş, on, elli yedi numaralı hattımızdan bize ulaşın.",
      },
    ],
  };
}

async function fetchBlogRssFallback() {
  try {
    const res = await fetch("https://digiguvenlik.company/blog/rss.xml", {
      signal: AbortSignal.timeout(8000),
    });
    if (!res.ok) return [];
    const xml = await res.text();
    const items = [];
    const itemMatches = xml.match(/<item>[\s\S]*?<\/item>/gi) || [];
    for (const raw of itemMatches) {
      const title = (raw.match(/<title><!\[CDATA\[([\s\S]*?)\]\]><\/title>|<title>([\s\S]*?)<\/title>/i) || [])[1] || "";
      const link = (raw.match(/<link>([\s\S]*?)<\/link>/i) || [])[1] || "";
      const desc = (raw.match(/<description><!\[CDATA\[([\s\S]*?)\]\]><\/description>|<description>([\s\S]*?)<\/description>/i) || [])[1] || "";
      const slug = link.split("/blog/")[1]?.replace(/\/+$/, "") || "";
      if (slug && title) {
        items.push({
          slug,
          title: title.trim(),
          tldrSummary: stripHtml(desc).slice(0, 140),
          categorySlug: "gizli-kameralar",
          categoryName: "Güvenlik Rehberi",
          readingMinutes: 4,
          contentHtml: desc,
          images: [],
        });
      }
    }
    return items;
  } catch {
    return [];
  }
}

export function loadYoutubeVideosStore() {
  if (!fs.existsSync(YOUTUBE_VIDEOS_PATH)) {
    return {
      updatedAt: new Date().toISOString(),
      channelId: process.env.YOUTUBE_CHANNEL_ID || "UC1gllxZhl-nhveP3txDMHJg",
      items: [],
    };
  }
  return JSON.parse(fs.readFileSync(YOUTUBE_VIDEOS_PATH, "utf8"));
}

export function saveYoutubeVideosStore(store) {
  store.updatedAt = new Date().toISOString();
  fs.mkdirSync(path.dirname(YOUTUBE_VIDEOS_PATH), { recursive: true });
  fs.writeFileSync(YOUTUBE_VIDEOS_PATH, JSON.stringify(store, null, 2), "utf8");
}

/**
 * Resolves the 365-day queue in priority order:
 * 1) Products (data/db.json)
 * 2) Blog posts (data/blog-posts.json + RSS fallback)
 * 3) Rotating 365-day theme gallery
 */
export async function selectQueueItems({ type = "auto", slug = null, limit = 1, includePublished = false }) {
  const dbData = fs.existsSync(SITE_DB_PATH)
    ? JSON.parse(fs.readFileSync(SITE_DB_PATH, "utf8"))
    : { products: [] };
  const products = dbData.products || [];

  let blogs = fs.existsSync(BLOG_POSTS_PATH)
    ? JSON.parse(fs.readFileSync(BLOG_POSTS_PATH, "utf8") || "[]")
    : [];
  if (blogs.length === 0) {
    blogs = await fetchBlogRssFallback();
  }

  const store = loadYoutubeVideosStore();
  const publishedKeys = new Set((store.items || []).map((i) => i.key));

  // If specific slug is requested
  if (slug) {
    if (type === "product" || type === "auto") {
      const p = products.find((x) => x.slug === slug);
      if (p) return [productToSpec(p)];
    }
    if (type === "blog" || type === "auto") {
      const b = blogs.find((x) => x.slug === slug);
      if (b) return [blogToSpec(b)];
    }
    if (type === "theme" || type === "auto") {
      const t = ROTATING_THEMES.find((x) => x.slug === slug);
      if (t) return [themeToSpec(t)];
    }
    throw new Error(`İstenen slug bulunamadı: ${slug} (type=${type})`);
  }

  const allCandidates = [];
  if (type === "product" || type === "auto") {
    for (const p of products) {
      allCandidates.push(productToSpec(p));
    }
  }
  if (type === "blog" || type === "auto") {
    for (const b of blogs) {
      allCandidates.push(blogToSpec(b));
    }
  }
  if (type === "theme" || type === "auto") {
    const now = new Date();
    const startOfYear = new Date(now.getFullYear(), 0, 0);
    const dayOfYear = Math.floor((now - startOfYear) / 86400000);
    for (let i = 0; i < ROTATING_THEMES.length; i++) {
      const idx = (dayOfYear + i) % ROTATING_THEMES.length;
      allCandidates.push(themeToSpec(ROTATING_THEMES[idx], dayOfYear + i));
    }
  }

  const filtered = includePublished
    ? allCandidates
    : allCandidates.filter((item) => !publishedKeys.has(item.key));

  const pool = filtered.length > 0 ? filtered : allCandidates;
  return pool.slice(0, Math.max(1, limit));
}
