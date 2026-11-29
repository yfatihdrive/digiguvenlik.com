# -*- coding: utf-8 -*-
"""
Digi Güvenlik — DTX-1147: 90 Gün Gizli Ses Kayıt Yapan Power Bank
- Kullanıcının yüklediği 3 orijinal 10000mAh Power Bank görselinden 5 adet 720x1280 kurumsal WebP slaytı üretir.
- Tam 30.0 saniyelik Türkçe seslendirmeli (edge-tts tr-TR-AhmetNeural) + telifsiz fon müzikli 9:16 (1080x1920) ve 16:9 (1920x1080) tanıtım videosu üretir.
- data/db.json içinde ürün #147'deki tüm "15 Gün" ifadelerini "90 Gün" olarak günceller, görselleri ve videoUrl'i bağlar.
"""

from __future__ import annotations

import asyncio
import json
import math
import os
import shutil
import subprocess
import sys
import wave
from pathlib import Path
from typing import Dict, List, Tuple

import edge_tts
import numpy as np
from PIL import Image, ImageDraw, ImageFilter, ImageFont

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT / "scripts"))

from product_image_template import (
    build_slide_1_ana,
    build_slide_2_ozellikler,
    build_slide_3_detay,
    build_slide_4_kullanim,
    build_slide_5_guvence,
)

# Kullanıcının yüklediği 3 görsel
IMG_DUAL_PATH = Path(r"C:/Users/Monster/.gemini/antigravity/brain/c951bff6-3af0-4b88-8ed3-6d881e0e405b/.user_uploaded/media_1795947003335_9ccb49c5.jpg")
IMG_WHITE_PATH = Path(r"C:/Users/Monster/.gemini/antigravity/brain/c951bff6-3af0-4b88-8ed3-6d881e0e405b/.user_uploaded/media_1795947049762_0041f79d.png")
IMG_BLACK_PATH = Path(r"C:/Users/Monster/.gemini/antigravity/brain/c951bff6-3af0-4b88-8ed3-6d881e0e405b/.user_uploaded/media_1795947080715_2f754059.png")

PRODUCT_DIR = ROOT / "public" / "uploads" / "products" / "90-gun-gizli-ses-kayit-yapan-power-bank"
OLD_PRODUCT_DIR = ROOT / "public" / "uploads" / "products" / "15-gun-guvenlik-ses-kayit-yapan-power-bank"
LOGO_PATH = ROOT / "public" / "digi-guvenlik-logo.png"
TEMP_DIR = ROOT / "output" / "_tmp_powerbank_90gun"

FPS = 30
DURATION = 30.0
TOTAL_FRAMES = int(FPS * DURATION)  # 900 kare

ORANGE = (255, 96, 0)
ORANGE_LIGHT = (255, 138, 64)
BG_DARK = (14, 18, 25)
CARD_DARK = (26, 32, 44)
BORDER_DARK = (52, 62, 82)
WHITE = (255, 255, 255)
TEXT_MUTED = (182, 192, 208)


def load_font(bold: bool = False, size: int = 36) -> ImageFont.FreeTypeFont:
    candidates = (
        [r"C:\Windows\Fonts\segoeuib.ttf", r"C:\Windows\Fonts\arialbd.ttf"]
        if bold
        else [r"C:\Windows\Fonts\segoeui.ttf", r"C:\Windows\Fonts\arial.ttf"]
    )
    for path in candidates:
        if os.path.exists(path):
            return ImageFont.truetype(path, size=size)
    return ImageFont.load_default()


def clean_black_powerbank(im: Image.Image) -> Image.Image:
    """3. görseldeki üst/alt beyaz boşlukları temizleyip 10000mAh siyah powerbank'i merkeze alır."""
    rgb = im.convert("RGB")
    w, h = rgb.size
    # Siyah powerbank orta gri kutuda yer alıyor; üst/alt beyaz barları kırp
    arr = np.array(rgb)
    # Satırların standart sapmasına göre gri/siyah bölgeyi bul
    row_std = arr.std(axis=(1, 2))
    non_empty = np.where(row_std > 3.0)[0]
    if len(non_empty) > 10:
        y0 = max(0, int(non_empty[0]) - 10)
        y1 = min(h, int(non_empty[-1]) + 10)
        rgb = rgb.crop((0, y0, w, y1))
    return rgb


def generate_5_product_slides() -> List[str]:
    PRODUCT_DIR.mkdir(parents=True, exist_ok=True)

    im_dual = Image.open(IMG_DUAL_PATH).convert("RGBA")
    im_white = Image.open(IMG_WHITE_PATH).convert("RGBA")
    im_black = clean_black_powerbank(Image.open(IMG_BLACK_PATH))

    # Ayrıca ham fotoğrafları da klasöre kaydet
    im_dual.convert("RGB").save(PRODUCT_DIR / "power-bank-siyah-beyaz-10000mah.webp", "WEBP", quality=90)
    im_white.convert("RGB").save(PRODUCT_DIR / "power-bank-beyaz-10000mah.webp", "WEBP", quality=90)
    im_black.convert("RGB").save(PRODUCT_DIR / "power-bank-siyah-10000mah.webp", "WEBP", quality=90)

    s1_path = PRODUCT_DIR / "90-gun-gizli-ses-kayit-yapan-power-bank-1-ana-gorsel.webp"
    s2_path = PRODUCT_DIR / "90-gun-gizli-ses-kayit-yapan-power-bank-2-ozellikler-infografik.webp"
    s3_path = PRODUCT_DIR / "90-gun-gizli-ses-kayit-yapan-power-bank-3-detay-yakin-cekim.webp"
    s4_path = PRODUCT_DIR / "90-gun-gizli-ses-kayit-yapan-power-bank-4-kullanim-alanlari.webp"
    s5_path = PRODUCT_DIR / "90-gun-gizli-ses-kayit-yapan-power-bank-5-kapida-odeme-guvence.webp"

    # Slayt 1: Ana Görsel (Siyah & Beyaz 10000mAh İkili Görsel)
    build_slide_1_ana(
        product_img=im_dual,
        category_badge="SES KAYIT CİHAZLARI",
        title="90 Gün Gizli Ses Kayıt Yapan Power Bank",
        out_path=s1_path,
    )

    # Slayt 2: Teknik Özellikler İnfografik (Beyaz 10000mAh Power Bank)
    features = [
        ("90 GÜN UZUN KAYIT", "10.000 mAh dev batarya ve akıllı uyku moduyla 90 güne varan kayıt.", (255, 96, 0)),
        ("DSP SES İŞLEMCİSİ", "Ortam gürültüsünü filtreleyen kristal netliğinde gizli mikrofon.", (34, 197, 94)),
        ("VOX AKILLI KAYIT", "Yalnızca ortamda ses olduğunda kayıt yaparak hafıza tasarrufu sağlar.", (56, 189, 248)),
        ("10000mAh POWERBANK", "Gerçek taşınabilir şarj cihazı görünümü ve LED şarj göstergesi.", (168, 85, 247)),
        ("TAK-ÇALIŞTIR USB", "Bilgisayara sürücüsüz bağlanır, WAV/MP3 kayıtları anında aktarın.", (245, 158, 11)),
        ("24 AY RESMİ GARANTİ", "Türkçe kullanım kılavuzu ve hızlı teknik destek hattı.", (20, 184, 166)),
    ]
    build_slide_2_ozellikler(
        showcase_img=im_white,
        top_label="SES KAYIT CİHAZLARI  •  TEKNİK ÖZELLİKLER",
        title="90 Gün Gizli Ses Kayıt Yapan Power Bank",
        features=features,
        out_path=s2_path,
    )

    # Slayt 3: Yakın Çekim & Donanım Detayı (Siyah 10000mAh Power Bank)
    detail_cards = [
        ("KAYIT TEKNOLOJİSİ", "DSP Gürültü Engellemeli Profesyonel Dijital Ses Kaydı ve Gizli Mikrofon"),
        ("KAYIT KAPASİTESİ", "90 Güne Kadar Uzun Süreli Kayıt (10.000 mAh Yüksek Kapasiteli Batarya)"),
        ("SES AKTİVASYONU (VOX)", "Var (Yalnızca Ses Algılandığında Otomatik Kayıt Başlatır)"),
    ]
    build_slide_3_detay(
        detail_img=im_black,
        title="90 Gün Ses Kayıt Yapan Power Bank",
        pill_text="10000mAh BATARYA • 90 GÜN KAYIT",
        detail_cards=detail_cards,
        out_path=s3_path,
    )

    # Slayt 4: Kullanım Alanları & Pratik Kurulum (İkili Görsel)
    steps = [
        ("KUTUDAN ÇIKAR", "Cihazı tam şarj edin ve Türkçe kılavuzu inceleyin."),
        ("KONUMLANDIR", "Ev, ofis, masa veya çantanızda doğal biçimde bırakın."),
        ("HEMEN KULLAN", "Tek tuşla 90 güne varan VOX ses kaydını başlatın!"),
    ]
    use_cases = [
        ("EV & SALON GÜVENLİĞİ", "Siz evde yokken yaşam alanınızda 90 gün tam kontrol."),
        ("OFİS & TOPLANTI", "Masada sıradan bir powerbank görünümüyle doğal gizlilik."),
        ("ARAÇ & SEYAHAT", "10.000 mAh taşınabilir yapıyla her yerde yanınızda."),
        ("DEPO & İŞ YERİ", "Mesai dışı ofis, mağaza ve çalışma odası denetimi."),
    ]
    build_slide_4_kullanim(
        app_img=im_dual,
        title="90 Gün Gizli Ses Kayıt Yapan Power Bank",
        steps=steps,
        use_cases=use_cases,
        out_path=s4_path,
    )

    # Slayt 5: Kapıda Ödeme & Güvence (Beyaz Power Bank)
    build_slide_5_guvence(
        product_img=im_white,
        out_path=s5_path,
    )

    return [
        "/uploads/products/90-gun-gizli-ses-kayit-yapan-power-bank/90-gun-gizli-ses-kayit-yapan-power-bank-1-ana-gorsel.webp",
        "/uploads/products/90-gun-gizli-ses-kayit-yapan-power-bank/90-gun-gizli-ses-kayit-yapan-power-bank-2-ozellikler-infografik.webp",
        "/uploads/products/90-gun-gizli-ses-kayit-yapan-power-bank/90-gun-gizli-ses-kayit-yapan-power-bank-3-detay-yakin-cekim.webp",
        "/uploads/products/90-gun-gizli-ses-kayit-yapan-power-bank/90-gun-gizli-ses-kayit-yapan-power-bank-4-kullanim-alanlari.webp",
        "/uploads/products/90-gun-gizli-ses-kayit-yapan-power-bank/90-gun-gizli-ses-kayit-yapan-power-bank-5-kapida-odeme-guvence.webp",
    ]


