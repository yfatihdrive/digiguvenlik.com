# -*- coding: utf-8 -*-
"""
Yalnızca ürünün kendi görsellerini kullanarak ~15 saniyelik Türkçe sesli ve alt yazılı
720x1280 YouTube Shorts / Galeri tanıtım videosu ve SEO metadata üretir.
"""

import asyncio
import json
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
