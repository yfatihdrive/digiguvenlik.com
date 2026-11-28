# -*- coding: utf-8 -*-
"""
Günlük YouTube Shorts video üretici ve yükleyici CLI.

Örnekler:
  python youtube_automation/run_daily.py --slug mouse-ses-dinleme-cihazi --no-upload --save-to-gallery
  python youtube_automation/run_daily.py --count 1
"""

import argparse
import json
import shutil
import tempfile
from pathlib import Path

import config
import db
import video_builder


def main() -> int:
    parser = argparse.ArgumentParser(description="Digi Güvenlik Günlük YouTube Shorts Otomasyonu")
    parser.add_argument("--slug", default=None, help="Belirli bir ürün slug'ı için video üret")
    parser.add_argument("--count", type=int, default=1, help="Üretilecek video sayısı (varsayılan: 1)")
    parser.add_argument("--no-upload", action="store_true", help="YouTube'a yükleme, sadece MP4 üret")
    parser.add_argument("--save-to-gallery", action="store_true", help="Üretilen videoyu ürün galeri klasörüne (video.mp4) de kopyala")
    args = parser.parse_args()

    site_data = json.loads(config.SITE_DB_JSON.read_text(encoding="utf-8"))
    products = site_data.get("products", [])
    config.OUTPUT_DIR.mkdir(parents=True, exist_ok=True)
    db.init_db()

    targets = 1 if args.slug else max(1, args.count)
    for _ in range(targets):
        product = db.get_next_pending_product(products, target_slug=args.slug)
        slug = product["slug"]
        out_mp4 = config.OUTPUT_DIR / f"{slug}.mp4"
        meta = video_builder.build_youtube_metadata(product)

        with tempfile.TemporaryDirectory() as tmp:
            dur = video_builder.build_product_video(product, out_mp4, Path(tmp))

        print(f"[VIDEO OK] {slug} -> {out_mp4} ({dur}s, {out_mp4.stat().st_size // 1024} KB)")
        print(f"  Başlık: {meta['title']}")
        print(f"  Etiket sayısı: {len(meta['tags'])} | Site URL: {meta['url']}")

        if args.save_to_gallery:
            # Ürünün kendi galeri görsel klasörünü bul (ör. mouse-ses-duyma-cihazi)
            first_rel = (product.get("images") or [product["image"]])[0].lstrip("/")
            gallery_dir = config.PUBLIC_DIR / Path(first_rel).parent
            gallery_video = gallery_dir / "video.mp4"
            shutil.copy2(out_mp4, gallery_video)
            print(f"  Galeri kopyalandı: {gallery_video}")

        if args.no_upload:
            db.record_video(
                product_id=product["id"],
                slug=slug,
                title=meta["title"],
                video_path=str(out_mp4),
                status="generated_local",
                duration_sec=dur,
            )
        else:
            import youtube_uploader
            up = youtube_uploader.upload_video(
                video_path=out_mp4,
                title=meta["title"],
                description=meta["description"],
                tags=meta["tags"],
            )
            print(f"  [YOUTUBE YÜKLENDİ] {up['url']}")
            db.record_video(
                product_id=product["id"],
                slug=slug,
                title=meta["title"],
                video_path=str(out_mp4),
                status="uploaded",
                duration_sec=dur,
                youtube_video_id=up["id"],
                youtube_url=up["url"],
            )

    return 0


if __name__ == "__main__":
    raise SystemExit(main())