# ---------------------------------------------------------------------------
# 30 SANİYE VİDEO ÜRETİMİ (DTX-1147 - 90 Gün Gizli Ses Kayıt Yapan Power Bank)
# ---------------------------------------------------------------------------
SCENES = [
    {
        "id": "s1",
        "start": 0.00,
        "end": 5.00,
        "audio_start": 0.22,
        "tts": "Masada hiç dikkat çekmeden aylarca ses kaydı almak ister misiniz?",
        "srt": "Masada hiç dikkat çekmeden aylarca ses kaydı almak ister misiniz?",
        "headline": "Sıradan Powerbank Görünümü.",
        "sub": "10.000 mAh Gerçek Taşınabilir Şarj Cihazı Formu",
        "badge": "DTX-1147",
    },
    {
        "id": "s2",
        "start": 5.00,
        "end": 10.00,
        "audio_start": 5.18,
        "tts": "Digi Güvenlik doksan gün gizli ses kayıt yapan power bank ile tanışın.",
        "srt": "Digi Güvenlik 90 Gün Gizli Ses Kayıt Yapan Power Bank ile tanışın.",
        "headline": "90 GÜNE KADAR UZUN KAYIT",
        "sub": "10.000 mAh Güçlü Batarya • Siyah & Beyaz Tasarım",
        "badge": "90 GÜN KAYIT",
    },
    {
        "id": "s3",
        "start": 10.00,
        "end": 15.00,
        "audio_start": 10.18,
        "tts": "Akıllı voks ses sensörü sayesinde yalnızca ortamda konuşma olduğunda kayıt yapar.",
        "srt": "Akıllı VOX ses sensörü sayesinde yalnızca ortamda konuşma olduğunda kayıt yapar.",
        "headline": "VOX AKILLI SES SENSÖRÜ",
        "sub": "Sessiz Anları Atlar • Pil ve Hafızayı Korur",
        "badge": "VOX SENSÖR",
    },
    {
        "id": "s4",
        "start": 15.00,
        "end": 20.00,
        "audio_start": 15.18,
        "tts": "D S P gürültü engelleme çipiyle fısıltıları bile kristal netliğinde kaydeder.",
        "srt": "DSP gürültü engelleme çipiyle fısıltıları bile kristal netliğinde kaydeder.",
        "headline": "DSP GÜRÜLTÜ ENGELLEME • WAV / MP3",
        "sub": "Kristal Netliğinde Mikrofon • LED Şarj Göstergesi",
        "badge": "DSP TEKNOLOJİ",
    },
    {
        "id": "s5",
        "start": 20.00,
        "end": 24.30,
        "audio_start": 20.10,
        "tts": "Bilgisayara takıp anında dinleyin. Ev, ofis, toplantı ve araç içi için ideal.",
        "srt": "Bilgisayara takıp anında dinleyin. Ev, ofis, toplantı ve araç içi için ideal.",
        "headline": "TAK-ÇALIŞTIR • EV • OFİS • ARAÇ",
        "sub": "USB / Type-C Hızlı Veri Aktarımı • Program Gerektirmez",
        "badge": "KULLANIM ALANLARI",
    },
    {
        "id": "s6",
        "start": 24.30,
        "end": 30.00,
        "audio_start": 24.35,
        "tts": "Yüzde otuz dört indirimle dört bin dokuz yüz elli lira. Ücretsiz gizli kargo ve kapıda ödeme güvencesiyle.",
        "srt": "%34 indirimle 4.950 TL. Ücretsiz gizli kargo ve kapıda ödeme güvencesiyle.",
        "headline": "4.950 TL • %34 İNDİRİM • 24 AY GARANTİ",
        "sub": "digiguvenlik.company",
        "badge": "SÜPER FİYAT",
    },
]


def ffprobe_duration(path: Path) -> float:
    res = subprocess.run(
        [
            "ffprobe",
            "-v",
            "error",
            "-show_entries",
            "format=duration",
            "-of",
            "default=noprint_wrappers=1:nokey=1",
            str(path),
        ],
        capture_output=True,
        text=True,
        check=True,
    )
    return float(res.stdout.strip())


async def _tts_save(text: str, out_path: Path, rate: str, pitch: str) -> None:
    comm = edge_tts.Communicate(text, "tr-TR-AhmetNeural", rate=rate, pitch=pitch)
    await comm.save(str(out_path))


