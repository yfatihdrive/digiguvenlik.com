# -*- coding: utf-8 -*-
"""
Sitedeki tüm ürünlerin ana görsellerini standart 720x1280 vitrin formatına günceller:
- Alt kutudaki 3 rozet (ÜCRETSİZ KARGO / KAPIDA ÖDEME / %100 GÜVENLİ PAKET) kaldırılır.
- Ürün adı Türkçe BÜYÜK HARF ile kutuya sığdırılıp yatay+dikey tam ortalanır.
- Immutable 1 yıllık tarayıcı önbelleğini kırmak için tüm ana görseller '-v4.webp' olarak kaydedilir
  ve db.json güncellenir; artık referans edilmeyen eski ana görseller temizlenir.
"""

from __future__ import annotations

import json
import re
import sys
from pathlib import Path
from typing import Set

from PIL import Image

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT / "scripts"))

from product_image_template import build_slide_1_ana, draw_bottom_showcase_card  # noqa: E402

DB_PATH = ROOT / "data" / "db.json"
BLOG_PATH = ROOT / "data" / "blog-posts.json"
PUBLIC_DIR = ROOT / "public"


def make_v4_rel_path(old_rel: str) -> str:
    """Eski /uploads/.../dosya-v2.webp yolunu .../dosya-v4.webp yoluna dönüştürür."""
    p = Path(old_rel.lstrip("/"))
    clean_stem = re.sub(r"-v\d+$", "", p.stem)
    new_name = f"{clean_stem}-v4.webp"
    return "/" + (p.parent / new_name).as_posix()


def collect_all_referenced_upload_paths(db_data: dict) -> Set[str]:
    """db.json ve blog-posts.json içinde geçen tüm /uploads/... yollarını toplar."""
    raw = json.dumps(db_data, ensure_ascii=False)
    refs = set(re.findall(r'"(/uploads/[^"]+)"', raw))
    if BLOG_PATH.exists():
        braw = BLOG_PATH.read_text(encoding="utf-8")
        refs.update(re.findall(r'"(/uploads/[^"]+)"', braw))
    return refs


def main() -> None:
    data = json.loads(DB_PATH.read_text(encoding="utf-8"))
    old_main_paths: Set[str] = set()
    updated_count = 0

    for prod in data["products"]:
        old_rel = prod["image"]
        old_abs = PUBLIC_DIR / old_rel.lstrip("/")
        if not old_abs.exists():
            raise FileNotFoundError(f"Eksik ana görsel: {old_abs}")

        new_rel = make_v4_rel_path(old_rel)
        new_abs = PUBLIC_DIR / new_rel.lstrip("/")

        if prod.get("slug") == "30-gun-ses-kayit-cihazi":
            # Kullanıcının yüklediği temiz solo ürün fotoğrafını (alt boyut yazısı kırpılmış) kullan
            solo_path = ROOT / "assets" / "images" / "03_urun_solo.png"
            with Image.open(solo_path) as solo:
                cropped = solo.convert("RGB").crop((0, 0, solo.width, 314))
                build_slide_1_ana(cropped, prod["category"], prod["name"], new_abs)
        else:
            with Image.open(old_abs) as im:
                canvas = im.convert("RGB").copy()
            if canvas.size != (720, 1280):
                raise ValueError(f"Beklenmeyen boyut {canvas.size}: {old_abs}")
            draw_bottom_showcase_card(canvas, prod["category"], prod["name"])
            new_abs.parent.mkdir(parents=True, exist_ok=True)
            canvas.save(new_abs, format="WEBP", quality=88, method=6)

        if old_rel != new_rel:
            old_main_paths.add(old_rel)

        prod["image"] = new_rel
        if isinstance(prod.get("images"), list) and len(prod["images"]) > 0:
            if prod["images"][0] == old_rel:
                prod["images"][0] = new_rel
        updated_count += 1

    DB_PATH.write_text(json.dumps(data, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")

    # Artık hiçbir yerde kullanılmayan eski ana görselleri temizle
    still_referenced = collect_all_referenced_upload_paths(data)
    removed = 0
    for old_rel in sorted(old_main_paths):
        if old_rel not in still_referenced:
            old_abs = PUBLIC_DIR / old_rel.lstrip("/")
            if old_abs.exists():
                old_abs.unlink()
                removed += 1

    # Doğrulama
    bad = []
    for prod in data["products"]:
        fp = PUBLIC_DIR / prod["image"].lstrip("/")
        if not fp.exists():
            bad.append((prod["slug"], "missing"))
            continue
        with Image.open(fp) as im:
            if im.size != (720, 1280):
                bad.append((prod["slug"], im.size))

    print(f"Güncellenen ürün sayısı: {updated_count}")
    print(f"Temizlenen eski dosya: {removed}")
    print(f"Hatalı/eksik görsel sayısı: {len(bad)}", bad[:5])
    if bad:
        sys.exit(1)


if __name__ == "__main__":
    main()
