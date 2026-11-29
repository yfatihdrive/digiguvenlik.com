# -*- coding: utf-8 -*-
"""
Yalnızca ürünün kendi görsellerini kullanarak ~15 saniyelik Türkçe sesli ve alt yazılı
720x1280 YouTube Shorts / Galeri tanıtım videosu ve SEO metadata üretir.
"""

import asyncio
import math
import re
import subprocess
from pathlib import Path
from typing import Any, Dict, List, Tuple
from PIL import Image, ImageDraw, ImageFont
import edge_tts

import config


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


def _shorten_sentence(text: str, max_words: int = 11) -> str:
    clean = re.sub(r"\([^)]*\)", "", text or "")
    clean = re.sub(r"\s+", " ", clean).strip(" .,:;-")
    words = clean.split()
    if len(words) > max_words:
        words = words[:max_words]
    res = " ".join(words).strip(" ,;:-")
    if res and res[-1] not in ".!?":
        res += "."
    return res


def build_voice_script(product: Dict[str, Any]) -> List[str]:
    """~15 saniyelik 4 kısa, anlam bütünlüklü Türkçe tanıtım cümlesi üretir."""
    name = product["name"].split("—")[0].strip()
    highlights = [h.strip() for h in product.get("highlights", []) if h.strip()]
    category = product.get("category", "Güvenlik Çözümleri")

    s1 = f"{name}, fark edilmeyen tasarımıyla tam güvenlik sunar."
    if highlights:
        h1 = highlights[0].split(":")[0].split("(")[0].strip()
        s2 = _shorten_sentence(h1, max_words=10)
    else:
        s2 = f"{category} kategorisinde yüksek netlikte performans sağlar."

    if len(highlights) > 1:
        h2 = highlights[1].split(":")[0].split("(")[0].strip()
        s3 = _shorten_sentence(h2, max_words=8)
    else:
        short = (product.get("shortDescription") or "").split(".")[0].strip()
        s3 = _shorten_sentence(short, max_words=8) if short else "Kompakt tasarımı ve uzun pil ömrüyle her an hazırdır."

    s4 = "24 ay garanti, gizli kargo ve kapıda ödemeyle hemen sipariş verin."
    return [s1, s2, s3, s4]


def _probe_audio_duration(mp3_path: Path) -> float:
    res = subprocess.run(
        [config.FFMPEG_BIN, "-i", str(mp3_path)],
        capture_output=True,
        text=True,
    )
    m = re.search(r"Duration:\s*(\d+):(\d+):(\d+(?:\.\d+)?)", res.stderr or "")
    if not m:
        return 3.5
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
    """Her cümleyi seslendirir, birleştirir ve ~15 sn hedef süreye oturtur."""
    work_dir.mkdir(parents=True, exist_ok=True)
    parts = asyncio.run(_synth_parts_async(sentences, work_dir, config.TTS_RATE))
    durations = [_probe_audio_duration(p) for p in parts]
    raw_total = sum(durations)

    # Çok kısa veya uzunsa hız ayarını bir kez daha optimize et
    if raw_total < 12.0:
        parts = asyncio.run(_synth_parts_async(sentences, work_dir, "+4%"))
        durations = [_probe_audio_duration(p) for p in parts]
        raw_total = sum(durations)
    elif raw_total > 16.0:
        parts = asyncio.run(_synth_parts_async(sentences, work_dir, "+28%"))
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

    # En az 14.5 - 15.5 saniyelik temiz akış için son kareyi kısa tut
    total_dur = max(14.5, cursor + 0.35)
    timings[-1] = (timings[-1][0], total_dur, timings[-1][2])
    return merged_audio, timings, total_dur