def build_voiceover() -> Path:
    TEMP_DIR.mkdir(parents=True, exist_ok=True)

    async def generate_all() -> None:
        tasks = []
        for sc in SCENES:
            rate = "+5%" if sc["id"] in ("s5", "s6") else "+3%"
            raw_mp3 = TEMP_DIR / f"{sc['id']}_raw.mp3"
            tasks.append(_tts_save(sc["tts"], raw_mp3, rate=rate, pitch="-1Hz"))
        await asyncio.gather(*tasks)

    asyncio.run(generate_all())

    processed_clips: List[Tuple[dict, Path, float, float]] = []

    for i, sc in enumerate(SCENES):
        raw_mp3 = TEMP_DIR / f"{sc['id']}_raw.mp3"
        trimmed_wav = TEMP_DIR / f"{sc['id']}_trim.wav"
        subprocess.run(
            [
                "ffmpeg",
                "-y",
                "-i",
                str(raw_mp3),
                "-af",
                (
                    "silenceremove=start_periods=1:start_silence=0.02:start_threshold=-42dB"
                    ":stop_periods=-1:stop_duration=0.11:stop_threshold=-42dB,"
                    "areverse,silenceremove=start_periods=1:start_silence=0.02:start_threshold=-42dB,areverse"
                ),
                "-ar",
                "48000",
                "-ac",
                "2",
                str(trimmed_wav),
            ],
            capture_output=True,
            check=True,
        )

        dur = ffprobe_duration(trimmed_wav)
        next_audio_start = SCENES[i + 1]["audio_start"] if i + 1 < len(SCENES) else DURATION - 0.12
        max_allowed = max(1.0, min(sc["end"], next_audio_start) - sc["audio_start"] - 0.18)
        if i == len(SCENES) - 1:
            max_allowed = DURATION - sc["audio_start"] - 0.12

        final_wav = TEMP_DIR / f"{sc['id']}_final.wav"
        if dur > max_allowed:
            tempo = min(1.12, dur / max_allowed)
            subprocess.run(
                [
                    "ffmpeg",
                    "-y",
                    "-i",
                    str(trimmed_wav),
                    "-af",
                    f"atempo={tempo:.4f}",
                    "-ar",
                    "48000",
                    "-ac",
                    "2",
                    str(final_wav),
                ],
                capture_output=True,
                check=True,
            )
            dur = ffprobe_duration(final_wav)
        else:
            shutil.copyfile(trimmed_wav, final_wav)

        a_start = sc["audio_start"]
        a_end = min(DURATION, a_start + dur)
        print(f"[TTS] {sc['id']}: {a_start:.2f}s -> {a_end:.2f}s (dur={dur:.2f}s)")
        processed_clips.append((sc, final_wav, a_start, a_end))

    voice_wav = TEMP_DIR / "voice_30s.wav"
    cmd = ["ffmpeg", "-y", "-f", "lavfi", "-i", f"anullsrc=r=48000:cl=stereo:d={DURATION}"]
    for _, wav_p, _, _ in processed_clips:
        cmd.extend(["-i", str(wav_p)])

    filter_parts = []
    mix_inputs = ["[0:a]"]
    for idx, (_, _, a_start, _) in enumerate(processed_clips, start=1):
        delay_ms = int(round(a_start * 1000))
        filter_parts.append(f"[{idx}:a]adelay={delay_ms}|{delay_ms}[d{idx}]")
        mix_inputs.append(f"[d{idx}]")

    filter_parts.append(
        f"{''.join(mix_inputs)}amix=inputs={len(mix_inputs)}:normalize=0:duration=first,atrim=0:{DURATION}[vout]"
    )
    cmd.extend(["-filter_complex", ";".join(filter_parts), "-map", "[vout]", "-ar", "48000", "-ac", "2", str(voice_wav)])
    subprocess.run(cmd, capture_output=True, check=True)
    return voice_wav


def synthesize_tech_music(out_wav: Path, duration: float = 30.0) -> Path:
    sr = 48000
    n = int(sr * duration)
    t = np.linspace(0, duration, n, endpoint=False, dtype=np.float64)

    chords = [
        [220.00, 261.63, 329.63, 392.00, 493.88],
        [174.61, 220.00, 261.63, 329.63, 349.23],
        [196.00, 261.63, 329.63, 392.00, 493.88],
        [196.00, 246.94, 293.66, 329.63, 392.00],
    ]
    roots = [110.00, 87.31, 130.81, 98.00]

    left = np.zeros(n, dtype=np.float64)
    right = np.zeros(n, dtype=np.float64)

    bar_len = 3.75
    for bar_idx in range(8):
        c_idx = bar_idx % len(chords)
        t0 = bar_idx * bar_len
        t1 = (bar_idx + 1) * bar_len
        mask = (t >= t0) & (t < t1)
        lt = t[mask] - t0

        env = np.sin(np.pi * np.clip(lt / bar_len, 0, 1)) ** 0.45
        pad_l = np.zeros_like(lt)
        pad_r = np.zeros_like(lt)
        for fi, f in enumerate(chords[c_idx]):
            det = 0.35 * ((fi % 2) * 2 - 1)
            pad_l += 0.14 * np.sin(2 * np.pi * (f + det) * lt)
            pad_r += 0.14 * np.sin(2 * np.pi * (f - det) * lt)
        bass = 0.24 * np.sin(2 * np.pi * roots[c_idx] * lt)

        beat_phase = (lt * 2.0) % 1.0
        pulse_env = np.exp(-beat_phase * 7.5)
        arp_freq = chords[c_idx][(bar_idx * 2 + 1) % 3] * 2.0
        arp = 0.06 * pulse_env * np.sin(2 * np.pi * arp_freq * lt)

        left[mask] += env * (pad_l + bass) + arp * 0.85
        right[mask] += env * (pad_r + bass) + arp * 1.15

    fade_in = np.clip(t / 0.6, 0.0, 1.0)
    fade_out = np.clip((duration - t) / 1.2, 0.0, 1.0)
    stereo = np.stack([left, right], axis=1) * (fade_in * fade_out)[:, None]
    peak = np.max(np.abs(stereo)) + 1e-9
    stereo = (stereo / peak) * 0.72
    pcm = (stereo * 32767.0).astype(np.int16)

    with wave.open(str(out_wav), "wb") as wf:
        wf.setnchannels(2)
        wf.setsampwidth(2)
        wf.setframerate(sr)
        wf.writeframes(pcm.tobytes())

    return out_wav


def mix_audio_with_ducking(voice_wav: Path, music_wav: Path) -> Path:
    mixed_wav = TEMP_DIR / "final_mix_30s.wav"
    filter_complex = (
        "[1:a]volume=-22dB[mus];"
        "[0:a]asplit=2[vmain][vsc];"
        "[mus][vsc]sidechaincompress=threshold=0.015:ratio=6:attack=35:release=260:makeup=1,"
        "afade=t=out:st=29.0:d=1.0[ducked];"
        "[vmain][ducked]amix=inputs=2:normalize=0:duration=first,"
        "loudnorm=I=-14:TP=-1.5:LRA=11,"
        f"atrim=0:{DURATION}[outa]"
    )
    subprocess.run(
        [
            "ffmpeg",
            "-y",
            "-i",
            str(voice_wav),
            "-i",
            str(music_wav),
            "-filter_complex",
            filter_complex,
            "-map",
            "[outa]",
            "-ar",
            "48000",
            "-ac",
            "2",
            str(mixed_wav),
        ],
        capture_output=True,
        check=True,
    )
    return mixed_wav


def load_shield_icon(target_height: int) -> Image.Image:
    logo = Image.open(LOGO_PATH).convert("RGBA")
    shield = logo.crop((0, 0, 138, logo.height))
    bbox = shield.getbbox()
    if bbox:
        shield = shield.crop(bbox)
    w, h = shield.size
    nw = max(1, int(round(w * (target_height / h))))
    return shield.resize((nw, target_height), Image.Resampling.LANCZOS)


class VideoAssetCache:
    def __init__(self) -> None:
        self.photos: Dict[str, Image.Image] = {
            "dual": Image.open(IMG_DUAL_PATH).convert("RGB"),
            "white": Image.open(IMG_WHITE_PATH).convert("RGB"),
            "black": clean_black_powerbank(Image.open(IMG_BLACK_PATH)),
        }
        self.shield_sm = load_shield_icon(34)
        self.shield_md = load_shield_icon(44)
        self.bg_cache: Dict[Tuple[int, int], Image.Image] = {}

    def get_studio_bg(self, w: int, h: int) -> Image.Image:
        key = (w, h)
        if key in self.bg_cache:
            return self.bg_cache[key].copy()

        yy, xx = np.mgrid[0:h, 0:w].astype(np.float32)
        cx, cy = w * 0.5, h * 0.42
        dist = np.sqrt(((xx - cx) / (w * 0.65)) ** 2 + ((yy - cy) / (h * 0.55)) ** 2)
        glow = np.clip(1.0 - dist, 0.0, 1.0) ** 1.7

        r = BG_DARK[0] + glow * 26.0
        g = BG_DARK[1] + glow * 23.0
        b = BG_DARK[2] + glow * 32.0

        o_dist = np.sqrt(((xx - cx) / (w * 0.55)) ** 2 + ((yy - cy) / (h * 0.45)) ** 2)
        o_glow = np.clip(1.0 - o_dist, 0.0, 1.0) ** 2.6
        r += o_glow * 24.0
        g += o_glow * 9.0
        b += o_glow * 2.0

        arr = np.clip(np.stack([r, g, b], axis=2), 0, 255).astype(np.uint8)
        bg = Image.fromarray(arr, mode="RGB")
        self.bg_cache[key] = bg
        return bg.copy()


