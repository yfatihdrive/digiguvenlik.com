# -*- coding: utf-8 -*-
"""
Yalnızca ürünün kendi görsellerini kullanarak ~60 saniyelik özgün Türkçe sesli, alt yazılı
ve ürün bazlı stilize arka planlı 720x1280 YouTube Shorts / Galeri tanıtım videosu üretir.
"""

import asyncio
import hashlib
import json
import math
import re
import subprocess
from pathlib import Path
from typing import Any, Dict, List, Tuple
from PIL import Image, ImageDraw, ImageFont
import edge_tts

import config

SHOWCASE_W = 640
SHOWCASE_H = 760
SHOWCASE_X = 40
SHOWCASE_Y = 185

STUDIO_PALETTES = [
    # (top_bg, bottom_bg, accent_rgb)
    ((10, 18, 36), (18, 34, 64), (255, 102, 0)),     # navy / orange
    ((13, 24, 33), (20, 44, 58), (0, 200, 235)),     # slate / cyan
    ((22, 20, 24), (42, 34, 28), (245, 170, 35)),    # charcoal / amber
    ((16, 18, 42), (24, 42, 48), (16, 205, 130)),    # indigo / emerald
]

YT_VOICE_SCHEMA = {
    "type": "object",
    "properties": {
        "sentences": {"type": "array", "items": {"type": "string"}},
    },
    "required": ["sentences"],
}


def _find_bold_font() -> str:
    candidates = [
        r"C:\Windows\Fonts\segoeuib.ttf",
        r"C:\Windows\Fonts\arialbd.ttf",
        "/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf",
        "/usr/share/fonts/truetype/liberation/LiberationSans-Bold.ttf",
        "/usr/share/fonts/truetype/noto/NotoSans-Bold.ttf",
    ]
    for c in candidates:
        if Path(c).exists():
            return c
    raise FileNotFoundError("Türkçe destekli kalın font bulunamadı.")


FONT_BOLD = _find_bold_font()


def _clean_spoken_sentence(text: str) -> str:
    clean = re.sub(r"\s+", " ", (text or "")).strip()
    if clean and clean[-1] not in ".!?":
        clean += "."
    return clean


def adapt_blog_post_for_video(post: Dict[str, Any]) -> Dict[str, Any]:
    """Blog yazısını mevcut video/kapak/metadata üreticisinin beklediği yapıya uyarlar."""
    html = post.get("contentHtml") or ""
    h2s = [
        re.sub(r"\s+", " ", re.sub(r"<[^>]+>", " ", h)).strip()
        for h in re.findall(r"<h2[^>]*>(.*?)</h2>", html, flags=re.S | re.I)
    ]
    h2s = [h for h in h2s if h]

    imgs = [im["url"] for im in (post.get("images") or []) if isinstance(im, dict) and im.get("url")]
    if not imgs and isinstance(post.get("featuredImage"), dict) and post["featuredImage"].get("url"):
        imgs = [post["featuredImage"]["url"]]

    tldr = (post.get("tldrSummary") or post.get("metaDescription") or "").strip()
    kws = [post.get("primaryKeyword", "")] + list(post.get("secondaryKeywords") or [])
    kws = [k.strip() for k in kws if k and k.strip()]

    return {
        "is_blog": True,
        "id": 0,
        "slug": post["slug"],
        "name": post["title"],
        "category": post.get("categoryName") or "Teknik Rehber",
        "categorySlug": post.get("categorySlug") or "blog",
        "image": imgs[0] if imgs else "",
        "images": imgs,
        "shortDescription": tldr,
        "highlights": h2s[:5] + ([tldr] if tldr else []),
        "specs": [{"label": f"Bölüm {i + 1}", "value": h} for i, h in enumerate(h2s[:6])],
        "faqs": post.get("faqs") or [],
        "seoKeywords": ", ".join(kws),
        "blog_url": f"{config.SITE_URL}/blog/{post['slug']}",
    }


def _build_fallback_voice_script(product: Dict[str, Any]) -> List[str]:
    """Gemini/OpenRouter erişilemezse sitedeki cümleleri kopyalamadan ~55-58 sn'lik fiyatsız özgün 11 cümle üretir."""
    name = product["name"].split("—")[0].strip()
    cat = product.get("category", "Güvenlik Çözümleri").strip()
    specs = [s for s in product.get("specs", []) if s.get("label") and s.get("value")]

    if product.get("is_blog"):
        sentences = [
            f"Digi Güvenlik teknik rehberine hoş geldiniz; bugün {name} konusunu adım adım inceliyoruz.",
            f"{cat} kategorisinde doğru ürünü seçerken dikkat etmeniz gereken temel mühendislik kriterlerini özetliyoruz.",
        ]
        for s in specs[:5]:
            sentences.append(f"Rehberimizde öne çıkan başlık: {s['value']}.")
        while len(sentences) < 7:
            sentences.append("Kullanım senaryosuna göre pil ömrü, bağlantı kararlılığı ve kurulum kolaylığı birlikte değerlendirilmelidir.")
        sentences.extend([
            "Karşılaştırma tablosu ve uzman tavsiyelerinin tamamı Digi Güvenlik blog sayfasında sizi bekliyor.",
            "Tüm cihazlarımız yirmi dört ay resmi garanti, gizli paketleme ve ücretsiz kargo ile gönderilir.",
            "Kapıda ödeme avantajıyla modelleri incelemek için digiguvenlik nokta company adresini ziyaret edebilirsiniz.",
        ])
        return [_clean_spoken_sentence(s) for s in sentences[:12]]

    sentences = [
        f"Digi Güvenlik incelemesine hoş geldiniz; bugün {name} modelini tüm detaylarıyla ele alıyoruz.",
        f"{cat} alanında pratik kullanım ve yüksek güvenilirlik arayanlar için özel olarak hazırlanmıştır.",
    ]
    for s in specs[:5]:
        lbl = s["label"].strip()
        val = s["value"].strip()
        sentences.append(f"Teknik donanım tarafında {lbl} özelliği {val} seviyesinde kararlı performans sunar.")

    while len(sentences) < 7:
        sentences.append("Kompakt yapısı sayesinde günlük ortamlara zahmetsizce uyum sağlar ve dikkat çekmez.")

    sentences.extend([
        "Türkçe yönlendirme kılavuzuyla kurulum süreci birkaç dakika içinde kolayca tamamlanır.",
        "Ev, ofis ve saha kullanımlarında kesintisiz takip avantajı elde etmenize yardımcı olur.",
        "Yirmi dört ay resmi garanti, gizli paketleme ve ücretsiz kargo güvencesiyle güvenle sipariş verebilirsiniz.",
        "Kapıda ödeme kolaylığı ve kurulum desteği için hemen digiguvenlik nokta company üzerinden inceleyebilirsiniz.",
    ])
    return [_clean_spoken_sentence(s) for s in sentences[:12]]


