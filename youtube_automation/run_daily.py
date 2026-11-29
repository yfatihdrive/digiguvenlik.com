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
    parser.add_argument("--count", type=int, default=3, help="Üretilecek video sayısı (varsayılan: 3)")
    parser.add_argument("--no-upload", action="store_true", help="YouTube'a yükleme, sadece MP4 üret")
    parser.add_argument("--existing-video", action="store_true", help="Varsa ürünün mevcut yerel video.mp4 dosyasını YouTube'a yükle")
    parser.add_argument("--save-to-gallery", action="store_true", help="Yerel test için üretilen videoyu galeri klasörüne kopyala")
    parser.add_argument("--update-video-id", default=None, help="Mevcut YouTube video ID'sinin SEO/GEO başlık, açıklama ve etiketlerini güncelle")
    args = parser.parse_args()

    site_data = json.loads(config.SITE_DB_JSON.read_text(encoding="utf-8"))
    products = site_data.get("products", [])
    config.OUTPUT_DIR.mkdir(parents=True, exist_ok=True)
    db.init_db()

    if args.update_video_id:
        if args.slug:
            product = next((p for p in products if p.get("slug") == args.slug), None)
            if not product:
                raise SystemExit(f"Ürün bulunamadı: {args.slug}")
        else:
            product = db.get_next_pending_product(products)
        meta = video_builder.build_youtube_metadata(product)
        copied = video_builder._has_copied_sentences(meta["description"], product)
        import youtube_uploader
        res = youtube_uploader.update_video_metadata(
            args.update_video_id,
            meta["title"],
            meta["description"],
            meta["tags"],
        )
        hashtags = [line for line in meta["description"].splitlines() if "#" in line]
        print(f"Güncellendi: {res['url']}")
        print(f"Başlık: {res['title']}")
        print(f"Hashtagler: {' '.join(hashtags)}")
        print(f"Etiketler ({len(res['tags'])}): {res['tags']}")
        print(f"Kopya kontrolü (copied={copied})")
        return 0

    targets = 1 if args.slug else max(1, args.count)
    for _ in range(targets):
        product = db.get_next_pending_product(products, target_slug=args.slug)
        slug = product["slug"]
        out_mp4 = config.OUTPUT_DIR / f"{slug}.mp4"
        meta = video_builder.build_youtube_metadata(product)

        local_rel_vid = (product.get("videoUrl") or "").strip()
        local_vid_path = (
            config.PUBLIC_DIR / local_rel_vid.lstrip("/")
            if local_rel_vid.startswith("/uploads/")
            else None
        )

        if args.existing_video and local_vid_path and local_vid_path.exists():
            out_mp4 = local_vid_path
            dur = round(video_builder._probe_audio_duration(out_mp4), 2)
            print(f"[MEVCUT VİDEO] {slug} -> {out_mp4} ({dur}s, {out_mp4.stat().st_size // 1024} KB)")
        else:
            with tempfile.TemporaryDirectory() as tmp:
                dur = video_builder.build_product_video(product, out_mp4, Path(tmp))
            print(f"[VIDEO OK] {slug} -> {out_mp4} ({dur}s, {out_mp4.stat().st_size // 1024} KB)")

        print(f"  Başlık: {meta['title']}")
        print(f"  Etiket sayısı: {len(meta['tags'])} | Site URL: {meta['url']}")

        if args.save_to_gallery and args.no_upload:
            first_rel = (product.get("images") or [product["image"]])[0].lstrip("/")
            gallery_dir = config.PUBLIC_DIR / Path(first_rel).parent
            gallery_video = gallery_dir / "video.mp4"
            if out_mp4.resolve() != gallery_video.resolve():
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
            watch_url = f"https://www.youtube.com/watch?v={up['id']}"
            print(f"  [YOUTUBE YÜKLENDİ] {watch_url} (Shorts: {up['url']})")

            # Site veritabanında yerel video yerine YouTube linkini kullan & yerel video.mp4'ü sil
            product["videoUrl"] = watch_url
            config.SITE_DB_JSON.write_text(
                json.dumps(site_data, ensure_ascii=False, indent=2) + "\n",
                encoding="utf-8",
            )
            print(f"  [DB GÜNCELLENDİ] {slug} videoUrl -> {watch_url}")

            # Varsa ürün klasöründeki yerel video.mp4 dosyasını kaldır (YouTube'dan izlensin)
            first_rel = (product.get("images") or [product["image"]])[0].lstrip("/")
            gallery_dir = config.PUBLIC_DIR / Path(first_rel).parent
            for candidate in {local_vid_path, gallery_dir / "video.mp4"}:
                if candidate and candidate.exists() and candidate.name == "video.mp4":
                    candidate.unlink()
                    print(f"  [YEREL VİDEO SİLİNDİ] {candidate}")

            db.record_video(
                product_id=product["id"],
                slug=slug,
                title=meta["title"],
                video_path=watch_url,
                status="uploaded",
                duration_sec=dur,
                youtube_video_id=up["id"],
                youtube_url=watch_url,
            )

    return 0


if __name__ == "__main__":
    raise SystemExit(main())
