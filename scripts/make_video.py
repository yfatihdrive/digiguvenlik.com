"""
Digi Güvenlik - DTX-1010 (30 Gün Ses Kayıt Cihazı)
Bölüm B: 30.0 sn Türkçe seslendirmeli 9:16 ve 16:9 MP4 tanıtım videosu + seslendirme.mp3 + altyazi.srt
Tek komutla çalıştırılabilir: python scripts/make_video.py
"""

from __future__ import annotations

import asyncio
import math
import os
import shutil
import subprocess
import wave
from pathlib import Path
from typing import Dict, List, Tuple

import edge_tts
import numpy as np
from PIL import Image, ImageDraw, ImageFilter, ImageFont

ROOT = Path(__file__).resolve().parent.parent
ASSETS_DIR = ROOT / "assets" / "images"
OUT_DIR = ROOT / "output"
AUDIO_OUT_DIR = OUT_DIR / "ses-ve-altyazi"
TEMP_DIR = OUT_DIR / "_tmp_build"
LOGO_PATH = ROOT / "public" / "digi-guvenlik-logo.png"

FPS = 30
DURATION = 30.0
TOTAL_FRAMES = int(FPS * DURATION)  # 900 kare

ORANGE = (255, 96, 0)         # #FF6000
ORANGE_LIGHT = (255, 138, 64)
BG_DARK = (14, 18, 25)        # #0E1219
BG_MID = (23, 29, 41)         # #171D29
CARD_DARK = (26, 32, 44)      # #1A202C
BORDER_DARK = (52, 62, 82)
WHITE = (255, 255, 255)
TEXT_MUTED = (182, 192, 208)

# Sahne zamanları (toplam 30.0 sn).
# Sahne 1-4 tam 5.0'er sn; Sahne 6 seslendirmesi 16 kelimelik yoğun teklif metni
# olduğu için %8 hız sınırını aşmadan rahat sığması adına 24.20–30.00 sn (5.80 sn) ayrıldı.
SCENES = [
    {
        "id": "s1",
        "start": 0.00,
        "end": 5.00,
        "audio_start": 0.25,
        "tts": "Kayıt almak için sürekli cihazın başında mı bekliyorsunuz?",
        "srt": "Kayıt almak için sürekli cihazın başında mı bekliyorsunuz?",
        "headline": "Bekleme. Kayıt kendisi alsın.",
        "sub": "Akıllı Ses Sensörü ile Zahmetsiz Takip",
        "badge": "DTX-1010",
    },
    {
        "id": "s2",
        "start": 5.00,
        "end": 10.00,
        "audio_start": 5.22,
        "tts": "Digi Güvenlik D T X bin on ile tanışın: otuz güne kadar uzun süreli ses kaydı.",
        "srt": "Digi Güvenlik DTX-1010 ile tanışın: 30 güne kadar uzun süreli ses kaydı.",
        "headline": "30 GÜNE KADAR KAYIT",
        "sub": "Düşük Güç Tüketimli Devre • Li-Po Şarjlı Batarya",
        "badge": "DİGİ GÜVENLİK",
    },
    {
        "id": "s3",
        "start": 10.00,
        "end": 15.00,
        "audio_start": 10.22,
        "tts": "Ses sensörü sayesinde yalnızca ses algılandığında kayıt yapar.",
        "srt": "Ses sensörü sayesinde yalnızca ses algılandığında kayıt yapar.",
        "headline": "SES ALGILAYINCA KAYDEDER",
        "sub": "VOX Ses Sensörü • Gereksiz Boşluk Yok",
        "badge": "VOX SENSÖR",
    },
    {
        "id": "s4",
        "start": 15.00,
        "end": 20.00,
        "audio_start": 15.22,
        "tts": "D S P gürültü engelleme ile kayıtlar net, VAV ya da M P üç formatında.",
        "srt": "DSP gürültü engelleme ile kayıtlar net, WAV ya da MP3 formatında.",
        "headline": "DSP GÜRÜLTÜ ENGELLEME • WAV / MP3",
        "sub": "Net Ses Kalitesi • Dayanıklı Kasa",
        "badge": "DSP TEKNOLOJİ",
    },
    {
        "id": "s5",
        "start": 20.00,
        "end": 24.20,
        "audio_start": 19.86,
        "tts": "Tayp Si ile saniyeler içinde aktarın. Ev, ofis, çalışma odası ve depo için.",
        "srt": "Type-C ile saniyeler içinde aktarın. Ev, ofis, çalışma odası ve depo için.",
        "headline": "TYPE-C • EV • OFİS • DEPO",
        "sub": "USB 2.0 / Type-C Hızlı Aktarım • Çalışma Odası",
        "badge": "KULLANIM ALANLARI",
    },
    {
        "id": "s6",
        "start": 24.20,
        "end": 30.00,
        "audio_start": 24.12,
        "tts": "Yüzde otuz yedi indirimle dört bin iki yüz elli lira. Aynı gün ücretsiz kargo, kapıda ödeme, yirmi dört ay garanti.",
        "srt": "%37 indirimle 4.250 TL. Aynı gün ücretsiz kargo, kapıda ödeme, 24 ay garanti.",
        "headline": "4.250 TL • %37 İNDİRİM • 24 AY GARANTİ",
        "sub": "digiguvenlik.company",
        "badge": "AVANTAJLI TEKLİF",
    },
]


