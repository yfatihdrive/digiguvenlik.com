# -*- coding: utf-8 -*-
"""
ID 405–418 (DTX-1405–DTX-1418) için beyaz kenarları koruyan güncel stüdyo temizleyici ile
70 WebP slaytını (14 ürün × 5 slayt) sıfırdan yeniler.
"""

from __future__ import annotations

import sys
from concurrent.futures import ThreadPoolExecutor, as_completed
from pathlib import Path
from typing import Any, Dict, List

from PIL import Image

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT / "scripts"))

from import_sahibinden_page1 import PRODUCTS_DATA as PAGE1_PRODUCTS
from product_image_template import (
    build_slide_1_ana,
    build_slide_2_ozellikler,
    build_slide_3_detay,
    build_slide_4_kullanim,
    build_slide_5_guvence,
)
from studio_image_cleaner import (
    clean_studio_photo,
    download_source_image,
    load_gemini_client,
    load_gemini_text_model,
)

PRODUCTS_UPLOAD_DIR = ROOT / "public" / "uploads" / "products"
CLEAN_CACHE_DIR = ROOT / "output" / "_clean_studio_v3"


def refresh_one(client: Any, text_model: str, p: Dict[str, Any]) -> str:
    slug = p["slug"]
    src_urls: List[str] = p["sourceImages"]
    cache_dir = CLEAN_CACHE_DIR / slug
    cache_dir.mkdir(parents=True, exist_ok=True)

    if len(src_urls) >= 2:
        targets = [
            (0, src_urls[0], "front three-quarter main studio view"),
            (1, src_urls[1], "alternate angle and hardware detail close-up view"),
        ]
    else:
        targets = [
            (0, src_urls[0], "front three-quarter main studio view"),
            (1, src_urls[0], "alternate close-up detail studio view"),
        ]

    cleaned_views: List[Image.Image] = []
    for idx, url, hint in targets:
        cache_path = cache_dir / f"view_{idx}.png"
        if cache_path.exists() and cache_path.stat().st_size > 0:
            cleaned_views.append(Image.open(cache_path).convert("RGB"))
        else:
            src_img = download_source_image(url)
            cleaned = clean_studio_photo(client, src_img, p["name"], hint, cache_path, text_model=text_model)
            cleaned_views.append(cleaned)

    out_dir = PRODUCTS_UPLOAD_DIR / slug
    out_dir.mkdir(parents=True, exist_ok=True)

    build_slide_1_ana(cleaned_views[0], p["category"], p["name"], out_dir / "1-ana-v4.webp")
    build_slide_2_ozellikler(cleaned_views[1], p["slide2_label"], p["name"], p["slide2_features"], out_dir / "2-ozellikler-v2.webp")
    build_slide_3_detay(cleaned_views[1], p["name"], p["slide3_pill"], p["slide3_cards"], out_dir / "3-teknik-v2.webp")
    build_slide_4_kullanim(cleaned_views[0], p["name"], p["slide4_steps"], p["slide4_uses"], out_dir / "4-kullanim-v2.webp")
    build_slide_5_guvence(cleaned_views[0], out_dir / "5-guvence-v2.webp")
    return f"[OK] {p['sku']} ({slug})"


def main() -> None:
    client = load_gemini_client()
    text_model = load_gemini_text_model()
    print(f"ID 405-418 arası {len(PAGE1_PRODUCTS)} ürünün görselleri yenileniyor... (text_model={text_model})")

    errors: List[str] = []
    with ThreadPoolExecutor(max_workers=4) as pool:
        futs = {pool.submit(refresh_one, client, text_model, p): p for p in PAGE1_PRODUCTS}
        for fut in as_completed(futs):
            p = futs[fut]
            try:
                print(fut.result())
            except Exception as exc:
                errors.append(f"{p['sku']} ({p['slug']}): {exc}")
                print(f"[ERR] {p['sku']}: {exc}")

    if errors:
        raise RuntimeError("Bazı ürünler başarısız oldu:\n" + "\n".join(errors))
    print("Tamamlandı! 14 ürünün 70 WebP görseli başarıyla yenilendi.")


if __name__ == "__main__":
    main()