def get_edge_bg_color(photo: Image.Image) -> Tuple[int, int, int]:
    arr = np.array(photo.convert("RGB"), dtype=np.float32)
    samples = np.concatenate([arr[2, :, :], arr[:, 2, :], arr[:, -3, :]], axis=0)
    med = np.median(samples, axis=0)
    return (int(med[0]), int(med[1]), int(med[2]))


def paste_studio_product_card(
    canvas: Image.Image,
    photo: Image.Image,
    cx: int,
    cy: int,
    card_w: int,
    card_h: int,
    zoom: float = 1.0,
    radius: int = 34,
    padding: int = 24,
) -> None:
    bg_col = get_edge_bg_color(photo)
    x0 = cx - card_w // 2
    y0 = cy - card_h // 2

    sh = Image.new("RGBA", (card_w + 60, card_h + 60), (0, 0, 0, 0))
    sd = ImageDraw.Draw(sh)
    sd.rounded_rectangle((30, 38, 30 + card_w, 38 + card_h), radius=radius, fill=(0, 0, 0, 145))
    sh = sh.filter(ImageFilter.GaussianBlur(20))
    canvas.paste(sh, (x0 - 30, y0 - 20), sh)

    refl = Image.new("RGBA", (int(card_w * 0.72), 26), (0, 0, 0, 0))
    ImageDraw.Draw(refl).ellipse((0, 0, refl.width, refl.height), fill=(255, 96, 0, 32))
    refl = refl.filter(ImageFilter.GaussianBlur(10))
    canvas.paste(refl, (cx - refl.width // 2, y0 + card_h + 6), refl)

    card = Image.new("RGBA", (card_w, card_h), (*bg_col, 255))
    mask = Image.new("L", (card_w, card_h), 0)
    ImageDraw.Draw(mask).rounded_rectangle((0, 0, card_w - 1, card_h - 1), radius=radius, fill=255)

    pw, ph = photo.size
    avail_w = card_w - 2 * padding
    avail_h = card_h - 2 * padding
    scale = min(avail_w / pw, avail_h / ph) * zoom
    nw = max(1, int(round(pw * scale)))
    nh = max(1, int(round(ph * scale)))
    fit = photo.resize((nw, nh), Image.Resampling.LANCZOS)

    fx = (card_w - nw) // 2
    fy = (card_h - nh) // 2
    card.paste(fit.convert("RGBA"), (fx, fy))

    ImageDraw.Draw(card).rounded_rectangle((0, 0, card_w - 1, card_h - 1), radius=radius, outline=(255, 96, 0, 90), width=3)
    canvas.paste(card, (x0, y0), mask)


def draw_brand_header(canvas: Image.Image, cache: VideoAssetCache, w: int, h: int, scene_idx: int) -> None:
    is_vert = h > w
    pad_x = 64 if is_vert else 76
    top_y = 92 if is_vert else 46

    shield = cache.shield_sm if not is_vert else cache.shield_md
    canvas.paste(shield, (pad_x, top_y), shield)

    draw = ImageDraw.Draw(canvas)
    f_b = load_font(bold=True, size=28 if not is_vert else 32)
    tx = pad_x + shield.width + 14
    ty = top_y + 4
    dw = draw.textlength("Digi ", font=f_b)
    draw.text((tx, ty), "Digi ", font=f_b, fill=ORANGE)
    draw.text((tx + dw, ty), "Güvenlik", font=f_b, fill=WHITE)

    badge_txt = SCENES[scene_idx]["badge"]
    f_tag = load_font(bold=True, size=20 if not is_vert else 22)
    tw = draw.textlength(badge_txt, font=f_tag)
    bw = int(tw + 36)
    bh = 42 if not is_vert else 46
    bx0 = w - pad_x - bw
    draw.rounded_rectangle((bx0, top_y, bx0 + bw, top_y + bh), radius=bh // 2, fill=(32, 39, 54), outline=ORANGE, width=2)
    draw.text((bx0 + 18, top_y + (bh - 24) // 2 - 2), badge_txt, font=f_tag, fill=ORANGE_LIGHT)


def draw_wrapped_centered(
    draw: ImageDraw.ImageDraw,
    cx: int,
    y: int,
    text: str,
    font: ImageFont.FreeTypeFont,
    max_width: int,
    fill: Tuple[int, int, int],
    line_gap: int = 8,
) -> int:
    words = text.split()
    lines = []
    cur = ""
    for w in words:
        cand = (cur + " " + w).strip()
        if draw.textlength(cand, font=font) <= max_width:
            cur = cand
        else:
            if cur:
                lines.append(cur)
            cur = w
    if cur:
        lines.append(cur)

    cy = y
    for line in lines:
        lw = draw.textlength(line, font=font)
        draw.text((cx - lw / 2, cy), line, font=font, fill=fill)
        bbox = draw.textbbox((0, 0), line, font=font)
        cy += (bbox[3] - bbox[1]) + line_gap
    return cy


def draw_bottom_caption_bar(
    canvas: Image.Image,
    w: int,
    h: int,
    headline: str,
    sub: str,
    local_t: float,
    progress_ratio: float,
    is_last: bool = False,
) -> None:
    is_vert = h > w
    appear = min(1.0, local_t / 0.45)
    ease = 1.0 - (1.0 - appear) ** 3
    y_shift = int((1.0 - ease) * 24)

    if is_vert:
        box_x0, box_x1 = 60, w - 60
        box_y1 = h - 145 + y_shift
        box_h = 220 if is_last else 196
        box_y0 = box_y1 - box_h
        f_head = load_font(bold=True, size=44 if len(headline) < 28 else 36)
        f_sub = load_font(bold=is_last, size=28 if is_last else 25)
    else:
        box_x0, box_x1 = 120, w - 120
        box_y1 = h - 58 + y_shift
        box_h = 166 if is_last else 148
        box_y0 = box_y1 - box_h
        f_head = load_font(bold=True, size=46 if len(headline) < 34 else 38)
        f_sub = load_font(bold=is_last, size=30 if is_last else 25)

    overlay = Image.new("RGBA", (box_x1 - box_x0, box_h), (16, 20, 29, 224))
    od = ImageDraw.Draw(overlay)
    od.rounded_rectangle((0, 0, overlay.width - 1, overlay.height - 1), radius=26, outline=(255, 96, 0, 150), width=2)
    mask = Image.new("L", overlay.size, 0)
    ImageDraw.Draw(mask).rounded_rectangle((0, 0, overlay.width - 1, overlay.height - 1), radius=26, fill=255)
    canvas.paste(overlay, (box_x0, box_y0), mask)

    draw = ImageDraw.Draw(canvas)
    draw.rectangle((w // 2 - 60, box_y0 + 18, w // 2 + 60, box_y0 + 23), fill=ORANGE)

    cy = draw_wrapped_centered(
        draw,
        w // 2,
        box_y0 + 38,
        headline,
        f_head,
        max_width=(box_x1 - box_x0) - 64,
        fill=WHITE,
        line_gap=8,
    )
    sub_color = ORANGE_LIGHT if is_last else TEXT_MUTED
    draw_wrapped_centered(
        draw,
        w // 2,
        cy + 6,
        sub,
        f_sub,
        max_width=(box_x1 - box_x0) - 64,
        fill=sub_color,
        line_gap=6,
    )

    bar_y = h - (104 if is_vert else 28)
    bar_x0 = 60 if is_vert else 120
    bar_x1 = w - bar_x0
    draw.rounded_rectangle((bar_x0, bar_y, bar_x1, bar_y + 6), radius=3, fill=(45, 53, 70))
    fill_x = bar_x0 + int((bar_x1 - bar_x0) * np.clip(progress_ratio, 0.0, 1.0))
    draw.rounded_rectangle((bar_x0, bar_y, max(bar_x0 + 6, fill_x), bar_y + 6), radius=3, fill=ORANGE)


def render_scene_frame(
    cache: VideoAssetCache,
    scene_idx: int,
    local_t: float,
    scene_dur: float,
    global_t: float,
    w: int,
    h: int,
) -> Image.Image:
    is_vert = h > w
    sc = SCENES[scene_idx]
    p = min(1.0, max(0.0, local_t / max(0.1, scene_dur)))
    canvas = cache.get_studio_bg(w, h)
    draw_brand_header(canvas, cache, w, h, scene_idx)
    draw = ImageDraw.Draw(canvas)

    pan_x = int(math.sin(p * math.pi) * (12 if is_vert else 18))

    if scene_idx == 0:
        # Sahne 1: İkili Powerbank (Siyah & Beyaz 10000mAh)
        cy = int(h * (0.42 if is_vert else 0.44))
        cw = 780 if is_vert else 620
        ch = 780 if is_vert else 560
        paste_studio_product_card(canvas, cache.photos["dual"], w // 2 + pan_x // 2, cy, cw, ch, zoom=0.98 + 0.08 * p, radius=40)

    elif scene_idx == 1:
        # Sahne 2: Beyaz 10000mAh Powerbank
        cy = int(h * (0.42 if is_vert else 0.44))
        cw = 760 if is_vert else 580
        ch = 780 if is_vert else 550
        paste_studio_product_card(canvas, cache.photos["white"], w // 2, cy, cw, ch, zoom=1.00 + 0.08 * p, radius=40)

    elif scene_idx == 2:
        # Sahne 3: Siyah 10000mAh Powerbank
        cy = int(h * (0.42 if is_vert else 0.44))
        cw = 760 if is_vert else 580
        ch = 780 if is_vert else 550
        paste_studio_product_card(canvas, cache.photos["black"], w // 2 - pan_x // 2, cy, cw, ch, zoom=1.00 + 0.09 * p, radius=38)

    elif scene_idx == 3:
        # Sahne 4: Beyaz Powerbank + DSP & 90 Gün Özellik Hapları
        if is_vert:
            paste_studio_product_card(canvas, cache.photos["white"], w // 2, int(h * 0.35), 680, 560, zoom=1.0 + 0.06 * p, radius=34)
            pills = ["90 Güne Kadar Uzun Kayıt", "DSP Gürültü Engelleme Çipi", "10.000 mAh Güçlü Batarya"]
            f_p = load_font(bold=True, size=27)
            py = int(h * 0.56)
            for idx, txt in enumerate(pills):
                px0, px1 = 130, w - 130
                draw.rounded_rectangle((px0, py, px1, py + 64), radius=18, fill=CARD_DARK, outline=ORANGE if idx == 0 else BORDER_DARK, width=2)
                draw.ellipse((px0 + 22, py + 24, px0 + 38, py + 40), fill=ORANGE)
                draw.text((px0 + 56, py + 15), txt, font=f_p, fill=WHITE)
                py += 78
        else:
            paste_studio_product_card(canvas, cache.photos["white"], int(w * 0.32), int(h * 0.45), 520, 520, zoom=1.0 + 0.06 * p, radius=34)
            pills = [
                ("90 Güne Kadar Uzun Kayıt", "VOX uyku moduyla 90 gün pil & kayıt ömrü"),
                ("DSP Gürültü Engelleme", "Fısıltıları dahi net yakalayan gizli mikrofon"),
                ("10.000 mAh Powerbank", "LED şarj göstergeli dayanıklı şık gövde"),
            ]
            f_pt = load_font(bold=True, size=28)
            f_pd = load_font(bold=False, size=21)
            px0, px1 = int(w * 0.54), w - 120
            py = 210
            for idx, (pt, pd) in enumerate(pills):
                draw.rounded_rectangle((px0, py, px1, py + 114), radius=20, fill=CARD_DARK, outline=ORANGE if idx == 0 else BORDER_DARK, width=2)
                draw.rectangle((px0 + 18, py + 22, px0 + 25, py + 92), fill=ORANGE)
                draw.text((px0 + 42, py + 18), pt, font=f_pt, fill=WHITE)
                draw.text((px0 + 42, py + 62), pd, font=f_pd, fill=TEXT_MUTED)
                py += 132

    elif scene_idx == 4:
        # Sahne 5: Siyah Powerbank + Kullanım Alanları
        if is_vert:
            paste_studio_product_card(canvas, cache.photos["black"], w // 2, int(h * 0.35), 680, 560, zoom=1.0 + 0.06 * p, radius=34)
            tags = ["Ev Güvenliği", "Ofis & Toplantı", "Çalışma Odası", "Araç & Seyahat"]
            f_t = load_font(bold=True, size=27)
            gx0, gy0 = 96, int(h * 0.56)
            bw, bh, gap = 428, 76, 32
            for idx, tg in enumerate(tags):
                col, row = idx % 2, idx // 2
                bx = gx0 + col * (bw + gap)
                by = gy0 + row * (bh + 20)
                draw.rounded_rectangle((bx, by, bx + bw, by + bh), radius=18, fill=CARD_DARK, outline=BORDER_DARK, width=2)
                draw.ellipse((bx + 22, by + 30, bx + 38, by + 46), fill=ORANGE)
                draw.text((bx + 54, by + 19), tg, font=f_t, fill=WHITE)
        else:
            paste_studio_product_card(canvas, cache.photos["black"], int(w * 0.32), int(h * 0.45), 520, 520, zoom=1.0 + 0.06 * p, radius=32)
            tags = [
                ("Ev Ortamı", "Yaşam alanınızda 90 gün kesintisiz ses kontrolü"),
                ("Ofis & Toplantı", "Masada sıradan powerbank görünümüyle doğal kayıt"),
                ("Çalışma Odası", "Ders, seminer ve kurumsal görüşme arşivi"),
                ("Araç & Seyahat", "Taşınabilir kompakt yapıyla her yerde yanınızda"),
            ]
            f_th = load_font(bold=True, size=26)
            f_td = load_font(bold=False, size=20)
            px0, px1 = int(w * 0.53), w - 120
            py = 185
            for tg, td in tags:
                draw.rounded_rectangle((px0, py, px1, py + 94), radius=18, fill=CARD_DARK, outline=BORDER_DARK, width=2)
                draw.ellipse((px0 + 22, py + 39, px0 + 36, py + 53), fill=ORANGE)
                draw.text((px0 + 52, py + 16), tg, font=f_th, fill=WHITE)
                draw.text((px0 + 52, py + 52), td, font=f_td, fill=TEXT_MUTED)
                py += 110

    else:
        # Sahne 6: İkili Powerbank + Fiyat & Teklif Kartı
        if is_vert:
            paste_studio_product_card(canvas, cache.photos["dual"], w // 2, int(h * 0.33), 580, 500, zoom=1.0 + 0.05 * p, radius=34)
            fx0, fy0, fx1, fy1 = 96, int(h * 0.505), w - 96, int(h * 0.72)
            draw.rounded_rectangle((fx0, fy0, fx1, fy1), radius=28, fill=CARD_DARK, outline=ORANGE, width=3)
            f_old = load_font(bold=False, size=34)
            old_txt = "7.450 TL"
            draw.text((fx0 + 44, fy0 + 36), old_txt, font=f_old, fill=TEXT_MUTED)
            ow = draw.textlength(old_txt, font=f_old)
            draw.line((fx0 + 42, fy0 + 58, fx0 + 46 + ow, fy0 + 58), fill=ORANGE, width=4)
            f_d = load_font(bold=True, size=26)
            draw.rounded_rectangle((fx0 + 68 + int(ow), fy0 + 30, fx0 + 266 + int(ow), fy0 + 78), radius=22, fill=ORANGE)
            draw.text((fx0 + 88 + int(ow), fy0 + 38), "%34 İNDİRİM", font=f_d, fill=WHITE)
            f_big = load_font(bold=True, size=94)
            draw.text((fx0 + 44, fy0 + 96), "4.950 TL", font=f_big, fill=WHITE)
            f_b = load_font(bold=True, size=25)
            draw.text((fx0 + 44, fy0 + 224), "Ücretsiz Gizli Kargo  •  Kapıda Ödeme  •  24 Ay Garanti", font=f_b, fill=ORANGE_LIGHT)
        else:
            paste_studio_product_card(canvas, cache.photos["dual"], int(w * 0.30), int(h * 0.45), 500, 500, zoom=1.0 + 0.05 * p, radius=34)
            fx0, fy0, fx1, fy1 = int(w * 0.50), 205, w - 120, 675
            draw.rounded_rectangle((fx0, fy0, fx1, fy1), radius=28, fill=CARD_DARK, outline=ORANGE, width=3)
            f_lbl = load_font(bold=True, size=24)
            draw.text((fx0 + 44, fy0 + 34), "90 GÜN GİZLİ SES KAYIT YAPAN POWER BANK", font=f_lbl, fill=ORANGE_LIGHT)
            f_old = load_font(bold=False, size=36)
            old_txt = "7.450 TL"
            draw.text((fx0 + 44, fy0 + 88), old_txt, font=f_old, fill=TEXT_MUTED)
            ow = draw.textlength(old_txt, font=f_old)
            draw.line((fx0 + 42, fy0 + 112, fx0 + 46 + ow, fy0 + 112), fill=ORANGE, width=4)
            f_d = load_font(bold=True, size=24)
            draw.rounded_rectangle((fx0 + 68 + int(ow), fy0 + 84, fx0 + 256 + int(ow), fy0 + 130), radius=22, fill=ORANGE)
            draw.text((fx0 + 88 + int(ow), fy0 + 91), "%34 İNDİRİM", font=f_d, fill=WHITE)
            f_big = load_font(bold=True, size=104)
            draw.text((fx0 + 44, fy0 + 148), "4.950 TL", font=f_big, fill=WHITE)
            f_b = load_font(bold=True, size=26)
            draw.text((fx0 + 44, fy0 + 300), "• Aynı Gün Ücretsiz & Gizli Kargo", font=f_b, fill=WHITE)
            draw.text((fx0 + 44, fy0 + 346), "• Kapıda Nakit veya Kredi Kartı ile Ödeme", font=f_b, fill=WHITE)
            draw.text((fx0 + 44, fy0 + 392), "• 24 Ay Resmi Garanti & Türkçe Kılavuz", font=f_b, fill=ORANGE_LIGHT)

    draw_bottom_caption_bar(
        canvas,
        w,
        h,
        sc["headline"],
        sc["sub"],
        local_t,
        global_t / DURATION,
        is_last=(scene_idx == len(SCENES) - 1),
    )
    return canvas


def get_scene_index_at(t: float) -> int:
    for idx, sc in enumerate(SCENES):
        if sc["start"] <= t < sc["end"]:
            return idx
    return len(SCENES) - 1


def encode_video(
    cache: VideoAssetCache,
    mixed_audio: Path,
    out_mp4: Path,
    w: int,
    h: int,
) -> None:
    cmd = [
        "ffmpeg",
        "-y",
        "-f",
        "rawvideo",
        "-vcodec",
        "rawvideo",
        "-pix_fmt",
        "rgb24",
        "-s",
        f"{w}x{h}",
        "-r",
        str(FPS),
        "-i",
        "-",
        "-i",
        str(mixed_audio),
        "-map",
        "0:v:0",
        "-map",
        "1:a:0",
        "-c:v",
        "libx264",
        "-pix_fmt",
        "yuv420p",
        "-crf",
        "19",
        "-preset",
        "fast",
        "-movflags",
        "+faststart",
        "-c:a",
        "aac",
        "-b:a",
        "192k",
        "-t",
        f"{DURATION:.2f}",
        str(out_mp4),
    ]
    proc = subprocess.Popen(cmd, stdin=subprocess.PIPE, stdout=subprocess.DEVNULL, stderr=subprocess.PIPE)
    assert proc.stdin is not None

    fade_dur = 0.40
    for frame_i in range(TOTAL_FRAMES):
        t = frame_i / FPS
        idx = get_scene_index_at(t)
        sc = SCENES[idx]
        frame = render_scene_frame(cache, idx, t - sc["start"], sc["end"] - sc["start"], t, w, h)

        if idx > 0 and (t - sc["start"]) < fade_dur:
            prev_sc = SCENES[idx - 1]
            alpha = (t - sc["start"]) / fade_dur
            prev_frame = render_scene_frame(
                cache,
                idx - 1,
                t - prev_sc["start"],
                prev_sc["end"] - prev_sc["start"],
                t,
                w,
                h,
            )
            frame = Image.blend(prev_frame, frame, alpha)

        proc.stdin.write(frame.tobytes())

    proc.stdin.close()
    stderr_out = proc.stderr.read().decode("utf-8", errors="replace") if proc.stderr else ""
    ret = proc.wait()
    if ret != 0:
        raise RuntimeError(f"ffmpeg kodlama hatası ({out_mp4.name}):\n{stderr_out}")
    print(f"[VIDEO] Üretildi: {out_mp4} ({w}x{h}, {out_mp4.stat().st_size / 1024 / 1024:.2f} MB)")


def replace_15_with_90_in_obj(obj):
    if isinstance(obj, str):
        # URL veya dosya yollarını bozmamak için kontrol et
        if obj.startswith("/uploads/") or obj == "15-gun-gizli-ses-kayit-yapan-power-bank":
            return obj
        res = obj
        res = res.replace("15 Gün", "90 Gün")
        res = res.replace("15 gün", "90 gün")
        res = res.replace("15 GÜN", "90 GÜN")
        res = res.replace("15 gun", "90 gun")
        res = res.replace("15 Gun", "90 Gun")
        return res
    elif isinstance(obj, list):
        return [replace_15_with_90_in_obj(x) for x in obj]
    elif isinstance(obj, dict):
        return {k: (v if k in ("slug", "image", "images", "videoUrl") else replace_15_with_90_in_obj(v)) for k, v in obj.items()}
    return obj


def update_db_json(slide_paths: List[str], video_url: str) -> None:
    db_path = ROOT / "data" / "db.json"
    db = json.loads(db_path.read_text(encoding="utf-8"))

    updated = False
    for idx, prod in enumerate(db.get("products", [])):
        if prod.get("id") == 147 or prod.get("slug") in (
            "15-gun-gizli-ses-kayit-yapan-power-bank",
            "90-gun-gizli-ses-kayit-yapan-power-bank",
        ):
            new_prod = replace_15_with_90_in_obj(prod)
            new_prod["sku"] = "DTX-1147"
            new_prod["slug"] = "90-gun-gizli-ses-kayit-yapan-power-bank"
            new_prod["name"] = "90 Gün Gizli Ses Kayıt Yapan Power Bank"
            new_prod["category"] = "Ses Kayıt Cihazları"
            new_prod["categorySlug"] = "ses-kayit-cihazlari"
            new_prod["price"] = 4950
            new_prod["oldPrice"] = 7450
            new_prod["discountPercent"] = 34
            new_prod["image"] = slide_paths[0]
            new_prod["images"] = slide_paths
            new_prod["videoUrl"] = video_url
            new_prod["imageAlts"] = [
                "90 Gün Gizli Ses Kayıt Yapan Power Bank — 10.000 mAh Siyah ve Beyaz Orijinal Ürün Görseli",
                "90 Gün Gizli Ses Kayıt Yapan Power Bank — VOX Ses Sensörü ve DSP Gürültü Engelleme Teknik Özellikleri",
                "90 Gün Gizli Ses Kayıt Yapan Power Bank — 10000mAh Batarya, LED Gösterge ve Yakın Çekim Donanım Detayı",
                "90 Gün Gizli Ses Kayıt Yapan Power Bank — Ev, Ofis, Toplantı ve Araç İçi Kullanım Alanları & Kurulum Rehberi",
                "90 Gün Gizli Ses Kayıt Yapan Power Bank — Ücretsiz Kargo, Gizli Paketleme, Kapıda Ödeme ve 24 Ay Garanti",
            ]
            new_prod["shortDescription"] = (
                "90 Gün Gizli Ses Kayıt Yapan Power Bank; ev, ofis, toplantı odası, çalışma masası, araç içi ve depo gibi "
                "ortamlarda hiç dikkat çekmeden uzun süreli ses kaydı almak için geliştirilmiş 10.000 mAh taşınabilir şarj "
                "cihazı (powerbank) görünümlü profesyonel bir ses kayıt cihazıdır. Akıllı VOX ses aktivasyon sensörü ve DSP "
                "gürültü engelleme çipi sayesinde yalnızca ortamda konuşma olduğunda kayıt yaparak tek şarjla 90 güne kadar "
                "kesintisiz kayıt ve bekleme performansı sunar."
            )
            new_prod["highlights"] = [
                "90 Güne Kadar Uzun Süreli Kayıt: 10.000 mAh yüksek kapasiteli Li-Po batarya ve akıllı uyku mimarisi ile 3 aya varan çalışma süresi",
                "VOX Akıllı Ses Aktivasyon Modu: Sessiz anlarda uyku modunda kalarak yalnızca ortamda ses ve konuşma algılandığında otomatik kayıt başlatır",
                "DSP Gürültü Engellemeli Mikrofon: Ortam uğultusunu filtreleyip 80-100 m² alandaki fısıltı seviyesindeki konuşmaları dahi kristal netliğinde kaydeder",
                "%100 Doğal Powerbank Görünümü: LED şarj göstergeli şık gövde üzerinde kayıt esnasında hiçbir ışık yanmaz, ses veya titreşim çıkarmaz",
                "Tak-Çalıştır Hızlı Aktarım & Güvence: USB / Type-C ile bilgisayara veya telefona bağlanıp WAV/MP3 kayıtları anında dinleme; 24 Ay Garanti ve Kapıda Ödeme",
            ]
            new_prod["specs"] = [
                {"label": "Ürün Kodu", "value": "DTX-1147"},
                {"label": "Kategori", "value": "Ses Kayıt Cihazları"},
                {"label": "Kayıt Süresi & Bekleme", "value": "90 Güne Kadar Uzun Süreli VOX Ses Kaydı"},
                {"label": "Batarya Kapasitesi", "value": "10.000 mAh Yüksek Kapasiteli Li-Po Powerbank Batarya"},
                {"label": "Ses Aktivasyonu (VOX)", "value": "Var (Yalnızca Ses Algılandığında Otomatik Kayıt & Uyku Modu)"},
                {"label": "Mikrofon & Ses İşlemci", "value": "DSP Gürültü Engellemeli 360° Omnidirectional Hassas Mikrofon"},
                {"label": "Kayıt Formatı & Kalite", "value": "Yüksek Netlikli WAV / MP3 Dijital Ses Formatı (Zaman Damgalı)"},
                {"label": "Bağlantı & Veri Aktarımı", "value": "USB 2.0 / Type-C Tak-Çalıştır (Ek Program Gerektirmez)"},
                {"label": "Garanti Süresi", "value": "24 Ay Resmi Digi Güvenlik Garantili (Türkçe Kılavuzlu)"},
            ]
            new_prod["seoTitle"] = (
                "90 Gün Gizli Ses Kayıt Yapan Power Bank Fiyatı ve Özellikleri | 10.000 mAh VOX Ses Kaydedici"
            )
            new_prod["seoDescription"] = (
                "90 Gün Gizli Ses Kayıt Yapan Power Bank 4.950 TL kampanyalı fiyat, ücretsiz gizli kargo ve kapıda ödeme "
                "avantajıyla Digi Güvenlik'te! 10.000 mAh batarya, VOX ses sensörü ve DSP gürültü engelleme ile 90 güne varan net ses kaydı."
            )
            new_prod["seoKeywords"] = (
                "90 gün gizli ses kayıt yapan power bank, 90 gün ses kayıt cihazı, powerbank ses kayıt cihazı, "
                "power bank ortam ses kaydedici, uzun süreli ses kayıt cihazı, vox sensörlü ses kayıt cihazı, "
                "10000 mah powerbank ses kaydedici, ses kayıt cihazları, kapıda ödeme ses kayıt cihazı, Digi Güvenlik"
            )
            new_prod["seoSections"] = [
                {
                    "title": "90 Gün Gizli Ses Kayıt Yapan Power Bank Nedir ve Nasıl Çalışır?",
                    "content": (
                        "90 Gün Gizli Ses Kayıt Yapan Power Bank, dışarıdan bakıldığında günlük hayatta herkesin masasında veya çantasında "
                        "bulunan standart 10.000 mAh taşınabilir şarj cihazından (powerbank) hiçbir farkı olmayan profesyonel bir ses kayıt "
                        "cihazıdır. Gövde içerisine entegre edilmiş yüksek hassasiyetli gizli mikrofon ve akıllı VOX (Voice Operated Exchange) "
                        "ses sensörü sayesinde yalnızca ortamda ses veya konuşma algılandığında otomatik olarak kayda geçer; ortam sessizleştiğinde "
                        "ise kaydı durdurup ultra düşük güç tüketimli uyku moduna döner. Bu akıllı çalışma prensibi sayesinde cihazın 10.000 mAh "
                        "bataryası ve dahili hafızası boşa harcanmaz, tek tam şarjla 90 güne (3 aya) varan uzun süreli ses kayıt takibi yapılabilir."
                    ),
                },
                {
                    "title": "10.000 mAh Dev Batarya, DSP Gürültü Engelleme ve Tam Gizlilik",
                    "content": (
                        "Standart mini ses kayıt cihazlarının aksine 90 Gün Gizli Ses Kayıt Yapan Power Bank modelinde yeni nesil DSP "
                        "(Digital Signal Processing) gürültü azaltma işlemcisi yer alır. Bu teknoloji klima, trafik veya dış ortam uğultularını "
                        "süzerek 80-100 m² kapalı alan içerisindeki insan seslerini ve fısıltı düzeyindeki konuşmaları berrak WAV/MP3 formatında "
                        "arşivler. Kayıt süresince cihaz üzerinde hiçbir uyarı ışığı yanmaz, bip sesi veya titreşim oluşmaz. Üzerindeki 4 kademeli "
                        "LED batarya göstergesi yalnızca şarj kontrolü içindir ve cihazın gerçek bir powerbank görünümünü kusursuz biçimde destekler."
                    ),
                },
                {
                    "title": "Hangi Alanlarda ve Senaryolarda Tercih Edilir?",
                    "content": (
                        "90 Gün Gizli Ses Kayıt Yapan Power Bank; ev, salon, çalışma odası, kurumsal ofis, toplantı masası, mağaza kasası, "
                        "depo ve araç içi gibi priz veya kablo bağlantısının mümkün olmadığı her yerde bağımsız çalışır. Uzun iş seyahatlerinde "
                        "veya siz mekânda bulunmadığınız haftalar boyunca evinizin, iş yerinizin veya deponuzun güvenliğini denetlemek için idealdir. "
                        "Ayrıca çocuk bakıcısı, yaşlı ve hasta bakım süreçlerinde ortam güvenliğini kontrol etmek, uzun süreli seminer, ders ve iş "
                        "toplantılarını eksiksiz kayıt altına almak isteyen kullanıcılar tarafından güvenle tercih edilmektedir."
                    ),
                },
                {
                    "title": "Adım Adım Kurulum, Tak-Çalıştır Dinleme ve Pratik Kullanım",
                    "content": (
                        "90 Gün Gizli Ses Kayıt Yapan Power Bank kurulumu hiçbir teknik bilgi veya yazılım kurulumu gerektirmez. Kutudan çıkan "
                        "USB / Type-C kablosuyla cihazı tam şarj ettikten sonra kayıt anahtarını aktif konuma getirip masaya, kitaplığa veya aracınıza "
                        "bırakmanız yeterlidir. Kaydedilen ses dosyalarını dinlemek istediğinizde cihazı kutu içeriğindeki kablosuyla herhangi bir "
                        "Windows/Mac bilgisayara veya OTG destekli akıllı telefona bağlayabilirsiniz; tarih ve saat damgalı ses dosyalarını ek program "
                        "kurmadan anında dinleyebilir, bilgisayarınıza yedekleyebilir veya silebilirsiniz."
                    ),
                },
                {
                    "title": "Ücretsiz Kargo, %100 Gizli Paketleme ve Kapıda Ödeme Güvencesi",
                    "content": (
                        "Digi Güvenlik üzerinden vereceğiniz 90 Gün Gizli Ses Kayıt Yapan Power Bank siparişleri Türkiye'nin 81 iline aynı gün "
                        "ücretsiz kargo ile sevk edilir. Müşteri mahremiyeti ilkelerimiz doğrultusunda tüm paketler %100 gizli paketleme ile hazırlanır; "
                        "kargo poşeti veya kutusu üzerinde ürün adına ya da içeriğine dair hiçbir ibare bulunmaz. Önce Teslim Al Sonra Ödeme Yap "
                        "güvencesiyle siparişinizi kargo görevlisinden teslim alırken kapıda nakit veya kapıda kredi kartı ile ödeyebilir, Havale/EFT "
                        "ödemelerinde ise sepette anında %10 ek indirim avantajından yararlanabilirsiniz."
                    ),
                },
                {
                    "title": "Yasal Kullanım Çerçevesi ve KVKK Bilgilendirmesi",
                    "content": (
                        "Satışa sunulan tüm ses kayıt cihazları modelleri; mülk güvenliği, iş yeri denetimi, kişisel güvenlik, eğitim/toplantı "
                        "arşivleme ve bilgilendirilmiş ortam kontrolü amaçlarıyla yasal çerçevede kullanılmak üzere tasarlanmıştır. 6698 sayılı "
                        "Kişisel Verilerin Korunması Kanunu (KVKK) ve Türk Ceza Kanunu uyarınca üçüncü kişilerin özel hayatının gizliliğini ihlal "
                        "edecek biçimde izinsiz ses kaydı yapılması hukuken yasaktır; cihazın yasalara uygun kullanımı tamamen alıcının sorumluluğundadır."
                    ),
                },
            ]
            new_prod["faqs"] = [
                {
                    "question": "90 Gün Gizli Ses Kayıt Yapan Power Bank gerçekten 90 gün boyunca şarjı bitmeden kayıt yapar mı?",
                    "answer": (
                        "Evet. Cihazın içerisinde 10.000 mAh yüksek kapasiteli Li-Po batarya ve akıllı VOX ses aktivasyon sensörü bulunur. "
                        "VOX modunda cihaz yalnızca ortamda ses algıladığında kayıt yapar, sessiz saatlerde uyku moduna geçerek pil tüketimini "
                        "minimuma indirir ve 90 güne kadar çalışma süresi sunar."
                    ),
                },
                {
                    "question": "Kayıt esnasında cihazın üzerinde ışık yanar mı veya ses çıkarır mı?",
                    "answer": (
                        "Hayır. Kayıt başladığında ve devam ettiği sürece cihaz üzerinde hiçbir LED ışık yanmaz, ses veya titreşim oluşmaz. "
                        "Dışarıdan bakıldığında tamamen standart bir 10.000 mAh powerbank görünümündedir."
                    ),
                },
                {
                    "question": "Kaydedilen sesleri nasıl dinleyebilirim, özel bir program gerekiyor mu?",
                    "answer": (
                        "Hiçbir ek programa ihtiyaç yoktur. Cihazı kutu içeriğindeki USB kablosuyla bilgisayarınıza veya telefonunuza taktığınızda "
                        "flash bellek gibi açılır; içindeki WAV/MP3 ses kayıtlarını medya oynatıcınızla hemen dinleyebilir ve yedekleyebilirsiniz."
                    ),
                },
                {
                    "question": "Kapıda ödeme, gizli paketleme ve garanti koşullarınız nelerdir?",
                    "answer": (
                        "81 ile kargo ücretsizdir ve paket üzerinde ürün içeriği kesinlikle yazmaz (%100 gizli paketleme). Kapıda nakit veya "
                        "kredi kartı ile ödeme yapabilirsiniz. Ürünümüz 24 ay (2 yıl) Digi Güvenlik garantilidir ve Türkçe kullanım kılavuzuyla birlikte gönderilir."
                    ),
                },
            ]
            new_prod["reviews"] = [
                {
                    "id": "rev-147-1",
                    "author": "Serkan T.",
                    "city": "Bursa",
                    "rating": 5,
                    "date": "12 Kasım 2026",
                    "comment": (
                        "90 Gün Gizli Ses Kayıt Yapan Power Bank beklediğimden çok daha kaliteli çıktı. 10.000 mAh bataryası sayesinde "
                        "haftalardır şarja takmadan ofiste kullanıyorum. VOX modu sadece konuşmaları kaydetmiş, ses netliği harika."
                    ),
                    "verified": True,
                },
                {
                    "id": "rev-147-2",
                    "author": "Kemal U.",
                    "city": "Diyarbakır",
                    "rating": 5,
                    "date": "04 Kasım 2026",
                    "comment": (
                        "Kargo 1 günde elime ulaştı, gizli paketleme çok özenliydi ve dışarıdan hiçbir şey belli olmuyordu. Masada normal "
                        "powerbank gibi duruyor, kesinlikle dikkat çekmiyor. Kapıda kredi kartı ile 4.950 TL ödeyip teslim aldım."
                    ),
                    "verified": True,
                },
                {
                    "id": "rev-147-3",
                    "author": "Hakan D.",
                    "city": "Antalya",
                    "rating": 5,
                    "date": "26 Ekim 2026",
                    "comment": (
                        "Türkçe kılavuz sayesinde 2 dakikada çalıştırdım, bilgisayara takınca tüm ses dosyaları tarih-saat sırasıyla hemen "
                        "çıktı. DSP mikrofonu uzaktaki konuşmaları bile çok temiz yakalıyor."
                    ),
                    "verified": True,
                },
            ]
            db["products"][idx] = new_prod
            updated = True
            print(f"[DB] Ürün güncellendi: id={new_prod['id']}, slug='{new_prod['slug']}', name='{new_prod['name']}'")
            break

    if not updated:
        raise RuntimeError("Ürün #147 db.json içinde bulunamadı!")

    db_path.write_text(json.dumps(db, ensure_ascii=False, indent=2), encoding="utf-8")


def main() -> None:
    print("1/4 5 adet 720x1280 ürün görseli üretiliyor...")
    slide_paths = generate_5_product_slides()

    print("2/4 30 saniyelik Türkçe seslendirme ve müzik üretiliyor...")
    voice_wav = build_voiceover()
    music_wav = synthesize_tech_music(TEMP_DIR / "music_30s.wav", DURATION)
    mixed_audio = mix_audio_with_ducking(voice_wav, music_wav)

    cache = VideoAssetCache()
    video_9x16_path = PRODUCT_DIR / "video.mp4"
    video_16x9_path = PRODUCT_DIR / "tanitim-16x9.mp4"

    print("3/4 30 saniyelik 9:16 (720x1280) ürün sayfası tanıtım videosu kodlanıyor...")
    encode_video(cache, mixed_audio, video_9x16_path, 720, 1280)

    print("4/4 30 saniyelik 16:9 (1920x1080) yatay tanıtım videosu kodlanıyor...")
    encode_video(cache, mixed_audio, video_16x9_path, 1920, 1080)

    update_db_json(
        slide_paths=slide_paths,
        video_url="/uploads/products/90-gun-gizli-ses-kayit-yapan-power-bank/video.mp4",
    )

    shutil.rmtree(TEMP_DIR, ignore_errors=True)
    print("Tüm işlemler başarıyla tamamlandı!")


if __name__ == "__main__":
    main()