# ---------------------------------------------------------------------------
# YARDIMCI FONKSİYONLAR
# ---------------------------------------------------------------------------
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


def format_srt_time(seconds: float) -> str:
    ms = int(round(max(0.0, seconds) * 1000))
    hh = ms // 3600000
    mm = (ms % 3600000) // 60000
    ss = (ms % 60000) // 1000
    rem = ms % 1000
    return f"{hh:02d}:{mm:02d}:{ss:02d},{rem:03d}"


def load_shield_icon(target_height: int) -> Image.Image:
    logo = Image.open(LOGO_PATH).convert("RGBA")
    shield = logo.crop((0, 0, 138, logo.height))
    bbox = shield.getbbox()
    if bbox:
        shield = shield.crop(bbox)
    w, h = shield.size
    nw = max(1, int(round(w * (target_height / h))))
    return shield.resize((nw, target_height), Image.Resampling.LANCZOS)


def load_clean_photo(name: str) -> Image.Image:
    im = Image.open(ASSETS_DIR / name).convert("RGB")
    w, h = im.size
    if name == "03_urun_solo.png":
        im = im.crop((0, 0, w, 314))  # Alttaki 65x32x17mm kutusunu çıkar
    elif name == "02_detay_klips.png":
        im = im.crop((24, 0, w, h))   # Sol karusel ok izini temizle
    elif name == "05_koyu_dalga.jpg":
        im = im.crop((24, 0, w, h))
    elif name == "06_koyu_el.jpg":
        im = im.crop((18, 0, w, h))
    elif name == "01_el_beyaz.png":
        im = im.crop((0, 95, w, h))
    return im


def get_edge_bg_color(photo: Image.Image) -> Tuple[int, int, int]:
    arr = np.array(photo.convert("RGB"), dtype=np.float32)
    samples = np.concatenate([arr[2, :, :], arr[:, 2, :], arr[:, -3, :]], axis=0)
    med = np.median(samples, axis=0)
    return (int(med[0]), int(med[1]), int(med[2]))


# ---------------------------------------------------------------------------
# 1) SESLENDİRME + ALTYAZI + ARKA PLAN MÜZİĞİ
# ---------------------------------------------------------------------------
async def _tts_save(text: str, out_path: Path, rate: str, pitch: str) -> None:
    comm = edge_tts.Communicate(text, "tr-TR-AhmetNeural", rate=rate, pitch=pitch)
    await comm.save(str(out_path))


