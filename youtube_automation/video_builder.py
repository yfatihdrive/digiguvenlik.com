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


def _build_fallback_voice_script(product: Dict[str, Any]) -> List[str]:
    """Gemini erişilemezse sitedeki cümleleri kopyalamadan ~55-58 sn'lik 11 özgün cümle üretir."""
    name = product["name"].split("—")[0].strip()
    cat = product.get("category", "Güvenlik Çözümleri").strip()
    specs = [s for s in product.get("specs", []) if s.get("label") and s.get("value")]
    price = int(round(float(product.get("price", 0))))
    price_str = f"{price:,}".replace(",", ".")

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
        f"Yirmi dört ay resmi garanti, gizli paketleme ve ücretsiz kargo güvencesiyle {price_str} TL fiyatla sunulur.",
        "Kapıda ödeme kolaylığı ve kurulum desteği için hemen digiguvenlik nokta company üzerinden inceleyebilirsiniz.",
    ])
    return [_clean_spoken_sentence(s) for s in sentences[:12]]


def build_voice_script(product: Dict[str, Any]) -> List[str]:
    """Gemini ile siteden kopya çekmeden ~55-59 saniyelik 10-12 cümlelik özgün Türkçe seslendirme metni üretir."""
    name = product["name"].split("—")[0].strip()
    cat = product.get("category", "Güvenlik Çözümleri").strip()
    specs_txt = "; ".join(f"{s.get('label')}: {s.get('value')}" for s in product.get("specs", [])[:8])
    ref_notes = "; ".join(product.get("highlights", [])[:5])
    faq_topics = "; ".join(f.get("question", "") for f in product.get("faqs", [])[:2])
    price = int(round(float(product.get("price", 0))))
    price_str = f"{price:,}".replace(",", ".")

    if config.GEMINI_API_KEY:
        try:
            from google import genai

            prompt = (
                f"Sen Digi Güvenlik markasının YouTube Shorts video metni yazarısın.\n"
                f"Aşağıdaki ürünü 55 ile 59 saniye arasında akıcı Türkçe ile tanıtan, izleyicide merak uyandıran ve güven veren bir seslendirme metni yaz.\n"
                f"ÇOK ÖNEMLİ KURALLAR:\n"
                f"1. Sitedeki açıklama veya maddeleri ASLA kelimesi kelimesine kopyalama; sadece teknik verilerden ve konulardan ilham alarak %100 ÖZGÜN yeni cümleler kur.\n"
                f"2. Tam olarak 10 veya 11 cümleden oluşan JSON dizi üret; toplam kelime sayısı yaklaşık 115 ile 135 kelime aralığında olsun.\n"
                f"3. Hiçbir yabancı marka adı, emoji veya parantez içi teknik kısaltma karmaşası koyma; seslendirmeye uygun doğal Türkçe konuşma dili kullan.\n"
                f"4. Son cümlede 24 ay garanti, ücretsiz gizli kargo ve kapıda ödeme imkanıyla Digi Güvenlik sitemizden sipariş verilebileceğini vurgula.\n\n"
                f"Ürün: {name}\n"
                f"Kategori: {cat}\n"
                f"Fiyat: {price_str} TL\n"
                f"Teknik Veriler: {specs_txt}\n"
                f"İlham Alınacak Noktalar (kopyalama, özgün anlat): {ref_notes}\n"
                f"Müşteri Sorusu Başlıkları: {faq_topics}\n"
            )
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
                        if not _has_copied_sentences(joined, product):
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
    """Her cümleyi seslendirir, birleştirir ve 54.0 - 60.0 saniye YouTube Shorts süresine oturtur."""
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