def _load_product_images(product: Dict[str, Any]) -> List[Image.Image]:
    """Yalnızca ürünün kendi görsellerini yükler (harici stok veya ekstra sahne eklemez)."""
    rel_paths = product.get("images") or [product["image"]]
    imgs: List[Image.Image] = []
    for rel in rel_paths:
        fp = config.PUBLIC_DIR / rel.lstrip("/")
        if fp.exists():
            with Image.open(fp) as raw:
                rgb = raw.convert("RGB")
                # 720x1280 tuvale tam oturt
                canvas = Image.new("RGB", (config.VIDEO_W, config.VIDEO_H), (255, 255, 255))
                ratio = min(config.VIDEO_W / rgb.width, config.VIDEO_H / rgb.height)
                nw = max(1, int(round(rgb.width * ratio)))
                nh = max(1, int(round(rgb.height * ratio)))
                resized = rgb.resize((nw, nh), Image.Resampling.LANCZOS)
                canvas.paste(resized, ((config.VIDEO_W - nw) // 2, (config.VIDEO_H - nh) // 2))
                imgs.append(canvas)
    if not imgs:
        raise FileNotFoundError(f"Ürün görseli bulunamadı: {product['slug']}")
    return imgs


def _zoom_slide(slide: Image.Image, zoom: float) -> Image.Image:
    if zoom <= 1.001:
        return slide
    w, h = slide.size
    nw, nh = int(round(w * zoom)), int(round(h * zoom))
    up = slide.resize((nw, nh), Image.Resampling.BILINEAR)
    x0 = (nw - w) // 2
    y0 = (nh - h) // 2
    return up.crop((x0, y0, x0 + w, y0 + h))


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


def _draw_subtitle_overlay(frame: Image.Image, text: str, font) -> Image.Image:
    if not text:
        return frame
    rgba = frame.convert("RGBA")
    overlay = Image.new("RGBA", rgba.size, (0, 0, 0, 0))
    d = ImageDraw.Draw(overlay)

    lines = _wrap_subtitle_lines(d, text, font, config.VIDEO_W - 104)
    line_heights = []
    for ln in lines:
        b = d.textbbox((0, 0), ln, font=font)
        line_heights.append(b[3] - b[1])
    pad_y = 20
    gap = 10
    box_h = sum(line_heights) + gap * max(0, len(lines) - 1) + 2 * pad_y
    y1 = config.VIDEO_H - 96
    y0 = y1 - box_h
    box = [32, y0, config.VIDEO_W - 32, y1]

    d.rounded_rectangle(box, radius=20, fill=(11, 18, 32, 224), outline=(255, 96, 0, 245), width=3)

    cur_y = y0 + pad_y
    for ln, lh in zip(lines, line_heights):
        b = d.textbbox((0, 0), ln, font=font)
        lw = b[2] - b[0]
        tx = (config.VIDEO_W - lw) / 2 - b[0]
        ty = cur_y - b[1]
        # Hafif gölge + keskin beyaz yazı
        d.text((tx + 1, ty + 2), ln, font=font, fill=(0, 0, 0, 200))
        d.text((tx, ty), ln, font=font, fill=(255, 255, 255, 255))
        cur_y += lh + gap

    return Image.alpha_composite(rgba, overlay).convert("RGB")


def build_product_video(
    product: Dict[str, Any],
    out_mp4: Path,
    work_dir: Path,
) -> float:
    """Ürünün kendi görsellerinden sesli + Türkçe alt yazılı ~15 sn H.264 MP4 üretir."""
    sentences = build_voice_script(product)
    audio_path, timings, total_dur = synthesize_voice_and_subtitles(sentences, work_dir)
    slides = _load_product_images(product)

    total_frames = max(1, int(round(total_dur * config.VIDEO_FPS)))
    n_slides = len(slides)
    frames_per_slide = total_frames / n_slides
    fade_frames = 6
    sub_font = ImageFont.truetype(FONT_BOLD, 28)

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
        "-preset", "medium",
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
        s_idx = min(n_slides - 1, int(fi / frames_per_slide))
        local_f = fi - s_idx * frames_per_slide
        local_prog = min(1.0, max(0.0, local_f / max(1.0, frames_per_slide)))

        zoom = 1.0 + 0.055 * (0.5 - 0.5 * math.cos(math.pi * local_prog))
        frame = _zoom_slide(slides[s_idx], zoom)

        # Sonraki slayta yumuşak geçiş
        if s_idx + 1 < n_slides and local_f >= frames_per_slide - fade_frames:
            alpha = (local_f - (frames_per_slide - fade_frames)) / fade_frames
            alpha = min(1.0, max(0.0, alpha))
            nxt_frame = _zoom_slide(slides[s_idx + 1], 1.0)
            frame = Image.blend(frame, nxt_frame, alpha)

        active_sub = ""
        for t0, t1, txt in timings:
            if t0 <= t_sec <= t1:
                active_sub = txt
                break
        if not active_sub:
            active_sub = timings[-1][2]

        frame = _draw_subtitle_overlay(frame, active_sub, sub_font)
        proc.stdin.write(frame.tobytes())

    proc.stdin.close()
    stderr = proc.stderr.read().decode("utf-8", errors="ignore") if proc.stderr else ""
    ret = proc.wait()
    if ret != 0:
        raise RuntimeError(f"ffmpeg video kodlama hatası ({ret}):\n{stderr}")

    return round(total_dur, 2)


def build_youtube_metadata(product: Dict[str, Any]) -> Dict[str, Any]:
    """YouTube Shorts için SEO başlıklı, GEO özetli, tıklanabilir site bağlantılı ve etiketli metadata üretir."""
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

    highlights = "\n".join(f"• {h}" for h in product.get("highlights", [])[:5])
    specs_lines = "\n".join(
        f"• {s.get('label', '').strip()}: {s.get('value', '').strip()}"
        for s in product.get("specs", [])[:5]
        if s.get("label") and s.get("value")
    )
    faq_blocks = []
    for f in product.get("faqs", [])[:2]:
        q = (f.get("question") or "").strip()
        a = (f.get("answer") or "").strip()
        if q and a:
            faq_blocks.append(f"S: {q}\nC: {a}")
    faqs_text = "\n\n".join(faq_blocks)

    base_tags = [
        name.lower(),
        cat_name.lower(),
        f"{cat_name.lower()} fiyatları",
        "digi güvenlik",
        "kapıda ödeme",
        "türkiye garantili güvenlik cihazları",
        "shorts",
    ]
    tags: List[str] = []
    seen = set()
    for t in raw_kws + base_tags:
        tl = t.strip()
        if tl and tl.lower() not in seen and len(tl) <= 45:
            seen.add(tl.lower())
            tags.append(tl)
        if len(tags) >= 20:
            break

    sections = [
        f"🛒 Ürünü Hemen İncele ve Güvenle Sipariş Ver:\n👉 {url}\n🌐 Mağaza: {config.SITE_URL}",
        f"📌 KISACA (ÜRÜN ÖZETİ):\n{product.get('shortDescription', '')}",
    ]
    if highlights:
        sections.append(f"✅ ÖNE ÇIKAN ÖZELLİKLER:\n{highlights}")
    if specs_lines:
        sections.append(f"⚙️ TEKNİK ÖZELLİKLER:\n{specs_lines}")
    if faqs_text:
        sections.append(f"❓ SIKÇA SORULAN SORULAR:\n{faqs_text}")

    cat_tag = re.sub(r"[^a-zA-Z0-9çğıöşüÇĞİÖŞÜ]", "", cat_name)
    sections.append(
        f"💰 Güncel Fiyat: {price_str} TL (Ücretsiz Kargo & Kapıda Nakit/Kartla Ödeme)\n"
        f"📦 %100 Gizli Paketleme • 24 Ay Resmi Garanti • Türkçe Kurulum Kılavuzu\n"
        f"📲 WhatsApp Sipariş & Teknik Destek: {config.WHATSAPP_TEXT}\n"
        f"📂 Tüm Kategori Modelleri: {cat_url}\n\n"
        f"#DigiGüvenlik #{cat_tag or 'Güvenlik'} #Shorts #GüvenlikTeknolojileri"
    )

    description = "\n\n".join(sections)[:4950]

    return {
        "title": raw_title,
        "description": description,
        "tags": tags,
        "url": url,
    }