def build_voiceover_and_srt() -> Tuple[Path, List[Tuple[float, float]]]:
    """
    edge-tts (tr-TR-AhmetNeural) ile cümleleri ayrı ayrı üretir,
    boşlukları temizler, gerekirse max %8 (atempo<=1.08) hızlandırır ve
    tam 30.0 sn'lik seslendirme.mp3 + altyazi.srt oluşturur.
    """
    TEMP_DIR.mkdir(parents=True, exist_ok=True)
    AUDIO_OUT_DIR.mkdir(parents=True, exist_ok=True)

    # Doğallık için s1..s4'te +3% (en doğal spiker temposu), s5..s6'da +5%
    async def generate_all() -> None:
        tasks = []
        for sc in SCENES:
            rate = "+5%" if sc["id"] in ("s5", "s6") else "+3%"
            raw_mp3 = TEMP_DIR / f"{sc['id']}_raw.mp3"
            tasks.append(_tts_save(sc["tts"], raw_mp3, rate=rate, pitch="-1Hz"))
        await asyncio.gather(*tasks)

    asyncio.run(generate_all())

    processed_clips: List[Tuple[dict, Path, float, float]] = []
    speech_intervals: List[Tuple[float, float]] = []

    for i, sc in enumerate(SCENES):
        raw_mp3 = TEMP_DIR / f"{sc['id']}_raw.mp3"
        trimmed_wav = TEMP_DIR / f"{sc['id']}_trim.wav"
        # Dış sessizlikleri kes; uzun iç duraklamaları (0.14s üstü) yumuşakça kısalt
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
        # Sahne sonundan ve sonraki cümleden 0.22 sn nefes payı bırak
        next_audio_start = SCENES[i + 1]["audio_start"] if i + 1 < len(SCENES) else DURATION - 0.12
        max_allowed = max(1.0, min(sc["end"], next_audio_start) - sc["audio_start"] - 0.20)
        if i == len(SCENES) - 1:
            max_allowed = DURATION - sc["audio_start"] - 0.12

        final_wav = TEMP_DIR / f"{sc['id']}_final.wav"
        if dur > max_allowed:
            tempo = min(1.08, dur / max_allowed)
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
        print(f"[TTS] {sc['id']}: {a_start:.2f}s -> {a_end:.2f}s (süre={dur:.2f}s, limit={max_allowed:.2f}s)")
        processed_clips.append((sc, final_wav, a_start, a_end))
        speech_intervals.append((a_start, a_end))

    # 30.0 sn tam seslendirme kanalı oluştur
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

    # seslendirme.mp3 kaydet
    voice_mp3 = AUDIO_OUT_DIR / "seslendirme.mp3"
    subprocess.run(
        [
            "ffmpeg",
            "-y",
            "-i",
            str(voice_wav),
            "-af",
            "loudnorm=I=-16:TP=-1.5:LRA=11",
            "-c:a",
            "libmp3lame",
            "-b:a",
            "192k",
            str(voice_mp3),
        ],
        capture_output=True,
        check=True,
    )

    # altyazi.srt yaz
    srt_path = AUDIO_OUT_DIR / "altyazi.srt"
    srt_lines = []
    for idx, (sc, _, a_start, a_end) in enumerate(processed_clips, start=1):
        srt_lines.append(f"{idx}\n{format_srt_time(a_start)} --> {format_srt_time(a_end)}\n{sc['srt']}\n")
    srt_path.write_text("\n".join(srt_lines), encoding="utf-8")

    return voice_wav, speech_intervals


def synthesize_tech_music(out_wav: Path, duration: float = 30.0) -> Path:
    """
    Telifsiz, yumuşak modern teknoloji ambient fon müziği üretir (48 kHz stereo).
    Am9 -> Fmaj7 -> Cmaj7 -> G6 akor döngüsü + yumuşak nabız + alt bas.
    """
    sr = 48000
    n = int(sr * duration)
    t = np.linspace(0, duration, n, endpoint=False, dtype=np.float64)

    # Akorlar (Hz): her biri 5 sn veya 2.5 sn yürüyüş (120 BPM = 0.5 sn vuruş)
    chords = [
        [220.00, 261.63, 329.63, 392.00, 493.88],  # Am9
        [174.61, 220.00, 261.63, 329.63, 349.23],  # Fmaj7
        [196.00, 261.63, 329.63, 392.00, 493.88],  # Cmaj7/G
        [196.00, 246.94, 293.66, 329.63, 392.00],  # G6
    ]
    roots = [110.00, 87.31, 130.81, 98.00]

    left = np.zeros(n, dtype=np.float64)
    right = np.zeros(n, dtype=np.float64)

    bar_len = 3.75  # 30 sn = 8 bar (2 döngü)
    for bar_idx in range(8):
        c_idx = bar_idx % len(chords)
        t0 = bar_idx * bar_len
        t1 = (bar_idx + 1) * bar_len
        mask = (t >= t0) & (t < t1)
        lt = t[mask] - t0

        # Yumuşak akor zarfı
        env = np.sin(np.pi * np.clip(lt / bar_len, 0, 1)) ** 0.45
        # Sıcak pad (hafif detune stereo)
        pad_l = np.zeros_like(lt)
        pad_r = np.zeros_like(lt)
        for fi, f in enumerate(chords[c_idx]):
            det = 0.35 * ((fi % 2) * 2 - 1)
            pad_l += 0.14 * np.sin(2 * np.pi * (f + det) * lt)
            pad_r += 0.14 * np.sin(2 * np.pi * (f - det) * lt)
        # Yumuşak alt bas
        bass = 0.24 * np.sin(2 * np.pi * roots[c_idx] * lt)

        # Sakin arpej / teknoloji nabzı (saniyede 2 vuruş)
        beat_phase = (lt * 2.0) % 1.0
        pulse_env = np.exp(-beat_phase * 7.5)
        arp_freq = chords[c_idx][(bar_idx * 2 + 1) % 3] * 2.0
        arp = 0.06 * pulse_env * np.sin(2 * np.pi * arp_freq * lt)

        left[mask] += env * (pad_l + bass) + arp * 0.85
        right[mask] += env * (pad_r + bass) + arp * 1.15

    # Genel fade-in (0.6s) ve fade-out (1.2s)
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
    """
    Müziği -22 dB seviyesine indirir, konuşma sırasında sidechaincompress ile otomatik kısar,
    son 1 sn fade-out uygular ve -14 LUFS civarına normalize eder.
    """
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


