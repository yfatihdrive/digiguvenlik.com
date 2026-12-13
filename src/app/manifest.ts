import type { MetadataRoute } from "next";
import { SITE_CONFIG } from "@/config/site";

export const dynamic = "force-static";

export default function manifest(): MetadataRoute.Manifest {
  return {
    name: `${SITE_CONFIG.name} — ${SITE_CONFIG.slogan}`,
    short_name: SITE_CONFIG.name,
    description:
      "Akıllı ev güvenlik kameraları, Wi-Fi iç mekan kameraları, dijital ses kayıt cihazları ve GPS konum sistemleri. Ücretsiz kargo ve kapıda ödeme.",
    start_url: "/",
    display: "standalone",
    background_color: "#F5F5F5",
    theme_color: "#FF6000",
    lang: "tr",
    icons: [
      {
        src: "/novasis-icon.svg",
        sizes: "any",
        type: "image/svg+xml",
      },
      {
        src: "/novasis-logo.png",
        sizes: "680x160",
        type: "image/png",
      },
    ],
  };
}