def _load_product_images(product: Dict[str, Any]) -> List[Image.Image]:
    """Ürünün kendi görsellerini yükleyip 640x760 vitrin tuvaline temiz şekilde yerleştirir."""
    rel_paths = product.get("images") or [product["image"]]
    imgs: List[Image.Image] = []
    for rel in rel_paths:
        fp = config.PUBLIC_DIR / rel.lstrip("/")
        if fp.exists():
            with Image.open(fp) as raw:
                rgb = raw.convert("RGB")
                canvas = Image.new("RGB", (SHOWCASE_W, SHOWCASE_H), (255, 255, 255))
                pad = 24
                ratio = min((SHOWCASE_W - 2 * pad) / rgb.width, (SHOWCASE_H - 2 * pad) / rgb.height)
                nw = max(1, int(round(rgb.width * ratio)))
                nh = max(1, int(round(rgb.height * ratio)))
                resized = rgb.resize((nw, nh), Image.Resampling.LANCZOS)
                canvas.paste(resized, ((SHOWCASE_W - nw) // 2, (SHOWCASE_H - nh) // 2))
                imgs.append(canvas)
    if not imgs:
        raise FileNotFoundError(f"Ürün görseli bulunamadı: {product['slug']}")
    return imgs


def _ken_burns_crop(slide: Image.Image, zoom: float, pan_norm: float) -> Image.Image:
    """640x760 slayt üzerinde yumuşak zoom ve hafif yatay kaydırma uygular."""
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


def _build_studio_backdrop(product: Dict[str, Any]) -> Tuple[Image.Image, Tuple[int, int, int]]:
    """Ürün slug'ına göre stilize koyu stüdyo degrade arka planı, üst marka rozeti ve ürün başlığı üretir."""
    slug = product.get("slug", "product")
    digest = hashlib.md5(slug.encode("utf-8")).digest()
    top_c, bot_c, accent = STUDIO_PALETTES[digest[0] % len(STUDIO_PALETTES)]

    bg = Image.new("RGB", (config.VIDEO_W, config.VIDEO_H), top_c)
    px = bg.load()
    for y in range(config.VIDEO_H):
        t = y / max(1, config.VIDEO_H - 1)
        r = int(top_c[0] * (1 - t) + bot_c[0] * t)
        g = int(top_c[1] * (1 - t) + bot_c[1] * t)
        b = int(top_c[2] * (1 - t) + bot_c[2] * t)
        for x in range(config.VIDEO_W):
            px[x, y] = (r, g, b)

    rgba = bg.convert("RGBA")
    overlay = Image.new("RGBA", rgba.size, (0, 0, 0, 0))
    d = ImageDraw.Draw(overlay)

    # Üst marka rozeti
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

    # Üst kısa ürün adı (max 2 satır)
    name = product["name"].split("—")[0].strip()
    title_font = ImageFont.truetype(FONT_BOLD, 26)
    words = name.split()
    lines: List[str] = []
    cur = ""
    for w in words:
        cand = f"{cur} {w}".strip()
        if d.textbbox((0, 0), cand, font=title_font)[2] <= config.VIDEO_W - 88 or not cur:
            cur = cand
        else:
            lines.append(cur)
            cur = w
    if cur:
        lines.append(cur)
    lines = lines[:2]
    ty = 96
    for ln in lines:
        tb = d.textbbox((0, 0), ln, font=title_font)
        lw = tb[2] - tb[0]
        d.text(((config.VIDEO_W - lw) / 2 - tb[0], ty - tb[1]), ln, font=title_font, fill=(242, 246, 255, 250))
        ty += (tb[3] - tb[1]) + 8

    # Vitrin kartı çerçevesi
    d.rounded_rectangle(
        [SHOWCASE_X - 3, SHOWCASE_Y - 3, SHOWCASE_X + SHOWCASE_W + 2, SHOWCASE_Y + SHOWCASE_H + 2],
        radius=26,
        fill=(255, 255, 255, 18),
        outline=(accent[0], accent[1], accent[2], 210),
        width=3,
    )

    combined = Image.alpha_composite(rgba, overlay).convert("RGB")
    return combined, accent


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


def _render_subtitle_banner(text: str, font, accent: Tuple[int, int, int]) -> Tuple[Image.Image, int]:
    """Altyazı kutusunu bir kez RGBA banner olarak çizer (kare bazlı önbellekleme için)."""
    probe = ImageDraw.Draw(Image.new("RGBA", (config.VIDEO_W, 10)))
    lines = _wrap_subtitle_lines(probe, text, font, config.VIDEO_W - 104)
    line_heights = []
    for ln in lines:
        b = probe.textbbox((0, 0), ln, font=font)
        line_heights.append(b[3] - b[1])
    pad_y = 20
    gap = 10
    box_h = sum(line_heights) + gap * max(0, len(lines) - 1) + 2 * pad_y
    y1 = config.VIDEO_H - 72
    y0 = y1 - box_h

    banner = Image.new("RGBA", (config.VIDEO_W, box_h + 4), (0, 0, 0, 0))
    d = ImageDraw.Draw(banner)
    d.rounded_rectangle(
        [32, 0, config.VIDEO_W - 32, box_h],
        radius=20,
        fill=(10, 16, 30, 230),
        outline=(accent[0], accent[1], accent[2], 245),
        width=3,
    )

    cur_y = pad_y
    for ln, lh in zip(lines, line_heights):
        b = d.textbbox((0, 0), ln, font=font)
        lw = b[2] - b[0]
        tx = (config.VIDEO_W - lw) / 2 - b[0]
        ty = cur_y - b[1]
        d.text((tx + 1, ty + 2), ln, font=font, fill=(0, 0, 0, 200))
        d.text((tx, ty), ln, font=font, fill=(255, 255, 255, 255))
        cur_y += lh + gap

    return banner, y0


def build_product_video(
    product: Dict[str, Any],
    out_mp4: Path,
    work_dir: Path,
) -> float:
    """Ürünün kendi görselleri + stilize stüdyo tuvalinden ~60 sn özgün sesli + Türkçe alt yazılı MP4 üretir."""
    sentences = build_voice_script(product)
    audio_path, timings, total_dur = synthesize_voice_and_subtitles(sentences, work_dir)
    slides = _load_product_images(product)
    backdrop, accent = _build_studio_backdrop(product)
    card_mask = _rounded_card_mask(SHOWCASE_W, SHOWCASE_H, 24)

    total_frames = max(1, int(round(total_dur * config.VIDEO_FPS)))
    n_scenes = max(10, len(slides) * 2)
    frames_per_scene = total_frames / n_scenes
    fade_frames = 8
    sub_font = ImageFont.truetype(FONT_BOLD, 27)
    sub_cache: Dict[str, Tuple[Image.Image, int]] = {}

    out_mp4.parent.mkdir(parents=True, exist_ok=True)
    cmd = [
        config.FFMPEG_BIN, "-y",
        "-f", "rawvideo",
        "-vcodec", "rawvideo",
        "-s", f"{config.VIDEO_W}x{config.VIDEO_H}",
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
        t_sec = fi / config.VIDEO_FPS
        sc_idx = min(n_scenes - 1, int(fi / frames_per_scene))
        s_idx = sc_idx % len(slides)
        local_f = fi - sc_idx * frames_per_scene
        local_prog = min(1.0, max(0.0, local_f / max(1.0, frames_per_scene)))

        # Tek sahnelerde zoom-in + sağa pan, çift sahnelerde zoom-out + sola pan
        zoom_curve = 0.5 - 0.5 * math.cos(math.pi * local_prog)
        if sc_idx % 2 == 0:
            zoom = 1.0 + 0.065 * zoom_curve
            pan = -0.35 + 0.7 * local_prog
        else:
            zoom = 1.065 - 0.065 * zoom_curve
            pan = 0.35 - 0.7 * local_prog

        card_img = _ken_burns_crop(slides[s_idx], zoom, pan)

        # Sonraki sahneye yumuşak geçiş
        if sc_idx + 1 < n_scenes and local_f >= frames_per_scene - fade_frames:
            alpha = min(1.0, max(0.0, (local_f - (frames_per_scene - fade_frames)) / fade_frames))
            nxt_idx = (sc_idx + 1) % len(slides)
            nxt_zoom = 1.0 if (sc_idx + 1) % 2 == 0 else 1.065
            nxt_pan = -0.35 if (sc_idx + 1) % 2 == 0 else 0.35
            nxt_card = _ken_burns_crop(slides[nxt_idx], nxt_zoom, nxt_pan)
            card_img = Image.blend(card_img, nxt_card, alpha)

        frame = backdrop.copy()
        frame.paste(card_img, (SHOWCASE_X, SHOWCASE_Y), card_mask)

        active_sub = ""
        for t0, t1, txt in timings:
            if t0 <= t_sec <= t1:
                active_sub = txt
                break
        if not active_sub:
            active_sub = timings[-1][2]

        if active_sub:
            if active_sub not in sub_cache:
                sub_cache[active_sub] = _render_subtitle_banner(active_sub, sub_font, accent)
            banner, y0 = sub_cache[active_sub]
            frame.paste(banner, (0, y0), banner)

        # İnce alt ilerleme çubuğu (%0 -> %100)
        prog_draw = ImageDraw.Draw(frame)
        bar_x0, bar_x1 = 40, config.VIDEO_W - 40
        bar_y0, bar_y1 = config.VIDEO_H - 36, config.VIDEO_H - 30
        prog_draw.rounded_rectangle([bar_x0, bar_y0, bar_x1, bar_y1], radius=3, fill=(255, 255, 255, 45))
        fill_w = max(8, int(round((bar_x1 - bar_x0) * min(1.0, (fi + 1) / max(1, total_frames)))))
        prog_draw.rounded_rectangle([bar_x0, bar_y0, bar_x0 + fill_w, bar_y1], radius=3, fill=accent)

        proc.stdin.write(frame.tobytes())

    proc.stdin.close()
    stderr = proc.stderr.read().decode("utf-8", errors="ignore") if proc.stderr else ""
    ret = proc.wait()
    if ret != 0:
        raise RuntimeError(f"ffmpeg video kodlama hatası ({ret}):\n{stderr}")

    return round(total_dur, 2)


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


def _build_product_hashtags(product: Dict[str, Any], raw_kws: List[str]) -> str:
    name = product["name"].split("—")[0].strip()
    cat_name = product.get("category", "Güvenlik").strip()
    candidates = [name] + raw_kws[:6] + [cat_name, "Digi Güvenlik", "Shorts"]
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


def _build_long_tail_tags(product: Dict[str, Any], raw_kws: List[str]) -> List[str]:
    name = product["name"].split("—")[0].strip()
    name_l = name.lower()
    cat_l = product.get("category", "").strip().lower()
    raw_candidates = [
        name_l,
        f"{name_l} fiyatı",
        f"{name_l} özellikleri",
        f"{name_l} nasıl kullanılır",
        f"{name_l} inceleme",
        f"{name_l} satın al",
        *raw_kws,
        f"{cat_l} fiyatları",
        f"kapıda ödeme {cat_l}",
        "digi güvenlik",
        "shorts",
    ]
    tags: List[str] = []
    seen = set()
    total_chars = 0
    for c in raw_candidates:
        t = re.sub(r"\s+", " ", c).strip()
        tl = t.lower()
        if not t or tl in seen or len(t) > 65:
            continue
        # YouTube toplam etiket limiti (~500 karakter; tırnak/virgül payı için <= 450)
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


def _generate_unique_yt_copy_with_gemini(product: Dict[str, Any]) -> Dict[str, Any] | None:
    if not config.GEMINI_API_KEY:
        return None
    try:
        from google import genai
    except Exception:
        return None

    name = product["name"].split("—")[0].strip()
    cat = product.get("category", "")
    specs_txt = "; ".join(f"{s.get('label')}: {s.get('value')}" for s in product.get("specs", [])[:8])
    ref_notes = "; ".join(product.get("highlights", [])[:5])
    faq_topics = "; ".join(f.get("question", "") for f in product.get("faqs", [])[:2])

    prompt = (
        f"Sen Digi Güvenlik markasının YouTube SEO & GEO içerik yazarısın.\n"
        f"Aşağıdaki ürünün özelliklerinden SADECE İLHAM ALARAK, YouTube video açıklaması için %100 ÖZGÜN Türkçe metin yaz.\n"
        f"ÖNEMLİ KURAL: Sitedeki cümleleri ASLA kelimesi kelimesine kopyalama; tamamen yeni kelimelerle ve video izleyicisine hitap eden özgün cümlelerle yaz. Hiçbir yabancı marka adı kullanma.\n\n"
        f"Ürün: {name}\n"
        f"Kategori: {cat}\n"
        f"Teknik Veriler: {specs_txt}\n"
        f"İlham Alınacak Noktalar (kopyalama, yeniden ifade et): {ref_notes}\n"
        f"İlham Alınacak Soru Başlıkları: {faq_topics}\n\n"
        f"İstenen JSON çıktısı:\n"
        f"- summary: YouTube izleyicisine yönelik 2 cümlelik net GEO ürün özeti (en fazla 45 kelime).\n"
        f"- bullets: Ürünün gerçek avantajlarını özgün ifadelerle anlatan 4 kısa madde (her biri tek cümle).\n"
        f"- specs_note: Teknik donanımı özetleyen 1 akıcı cümle.\n"
        f"- faqs: Videoyu izleyen müşterinin aklına gelebilecek 2 kısa ve özgün Soru-Cevap çifti."
    )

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
            if data.get("summary") and not _has_copied_sentences(joined_check, product):
                return data
        except Exception as exc:
            print(f"  [Gemini YT Copy uyarısı - {model_name}]: {type(exc).__name__}")
    return None


def _build_unique_fallback_copy(product: Dict[str, Any]) -> Dict[str, Any]:
    """API yokken sitedeki cümleleri kopyalamadan teknik verilerden özgün YouTube metni kurar."""
    name = product["name"].split("—")[0].strip()
    cat = product.get("category", "Güvenlik Çözümleri")
    specs = [s for s in product.get("specs", []) if s.get("label") and s.get("value")]

    summary = (
        f"Bu kısa tanıtım videosunda {name} modelinin günlük kullanımdaki öne çıkan performansını ve "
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


def build_youtube_metadata(product: Dict[str, Any]) -> Dict[str, Any]:
    """Kopya içerik üretmeden %100 özgün SEO/GEO açıklamalı, ürün isimli hashtag ve long-tail etiketli metadata üretir."""
    import json as _json  # local guarantee

    name = product["name"].split("—")[0].strip()
    cat_name = product.get("category", "Güvenlik Çözümleri").strip()
    url = f"{config.SITE_URL}/urun/{product['slug']}"
    cat_url = f"{config.SITE_URL}/kategori/{product['categorySlug']}"
    price = int(round(float(product.get("price", 0))))
    price_str = f"{price:,}".replace(",", ".")

    raw_kws = [k.strip() for k in (product.get("seoKeywords") or "").split(",") if k.strip()]
    first_kw = raw_kws[0] if raw_kws and raw_kws[0].lower() != name.lower() else cat_name
    raw_title = f"{name} | {first_kw} #Shorts"
    if len(raw_title) > 95:
        raw_title = f"{name} | {cat_name} #Shorts"
    if len(raw_title) > 95:
        max_name = 95 - len(" | Digi Güvenlik #Shorts")
        raw_title = f"{name[:max_name].rstrip()} | Digi Güvenlik #Shorts"

    copy_data = _generate_unique_yt_copy_with_gemini(product) or _build_unique_fallback_copy(product)
    bullets_txt = "\n".join(f"• {b}" for b in copy_data.get("bullets", [])[:5])
    faq_blocks = []
    for f in copy_data.get("faqs", [])[:2]:
        faq_blocks.append(f"S: {f['question']}\nC: {f['answer']}")
    faqs_txt = "\n\n".join(faq_blocks)

    hashtags = _build_product_hashtags(product, raw_kws)
    tags = _build_long_tail_tags(product, raw_kws)

    sections = [
        f"🛒 Ürünü Sitede İncele & Sipariş Ver:\n👉 {url}\n🌐 Ana Sayfa: {config.SITE_URL}",
        f"📌 VİDEO ÖZETİ:\n{copy_data['summary']}",
        f"✅ ÖNE ÇIKAN AVANTAJLAR:\n{bullets_txt}",
    ]
    if copy_data.get("specs_note"):
        sections.append(f"⚙️ DONANIM BİLGİSİ:\n{copy_data['specs_note']}")
    if faqs_txt:
        sections.append(f"❓ MERAK EDİLENLER:\n{faqs_txt}")

    sections.append(
        f"💰 Fiyat: {price_str} TL (Ücretsiz & Gizli Kargo • Kapıda Ödeme)\n"
        f"🛡️ 24 Ay Resmi Garanti • Türkçe Kurulum Desteği: {config.WHATSAPP_TEXT}\n"
        f"📂 Benzer Modeller: {cat_url}\n\n"
        f"{hashtags}"
    )

    description = "\n\n".join(sections)[:4950]

    return {
        "title": raw_title,
        "description": description,
        "tags": tags,
        "url": url,
    }