def build_voice_script(product: Dict[str, Any]) -> List[str]:
    """Gemini ile siteden kopya çekmeden ve fiyat belirtmeden ~55-59 sn'lik 10-12 cümlelik Türkçe seslendirme üretir."""
    name = product["name"].split("—")[0].strip()
    cat = product.get("category", "Güvenlik Çözümleri").strip()
    specs_txt = "; ".join(f"{s.get('label')}: {s.get('value')}" for s in product.get("specs", [])[:8])
    ref_notes = "; ".join(product.get("highlights", [])[:5])
    faq_topics = "; ".join(f.get("question", "") for f in product.get("faqs", [])[:2])

    if config.USE_OPENROUTER or config.GEMINI_API_KEY:
        try:
            if product.get("is_blog"):
                prompt = (
                    f"Sen Digi Güvenlik markasının YouTube eğitici rehber video metni yazarısın.\n"
                    f"Aşağıdaki blog rehberini 55 ile 59 saniye arasında akıcı Türkçe ile özetleyen, izleyiciye pratik seçim bilgisi veren ve siteye yönlendiren bir seslendirme metni yaz.\n"
                    f"ÇOK ÖNEMLİ KURALLAR:\n"
                    f"1. Makale özetini ASLA kelimesi kelimesine kopyalama; sadece ana başlıklardan ilham alarak %100 ÖZGÜN yeni cümleler kur.\n"
                    f"2. ASLA fiyat, TL tutarı veya indirim rakamı söyleme.\n"
                    f"3. Tam olarak 10 veya 11 cümleden oluşan JSON dizi üret (\"sentences\": [...]); toplam kelime sayısı yaklaşık 115 ile 135 kelime aralığında olsun.\n"
                    f"4. Doğal Türkçe konuşma dili kullan; emoji veya yabancı marka adı koyma.\n"
                    f"5. Son cümlede rehberin tamamının Digi Güvenlik blogunda yer aldığını ve 24 ay garanti, gizli kargo ve kapıda ödeme ile sipariş verilebileceğini vurgula.\n\n"
                    f"Rehber Başlığı: {name}\n"
                    f"Kategori: {cat}\n"
                    f"Ana Bölümler: {specs_txt}\n"
                    f"Özet Fikir (kopyalama, özgün anlat): {ref_notes}\n"
                    f"SSS Konuları: {faq_topics}\n"
                )
            else:
                prompt = (
                    f"Sen Digi Güvenlik markasının YouTube video metni yazarısın.\n"
                    f"Aşağıdaki ürünü 55 ile 59 saniye arasında akıcı Türkçe ile tanıtan, izleyicide merak uyandıran ve güven veren bir seslendirme metni yaz.\n"
                    f"ÇOK ÖNEMLİ KURALLAR:\n"
                    f"1. Sitedeki açıklama veya maddeleri ASLA kelimesi kelimesine kopyalama; sadece teknik verilerden ve konulardan ilham alarak %100 ÖZGÜN yeni cümleler kur.\n"
                    f"2. ASLA ürün fiyatı, TL tutarı, rakamla ücret veya indirim tutarı söyleme; yalnızca teknik özelliklere, kullanım kolaylığına ve güven unsurlarına odaklan.\n"
                    f"3. Tam olarak 10 veya 11 cümleden oluşan JSON dizi üret (\"sentences\": [...]); toplam kelime sayısı yaklaşık 115 ile 135 kelime aralığında olsun.\n"
                    f"4. Hiçbir yabancı marka adı, emoji veya parantez içi teknik kısaltma karmaşası koyma; seslendirmeye uygun doğal Türkçe konuşma dili kullan.\n"
                    f"5. Son cümlede 24 ay garanti, ücretsiz gizli kargo ve kapıda ödeme imkanıyla Digi Güvenlik sitemizden sipariş verilebileceğini vurgula.\n\n"
                    f"Ürün: {name}\n"
                    f"Kategori: {cat}\n"
                    f"Teknik Veriler: {specs_txt}\n"
                    f"İlham Alınacak Noktalar (kopyalama, özgün anlat): {ref_notes}\n"
                    f"Müşteri Sorusu Başlıkları: {faq_topics}\n"
                )
            if config.USE_OPENROUTER:
                data = config.generate_json_via_openrouter(prompt) or {}
                raw_sents = [
                    _clean_spoken_sentence(str(s))
                    for s in data.get("sentences", [])
                    if str(s).strip()
                ]
                if 8 <= len(raw_sents) <= 14:
                    joined = " ".join(raw_sents)
                    if not _has_copied_sentences(joined, product) and not re.search(r"\b(?:tl|lira)\b", joined, re.I):
                        return raw_sents[:12]
            else:
                from google import genai
                client = genai.Client(api_key=config.GEMINI_API_KEY)
                for model_name in config.GEMINI_TEXT_MODELS:
                    try:
                        inter = client.interactions.create(
                            model=model_name,
                            input=prompt,
                            response_format={
                                "type": "text",
                                "mime_type": "application/json",
                                "schema": YT_VOICE_SCHEMA,
                            },
                        )
                        data = json.loads(inter.output_text or "{}")
                        raw_sents = [
                            _clean_spoken_sentence(str(s))
                            for s in data.get("sentences", [])
                            if str(s).strip()
                        ]
                        if 8 <= len(raw_sents) <= 14:
                            joined = " ".join(raw_sents)
                            if not _has_copied_sentences(joined, product) and not re.search(r"\b(?:tl|lira)\b", joined, re.I):
                                return raw_sents[:12]
                    except Exception as exc:
                        print(f"  [Gemini Ses Metni uyarısı - {model_name}]: {type(exc).__name__}")
        except Exception:
            pass

    return _build_fallback_voice_script(product)


def _probe_audio_duration(mp3_path: Path) -> float:
    res = subprocess.run(
        [config.FFMPEG_BIN, "-i", str(mp3_path)],
        capture_output=True,
        text=True,
    )
    m = re.search(r"Duration:\s*(\d+):(\d+):(\d+(?:\.\d+)?)", res.stderr or "")
    if not m:
        return 4.5
    h, mn, sec = int(m.group(1)), int(m.group(2)), float(m.group(3))
    return h * 3600 + mn * 60 + sec


async def _synth_parts_async(sentences: List[str], work_dir: Path, rate: str) -> List[Path]:
    parts: List[Path] = []
    for idx, text in enumerate(sentences):
        out = work_dir / f"voice_{idx}.mp3"
        comm = edge_tts.Communicate(text, config.TTS_VOICE, rate=rate)
        await comm.save(str(out))
        parts.append(out)
    return parts


