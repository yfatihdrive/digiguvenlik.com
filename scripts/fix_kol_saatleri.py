# -*- coding: utf-8 -*-
"""
Dama tahtası (pngtree) arka planına sahip 7 kol saati gizli kamera ürünü
(IDs 50, 52, 53, 55, 58, 60, 61) için API kullanmadan yerel NumPy/PIL
flood-fill ile arka planı tamamen saf beyaz (#FFFFFF) yapar ve 5'er adet
-v6.webp kurumsal slaytı üretip data/db.json'ı günceller.
"""

from __future__ import annotations

import json
import os
import sys
from collections import deque
from pathlib import Path
from typing import Any, Dict, List, Tuple

import numpy as np
from PIL import Image, ImageFilter

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT / "scripts"))

from product_image_template import (
    build_slide_1_ana,
    build_slide_2_ozellikler,
    build_slide_3_detay,
    build_slide_4_kullanim,
    build_slide_5_guvence,
)

DB_PATH = ROOT / "data" / "db.json"
TARGET_IDS = {50, 52, 53, 55, 58, 60, 61}

ORANGE = (255, 96, 0)
SKY = (56, 189, 248)
PURPLE = (168, 85, 247)
GREEN = (34, 197, 94)
AMBER = (245, 158, 11)
ROSE = (244, 63, 94)


def clean_checkerboard_watch(img_path: Path) -> Image.Image:
    im = Image.open(img_path).convert("RGB")
    w, h = im.size
    if w == 720 and h == 1280:
        im = im.crop((32, 124, 688, 886))

    arr = np.array(im, dtype=np.uint8)
    ih, iw, _ = arr.shape

    r = arr[:, :, 0].astype(np.int16)
    g = arr[:, :, 1].astype(np.int16)
    b = arr[:, :, 2].astype(np.int16)
    mn = np.minimum(np.minimum(r, g), b)
    mx = np.maximum(np.maximum(r, g), b)

    is_bg_cand = (mn >= 190) & ((mx - mn) <= 16)
    visited = np.zeros((ih, iw), dtype=bool)
    q: deque[tuple[int, int]] = deque()

    for x in range(iw):
        if is_bg_cand[0, x] and not visited[0, x]:
            visited[0, x] = True
            q.append((0, x))
        if is_bg_cand[ih - 1, x] and not visited[ih - 1, x]:
            visited[ih - 1, x] = True
            q.append((ih - 1, x))
    for y in range(ih):
        if is_bg_cand[y, 0] and not visited[y, 0]:
            visited[y, 0] = True
            q.append((y, 0))
        if is_bg_cand[y, iw - 1] and not visited[y, iw - 1]:
            visited[y, iw - 1] = True
            q.append((y, iw - 1))

    while q:
        cy, cx = q.popleft()
        for ny, nx in ((cy - 1, cx), (cy + 1, cx), (cy, cx - 1), (cy, cx + 1)):
            if 0 <= ny < ih and 0 <= nx < iw and not visited[ny, nx] and is_bg_cand[ny, nx]:
                visited[ny, nx] = True
                q.append((ny, nx))

    # 2px anti-aliased fringe cleanup on light neutral border pixels
    fringe_cand = (mn >= 175) & ((mx - mn) <= 18)
    for _ in range(2):
        dilated = visited.copy()
        dilated[1:, :] |= visited[:-1, :]
        dilated[:-1, :] |= visited[1:, :]
        dilated[:, 1:] |= visited[:, :-1]
        dilated[:, :-1] |= visited[:, 1:]
        visited |= (dilated & fringe_cand)

    arr[visited] = [255, 255, 255]

    non_white = np.any(arr < 245, axis=2)
    ys, xs = np.where(non_white)
    if len(ys) == 0 or len(xs) == 0:
        return Image.fromarray(arr)

    y0, y1 = int(ys.min()), int(ys.max()) + 1
    x0, x1 = int(xs.min()), int(xs.max()) + 1
    pw, ph = x1 - x0, y1 - y0
    pad = max(10, int(round(max(pw, ph) * 0.04)))

    cropped = Image.fromarray(arr[y0:y1, x0:x1])
    canvas = Image.new("RGB", (pw + 2 * pad, ph + 2 * pad), (255, 255, 255))
    canvas.paste(cropped, (pad, pad))
    return canvas.filter(ImageFilter.UnsharpMask(radius=0.8, percent=55, threshold=2))


