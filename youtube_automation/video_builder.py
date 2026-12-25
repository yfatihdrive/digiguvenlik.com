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

SHOWCASE_W = 960
SHOWCASE_H = 1120
SHOWCASE_X = 60
SHOWCASE_Y = 255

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
    """Gemini erişilemezse sitedeki cümleleri kopyalamadan ~55-58 sn'lik fiyatsız özgün 11 cümle üretir."""
    name = product["name"].split("—")[0].strip()
    cat = product.get("category", "Güvenlik Çözümleri").strip()
    specs = [s for s in product.get("specs", []) if s.get("label") and s.get("value")]

    sentences = [
        f"Novassistek incelemesine hoş geldiniz; bugün {name} modelini tüm detaylarıyla ele alıyoruz.",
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
        "Yirmi dört ay resmi garanti, özenli ve korunaklı paketleme ve ücretsiz kargo güvencesiyle güvenle sipariş verebilirsiniz.",
        "Kapıda ödeme kolaylığı ve kurulum desteği için hemen novassistek.com.tr üzerinden inceleyebilirsiniz.",
    ])
    return [_clean_spoken_sentence(s) for s in sentences[:12]]


def build_voice_script(product: Dict[str, Any]) -> List[str]:
    """Gemini ile siteden kopya çekmeden ve fiyat belirtmeden ~55-59 sn'lik 10-12 cümlelik Türkçe seslendirme üretir."""
    name = product["name"].split("—")[0].strip()
    cat = product.get("category", "Güvenlik Çözümleri").strip()
    specs_txt = "; ".join(f"{s.get('label')}: {s.get('value')}" for s in product.get("specs", [])[:8])
    ref_notes = "; ".join(product.get("highlights", [])[:5])
    faq_topics = "; ".join(f.get("question", "") for f in product.get("faqs", [])[:2])

    if config.GEMINI_API_KEY:
        try:
            from google import genai

            prompt = (
                f"Sen Novassistek markasının YouTube video metni yazarısın.\n"
                f"Aşağıdaki ürünü 55 ile 59 saniye arasında akıcı Türkçe ile tanıtan, izleyicide merak uyandıran ve güven veren bir seslendirme metni yaz.\n"
                f"ÇOK ÖNEMLİ KURALLAR:\n"
                f"1. Sitedeki açıklama veya maddeleri ASLA kelimesi kelimesine kopyalama; sadece teknik verilerden ve konulardan ilham alarak %100 ÖZGÜN yeni cümleler kur.\n"
                f"2. ASLA ürün fiyatı, TL tutarı, rakamla ücret veya indirim tutarı söyleme; yalnızca teknik özelliklere, kullanım kolaylığına ve güven unsurlarına odaklan.\n"
                f"3. Tam olarak 10 veya 11 cümleden oluşan JSON dizi üret; toplam kelime sayısı yaklaşık 115 ile 135 kelime aralığında olsun.\n"
                f"4. Hiçbir yabancı marka adı, emoji veya parantez içi teknik kısaltma karmaşası koyma; seslendirmeye uygun doğal Türkçe konuşma dili kullan.\n"
                f"5. Son cümlede 24 ay garanti, ücretsiz ve hızlı kargo ve kapıda ödeme imkanıyla Novassistek sitemizden sipariş verilebileceğini vurgula.\n\n"
                f"Ürün: {name}\n"
                f"Kategori: {cat}\n"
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
    """Her cümleyi seslendirir, birleştirir ve YouTube Shorts (<60 sn) süresine oturtur."""
    work_dir.mkdir(parents=True, exist_ok=True)
    base_rate = config.TTS_RATE or "+12%"
    parts = asyncio.run(_synth_parts_async(sentences, work_dir, base_rate))
    durations = [_probe_audio_duration(p) for p in parts]
    raw_total = sum(durations)

    if raw_total < 44.0:
        parts = asyncio.run(_synth_parts_async(sentences, work_dir, "+0%"))
        durations = [_probe_audio_duration(p) for p in parts]
        raw_total = sum(durations)
    elif raw_total > 58.5:
        parts = asyncio.run(_synth_parts_async(sentences, work_dir, "+20%"))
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
            "-c:a", "libmp3lame", "-b:a", "192k",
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

    total_dur = min(59.8, max(35.0, cursor + 0.6))
    timings[-1] = (timings[-1][0], total_dur, timings[-1][2])
    return merged_audio, timings, total_dur


def _mix_voice_with_bgm(
    voice_path: Path,
    total_dur: float,
    work_dir: Path,
) -> Path:
    """FFmpeg ile %100 telifsiz sıcak ambient fon müziği üretir ve konuşma altında otomatik kısarak (ducking) mikser."""
    if not config.BGM_ENABLED:
        return voice_path

    bgm_wav = work_dir / "ambient_bgm.wav"
    mixed_m4a = work_dir / "mixed_audio.m4a"
    dur_sec = max(10.0, float(total_dur) + 0.5)
    fade_out_start = max(1.0, dur_sec - 2.0)

    # 16 sn döngülü 4 yumuşak akor (Am7 -> Fmaj7 -> Cmaj7 -> G6)
    chord_l = (
        "0.22*(if(lt(mod(t\\,16)\\,4)\\,"
        "sin(2*PI*110*t)+0.65*sin(2*PI*164.81*t)+0.55*sin(2*PI*196*t)+0.35*sin(2*PI*261.63*t)\\,"
        "if(lt(mod(t\\,16)\\,8)\\,"
        "sin(2*PI*87.31*t)+0.65*sin(2*PI*130.81*t)+0.55*sin(2*PI*164.81*t)+0.35*sin(2*PI*220*t)\\,"
        "if(lt(mod(t\\,16)\\,12)\\,"
        "sin(2*PI*130.81*t)+0.65*sin(2*PI*164.81*t)+0.55*sin(2*PI*196*t)+0.35*sin(2*PI*246.94*t)\\,"
        "sin(2*PI*98*t)+0.65*sin(2*PI*146.83*t)+0.55*sin(2*PI*196*t)+0.35*sin(2*PI*246.94*t)))))"
        "*(0.82+0.18*sin(2*PI*0.25*t))"
    )
    chord_r = (
        "0.22*(if(lt(mod(t\\,16)\\,4)\\,"
        "sin(2*PI*110.2*t)+0.65*sin(2*PI*164.95*t)+0.55*sin(2*PI*196.15*t)+0.35*sin(2*PI*261.8*t)\\,"
        "if(lt(mod(t\\,16)\\,8)\\,"
        "sin(2*PI*87.45*t)+0.65*sin(2*PI*130.95*t)+0.55*sin(2*PI*164.95*t)+0.35*sin(2*PI*220.2*t)\\,"
        "if(lt(mod(t\\,16)\\,12)\\,"
        "sin(2*PI*130.95*t)+0.65*sin(2*PI*164.95*t)+0.55*sin(2*PI*196.15*t)+0.35*sin(2*PI*247.1*t)\\,"
        "sin(2*PI*98.15*t)+0.65*sin(2*PI*146.98*t)+0.55*sin(2*PI*196.15*t)+0.35*sin(2*PI*247.1*t)))))"
        "*(0.82+0.18*cos(2*PI*0.25*t))"
    )
    try:
        subprocess.run(
            [
                config.FFMPEG_BIN, "-y",
                "-f", "lavfi",
                "-i", f"aevalsrc=exprs='{chord_l}|{chord_r}':s=44100:d={dur_sec:.2f}",
                "-af", f"highpass=f=90,lowpass=f=560,volume=0.38,afade=t=in:st=0:d=1.2,afade=t=out:st={fade_out_start:.2f}:d=2.0",
                str(bgm_wav),
            ],
            check=True,
            capture_output=True,
        )
        subprocess.run(
            [
                config.FFMPEG_BIN, "-y",
                "-i", str(voice_path),
                "-i", str(bgm_wav),
                "-filter_complex",
                "[0:a]aformat=sample_rates=44100:channel_layouts=stereo,dynaudnorm=f=150:g=13,volume=1.08,asplit=2[vo_main][vo_sc];"
                "[1:a]aformat=sample_rates=44100:channel_layouts=stereo,volume=0.32[bgm_in];"
                "[bgm_in][vo_sc]sidechaincompress=threshold=0.025:ratio=4.5:attack=25:release=380[bgm_duck];"
                "[vo_main][bgm_duck]amix=inputs=2:duration=first:dropout_transition=2:normalize=0[aout]",
                "-map", "[aout]",
                "-c:a", "aac",
                "-b:a", "192k",
                "-ar", "44100",
                "-ac", "2",
                str(mixed_m4a),
            ],
            check=True,
            capture_output=True,
        )
        if mixed_m4a.exists() and mixed_m4a.stat().st_size > 10_000:
            return mixed_m4a
    except Exception as exc:
        print(f"  [BGM UYARI - saf ses kullanılıyor] {type(exc).__name__}: {exc}")
    return voice_path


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
    """Hızlı dikey degrade + ürün kartı arkasında yumuşak radyal vurgu ışığı üretir."""
    digest = hashlib.md5(slug.encode("utf-8")).digest()
    top_c, bot_c, accent = STUDIO_PALETTES[digest[0] % len(STUDIO_PALETTES)]
    strip = Image.new("RGB", (1, h), top_c)
    spx = strip.load()
    for y in range(h):
        t = y / max(1, h - 1)
        spx[0, y] = (
            int(top_c[0] * (1 - t) + bot_c[0] * t),
            int(top_c[1] * (1 - t) + bot_c[1] * t),
            int(top_c[2] * (1 - t) + bot_c[2] * t),
        )
    bg = strip.resize((w, h), Image.Resampling.BILINEAR).convert("RGBA")

    # Yumuşak radyal stüdyo ışığı (düşük çözünürlükten ölçeklenerek çok hızlı çizilir)
    gw, gh = 160, max(90, int(round(160 * h / max(1, w))))
    glow = Image.new("RGBA", (gw, gh), (0, 0, 0, 0))
    gpx = glow.load()
    cx = gw * (0.5 if h >= w else 0.27)
    cy = gh * (0.40 if h >= w else 0.50)
    rad = gw * (0.55 if h >= w else 0.42)
    for y in range(gh):
        dy = y - cy
        for x in range(gw):
            dx = x - cx
            d2 = (dx * dx + dy * dy) / (rad * rad)
            if d2 < 1.0:
                a = int(52 * ((1.0 - d2) ** 2))
                gpx[x, y] = (accent[0], accent[1], accent[2], a)
    glow_full = glow.resize((w, h), Image.Resampling.BILINEAR)
    return Image.alpha_composite(bg, glow_full).convert("RGB"), accent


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

        seg_w = w / len(strip_colors)
        for i, col in enumerate(strip_colors):
            d.rectangle([int(round(i * seg_w)), 0, int(round((i + 1) * seg_w)), 18], fill=col)

        prod_slide = _load_product_images(product, 870, 930)[0]
        img.paste(prod_slide, (54, 84))

        rx, rw = 960, 894
        trust_font = ImageFont.truetype(FONT_BOLD, 27)
        trust_txt = "NOVASİSTEK  •  %100 ORİJİNAL  •  24 AY GARANTİLİ"
        tb = d.textbbox((0, 0), trust_txt, font=trust_font)
        d.rounded_rectangle([rx, 84, rx + rw, 154], radius=35, fill=(255, 248, 238), outline=(232, 198, 150), width=3)
        d.text((rx + (rw - (tb[2] - tb[0])) / 2 - tb[0], 119 - (tb[3] - tb[1]) / 2 - tb[1]), trust_txt, font=trust_font, fill=(175, 82, 0))

        card_top, card_bot = 192, 1002
        d.rounded_rectangle([rx, card_top, rx + rw, card_bot], radius=42, fill=(14, 23, 41), outline=(255, 96, 0), width=6)

        cat_font = ImageFont.truetype(FONT_BOLD, 30)
        cb = d.textbbox((0, 0), cat_upper, font=cat_font)
        cw = min(rw - 90, (cb[2] - cb[0]) + 80)
        cx0 = rx + (rw - cw) // 2
        d.rounded_rectangle([cx0, card_top + 56, cx0 + cw, card_top + 122], radius=33, fill=(255, 96, 0))
        d.text((rx + (rw - (cb[2] - cb[0])) / 2 - cb[0], card_top + 89 - (cb[3] - cb[1]) / 2 - cb[1]), cat_upper, font=cat_font, fill=(255, 255, 255))

        chosen_font = ImageFont.truetype(FONT_BOLD, 50)
        chosen_lines = _wrap_text(d, name_upper, chosen_font, rw - 84, 4)
        for fs in (68, 62, 56, 50, 44):
            f_cand = ImageFont.truetype(FONT_BOLD, fs)
            lines = _wrap_text(d, name_upper, f_cand, rw - 84, 4)
            if len(" ".join(lines)) >= len(name_upper) * 0.9:
                chosen_font, chosen_lines = f_cand, lines
                break
        lhs = [d.textbbox((0, 0), ln, font=chosen_font)[3] - d.textbbox((0, 0), ln, font=chosen_font)[1] for ln in chosen_lines]
        block_h = sum(lhs) + 21 * max(0, len(chosen_lines) - 1)
        ty = (card_top + 150 + card_bot - 102 - block_h) / 2
        for ln, lh in zip(chosen_lines, lhs):
            lb = d.textbbox((0, 0), ln, font=chosen_font)
            d.text((rx + (rw - (lb[2] - lb[0])) / 2 - lb[0], ty - lb[1]), ln, font=chosen_font, fill=(255, 255, 255))
            ty += lh + 21

        sub_font = ImageFont.truetype(FONT_BOLD, 27)
        sub_txt = "ÜCRETSİZ & HIZLI KARGO  •  KAPIDA ÖDEME"
        sb = d.textbbox((0, 0), sub_txt, font=sub_font)
        d.text((rx + (rw - (sb[2] - sb[0])) / 2 - sb[0], card_bot - 72 - sb[1]), sub_txt, font=sub_font, fill=(255, 178, 102))
    else:
        w, h = config.VIDEO_W, config.VIDEO_H
        img = Image.new("RGB", (w, h), (255, 255, 255))
        d = ImageDraw.Draw(img)

        seg_w = w / len(strip_colors)
        for i, col in enumerate(strip_colors):
            d.rectangle([int(round(i * seg_w)), 0, int(round((i + 1) * seg_w)), 20], fill=col)

        trust_font = ImageFont.truetype(FONT_BOLD, 30)
        trust_txt = "NOVASİSTEK  •  %100 ORİJİNAL  •  24 AY GARANTİLİ"
        tb = d.textbbox((0, 0), trust_txt, font=trust_font)
        pw = w - 96
        d.rounded_rectangle([48, 52, 48 + pw, 128], radius=38, fill=(255, 248, 238), outline=(232, 198, 150), width=3)
        d.text(((w - (tb[2] - tb[0])) / 2 - tb[0], 90 - (tb[3] - tb[1]) / 2 - tb[1]), trust_txt, font=trust_font, fill=(175, 82, 0))

        prod_slide = _load_product_images(product, 972, 1120)[0]
        img.paste(prod_slide, ((w - 972) // 2, 176))

        cx0, cy0, cx1, cy1 = 52, 1344, w - 52, 1852
        cw_card = cx1 - cx0
        d.rounded_rectangle([cx0, cy0, cx1, cy1], radius=42, fill=(14, 23, 41), outline=(255, 96, 0), width=6)

        cat_font = ImageFont.truetype(FONT_BOLD, 30)
        cb = d.textbbox((0, 0), cat_upper, font=cat_font)
        cat_w = min(cw_card - 88, (cb[2] - cb[0]) + 84)
        cat_x0 = (w - cat_w) // 2
        d.rounded_rectangle([cat_x0, cy0 + 42, cat_x0 + cat_w, cy0 + 108], radius=33, fill=(255, 96, 0))
        d.text(((w - (cb[2] - cb[0])) / 2 - cb[0], cy0 + 75 - (cb[3] - cb[1]) / 2 - cb[1]), cat_upper, font=cat_font, fill=(255, 255, 255))

        chosen_font = ImageFont.truetype(FONT_BOLD, 50)
        chosen_lines = _wrap_text(d, name_upper, chosen_font, cw_card - 78, 4)
        for fs in (68, 62, 56, 50, 44):
            f_cand = ImageFont.truetype(FONT_BOLD, fs)
            lines = _wrap_text(d, name_upper, f_cand, cw_card - 78, 4)
            if len(" ".join(lines)) >= len(name_upper) * 0.9:
                chosen_font, chosen_lines = f_cand, lines
                break
        lhs = [d.textbbox((0, 0), ln, font=chosen_font)[3] - d.textbbox((0, 0), ln, font=chosen_font)[1] for ln in chosen_lines]
        block_h = sum(lhs) + 20 * max(0, len(chosen_lines) - 1)
        ty = (cy0 + 132 + cy1 - 80 - block_h) / 2
        for ln, lh in zip(chosen_lines, lhs):
            lb = d.textbbox((0, 0), ln, font=chosen_font)
            d.text(((w - (lb[2] - lb[0])) / 2 - lb[0], ty - lb[1]), ln, font=chosen_font, fill=(255, 255, 255))
            ty += lh + 20

        foot_font = ImageFont.truetype(FONT_BOLD, 28)
        foot_txt = "ÜCRETSİZ & HIZLI KARGO  •  KAPIDA ÖDEME"
        fb = d.textbbox((0, 0), foot_txt, font=foot_font)
        d.text(((w - (fb[2] - fb[0])) / 2 - fb[0], cy1 - 58 - fb[1]), foot_txt, font=foot_font, fill=(255, 178, 102))

    if out_jpg is not None:
        out_jpg.parent.mkdir(parents=True, exist_ok=True)
        img.save(out_jpg, format="JPEG", quality=93, optimize=True)
    return img


def _build_studio_backdrop(product: Dict[str, Any]) -> Tuple[Image.Image, Tuple[int, int, int]]:
    """9:16 (1080x1920) Full HD stilize koyu stüdyo arka planı, vitrin çerçevesi ve alt CTA şeridi üretir."""
    slug = product.get("slug", "product")
    bg, accent = _make_gradient_bg(config.VIDEO_W, config.VIDEO_H, slug)

    rgba = bg.convert("RGBA")
    overlay = Image.new("RGBA", rgba.size, (0, 0, 0, 0))
    d = ImageDraw.Draw(overlay)

    pill_font = ImageFont.truetype(FONT_BOLD, 28)
    pill_txt = "NOVASİSTEK  •  ÜRÜN İNCELEME"
    pb = d.textbbox((0, 0), pill_txt, font=pill_font)
    pw = pb[2] - pb[0] + 58
    px0 = (config.VIDEO_W - pw) // 2
    d.rounded_rectangle(
        [px0, 44, px0 + pw, 102],
        radius=29,
        fill=(accent[0], accent[1], accent[2], 45),
        outline=(accent[0], accent[1], accent[2], 235),
        width=3,
    )
    d.text(
        ((config.VIDEO_W - (pb[2] - pb[0])) / 2 - pb[0], 73 - (pb[3] - pb[1]) / 2 - pb[1]),
        pill_txt,
        font=pill_font,
        fill=(255, 255, 255, 250),
    )

    name_upper = _tr_upper(product["name"].split("—")[0].strip())
    title_font = ImageFont.truetype(FONT_BOLD, 38)
    lines = _wrap_text(d, name_upper, title_font, config.VIDEO_W - 110, 2)
    ty = 122 if len(lines) == 2 else 150
    for ln in lines:
        tb = d.textbbox((0, 0), ln, font=title_font)
        lw = tb[2] - tb[0]
        d.text(((config.VIDEO_W - lw) / 2 - tb[0], ty - tb[1]), ln, font=title_font, fill=(255, 255, 255, 255))
        ty += (tb[3] - tb[1]) + 12

    # Vitrin yumuşak dış gölge/vurgu çerçevesi
    d.rounded_rectangle(
        [SHOWCASE_X - 8, SHOWCASE_Y - 8, SHOWCASE_X + SHOWCASE_W + 7, SHOWCASE_Y + SHOWCASE_H + 7],
        radius=42,
        fill=(accent[0], accent[1], accent[2], 28),
    )
    d.rounded_rectangle(
        [SHOWCASE_X - 4, SHOWCASE_Y - 4, SHOWCASE_X + SHOWCASE_W + 3, SHOWCASE_Y + SHOWCASE_H + 3],
        radius=38,
        fill=(255, 255, 255, 22),
        outline=(accent[0], accent[1], accent[2], 225),
        width=4,
    )

    # Alt sabit CTA / İletişim şeridi
    cta_font = ImageFont.truetype(FONT_BOLD, 28)
    cta_txt = f"novassistek.com.tr   •   WhatsApp: {config.WHATSAPP_TEXT}"
    cb = d.textbbox((0, 0), cta_txt, font=cta_font)
    d.text(
        ((config.VIDEO_W - (cb[2] - cb[0])) / 2 - cb[0], 1816 - (cb[3] - cb[1]) / 2 - cb[1]),
        cta_txt,
        font=cta_font,
        fill=(226, 232, 240, 235),
    )

    return Image.alpha_composite(rgba, overlay).convert("RGB"), accent


def _build_studio_backdrop_16x9(product: Dict[str, Any]) -> Tuple[Image.Image, Tuple[int, int, int]]:
    """16:9 (1920x1080) Full HD yatay YouTube video tuvali üretir."""
    slug = product.get("slug", "product")
    w, h = config.VIDEO_16X9_W, config.VIDEO_16X9_H
    bg, accent = _make_gradient_bg(w, h, slug)

    rgba = bg.convert("RGBA")
    overlay = Image.new("RGBA", rgba.size, (0, 0, 0, 0))
    d = ImageDraw.Draw(overlay)

    d.rounded_rectangle(
        [68, 116, 72 + 840 + 3, 120 + 840 + 3],
        radius=39,
        fill=(255, 255, 255, 22),
        outline=(accent[0], accent[1], accent[2], 225),
        width=4,
    )

    rx = 966
    rw = 1848 - rx

    pill_font = ImageFont.truetype(FONT_BOLD, 28)
    pill_txt = "NOVASİSTEK  •  ÜRÜN İNCELEME"
    pb = d.textbbox((0, 0), pill_txt, font=pill_font)
    pw = pb[2] - pb[0] + 52
    d.rounded_rectangle(
        [rx, 116, rx + pw, 174],
        radius=29,
        fill=(accent[0], accent[1], accent[2], 45),
        outline=(accent[0], accent[1], accent[2], 230),
        width=3,
    )
    d.text((rx + 26 - pb[0], 145 - (pb[3] - pb[1]) / 2 - pb[1]), pill_txt, font=pill_font, fill=(255, 255, 255, 250))

    name_upper = _tr_upper(product["name"].split("—")[0].strip())
    title_font = ImageFont.truetype(FONT_BOLD, 45)
    t_lines = _wrap_text(d, name_upper, title_font, rw, 3)
    ty = 204
    for ln in t_lines:
        tb = d.textbbox((0, 0), ln, font=title_font)
        d.text((rx - tb[0], ty - tb[1]), ln, font=title_font, fill=(255, 255, 255, 255))
        ty += (tb[3] - tb[1]) + 15

    cat_font = ImageFont.truetype(FONT_BOLD, 28)
    cat_name = product.get("category", "Güvenlik Çözümleri").strip()
    cb = d.textbbox((0, 0), cat_name, font=cat_font)
    cw = cb[2] - cb[0] + 42
    d.rounded_rectangle(
        [rx, ty + 12, rx + cw, ty + 62],
        radius=18,
        fill=(255, 255, 255, 26),
        outline=(255, 255, 255, 90),
        width=2,
    )
    d.text((rx + 21 - cb[0], ty + 37 - (cb[3] - cb[1]) / 2 - cb[1]), cat_name, font=cat_font, fill=(accent[0], accent[1], accent[2], 255))

    badge_font = ImageFont.truetype(FONT_BOLD, 28)
    trust_items = [
        "✓ 24 Ay Resmi Garanti",
        "✓ Ücretsiz & Hızlı Kargo",
        "✓ Kapıda Ödeme Güvencesi",
    ]
    by = ty + 88
    for item in trust_items:
        ib = d.textbbox((0, 0), item, font=badge_font)
        d.text((rx - ib[0], by - ib[1]), item, font=badge_font, fill=(215, 226, 242, 238))
        by += (ib[3] - ib[1]) + 14

    site_font = ImageFont.truetype(FONT_BOLD, 30)
    d.text((rx, by + 16), f"novassistek.com.tr  •  {config.WHATSAPP_TEXT}", font=site_font, fill=(accent[0], accent[1], accent[2], 248))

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


def _shorten_pill(text: str, max_len: int = 44) -> str:
    clean = re.sub(r"\s+", " ", (text or "")).strip()
    if len(clean) <= max_len:
        return clean
    return clean[: max_len - 1].rsplit(" ", 1)[0].rstrip(".,;:—–-") + "…"


def _build_scene_badges(product: Dict[str, Any]) -> List[str]:
    """Her sahnede ürün hakkında gerçek bilgi gösteren 4–6 dinamik rozet metni üretir."""
    badges: List[str] = []
    cat = (product.get("category") or "Güvenlik Çözümleri").strip()
    badges.append(_shorten_pill(f"01 • {cat.upper()}"))

    specs = [s for s in product.get("specs", []) if s.get("label") and s.get("value")]
    for idx, sp in enumerate(specs[:3], start=2):
        badges.append(_shorten_pill(f"0{idx} • {sp['label'].strip()}: {sp['value'].strip()}"))

    if len(badges) < 4:
        for hl in product.get("highlights", [])[:2]:
            clean_hl = re.sub(r"^[^:—–-]+[:—–-]\s*", "", hl or "").strip()
            if clean_hl:
                badges.append(_shorten_pill(f"0{len(badges) + 1} • {clean_hl}"))
            if len(badges) >= 4:
                break

    badges.append("TÜRKÇE KURULUM & CANLI DESTEK")
    badges.append("24 AY GARANTİ • ÜCRETSİZ & HIZLI KARGO")
    return badges


def _render_scene_pill(
    text: str,
    font,
    accent: Tuple[int, int, int],
    max_w: int,
) -> Image.Image:
    """Sahne üstü özellik rozetini tek kez şeffaf RGBA katmanı olarak çizer."""
    probe = ImageDraw.Draw(Image.new("RGBA", (max_w, 10)))
    display_txt = text
    tb = probe.textbbox((0, 0), display_txt, font=font)
    while (tb[2] - tb[0]) + 72 > max_w and len(display_txt) > 12:
        display_txt = display_txt[:-2].rstrip() + "…"
        tb = probe.textbbox((0, 0), display_txt, font=font)
    pill_w = min(max_w, (tb[2] - tb[0]) + 78)
    pill_h = 58

    img = Image.new("RGBA", (pill_w + 4, pill_h + 4), (0, 0, 0, 0))
    d = ImageDraw.Draw(img)
    d.rounded_rectangle(
        [0, 0, pill_w, pill_h],
        radius=pill_h // 2,
        fill=(15, 23, 42, 235),
        outline=(accent[0], accent[1], accent[2], 245),
        width=3,
    )
    # Sol küçük vurgu noktası
    d.ellipse([22, pill_h // 2 - 7, 36, pill_h // 2 + 7], fill=(accent[0], accent[1], accent[2], 255))
    tx = 50 - tb[0]
    ty = (pill_h - (tb[3] - tb[1])) / 2 - tb[1]
    d.text((tx, ty), display_txt, font=font, fill=(255, 255, 255, 255))
    return img


def _compute_active_word_idx(words: List[str], frac: float) -> int:
    """Karakter uzunluğuna göre ağırlıklandırılmış aktif kelime indeksini döndürür."""
    if not words:
        return -1
    if len(words) == 1:
        return 0
    weights = [max(2, len(re.sub(r"[^0-9A-Za-zçğıöşüÇĞİÖŞÜ]", "", w))) + 1 for w in words]
    total_w = float(sum(weights))
    target = min(1.0, max(0.0, frac)) * total_w
    acc = 0.0
    for idx, wt in enumerate(weights):
        acc += wt
        if target <= acc:
            return idx
    return len(words) - 1


def _render_karaoke_subtitle_banner(
    text: str,
    active_word_idx: int,
    font,
    accent: Tuple[int, int, int],
    box_w: int,
    bottom_y: int,
) -> Tuple[Image.Image, int]:
    """Aktif konuşulan kelimeyi vurgu rengiyle boyayan canlı karaoke Türkçe altyazı kutusu üretir."""
    probe = ImageDraw.Draw(Image.new("RGBA", (box_w, 10)))
    max_text_w = box_w - 68
    words = text.split()
    lines_words: List[List[Tuple[int, str]]] = []
    cur: List[Tuple[int, str]] = []
    for wi, w in enumerate(words):
        cand = " ".join([cw for _, cw in cur] + [w])
        if probe.textbbox((0, 0), cand, font=font)[2] <= max_text_w or not cur:
            cur.append((wi, w))
        else:
            lines_words.append(cur)
            cur = [(wi, w)]
    if cur:
        lines_words.append(cur)
    lines_words = lines_words[:4]

    line_heights = []
    for lw in lines_words:
        ln = " ".join(w for _, w in lw)
        b = probe.textbbox((0, 0), ln, font=font)
        line_heights.append(b[3] - b[1])

    pad_y = 26
    gap = 14
    box_h = sum(line_heights) + gap * max(0, len(lines_words) - 1) + 2 * pad_y
    y0 = bottom_y - box_h

    banner = Image.new("RGBA", (box_w, box_h + 6), (0, 0, 0, 0))
    d = ImageDraw.Draw(banner)
    d.rounded_rectangle(
        [0, 0, box_w - 1, box_h],
        radius=26,
        fill=(10, 16, 30, 238),
        outline=(accent[0], accent[1], accent[2], 245),
        width=4,
    )

    highlight_rgb = (
        min(255, accent[0] + 25),
        min(255, accent[1] + 55),
        min(255, accent[2] + 10),
        255,
    )
    space_w = d.textbbox((0, 0), " ", font=font)[2] - d.textbbox((0, 0), " ", font=font)[0]
    if space_w < 8:
        space_w = 10

    cur_y = pad_y
    for lw, lh in zip(lines_words, line_heights):
        full_line = " ".join(w for _, w in lw)
        fb = d.textbbox((0, 0), full_line, font=font)
        line_w = fb[2] - fb[0]
        tx = (box_w - line_w) / 2
        ty = cur_y - fb[1]
        for wi, w in lw:
            wb = d.textbbox((0, 0), w, font=font)
            w_adv = max(1, wb[2] - wb[0])
            if wi == active_word_idx:
                # Aktif kelimenin arkasına ince parlak vurgu kutusu
                d.rounded_rectangle(
                    [tx - 6, cur_y - 5, tx + w_adv + 6, cur_y + lh + 7],
                    radius=10,
                    fill=(accent[0], accent[1], accent[2], 78),
                )
                color = highlight_rgb
            elif wi < active_word_idx:
                color = (255, 255, 255, 255)
            else:
                color = (203, 213, 225, 235)
            d.text((tx + 2 - wb[0], ty + 2), w, font=font, fill=(0, 0, 0, 210))
            d.text((tx - wb[0], ty), w, font=font, fill=color)
            tx += w_adv + space_w
        cur_y += lh + gap

    return banner, y0


def _render_video_from_audio(
    product: Dict[str, Any],
    audio_path: Path,
    timings: List[Tuple[float, float, str]],
    total_dur: float,
    out_mp4: Path,
    format_type: str = "9:16",
    work_dir: Path | None = None,
) -> float:
    """Hazır ses + altyazı zamanlamasından Full HD 9:16 veya 16:9 V2 stüdyo MP4 üretir."""
    is_16x9 = format_type == "16:9"
    if is_16x9:
        vid_w, vid_h = config.VIDEO_16X9_W, config.VIDEO_16X9_H
        box_w, box_h, box_x, box_y = 840, 840, 72, 120
        sub_x, sub_w, sub_bottom_y = 966, 882, vid_h - 92
        sub_font_size = 34
        pill_font_size = 24
        pill_y = 635
        pill_center_x = 966 + 882 // 2
        pill_max_w = 882
        backdrop, accent = _build_studio_backdrop_16x9(product)
    else:
        vid_w, vid_h = config.VIDEO_W, config.VIDEO_H
        box_w, box_h, box_x, box_y = SHOWCASE_W, SHOWCASE_H, SHOWCASE_X, SHOWCASE_Y
        sub_x, sub_w, sub_bottom_y = 48, vid_w - 96, 1775
        sub_font_size = 34
        pill_font_size = 26
        pill_y = 1396
        pill_center_x = vid_w // 2
        pill_max_w = 980
        backdrop, accent = _build_studio_backdrop(product)

    mix_dir = work_dir or out_mp4.parent
    final_audio = _mix_voice_with_bgm(audio_path, total_dur, mix_dir)

    slides = _load_product_images(product, box_w, box_h)
    cover_img = build_cover_image(product, format_type=format_type)
    card_mask = _rounded_card_mask(box_w, box_h, 36)
    total_frames = max(1, int(round(total_dur * config.VIDEO_FPS)))
    cover_frames = min(total_frames // 4, int(round(1.4 * config.VIDEO_FPS)))
    scene_total_frames = max(1, total_frames - cover_frames)
    n_scenes = max(8, len(slides) * 2)
    frames_per_scene = scene_total_frames / n_scenes
    fade_frames = 10
    cover_fade = min(10, max(1, cover_frames // 3))

    sub_font = ImageFont.truetype(FONT_BOLD, sub_font_size)
    pill_font = ImageFont.truetype(FONT_BOLD, pill_font_size)
    scene_badges = _build_scene_badges(product)
    pill_imgs = [_render_scene_pill(txt, pill_font, accent, pill_max_w) for txt in scene_badges]
    sub_cache: Dict[Tuple[str, int], Tuple[Image.Image, int]] = {}

    out_mp4.parent.mkdir(parents=True, exist_ok=True)
    cmd = [
        config.FFMPEG_BIN, "-y",
        "-f", "rawvideo",
        "-vcodec", "rawvideo",
        "-s", f"{vid_w}x{vid_h}",
        "-pix_fmt", "rgb24",
        "-r", str(config.VIDEO_FPS),
        "-i", "-",
        "-i", str(final_audio),
        "-c:v", "libx264",
        "-pix_fmt", "yuv420p",
        "-crf", "21",
        "-preset", "fast",
        "-c:a", "aac",
        "-b:a", "192k",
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
            zoom = 1.0 + 0.075 * zoom_curve
            pan = -0.35 + 0.7 * local_prog
        else:
            zoom = 1.075 - 0.075 * zoom_curve
            pan = 0.35 - 0.7 * local_prog

        card_img = _ken_burns_crop(slides[s_idx], zoom, pan)
        if sc_idx + 1 < n_scenes and local_f >= frames_per_scene - fade_frames:
            alpha = min(1.0, max(0.0, (local_f - (frames_per_scene - fade_frames)) / fade_frames))
            nxt_idx = (sc_idx + 1) % len(slides)
            nxt_zoom = 1.0 if (sc_idx + 1) % 2 == 0 else 1.075
            nxt_pan = -0.35 if (sc_idx + 1) % 2 == 0 else 0.35
            nxt_card = _ken_burns_crop(slides[nxt_idx], nxt_zoom, nxt_pan)
            card_img = Image.blend(card_img, nxt_card, alpha)

        frame = backdrop.copy()
        frame.paste(card_img, (box_x, box_y), card_mask)

        # Dinamik sahne özellik rozeti
        pill_img = pill_imgs[sc_idx % len(pill_imgs)]
        pill_x = pill_center_x - pill_img.width // 2
        frame.paste(pill_img, (pill_x, pill_y), pill_img)

        # Aktif konuşulan cümle ve karaoke kelime vurgusu
        active_sub = ""
        active_frac = 0.0
        for t0, t1, txt in timings:
            if t0 <= t_sec <= t1:
                active_sub = txt
                active_frac = (t_sec - t0) / max(0.05, t1 - t0)
                break
        if not active_sub:
            active_sub = timings[-1][2]
            active_frac = 1.0

        if active_sub:
            words = active_sub.split()
            active_w_idx = _compute_active_word_idx(words, active_frac)
            cache_key = (active_sub, active_w_idx)
            if cache_key not in sub_cache:
                sub_cache[cache_key] = _render_karaoke_subtitle_banner(
                    active_sub, active_w_idx, sub_font, accent, sub_w, sub_bottom_y
                )
            banner, y0 = sub_cache[cache_key]
            frame.paste(banner, (sub_x, y0), banner)

        prog_draw = ImageDraw.Draw(frame)
        bar_x0, bar_x1 = (72, vid_w - 72) if is_16x9 else (60, vid_w - 60)
        bar_y0, bar_y1 = (vid_h - 48, vid_h - 38) if is_16x9 else (1868, 1878)
        prog_draw.rounded_rectangle([bar_x0, bar_y0, bar_x1, bar_y1], radius=5, fill=(255, 255, 255, 48))
        fill_w = max(12, int(round((bar_x1 - bar_x0) * min(1.0, (fi + 1) / max(1, total_frames)))))
        prog_draw.rounded_rectangle([bar_x0, bar_y0, bar_x0 + fill_w, bar_y1], radius=5, fill=accent)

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
    """Tek seslendirme ile hem 9:16 dikey hem 16:9 yatay Full HD V2 MP4 video çiftini üretir."""
    sentences = build_voice_script(product)
    audio_path, timings, total_dur = synthesize_voice_and_subtitles(sentences, work_dir)
    _render_video_from_audio(product, audio_path, timings, total_dur, out_9x16, format_type="9:16", work_dir=work_dir)
    _render_video_from_audio(product, audio_path, timings, total_dur, out_16x9, format_type="16:9", work_dir=work_dir)
    return round(total_dur, 2)


def build_product_video(
    product: Dict[str, Any],
    out_mp4: Path,
    work_dir: Path,
) -> float:
    """Tekli Full HD 9:16 V2 MP4 üretici sarmalayıcı."""
    sentences = build_voice_script(product)
    audio_path, timings, total_dur = synthesize_voice_and_subtitles(sentences, work_dir)
    return _render_video_from_audio(product, audio_path, timings, total_dur, out_mp4, format_type="9:16", work_dir=work_dir)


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
    candidates = [name] + raw_kws[:6] + [cat_name, "Novassistek", end_tag]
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
        "Novassistek",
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
    fmt_note = "dikey YouTube Shorts" if format_type == "9:16" else "geniş ekran 16:9 detaylı inceleme"

    prompt = (
        f"Sen Novassistek markasının YouTube SEO & GEO içerik yazarısın.\n"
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
        f"- faqs: Videoyu izleyen müşterinin aklına gelebilecek 2 kısa ve özgün Soru-Cevap çifti (fiyat sorusu olmadan)."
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
            "answer": "Türkiye geneline özenli ve korunaklı dış paketle ücretsiz kargolanır; dilerseniz kapıda nakit veya kartla ödeme yapabilirsiniz.",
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
    url = f"{config.SITE_URL}/urun/{product['slug']}"
    cat_url = f"{config.SITE_URL}/kategori/{product['categorySlug']}"

    raw_kws = [k.strip() for k in (product.get("seoKeywords") or "").split(",") if k.strip()]
    suffix = "#Shorts" if format_type == "9:16" else "Detaylı İnceleme"
    raw_title = f"{name_upper} | {cat_name} {suffix}" if format_type == "9:16" else f"{name_upper} | {suffix}"
    if len(raw_title) > 95:
        end_part = " | Novassistek #Shorts" if format_type == "9:16" else " | Novassistek"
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

    sections = [
        f"🔥 {name_upper}\n\n🛒 Ürünü Sitede İncele & Sipariş Ver:\n👉 {url}\n🌐 Ana Sayfa: {config.SITE_URL}",
        f"📌 VİDEO ÖZETİ:\n{copy_data['summary']}",
        f"✅ ÖNE ÇIKAN AVANTAJLAR:\n{bullets_txt}",
    ]
    if copy_data.get("specs_note"):
        sections.append(f"⚙️ DONANIM BİLGİSİ:\n{copy_data['specs_note']}")
    if faqs_txt:
        sections.append(f"❓ MERAK EDİLENLER:\n{faqs_txt}")

    sections.append(
        f"🚚 Ücretsiz & Hızlı Kargo • Kapıda Ödeme İmkanı\n"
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