# ---------------------------------------------------------------------------
# 2) GÖRSEL SAHNE MOTORU (1080x1920 ve 1920x1080, 30 fps)
# ---------------------------------------------------------------------------
class AssetCache:
    def __init__(self) -> None:
        self.photos: Dict[str, Image.Image] = {
            "el_beyaz": load_clean_photo("01_el_beyaz.png"),
            "klips": load_clean_photo("02_detay_klips.png"),
            "solo": load_clean_photo("03_urun_solo.png"),
            "typec": load_clean_photo("04_typec_aktarim.png"),
            "koyu_dalga": load_clean_photo("05_koyu_dalga.jpg"),
            "koyu_el": load_clean_photo("06_koyu_el.jpg"),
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

        # Turuncu çok hafif stüdyo alt yansıması + koyu antrasit derinlik
        r = BG_DARK[0] + glow * 26.0
        g = BG_DARK[1] + glow * 23.0
        b = BG_DARK[2] + glow * 32.0

        # Hafif turuncu kenar parıltısı (üst/orta arkada çok zarif)
        o_dist = np.sqrt(((xx - cx) / (w * 0.55)) ** 2 + ((yy - cy) / (h * 0.45)) ** 2)
        o_glow = np.clip(1.0 - o_dist, 0.0, 1.0) ** 2.6
        r += o_glow * 24.0
        g += o_glow * 9.0
        b += o_glow * 2.0

        arr = np.clip(np.stack([r, g, b], axis=2), 0, 255).astype(np.uint8)
        bg = Image.fromarray(arr, mode="RGB")
        self.bg_cache[key] = bg
        return bg.copy()


def paste_dark_photo_feathered(
    canvas: Image.Image,
    photo: Image.Image,
    cx: int,
    cy: int,
    target_w: int,
    target_h: int,
    zoom: float = 1.0,
) -> None:
    """Koyu arka planlı gerçek ürün fotoğrafını kenar yumuşatmasıyla antrasit zemine kaynaştırır."""
    pw, ph = photo.size
    scale = max(target_w / pw, target_h / ph) * zoom
    nw = max(1, int(round(pw * scale)))
    nh = max(1, int(round(ph * scale)))
    resized = photo.resize((nw, nh), Image.Resampling.LANCZOS)

    # Hedef pencereye ortala kırp
    x0 = max(0, (nw - target_w) // 2)
    y0 = max(0, (nh - target_h) // 2)
    cropped = resized.crop((x0, y0, x0 + target_w, y0 + target_h))

    # Yumuşak eliptik/dikdörtgen kenar geçişi
    yy, xx = np.mgrid[0:target_h, 0:target_w].astype(np.float32)
    dx = np.minimum(xx, target_w - 1 - xx) / (target_w * 0.14)
    dy = np.minimum(yy, target_h - 1 - yy) / (target_h * 0.14)
    alpha = np.clip(np.minimum(dx, dy), 0.0, 1.0) ** 1.3
    mask = Image.fromarray((alpha * 255).astype(np.uint8), mode="L")
    canvas.paste(cropped, (cx - target_w // 2, cy - target_h // 2), mask)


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
    """Açık/beyaz arka planlı ürün fotoğrafını gerçekçi gölgeli premium stüdyo kartına koyar."""
    bg_col = get_edge_bg_color(photo)
    x0 = cx - card_w // 2
    y0 = cy - card_h // 2

    # Gerçekçi stüdyo alt gölgesi + ince turuncu alt yansıma çizgisi
    sh = Image.new("RGBA", (card_w + 60, card_h + 60), (0, 0, 0, 0))
    sd = ImageDraw.Draw(sh)
    sd.rounded_rectangle((30, 38, 30 + card_w, 38 + card_h), radius=radius, fill=(0, 0, 0, 145))
    sh = sh.filter(ImageFilter.GaussianBlur(20))
    canvas.paste(sh, (x0 - 30, y0 - 20), sh)

    # Alt zemin yansıması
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

    # İnce çerçeve
    ImageDraw.Draw(card).rounded_rectangle((0, 0, card_w - 1, card_h - 1), radius=radius, outline=(255, 255, 255, 45), width=2)
    canvas.paste(card, (x0, y0), mask)


def draw_brand_header(canvas: Image.Image, cache: AssetCache, w: int, h: int, scene_idx: int) -> None:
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

    # Sağ üst rozet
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
    draw = ImageDraw.Draw(canvas)

    # Hafif yukarı kayarak belirme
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

    # Yarı saydam koyu cam panel
    overlay = Image.new("RGBA", (box_x1 - box_x0, box_h), (16, 20, 29, 224))
    od = ImageDraw.Draw(overlay)
    od.rounded_rectangle((0, 0, overlay.width - 1, overlay.height - 1), radius=26, outline=(255, 96, 0, 150), width=2)
    mask = Image.new("L", overlay.size, 0)
    ImageDraw.Draw(mask).rounded_rectangle((0, 0, overlay.width - 1, overlay.height - 1), radius=26, fill=255)
    canvas.paste(overlay, (box_x0, box_y0), mask)

    draw = ImageDraw.Draw(canvas)
    # Üst turuncu vurgu çizgisi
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

    # Alt ilerleme çubuğu (güvenli alanda)
    bar_y = h - (104 if is_vert else 28)
    bar_x0 = 60 if is_vert else 120
    bar_x1 = w - bar_x0
    draw.rounded_rectangle((bar_x0, bar_y, bar_x1, bar_y + 6), radius=3, fill=(45, 53, 70))
    fill_x = bar_x0 + int((bar_x1 - bar_x0) * np.clip(progress_ratio, 0.0, 1.0))
    draw.rounded_rectangle((bar_x0, bar_y, max(bar_x0 + 6, fill_x), bar_y + 6), radius=3, fill=ORANGE)


def render_scene_frame(
    cache: AssetCache,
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

    # Parallax & yumuşak zoom hesapları
    zoom_in = 1.00 + 0.09 * p
    pan_x = int(math.sin(p * math.pi) * (12 if is_vert else 18))

    if scene_idx == 0:
        # 1) Ana görsel (koyu dalga) + yavaş zoom-in
        cy = int(h * (0.43 if is_vert else 0.44))
        tw = 900 if is_vert else 880
        th = 760 if is_vert else 600
        paste_dark_photo_feathered(cache.photos["koyu_dalga"], canvas_or_unused=None) if False else None
        paste_dark_photo_feathered(canvas, cache.photos["koyu_dalga"], w // 2 + pan_x // 2, cy, tw, th, zoom=zoom_in)

    elif scene_idx == 1:
        # 2) Ürün tam ekran stüdyo vitrini + logo
        cy = int(h * (0.42 if is_vert else 0.44))
        cw = 760 if is_vert else 560
        ch = 760 if is_vert else 540
        paste_studio_product_card(canvas, cache.photos["solo"], w // 2, cy, cw, ch, zoom=0.98 + 0.08 * p, radius=40)

    elif scene_idx == 2:
        # 3) Detay yakın çekim (klips & üst kontrol)
        cy = int(h * (0.42 if is_vert else 0.44))
        cw = 760 if is_vert else 580
        ch = 780 if is_vert else 540
        paste_studio_product_card(canvas, cache.photos["klips"], w // 2 - pan_x // 2, cy, cw, ch, zoom=1.02 + 0.10 * p, radius=38)

    elif scene_idx == 3:
        # 4) Detay + mini infografik şeritleri
        if is_vert:
            paste_dark_photo_feathered(canvas, cache.photos["koyu_el"], w // 2, int(h * 0.36), 860, 620, zoom=zoom_in)
            pills = ["DSP Gürültü Engelleme", "WAV & MP3 Formatı", "Dayanıklı Kasa"]
            f_p = load_font(bold=True, size=27)
            py = int(h * 0.56)
            for idx, txt in enumerate(pills):
                px0, px1 = 150, w - 150
                draw.rounded_rectangle((px0, py, px1, py + 62), radius=18, fill=CARD_DARK, outline=ORANGE if idx == 0 else BORDER_DARK, width=2)
                draw.ellipse((px0 + 22, py + 23, px0 + 38, py + 39), fill=ORANGE)
                draw.text((px0 + 56, py + 14), txt, font=f_p, fill=WHITE)
                py += 76
        else:
            paste_dark_photo_feathered(canvas, cache.photos["koyu_el"], int(w * 0.34), int(h * 0.45), 680, 560, zoom=zoom_in)
            pills = [
                ("DSP Gürültü Engelleme", "Arka plan gürültüsünü azaltan net ses"),
                ("WAV / MP3 Formatı", "Yaygın tüm cihazlarla tam uyumluluk"),
                ("Li-Po Şarjlı Batarya", "Düşük güç tüketimli dayanıklı devre"),
            ]
            f_pt = load_font(bold=True, size=28)
            f_pd = load_font(bold=False, size=21)
            px0, px1 = int(w * 0.56), w - 120
            py = 210
            for idx, (pt, pd) in enumerate(pills):
                draw.rounded_rectangle((px0, py, px1, py + 114), radius=20, fill=CARD_DARK, outline=ORANGE if idx == 0 else BORDER_DARK, width=2)
                draw.rectangle((px0 + 18, py + 22, px0 + 25, py + 92), fill=ORANGE)
                draw.text((px0 + 42, py + 18), pt, font=f_pt, fill=WHITE)
                draw.text((px0 + 42, py + 62), pd, font=f_pd, fill=TEXT_MUTED)
                py += 132

    elif scene_idx == 4:
        # 5) Kullanım alanları + Type-C aktarım
        if is_vert:
            paste_studio_product_card(canvas, cache.photos["typec"], w // 2, int(h * 0.36), 690, 580, zoom=1.0 + 0.06 * p, radius=34)
            tags = ["Ev", "Ofis", "Çalışma Odası", "Depo"]
            f_t = load_font(bold=True, size=28)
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
            paste_studio_product_card(canvas, cache.photos["typec"], int(w * 0.32), int(h * 0.45), 520, 520, zoom=1.0 + 0.06 * p, radius=32)
            tags = [
                ("Ev Ortamı", "Kendi yaşam alanınızda yasal ses kaydı"),
                ("Ofis & Toplantı", "İş görüşmeleri ve sunum kayıtları"),
                ("Çalışma Odası", "Ders, seminer ve kişisel çalışma notları"),
                ("Depo & İşletme", "Kendi mülkünüzde güvenli ses takibi"),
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
        # 6) Ürün + Fiyat Kartı + Logo (24.20 - 30.00 sn)
        if is_vert:
            paste_studio_product_card(canvas, cache.photos["solo"], w // 2, int(h * 0.34), 560, 500, zoom=1.0 + 0.05 * p, radius=34)
            # Fiyat kartı
            fx0, fy0, fx1, fy1 = 96, int(h * 0.505), w - 96, int(h * 0.72)
            draw.rounded_rectangle((fx0, fy0, fx1, fy1), radius=28, fill=CARD_DARK, outline=ORANGE, width=3)
            f_old = load_font(bold=False, size=34)
            old_txt = "6.750 TL"
            draw.text((fx0 + 44, fy0 + 36), old_txt, font=f_old, fill=TEXT_MUTED)
            ow = draw.textlength(old_txt, font=f_old)
            draw.line((fx0 + 42, fy0 + 58, fx0 + 46 + ow, fy0 + 58), fill=ORANGE, width=4)
            # İndirim rozeti
            f_d = load_font(bold=True, size=26)
            draw.rounded_rectangle((fx0 + 68 + int(ow), fy0 + 30, fx0 + 266 + int(ow), fy0 + 78), radius=22, fill=ORANGE)
            draw.text((fx0 + 88 + int(ow), fy0 + 38), "%37 İNDİRİM", font=f_d, fill=WHITE)
            # Büyük fiyat
            f_big = load_font(bold=True, size=94)
            draw.text((fx0 + 44, fy0 + 96), "4.250 TL", font=f_big, fill=WHITE)
            f_b = load_font(bold=True, size=25)
            draw.text((fx0 + 44, fy0 + 224), "Aynı Gün Ücretsiz Kargo  •  Kapıda Ödeme  •  24 Ay Garanti", font=f_b, fill=ORANGE_LIGHT)
        else:
            paste_studio_product_card(canvas, cache.photos["solo"], int(w * 0.30), int(h * 0.45), 500, 500, zoom=1.0 + 0.05 * p, radius=34)
            fx0, fy0, fx1, fy1 = int(w * 0.50), 205, w - 120, 675
            draw.rounded_rectangle((fx0, fy0, fx1, fy1), radius=28, fill=CARD_DARK, outline=ORANGE, width=3)
            f_lbl = load_font(bold=True, size=24)
            draw.text((fx0 + 44, fy0 + 34), "30 GÜN SES KAYIT CİHAZI (DTX-1010)", font=f_lbl, fill=ORANGE_LIGHT)
            f_old = load_font(bold=False, size=36)
            old_txt = "6.750 TL"
            draw.text((fx0 + 44, fy0 + 88), old_txt, font=f_old, fill=TEXT_MUTED)
            ow = draw.textlength(old_txt, font=f_old)
            draw.line((fx0 + 42, fy0 + 112, fx0 + 46 + ow, fy0 + 112), fill=ORANGE, width=4)
            f_d = load_font(bold=True, size=24)
            draw.rounded_rectangle((fx0 + 68 + int(ow), fy0 + 84, fx0 + 256 + int(ow), fy0 + 130), radius=22, fill=ORANGE)
            draw.text((fx0 + 88 + int(ow), fy0 + 91), "%37 İNDİRİM", font=f_d, fill=WHITE)
            f_big = load_font(bold=True, size=104)
            draw.text((fx0 + 44, fy0 + 148), "4.250 TL", font=f_big, fill=WHITE)
            f_b = load_font(bold=True, size=26)
            draw.text((fx0 + 44, fy0 + 300), "• Aynı Gün Ücretsiz Kargo", font=f_b, fill=WHITE)
            draw.text((fx0 + 44, fy0 + 346), "• Kapıda Ödeme & Türkçe Kılavuz", font=f_b, fill=WHITE)
            draw.text((fx0 + 44, fy0 + 392), "• 24 Ay Resmi Garanti", font=f_b, fill=ORANGE_LIGHT)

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
    cache: AssetCache,
    mixed_audio: Path,
    out_mp4: Path,
    w: int,
    h: int,
) -> None:
    """900 kareyi bellekte üretip doğrudan ffmpeg H.264 + AAC borusuna yazar."""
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
        "18",
        "-preset",
        "medium",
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

    fade_dur = 0.40  # 0.4 sn yumuşak geçiş
    for frame_i in range(TOTAL_FRAMES):
        t = frame_i / FPS
        idx = get_scene_index_at(t)
        sc = SCENES[idx]
        frame = render_scene_frame(cache, idx, t - sc["start"], sc["end"] - sc["start"], t, w, h)

        # Önceki sahneden 0.4 sn yumuşak crossfade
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
    print(f"[VIDEO] Üretildi: {out_mp4} ({w}x{h})")


def main() -> None:
    OUT_DIR.mkdir(parents=True, exist_ok=True)
    TEMP_DIR.mkdir(parents=True, exist_ok=True)

    print("1/4 Seslendirme ve altyazı üretiliyor...")
    voice_wav, _ = build_voiceover_and_srt()

    print("2/4 Arka plan müziği sentezleniyor ve miksleniyor...")
    music_wav = synthesize_tech_music(TEMP_DIR / "music_30s.wav", DURATION)
    mixed_audio = mix_audio_with_ducking(voice_wav, music_wav)

    cache = AssetCache()

    print("3/4 Dikey video (1080x1920) kodlanıyor...")
    encode_video(cache, mixed_audio, OUT_DIR / "tanitim-9x16.mp4", 1080, 1920)

    print("4/4 Yatay video (1920x1080) kodlanıyor...")
    encode_video(cache, mixed_audio, OUT_DIR / "tanitim-16x9.mp4", 1920, 1080)

    # Geçici ses dosyalarını temizle
    shutil.rmtree(TEMP_DIR, ignore_errors=True)
    print("Bölüm B tamamlandı!")


if __name__ == "__main__":
    main()