def synthesize_voice_and_subtitles(
    sentences: List[str], work_dir: Path
) -> Tuple[Path, List[Tuple[float, float, str]], float]:
    """Her cümleyi seslendirir, birleştirir ve 54.0 - 60.0 saniye YouTube süresine oturtur."""
    work_dir.mkdir(parents=True, exist_ok=True)
    parts = asyncio.run(_synth_parts_async(sentences, work_dir, "+6%"))
    durations = [_probe_audio_duration(p) for p in parts]
    raw_total = sum(durations)

    if raw_total < 50.0:
        parts = asyncio.run(_synth_parts_async(sentences, work_dir, "-6%"))
        durations = [_probe_audio_duration(p) for p in parts]
        raw_total = sum(durations)
    elif raw_total > 59.5:
        parts = asyncio.run(_synth_parts_async(sentences, work_dir, "+18%"))
        durations = [_probe_audio_duration(p) for p in parts]
        raw_total = sum(durations)

    concat_list = work_dir / "concat.txt"
    concat_list.write_text(
        "\n".join(f"file '{p.as_posix()}'" for p in parts), encoding="utf-8"
    )
    merged_audio = work_dir / "voice_merged.mp3"
    subprocess.run(
        [
            config.FFMPEG_BIN, "-y",
            "-f", "concat", "-safe", "0",
            "-i", str(concat_list),
            "-c:a", "libmp3lame", "-b:a", "128k",
            str(merged_audio),
        ],
        check=True,
        capture_output=True,
    )

    timings: List[Tuple[float, float, str]] = []
    cursor = 0.0
    for txt, dur in zip(sentences, durations):
        timings.append((cursor, cursor + dur, txt))
        cursor += dur

    total_dur = min(60.0, max(54.0, cursor + 0.4))
    timings[-1] = (timings[-1][0], total_dur, timings[-1][2])
    return merged_audio, timings, total_dur