def rebuild_watch_slides(p: Dict[str, Any]) -> List[str]:
    old_rel = (p.get("image") or "").lstrip("/")
    img_path = ROOT / "public" / old_rel
    clean_watch = clean_checkerboard_watch(img_path)

    rel_dir = Path(old_rel).parent.as_posix()
    out_dir = ROOT / "public" / rel_dir
    out_dir.mkdir(parents=True, exist_ok=True)

    accents = [ORANGE, SKY, GREEN, PURPLE, AMBER, ROSE]
    specs = p.get("specs") or []
    highlights = p.get("highlights") or []

    features: List[Tuple[str, str, Tuple[int, int, int]]] = []
    for i in range(6):
        if i < len(specs):
            lbl = str(specs[i].get("label", "ÖZELLİK"))[:24]
            val = str(specs[i].get("value", ""))[:65]
        else:
            lbl = f"AVANTAJ {i+1}"
            val = str(highlights[i % max(1, len(highlights))])[:65] if highlights else "Yüksek kaliteli kol saati kamera donanımı."
        features.append((lbl, val, accents[i % len(accents)]))

    detail_cards: List[Tuple[str, str]] = []
    for i in range(3):
        hl = str(highlights[i]) if i < len(highlights) else f"{p['name']} ile yüksek netlikte güvenli kayıt."
        detail_cards.append((f"DONANIM DETAYI {i+1}", hl[:95]))

    steps = [
        ("KARTI TAK", "Uyumlu microSD hafıza kartını gizli yuvaya yerleştirin."),
        ("ŞARJ ET", "Cihazı USB kablosuyla tam şarj ederek kullanıma hazırlayın."),
        ("KAYDET", "Yan düğmeyle tek dokunuşta sesli video kaydını başlatın."),
    ]
    uses = [
        ("TOPLANTI & OFİS", "Kolda şık saat görünümünde doğal çekim."),
        ("SAHA DENETİMİ", "Eller serbest hareket halinde kesintisiz kayıt."),
        ("EĞİTİM & SUNUM", "Önemli görüşme ve sunumları pratik belgeleme."),
        ("GÜNLÜK GÜVENLİK", "Her an yanınızda taşınabilen şık koruma."),
    ]

    build_slide_1_ana(clean_watch, p.get("category", "Kol Saati Gizli Kameralar"), p["name"], out_dir / "1-ana-v6.webp")
    build_slide_2_ozellikler(clean_watch, "TEKNİK ÖZELLİKLER", p["name"], features, out_dir / "2-ozellikler-v6.webp")
    build_slide_3_detay(clean_watch, p["name"], "SAF BEYAZ STÜDYO & FULL HD", detail_cards, out_dir / "3-detay-v6.webp")
    build_slide_4_kullanim(clean_watch, p["name"], steps, uses, out_dir / "4-kullanim-v6.webp")
    build_slide_5_guvence(clean_watch, out_dir / "5-guvence-v6.webp")

    return [
        f"/{rel_dir}/1-ana-v6.webp",
        f"/{rel_dir}/2-ozellikler-v6.webp",
        f"/{rel_dir}/3-detay-v6.webp",
        f"/{rel_dir}/4-kullanim-v6.webp",
        f"/{rel_dir}/5-guvence-v6.webp",
    ]


def main() -> None:
    db = json.loads(DB_PATH.read_text(encoding="utf-8"))
    updated = 0
    for p in db["products"]:
        if p["id"] in TARGET_IDS:
            urls = rebuild_watch_slides(p)
            p["image"] = urls[0]
            p["images"] = urls
            updated += 1
            print(f"[FIXED] {p['id']} {p['slug']}")

    tmp_path = DB_PATH.with_suffix(".json.tmp")
    with open(tmp_path, "w", encoding="utf-8", newline="\n") as f:
        f.write(json.dumps(db, ensure_ascii=False, indent=2))
    os.replace(tmp_path, DB_PATH)
    print(f"\nTamamlandı! {updated} saat ürünü saf beyaz arka planla -v6.webp olarak güncellendi.")


if __name__ == "__main__":
    main()