def _load_product_images(
    product: Dict[str, Any],
    box_w: int = SHOWCASE_W,
    box_h: int = SHOWCASE_H,
) -> List[Image.Image]:
    """Ürünün kendi görsellerini yükleyip hedef vitrin tuvaline temiz şekilde yerleştirir."""
    rel_paths = product.get("images") or [product["image"]]
    imgs: List[Image.Image] = []
    for rel in rel_paths:
        fp = config.PUBLIC_DIR / rel.lstrip("/")
        if fp.exists():
            with Image.open(fp) as raw:
                rgb = raw.convert("RGB")
                canvas = Image.new("RGB", (box_w, box_h), (255, 255, 255))
                pad = 20
                ratio = min((box_w - 2 * pad) / rgb.width, (box_h - 2 * pad) / rgb.height)
                nw = max(1, int(round(rgb.width * ratio)))
                nh = max(1, int(round(rgb.height * ratio)))
                resized = rgb.resize((nw, nh), Image.Resampling.LANCZOS)
                canvas.paste(resized, ((box_w - nw) // 2, (box_h - nh) // 2))
                imgs.append(canvas)
    if not imgs:
        raise FileNotFoundError(f"Ürün görseli bulunamadı: {product['slug']}")
    return imgs


def _ken_burns_crop(slide: Image.Image, zoom: float, pan_norm: float) -> Image.Image:
    """Slayt üzerinde yumuşak zoom ve hafif yatay kaydırma uygular."""
    if zoom <= 1.001 and abs(pan_norm) < 0.001:
        return slide
    w, h = slide.size
    nw = max(w, int(round(w * zoom)))
    nh = max(h, int(round(h * zoom)))
    up = slide.resize((nw, nh), Image.Resampling.BILINEAR)
    extra_x = max(0, nw - w)
    x0 = int(round((extra_x / 2) + pan_norm * (extra_x / 2)))
    x0 = max(0, min(extra_x, x0))
    y0 = (nh - h) // 2
    return up.crop((x0, y0, x0 + w, y0 + h))


def _rounded_card_mask(w: int, h: int, radius: int) -> Image.Image:
    mask = Image.new("L", (w, h), 0)
    d = ImageDraw.Draw(mask)
    d.rounded_rectangle([0, 0, w - 1, h - 1], radius=radius, fill=255)
    return mask


def _wrap_text(d: ImageDraw.ImageDraw, text: str, font, max_w: int, max_lines: int) -> List[str]:
    words = text.split()
    lines: List[str] = []
    cur = ""
    for w in words:
        cand = f"{cur} {w}".strip()
        if d.textbbox((0, 0), cand, font=font)[2] <= max_w or not cur:
            cur = cand
        else:
            lines.append(cur)
            cur = w
    if cur:
        lines.append(cur)
    return lines[:max_lines]


def _make_gradient_bg(w: int, h: int, slug: str) -> Tuple[Image.Image, Tuple[int, int, int]]:
    digest = hashlib.md5(slug.encode("utf-8")).digest()
    top_c, bot_c, accent = STUDIO_PALETTES[digest[0] % len(STUDIO_PALETTES)]
    bg = Image.new("RGB", (w, h), top_c)
    px = bg.load()
    for y in range(h):
        t = y / max(1, h - 1)
        r = int(top_c[0] * (1 - t) + bot_c[0] * t)
        g = int(top_c[1] * (1 - t) + bot_c[1] * t)
        b = int(top_c[2] * (1 - t) + bot_c[2] * t)
        for x in range(w):
            px[x, y] = (r, g, b)
    return bg, accent


def _tr_upper(text: str) -> str:
    """Türkçe karakter kurallarına uygun büyük harfe çevirir (i->İ, ı->I)."""
    trans = str.maketrans({"i": "İ", "ı": "I", "ğ": "Ğ", "ü": "Ü", "ş": "Ş", "ö": "Ö", "ç": "Ç"})
    return (text or "").translate(trans).upper()


def build_cover_image(
    product: Dict[str, Any],
    format_type: str = "9:16",
    out_jpg: Path | None = None,
) -> Image.Image:
    """Tüm platformlar (YouTube, Instagram, Facebook, TikTok) için ürün fotoğraflı ve büyük harfli kapak üretir."""
    name_upper = _tr_upper(product["name"].split("—")[0].strip())
    cat_upper = _tr_upper(product.get("category", "GÜVENLİK ÇÖZÜMLERİ").strip())
    strip_colors = [
        (255, 96, 0),    # #FF6000
        (41, 182, 246),  # #29B6F6
        (126, 87, 194),  # #7E57C2
        (67, 160, 71),   # #43A047
        (255, 152, 0),   # #FF9800
    ]

    if format_type == "16:9":
        w, h = config.VIDEO_16X9_W, config.VIDEO_16X9_H
        img = Image.new("RGB", (w, h), (255, 255, 255))
        d = ImageDraw.Draw(img)

        # Üst 5 renkli ince şerit
        seg_w = w / len(strip_colors)
        for i, col in enumerate(strip_colors):
            d.rectangle([int(round(i * seg_w)), 0, int(round((i + 1) * seg_w)), 12], fill=col)

        # Sol net ürün görseli (580x620)
        prod_slide = _load_product_images(product, 580, 620)[0]
        img.paste(prod_slide, (36, 56))

        # Sağ üst güven rozeti
        rx, rw = 640, 596
        trust_font = ImageFont.truetype(FONT_BOLD, 18)
        trust_txt = "DİGİ GÜVENLİK  •  %100 ORİJİNAL  •  24 AY GARANTİLİ"
        tb = d.textbbox((0, 0), trust_txt, font=trust_font)
        d.rounded_rectangle([rx, 56, rx + rw, 102], radius=23, fill=(255, 248, 238), outline=(232, 198, 150), width=2)
        d.text((rx + (rw - (tb[2] - tb[0])) / 2 - tb[0], 79 - (tb[3] - tb[1]) / 2 - tb[1]), trust_txt, font=trust_font, fill=(175, 82, 0))

        # Sağ koyu lacivert ürün adı kartı
        card_top, card_bot = 128, 668
        d.rounded_rectangle([rx, card_top, rx + rw, card_bot], radius=28, fill=(14, 23, 41), outline=(255, 96, 0), width=4)

        # Turuncu kategori etiketi
        cat_font = ImageFont.truetype(FONT_BOLD, 20)
        cb = d.textbbox((0, 0), cat_upper, font=cat_font)
        cw = min(rw - 60, (cb[2] - cb[0]) + 54)
        cx0 = rx + (rw - cw) // 2
        d.rounded_rectangle([cx0, card_top + 38, cx0 + cw, card_top + 82], radius=22, fill=(255, 96, 0))
        d.text((rx + (rw - (cb[2] - cb[0])) / 2 - cb[0], card_top + 60 - (cb[3] - cb[1]) / 2 - cb[1]), cat_upper, font=cat_font, fill=(255, 255, 255))

        # Büyük harfli beyaz ürün adı (otomatik boyutlama)
        chosen_font = ImageFont.truetype(FONT_BOLD, 34)
        chosen_lines = _wrap_text(d, name_upper, chosen_font, rw - 56, 4)
        for fs in (46, 42, 38, 34, 30):
            f_cand = ImageFont.truetype(FONT_BOLD, fs)
            lines = _wrap_text(d, name_upper, f_cand, rw - 56, 4)
            if len(" ".join(lines)) >= len(name_upper) * 0.9:
                chosen_font, chosen_lines = f_cand, lines
                break
        lhs = [d.textbbox((0, 0), ln, font=chosen_font)[3] - d.textbbox((0, 0), ln, font=chosen_font)[1] for ln in chosen_lines]
        block_h = sum(lhs) + 14 * max(0, len(chosen_lines) - 1)
        ty = (card_top + 100 + card_bot - 68 - block_h) / 2
        for ln, lh in zip(chosen_lines, lhs):
            lb = d.textbbox((0, 0), ln, font=chosen_font)
            d.text((rx + (rw - (lb[2] - lb[0])) / 2 - lb[0], ty - lb[1]), ln, font=chosen_font, fill=(255, 255, 255))
            ty += lh + 14

        sub_font = ImageFont.truetype(FONT_BOLD, 18)
        sub_txt = "ÜCRETSİZ & GİZLİ KARGO  •  KAPIDA ÖDEME"
        sb = d.textbbox((0, 0), sub_txt, font=sub_font)
        d.text((rx + (rw - (sb[2] - sb[0])) / 2 - sb[0], card_bot - 48 - sb[1]), sub_txt, font=sub_font, fill=(255, 178, 102))
    else:
        w, h = config.VIDEO_W, config.VIDEO_H
        img = Image.new("RGB", (w, h), (255, 255, 255))
        d = ImageDraw.Draw(img)

        # Üst 5 renkli ince şerit
        seg_w = w / len(strip_colors)
        for i, col in enumerate(strip_colors):
            d.rectangle([int(round(i * seg_w)), 0, int(round((i + 1) * seg_w)), 14], fill=col)

        # Üst güven rozeti
        trust_font = ImageFont.truetype(FONT_BOLD, 20)
        trust_txt = "DİGİ GÜVENLİK  •  %100 ORİJİNAL  •  24 AY GARANTİLİ"
        tb = d.textbbox((0, 0), trust_txt, font=trust_font)
        pw = w - 64
        d.rounded_rectangle([32, 34, 32 + pw, 86], radius=26, fill=(255, 248, 238), outline=(232, 198, 150), width=2)
        d.text(((w - (tb[2] - tb[0])) / 2 - tb[0], 60 - (tb[3] - tb[1]) / 2 - tb[1]), trust_txt, font=trust_font, fill=(175, 82, 0))

        # Orta büyük ürün görseli (648x750)
        prod_slide = _load_product_images(product, 648, 750)[0]
        img.paste(prod_slide, ((w - 648) // 2, 118))

        # Alt koyu lacivert ürün adı kartı
        cx0, cy0, cx1, cy1 = 34, 906, w - 34, 1236
        cw_card = cx1 - cx0
        d.rounded_rectangle([cx0, cy0, cx1, cy1], radius=28, fill=(14, 23, 41), outline=(255, 96, 0), width=4)

        cat_font = ImageFont.truetype(FONT_BOLD, 21)
        cb = d.textbbox((0, 0), cat_upper, font=cat_font)
        cat_w = min(cw_card - 60, (cb[2] - cb[0]) + 56)
        cat_x0 = (w - cat_w) // 2
        d.rounded_rectangle([cat_x0, cy0 + 28, cat_x0 + cat_w, cy0 + 72], radius=22, fill=(255, 96, 0))
        d.text(((w - (cb[2] - cb[0])) / 2 - cb[0], cy0 + 50 - (cb[3] - cb[1]) / 2 - cb[1]), cat_upper, font=cat_font, fill=(255, 255, 255))

        chosen_font = ImageFont.truetype(FONT_BOLD, 34)
        chosen_lines = _wrap_text(d, name_upper, chosen_font, cw_card - 52, 4)
        for fs in (46, 42, 38, 34, 30):
            f_cand = ImageFont.truetype(FONT_BOLD, fs)
            lines = _wrap_text(d, name_upper, f_cand, cw_card - 52, 4)
            if len(" ".join(lines)) >= len(name_upper) * 0.9:
                chosen_font, chosen_lines = f_cand, lines
                break
        lhs = [d.textbbox((0, 0), ln, font=chosen_font)[3] - d.textbbox((0, 0), ln, font=chosen_font)[1] for ln in chosen_lines]
        block_h = sum(lhs) + 14 * max(0, len(chosen_lines) - 1)
        ty = (cy0 + 88 + cy1 - 24 - block_h) / 2
        for ln, lh in zip(chosen_lines, lhs):
            lb = d.textbbox((0, 0), ln, font=chosen_font)
            d.text(((w - (lb[2] - lb[0])) / 2 - lb[0], ty - lb[1]), ln, font=chosen_font, fill=(255, 255, 255))
            ty += lh + 14

    if out_jpg is not None:
        out_jpg.parent.mkdir(parents=True, exist_ok=True)
        img.save(out_jpg, format="JPEG", quality=93, optimize=True)
    return img


def _build_studio_backdrop(product: Dict[str, Any]) -> Tuple[Image.Image, Tuple[int, int, int]]:
    """9:16 (720x1280) stilize koyu stüdyo degrade arka planı ve vitrin çerçevesi üretir."""
    slug = product.get("slug", "product")
    bg, accent = _make_gradient_bg(config.VIDEO_W, config.VIDEO_H, slug)

    rgba = bg.convert("RGBA")
    overlay = Image.new("RGBA", rgba.size, (0, 0, 0, 0))
    d = ImageDraw.Draw(overlay)

    pill_font = ImageFont.truetype(FONT_BOLD, 20)
    pill_txt = "DİGİ GÜVENLİK • ÜRÜN İNCELEME"
    pb = d.textbbox((0, 0), pill_txt, font=pill_font)
    pw = pb[2] - pb[0] + 38
    px0 = (config.VIDEO_W - pw) // 2
    d.rounded_rectangle(
        [px0, 38, px0 + pw, 78],
        radius=20,
        fill=(accent[0], accent[1], accent[2], 38),
        outline=(accent[0], accent[1], accent[2], 220),
        width=2,
    )
    d.text(
        ((config.VIDEO_W - (pb[2] - pb[0])) / 2 - pb[0], 48 - pb[1]),
        pill_txt,
        font=pill_font,
        fill=(255, 255, 255, 245),
    )

    name_upper = _tr_upper(product["name"].split("—")[0].strip())
    title_font = ImageFont.truetype(FONT_BOLD, 25)
    lines = _wrap_text(d, name_upper, title_font, config.VIDEO_W - 76, 2)
    ty = 94
    for ln in lines:
        tb = d.textbbox((0, 0), ln, font=title_font)
        lw = tb[2] - tb[0]
        d.text(((config.VIDEO_W - lw) / 2 - tb[0], ty - tb[1]), ln, font=title_font, fill=(255, 255, 255, 255))
        ty += (tb[3] - tb[1]) + 8

    d.rounded_rectangle(
        [SHOWCASE_X - 3, SHOWCASE_Y - 3, SHOWCASE_X + SHOWCASE_W + 2, SHOWCASE_Y + SHOWCASE_H + 2],
        radius=26,
        fill=(255, 255, 255, 18),
        outline=(accent[0], accent[1], accent[2], 210),
        width=3,
    )

    return Image.alpha_composite(rgba, overlay).convert("RGB"), accent


def _build_studio_backdrop_16x9(product: Dict[str, Any]) -> Tuple[Image.Image, Tuple[int, int, int]]:
    """16:9 (1280x720) yatay YouTube ve Facebook video tuvali üretir."""
    slug = product.get("slug", "product")
    w, h = config.VIDEO_16X9_W, config.VIDEO_16X9_H
    bg, accent = _make_gradient_bg(w, h, slug)

    rgba = bg.convert("RGBA")
    overlay = Image.new("RGBA", rgba.size, (0, 0, 0, 0))
    d = ImageDraw.Draw(overlay)

    # Sol 560x560 vitrin kartı (x=48, y=80)
    d.rounded_rectangle(
        [45, 77, 48 + 560 + 2, 80 + 560 + 2],
        radius=26,
        fill=(255, 255, 255, 18),
        outline=(accent[0], accent[1], accent[2], 215),
        width=3,
    )

    # Sağ bilgi sütunu (x=644..1232)
    rx = 644
    rw = 1232 - rx

    pill_font = ImageFont.truetype(FONT_BOLD, 19)
    pill_txt = "DİGİ GÜVENLİK • ÜRÜN İNCELEME"
    pb = d.textbbox((0, 0), pill_txt, font=pill_font)
    pw = pb[2] - pb[0] + 34
    d.rounded_rectangle(
        [rx, 78, rx + pw, 116],
        radius=19,
        fill=(accent[0], accent[1], accent[2], 42),
        outline=(accent[0], accent[1], accent[2], 220),
        width=2,
    )
    d.text((rx + 17 - pb[0], 88 - pb[1]), pill_txt, font=pill_font, fill=(255, 255, 255, 245))

    name_upper = _tr_upper(product["name"].split("—")[0].strip())
    title_font = ImageFont.truetype(FONT_BOLD, 30)
    t_lines = _wrap_text(d, name_upper, title_font, rw, 3)
    ty = 136
    for ln in t_lines:
        tb = d.textbbox((0, 0), ln, font=title_font)
        d.text((rx - tb[0], ty - tb[1]), ln, font=title_font, fill=(255, 255, 255, 255))
        ty += (tb[3] - tb[1]) + 10

    # Kategori rozeti + güven maddeleri
    cat_font = ImageFont.truetype(FONT_BOLD, 20)
    cat_name = product.get("category", "Güvenlik Çözümleri").strip()
    cb = d.textbbox((0, 0), cat_name, font=cat_font)
    cw = cb[2] - cb[0] + 28
    d.rounded_rectangle(
        [rx, ty + 8, rx + cw, ty + 42],
        radius=12,
        fill=(255, 255, 255, 24),
        outline=(255, 255, 255, 80),
        width=1,
    )
    d.text((rx + 14 - cb[0], ty + 16 - cb[1]), cat_name, font=cat_font, fill=(accent[0], accent[1], accent[2], 255))

    badge_font = ImageFont.truetype(FONT_BOLD, 20)
    trust_items = [
        "✓ 24 Ay Resmi Garanti",
        "✓ Ücretsiz & Gizli Kargo",
        "✓ Kapıda Ödeme Güvencesi",
    ]
    by = ty + 62
    for item in trust_items:
        ib = d.textbbox((0, 0), item, font=badge_font)
        d.text((rx - ib[0], by - ib[1]), item, font=badge_font, fill=(215, 226, 242, 235))
        by += (ib[3] - ib[1]) + 10

    site_font = ImageFont.truetype(FONT_BOLD, 21)
    d.text((rx, by + 10), "digiguvenlik.company  •  0 216 825 10 57", font=site_font, fill=(accent[0], accent[1], accent[2], 245))

    return Image.alpha_composite(rgba, overlay).convert("RGB"), accent


def _wrap_subtitle_lines(d: ImageDraw.ImageDraw, text: str, font, max_w: int) -> List[str]:
    words = text.split()
    lines: List[str] = []
    cur = ""
    for w in words:
        cand = f"{cur} {w}".strip()
        bw = d.textbbox((0, 0), cand, font=font)[2]
        if bw <= max_w or not cur:
            cur = cand
        else:
            lines.append(cur)
            cur = w
    if cur:
        lines.append(cur)
    return lines[:3]


def _render_subtitle_banner(
    text: str,
    font,
    accent: Tuple[int, int, int],
    box_w: int,
    bottom_y: int,
) -> Tuple[Image.Image, int]:
    """Altyazı kutusunu bir kez RGBA banner olarak çizer (kare bazlı önbellekleme için)."""
    probe = ImageDraw.Draw(Image.new("RGBA", (box_w, 10)))
    lines = _wrap_subtitle_lines(probe, text, font, box_w - 48)
    line_heights = []
    for ln in lines:
        b = probe.textbbox((0, 0), ln, font=font)
        line_heights.append(b[3] - b[1])
    pad_y = 18
    gap = 9
    box_h = sum(line_heights) + gap * max(0, len(lines) - 1) + 2 * pad_y
    y0 = bottom_y - box_h

    banner = Image.new("RGBA", (box_w, box_h + 4), (0, 0, 0, 0))
    d = ImageDraw.Draw(banner)
    d.rounded_rectangle(
        [0, 0, box_w - 1, box_h],
        radius=18,
        fill=(10, 16, 30, 232),
        outline=(accent[0], accent[1], accent[2], 245),
        width=3,
    )

    cur_y = pad_y
    for ln, lh in zip(lines, line_heights):
        b = d.textbbox((0, 0), ln, font=font)
        lw = b[2] - b[0]
        tx = (box_w - lw) / 2 - b[0]
        ty = cur_y - b[1]
        d.text((tx + 1, ty + 2), ln, font=font, fill=(0, 0, 0, 200))
        d.text((tx, ty), ln, font=font, fill=(255, 255, 255, 255))
        cur_y += lh + gap

    return banner, y0


def _render_video_from_audio(
    product: Dict[str, Any],
    audio_path: Path,
    timings: List[Tuple[float, float, str]],
    total_dur: float,
    out_mp4: Path,
    format_type: str = "9:16",
) -> float:
    """Hazır ses + altyazı zamanlamasından 9:16 veya 16:9 stilize MP4 üretir."""
    is_16x9 = format_type == "16:9"
    if is_16x9:
        vid_w, vid_h = config.VIDEO_16X9_W, config.VIDEO_16X9_H
        box_w, box_h, box_x, box_y = 560, 560, 48, 80
        sub_x, sub_w, sub_bottom_y = 644, 588, vid_h - 62
        sub_font_size = 24
        backdrop, accent = _build_studio_backdrop_16x9(product)
    else:
        vid_w, vid_h = config.VIDEO_W, config.VIDEO_H
        box_w, box_h, box_x, box_y = SHOWCASE_W, SHOWCASE_H, SHOWCASE_X, SHOWCASE_Y
        sub_x, sub_w, sub_bottom_y = 32, vid_w - 64, vid_h - 72
        sub_font_size = 27
        backdrop, accent = _build_studio_backdrop(product)

    slides = _load_product_images(product, box_w, box_h)
    cover_img = build_cover_image(product, format_type=format_type)
    card_mask = _rounded_card_mask(box_w, box_h, 24)
    total_frames = max(1, int(round(total_dur * config.VIDEO_FPS)))
    cover_frames = min(total_frames // 4, int(round(1.5 * config.VIDEO_FPS)))
    scene_total_frames = max(1, total_frames - cover_frames)
    n_scenes = max(10, len(slides) * 2)
    frames_per_scene = scene_total_frames / n_scenes
    fade_frames = 8
    cover_fade = min(8, max(1, cover_frames // 3))
    sub_font = ImageFont.truetype(FONT_BOLD, sub_font_size)
    sub_cache: Dict[str, Tuple[Image.Image, int]] = {}

    out_mp4.parent.mkdir(parents=True, exist_ok=True)
    cmd = [
        config.FFMPEG_BIN, "-y",
        "-f", "rawvideo",
        "-vcodec", "rawvideo",
        "-s", f"{vid_w}x{vid_h}",
        "-pix_fmt", "rgb24",
        "-r", str(config.VIDEO_FPS),
        "-i", "-",
        "-i", str(audio_path),
        "-c:v", "libx264",
        "-pix_fmt", "yuv420p",
        "-crf", "21",
        "-preset", "faster",
        "-c:a", "aac",
        "-b:a", "128k",
        "-shortest",
        "-movflags", "+faststart",
        str(out_mp4),
    ]
    proc = subprocess.Popen(cmd, stdin=subprocess.PIPE, stderr=subprocess.PIPE)
    assert proc.stdin is not None

    for fi in range(total_frames):
        if fi < cover_frames - cover_fade:
            proc.stdin.write(cover_img.tobytes())
            continue

        t_sec = fi / config.VIDEO_FPS
        scene_fi = max(0, fi - cover_frames)
        sc_idx = min(n_scenes - 1, int(scene_fi / frames_per_scene))
        s_idx = sc_idx % len(slides)
        local_f = scene_fi - sc_idx * frames_per_scene
        local_prog = min(1.0, max(0.0, local_f / max(1.0, frames_per_scene)))

        zoom_curve = 0.5 - 0.5 * math.cos(math.pi * local_prog)
        if sc_idx % 2 == 0:
            zoom = 1.0 + 0.065 * zoom_curve
            pan = -0.35 + 0.7 * local_prog
        else:
            zoom = 1.065 - 0.065 * zoom_curve
            pan = 0.35 - 0.7 * local_prog

        card_img = _ken_burns_crop(slides[s_idx], zoom, pan)
        if sc_idx + 1 < n_scenes and local_f >= frames_per_scene - fade_frames:
            alpha = min(1.0, max(0.0, (local_f - (frames_per_scene - fade_frames)) / fade_frames))
            nxt_idx = (sc_idx + 1) % len(slides)
            nxt_zoom = 1.0 if (sc_idx + 1) % 2 == 0 else 1.065
            nxt_pan = -0.35 if (sc_idx + 1) % 2 == 0 else 0.35
            nxt_card = _ken_burns_crop(slides[nxt_idx], nxt_zoom, nxt_pan)
            card_img = Image.blend(card_img, nxt_card, alpha)

        frame = backdrop.copy()
        frame.paste(card_img, (box_x, box_y), card_mask)

        active_sub = ""
        for t0, t1, txt in timings:
            if t0 <= t_sec <= t1:
                active_sub = txt
                break
        if not active_sub:
            active_sub = timings[-1][2]

        if active_sub:
            if active_sub not in sub_cache:
                sub_cache[active_sub] = _render_subtitle_banner(active_sub, sub_font, accent, sub_w, sub_bottom_y)
            banner, y0 = sub_cache[active_sub]
            frame.paste(banner, (sub_x, y0), banner)

        prog_draw = ImageDraw.Draw(frame)
        bar_x0, bar_x1 = 40, vid_w - 40
        bar_y0, bar_y1 = vid_h - 34, vid_h - 28
        prog_draw.rounded_rectangle([bar_x0, bar_y0, bar_x1, bar_y1], radius=3, fill=(255, 255, 255, 45))
        fill_w = max(8, int(round((bar_x1 - bar_x0) * min(1.0, (fi + 1) / max(1, total_frames)))))
        prog_draw.rounded_rectangle([bar_x0, bar_y0, bar_x0 + fill_w, bar_y1], radius=3, fill=accent)

        if fi < cover_frames:
            c_alpha = (fi - (cover_frames - cover_fade) + 1) / max(1, cover_fade)
            frame = Image.blend(cover_img, frame, min(1.0, max(0.0, c_alpha)))

        proc.stdin.write(frame.tobytes())

    proc.stdin.close()
    stderr = proc.stderr.read().decode("utf-8", errors="ignore") if proc.stderr else ""
    ret = proc.wait()
    if ret != 0:
        raise RuntimeError(f"ffmpeg video kodlama hatası ({format_type}, {ret}):\n{stderr}")

    return round(total_dur, 2)


def build_product_videos(
    product: Dict[str, Any],
    out_9x16: Path,
    out_16x9: Path,
    work_dir: Path,
) -> float:
    """Tek seslendirme ile hem 9:16 dikey hem 16:9 yatay ~60 sn MP4 video çiftini üretir."""
    sentences = build_voice_script(product)
    audio_path, timings, total_dur = synthesize_voice_and_subtitles(sentences, work_dir)
    _render_video_from_audio(product, audio_path, timings, total_dur, out_9x16, format_type="9:16")
    _render_video_from_audio(product, audio_path, timings, total_dur, out_16x9, format_type="16:9")
    return round(total_dur, 2)


def build_product_video(
    product: Dict[str, Any],
    out_mp4: Path,
    work_dir: Path,
) -> float:
    """Tekli 9:16 (~60 sn) MP4 üretici sarmalayıcı."""
    sentences = build_voice_script(product)
    audio_path, timings, total_dur = synthesize_voice_and_subtitles(sentences, work_dir)
    return _render_video_from_audio(product, audio_path, timings, total_dur, out_mp4, format_type="9:16")


YT_META_SCHEMA = {
    "type": "object",
    "properties": {
        "summary": {"type": "string"},
        "bullets": {"type": "array", "items": {"type": "string"}},
        "specs_note": {"type": "string"},
        "faqs": {
            "type": "array",
            "items": {
                "type": "object",
                "properties": {
                    "question": {"type": "string"},
                    "answer": {"type": "string"},
                },
                "required": ["question", "answer"],
            },
        },
    },
    "required": ["summary", "bullets", "specs_note", "faqs"],
}


def _to_hashtag(phrase: str) -> str:
    words = re.findall(r"[0-9A-Za-zçğıöşüÇĞİÖŞÜ]+", phrase or "")
    if not words:
        return ""
    joined = "".join(w[:1].upper() + w[1:] if len(w) > 1 else w.upper() for w in words)
    return f"#{joined}" if len(joined) >= 3 else ""


def _build_product_hashtags(
    product: Dict[str, Any],
    raw_kws: List[str],
    format_type: str = "9:16",
) -> str:
    name = product["name"].split("—")[0].strip()
    cat_name = product.get("category", "Güvenlik").strip()
    end_tag = "Shorts" if format_type == "9:16" else "Ürünİnceleme"
    candidates = [name] + raw_kws[:6] + [cat_name, "Digi Güvenlik", end_tag]
    tags: List[str] = []
    seen = set()
    for c in candidates:
        ht = _to_hashtag(c)
        if ht and ht.lower() not in seen and len(ht) <= 42:
            seen.add(ht.lower())
            tags.append(ht)
        if len(tags) >= 9:
            break
    return " ".join(tags)


def _build_long_tail_tags(
    product: Dict[str, Any],
    raw_kws: List[str],
    format_type: str = "9:16",
) -> List[str]:
    name = product["name"].split("—")[0].strip()
    name_l = name.lower()
    cat_l = product.get("category", "").strip().lower()
    filtered_kws = [k for k in raw_kws if "fiyat" not in k.lower()]
    end_kw = "shorts" if format_type == "9:16" else "ürün inceleme"
    raw_candidates = [
        name_l,
        f"{name_l} tanıtım",
        f"{name_l} özellikleri",
        f"{name_l} nasıl kullanılır",
        f"{name_l} inceleme",
        f"{name_l} satın al",
        *filtered_kws,
        f"{cat_l} modelleri",
        f"kapıda ödeme {cat_l}",
        "digi güvenlik",
        end_kw,
    ]
    tags: List[str] = []
    seen = set()
    total_chars = 0
    for c in raw_candidates:
        t = re.sub(r"\s+", " ", c).strip()
        tl = t.lower()
        if not t or tl in seen or len(t) > 65:
            continue
        if total_chars + len(t) + 3 > 450:
            continue
        seen.add(tl)
        tags.append(t)
        total_chars += len(t) + 3
        if len(tags) >= 20:
            break
    return tags


def _has_copied_sentences(candidate_text: str, product: Dict[str, Any]) -> bool:
    """Üretilen YouTube metninde site açıklamalarından kopyalanmış uzun cümle parçası var mı kontrol eder."""
    src_pieces = [product.get("shortDescription", "")] + list(product.get("highlights", []))
    for f in product.get("faqs", []):
        src_pieces.append(f.get("answer", ""))
    cand_norm = re.sub(r"\s+", " ", candidate_text).lower()
    for piece in src_pieces:
        words = re.findall(r"[0-9a-zçğıöşü]+", (piece or "").lower())
        if len(words) < 7:
            continue
        for i in range(0, len(words) - 6):
            phrase = " ".join(words[i : i + 7])
            if phrase in cand_norm:
                return True
    return False


def _generate_unique_yt_copy_with_gemini(
    product: Dict[str, Any],
    format_type: str = "9:16",
) -> Dict[str, Any] | None:
    if not (config.USE_OPENROUTER or config.GEMINI_API_KEY):
        return None

    name = product["name"].split("—")[0].strip()
    cat = product.get("category", "")
    specs_txt = "; ".join(f"{s.get('label')}: {s.get('value')}" for s in product.get("specs", [])[:8])
    ref_notes = "; ".join(product.get("highlights", [])[:5])
    faq_topics = "; ".join(f.get("question", "") for f in product.get("faqs", [])[:2])
    fmt_note = "dikey YouTube Shorts" if format_type == "9:16" else "geniş ekran 16:9 detaylı inceleme"

    prompt = (
        f"Sen Digi Güvenlik markasının YouTube SEO & GEO içerik yazarısın.\n"
        f"Aşağıdaki ürünün özelliklerinden SADECE İLHAM ALARAK, {fmt_note} video açıklaması için %100 ÖZGÜN Türkçe metin yaz.\n"
        f"ÖNEMLİ KURALLAR:\n"
        f"1. Sitedeki cümleleri ASLA kelimesi kelimesine kopyalama; tamamen yeni kelimelerle ve video izleyicisine hitap eden özgün cümlelerle yaz.\n"
        f"2. ASLA ürün fiyatı, TL tutarı veya indirim rakamı yazma; fiyat bilgisi kesinlikle yer almasın.\n"
        f"3. Hiçbir yabancı marka adı kullanma.\n\n"
        f"Ürün: {name}\n"
        f"Kategori: {cat}\n"
        f"Teknik Veriler: {specs_txt}\n"
        f"İlham Alınacak Noktalar (kopyalama, yeniden ifade et): {ref_notes}\n"
        f"İlham Alınacak Soru Başlıkları: {faq_topics}\n\n"
        f"İstenen JSON çıktısı:\n"
        f"- summary: YouTube izleyicisine yönelik 2 cümlelik net GEO ürün özeti (en fazla 45 kelime, fiyatsız).\n"
        f"- bullets: Ürünün gerçek avantajlarını özgün ifadelerle anlatan 4 kısa madde (her biri tek cümle, fiyatsız).\n"
        f"- specs_note: Teknik donanımı özetleyen 1 akıcı cümle.\n"
        f"- faqs: Videoyu izleyen müşterinin aklına gelebilecek 2 kısa ve özgün Soru-Cevap çifti (fiyat sorusu olmadan, question ve answer alanları)."
    )

    if config.USE_OPENROUTER:
        data = config.generate_json_via_openrouter(prompt) or {}
        joined_check = " ".join([
            str(data.get("summary", "")),
            " ".join(str(x) for x in data.get("bullets", [])),
            str(data.get("specs_note", "")),
            " ".join(f"{f.get('question','')} {f.get('answer','')}" for f in data.get("faqs", []) if isinstance(f, dict)),
        ])
        if (
            data.get("summary")
            and not _has_copied_sentences(joined_check, product)
            and not re.search(r"\b(?:tl|lira)\b", joined_check, re.I)
        ):
            return data
        return None

    try:
        from google import genai
    except Exception:
        return None

    client = genai.Client(api_key=config.GEMINI_API_KEY)
    for model_name in config.GEMINI_TEXT_MODELS:
        try:
            inter = client.interactions.create(
                model=model_name,
                input=prompt,
                response_format={
                    "type": "text",
                    "mime_type": "application/json",
                    "schema": YT_META_SCHEMA,
                },
            )
            data = json.loads(inter.output_text or "{}")
            joined_check = " ".join([
                data.get("summary", ""),
                " ".join(data.get("bullets", [])),
                data.get("specs_note", ""),
                " ".join(f"{f.get('question','')} {f.get('answer','')}" for f in data.get("faqs", [])),
            ])
            if (
                data.get("summary")
                and not _has_copied_sentences(joined_check, product)
                and not re.search(r"\b(?:tl|lira)\b", joined_check, re.I)
            ):
                return data
        except Exception as exc:
            print(f"  [Gemini YT Copy uyarısı - {model_name}]: {type(exc).__name__}")
    return None


def _build_unique_fallback_copy(product: Dict[str, Any]) -> Dict[str, Any]:
    """API yokken sitedeki cümleleri kopyalamadan teknik verilerden fiyatsız özgün YouTube metni kurar."""
    name = product["name"].split("—")[0].strip()
    cat = product.get("category", "Güvenlik Çözümleri")
    specs = [s for s in product.get("specs", []) if s.get("label") and s.get("value")]

    summary = (
        f"Bu tanıtım videosunda {name} modelinin günlük kullanımdaki öne çıkan performansını ve "
        f"{cat.lower()} alanındaki pratik avantajlarını yakından görebilirsiniz."
    )
    bullets = []
    for s in specs[:4]:
        lbl = s["label"].strip()
        val = s["value"].strip()
        bullets.append(f"{lbl} konusunda {val} donanımıyla istikrarlı sonuç verir.")
    if len(bullets) < 3:
        bullets.append(f"{cat} ihtiyacı olan ev, ofis ve saha kullanıcıları için sade kurulum sunar.")
        bullets.append("Türkçe yönlendirme rehberi ile kutudan çıkar çıkmaz kısa sürede hazırlanır.")

    specs_note = " • ".join(f"{s['label']}: {s['value']}" for s in specs[:5]) if specs else f"Kategori: {cat}"
    faqs = [
        {
            "question": f"{name} siparişi nasıl ve hangi güvencelerle gönderilir?",
            "answer": "Türkiye geneline gizli dış paketle ücretsiz kargolanır; dilerseniz kapıda nakit veya kartla ödeme yapabilirsiniz.",
        },
        {
            "question": "Kurulum aşamasında destek alabilir miyim?",
            "answer": f"Her ürün resmi faturalı, 24 ay garantili ve Türkçe kılavuzludur; takıldığınız noktada {config.WHATSAPP_TEXT} hattından destek alabilirsiniz.",
        },
    ]
    return {"summary": summary, "bullets": bullets, "specs_note": specs_note, "faqs": faqs}


def build_youtube_metadata(product: Dict[str, Any], format_type: str = "9:16") -> Dict[str, Any]:
    """Kopya içerik ve fiyat bilgisi olmadan %100 özgün SEO/GEO, sosyal medya linkli, hashtag ve long-tail etiketli metadata üretir."""
    name = product["name"].split("—")[0].strip()
    name_upper = _tr_upper(name)
    cat_name = product.get("category", "Güvenlik Çözümleri").strip()
    is_blog = bool(product.get("is_blog"))
    url = product.get("blog_url") if is_blog else f"{config.SITE_URL}/urun/{product['slug']}"
    cat_url = f"{config.SITE_URL}/kategori/{product['categorySlug']}"

    raw_kws = [k.strip() for k in (product.get("seoKeywords") or "").split(",") if k.strip()]
    suffix = "#Shorts" if format_type == "9:16" else ("Teknik Rehber" if is_blog else "Detaylı İnceleme")
    raw_title = f"{name_upper} | {cat_name} {suffix}" if format_type == "9:16" else f"{name_upper} | {suffix}"
    if len(raw_title) > 95:
        end_part = " | Digi Güvenlik #Shorts" if format_type == "9:16" else " | Digi Güvenlik"
        max_name = 95 - len(end_part)
        raw_title = f"{name_upper[:max_name].rstrip()}{end_part}"

    copy_data = _generate_unique_yt_copy_with_gemini(product, format_type=format_type) or _build_unique_fallback_copy(product)
    bullets_txt = "\n".join(f"• {b}" for b in copy_data.get("bullets", [])[:5])
    faq_blocks = []
    for f in copy_data.get("faqs", [])[:2]:
        faq_blocks.append(f"S: {f['question']}\nC: {f['answer']}")
    faqs_txt = "\n\n".join(faq_blocks)

    hashtags = _build_product_hashtags(product, raw_kws, format_type=format_type)
    tags = _build_long_tail_tags(product, raw_kws, format_type=format_type)

    cta_label = "📖 Rehberin Tamamını Sitede Oku:" if is_blog else "🛒 Ürünü Sitede İncele & Sipariş Ver:"
    sections = [
        f"🔥 {name_upper}\n\n{cta_label}\n👉 {url}\n🌐 Ana Sayfa: {config.SITE_URL}",
        f"📌 VİDEO ÖZETİ:\n{copy_data['summary']}",
        f"✅ ÖNE ÇIKAN AVANTAJLAR:\n{bullets_txt}",
    ]
    if copy_data.get("specs_note"):
        sections.append(f"⚙️ DONANIM BİLGİSİ:\n{copy_data['specs_note']}")
    if faqs_txt:
        sections.append(f"❓ MERAK EDİLENLER:\n{faqs_txt}")

    sections.append(
        f"🚚 Ücretsiz & Gizli Kargo • Kapıda Ödeme İmkanı\n"
        f"🛡️ 24 Ay Resmi Garanti • Türkçe Kurulum Desteği: {config.WHATSAPP_TEXT}\n"
        f"💬 WhatsApp Sipariş & Destek: {config.WHATSAPP_URL} ({config.WHATSAPP_NUMBER})\n"
        f"📂 Benzer Modeller: {cat_url}\n\n"
        f"📱 BİZİ TAKİP EDİN:\n"
        f"• Instagram: {config.INSTAGRAM_URL}\n"
        f"• Facebook: {config.FACEBOOK_URL}\n"
        f"• TikTok: {config.TIKTOK_URL}\n\n"
        f"{hashtags}"
    )

    description = "\n\n".join(sections)[:4950]

    return {
        "title": raw_title,
        "description": description,
        "tags": tags,
        "url": url,
    }
