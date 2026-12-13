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


def _process_product(
    product: dict,
    site_data: dict,
    args: argparse.Namespace,
) -> dict:
    slug = product["slug"]
    out_9x16 = config.OUTPUT_DIR / f"{slug}.mp4"
    out_16x9 = config.OUTPUT_DIR / f"{slug}_16x9.mp4"
    cover_9x16 = config.OUTPUT_DIR / f"{slug}_cover_9x16.jpg"
    cover_16x9 = config.OUTPUT_DIR / f"{slug}_cover_16x9.jpg"
    video_builder.build_cover_image(product, format_type="9:16", out_jpg=cover_9x16)
    video_builder.build_cover_image(product, format_type="16:9", out_jpg=cover_16x9)
    meta_9x16 = video_builder.build_youtube_metadata(product, format_type="9:16")
    meta_16x9 = video_builder.build_youtube_metadata(product, format_type="16:9")

    local_rel_vid = (product.get("videoUrl") or "").strip()
    local_vid_path = (
        config.PUBLIC_DIR / local_rel_vid.lstrip("/")
        if local_rel_vid.startswith("/uploads/")
        else None
    )

    if (
        args.reuse_local
        and out_9x16.exists()
        and out_16x9.exists()
        and cover_9x16.exists()
        and cover_16x9.exists()
    ):
        dur = round(video_builder._probe_audio_duration(out_9x16), 2)
        print(
            f"[YEREL ÜRÜN VİDEOLARI YENİDEN KULLANILDI] {slug} -> 9:16 ({out_9x16.stat().st_size // 1024} KB) & "
            f"16:9 ({out_16x9.stat().st_size // 1024} KB) ({dur}s)"
        )
    elif args.existing_video and local_vid_path and local_vid_path.exists():
        out_9x16 = local_vid_path
        dur = round(video_builder._probe_audio_duration(out_9x16), 2)
        with tempfile.TemporaryDirectory() as tmp:
            video_builder._render_video_from_audio(
                product,
                *video_builder.synthesize_voice_and_subtitles(
                    video_builder.build_voice_script(product), Path(tmp)
                ),
                out_16x9,
                format_type="16:9",
            )
        print(f"[MEVCUT 9:16 + YENİ 16:9 OK] {slug} ({dur}s)")
    else:
        with tempfile.TemporaryDirectory() as tmp:
            dur = video_builder.build_product_videos(product, out_9x16, out_16x9, Path(tmp))
        print(
            f"[ÜRÜN VİDEOLARI OK] {slug} -> 9:16 ({out_9x16.stat().st_size // 1024} KB) & "
            f"16:9 ({out_16x9.stat().st_size // 1024} KB) ({dur}s)"
        )

    print(f"  Başlık (9:16): {meta_9x16['title']}")
    print(f"  Başlık (16:9): {meta_16x9['title']}")
    print(f"  Etiket sayısı: {len(meta_9x16['tags'])} | Site URL: {meta_9x16['url']}")

    if args.save_to_gallery and args.no_upload:
        first_rel = (product.get("images") or [product["image"]])[0].lstrip("/")
        gallery_dir = config.PUBLIC_DIR / Path(first_rel).parent
        gallery_video = gallery_dir / "video.mp4"
        if out_9x16.resolve() != gallery_video.resolve():
            shutil.copy2(out_9x16, gallery_video)
        print(f"  Galeri kopyalandı: {gallery_video}")

    if args.no_upload:
        db.record_video(
            product_id=product["id"],
            slug=slug,
            title=meta_9x16["title"],
            video_path=str(out_9x16),
            status="generated_local",
            duration_sec=dur,
        )
        return {
            "kind": "product",
            "slug": slug,
            "name": product["name"],
            "url": meta_9x16["url"],
            "title_9x16": meta_9x16["title"],
            "title_16x9": meta_16x9["title"],
            "video_9x16": str(out_9x16),
            "video_16x9": str(out_16x9),
            "cover_9x16": str(cover_9x16),
            "cover_16x9": str(cover_16x9),
            "duration_sec": dur,
        }

    import youtube_uploader
    import social_publisher

    up_9x16 = youtube_uploader.upload_video(
        video_path=out_9x16,
        title=meta_9x16["title"],
        description=meta_9x16["description"],
        tags=meta_9x16["tags"],
    )
    watch_url = f"https://www.youtube.com/watch?v={up_9x16['id']}"
    print(f"  [YOUTUBE 9:16 SHORTS OK] {watch_url} (Shorts: {up_9x16['url']})")

    up_16x9 = youtube_uploader.upload_video(
        video_path=out_16x9,
        title=meta_16x9["title"],
        description=meta_16x9["description"],
        tags=meta_16x9["tags"],
    )
    watch_16x9_url = f"https://www.youtube.com/watch?v={up_16x9['id']}"
    print(f"  [YOUTUBE 16:9 YATAY OK] {watch_16x9_url}")
    youtube_uploader.set_thumbnail(up_16x9["id"], cover_16x9)

    product["videoUrl"] = watch_url
    config.SITE_DB_JSON.write_text(
        json.dumps(site_data, ensure_ascii=False, indent=2) + "\n",
        encoding="utf-8",
    )
    print(f"  [DB GÜNCELLENDİ] {slug} videoUrl -> {watch_url}")

    first_rel = (product.get("images") or [product["image"]])[0].lstrip("/")
    gallery_dir = config.PUBLIC_DIR / Path(first_rel).parent
    for candidate in {local_vid_path, gallery_dir / "video.mp4"}:
        if candidate and candidate.exists() and candidate.name == "video.mp4":
            candidate.unlink()
            print(f"  [YEREL VİDEO SİLİNDİ] {candidate}")

    social_res = social_publisher.publish_all(
        product,
        out_9x16,
        out_16x9,
        cover_9x16=cover_9x16,
        cover_16x9=cover_16x9,
    )

    db.record_video(
        product_id=product["id"],
        slug=slug,
        title=meta_9x16["title"],
        video_path=watch_url,
        status="uploaded",
        duration_sec=dur,
        youtube_video_id=up_9x16["id"],
        youtube_url=watch_url,
        youtube_16x9_id=up_16x9["id"],
        youtube_16x9_url=watch_16x9_url,
        instagram_id=social_res.get("instagram_id"),
        facebook_reel_id=social_res.get("facebook_reel_id"),
        facebook_16x9_id=social_res.get("facebook_16x9_id"),
        tiktok_publish_id=social_res.get("tiktok_publish_id"),
    )
    return {"kind": "product", "slug": slug, "watch_url": watch_url, "watch_16x9_url": watch_16x9_url}


def _process_blog_post(
    raw_post: dict,
    blog_posts: list,
    args: argparse.Namespace,
) -> dict:
    slug = raw_post["slug"]
    adapted = video_builder.adapt_blog_post_for_video(raw_post)
    out_9x16 = config.OUTPUT_DIR / f"blog_{slug}.mp4"
    out_16x9 = config.OUTPUT_DIR / f"blog_{slug}_16x9.mp4"
    cover_9x16 = config.OUTPUT_DIR / f"blog_{slug}_cover_9x16.jpg"
    cover_16x9 = config.OUTPUT_DIR / f"blog_{slug}_cover_16x9.jpg"

    video_builder.build_cover_image(adapted, format_type="9:16", out_jpg=cover_9x16)
    video_builder.build_cover_image(adapted, format_type="16:9", out_jpg=cover_16x9)
    meta_9x16 = video_builder.build_youtube_metadata(adapted, format_type="9:16")
    meta_16x9 = video_builder.build_youtube_metadata(adapted, format_type="16:9")

    if (
        args.reuse_local
        and out_9x16.exists()
        and out_16x9.exists()
        and cover_9x16.exists()
        and cover_16x9.exists()
    ):
        dur = round(video_builder._probe_audio_duration(out_9x16), 2)
        print(
            f"[YEREL MAKALE VİDEOLARI YENİDEN KULLANILDI] {slug} -> 9:16 ({out_9x16.stat().st_size // 1024} KB) & "
            f"16:9 ({out_16x9.stat().st_size // 1024} KB) ({dur}s)"
        )
    else:
        with tempfile.TemporaryDirectory() as tmp:
            dur = video_builder.build_product_videos(adapted, out_9x16, out_16x9, Path(tmp))

        print(
            f"[MAKALE VİDEOLARI OK] {slug} -> 9:16 ({out_9x16.stat().st_size // 1024} KB) & "
            f"16:9 ({out_16x9.stat().st_size // 1024} KB) ({dur}s)"
        )
    print(f"  Başlık (9:16): {meta_9x16['title']}")
    print(f"  Başlık (16:9): {meta_16x9['title']}")
    print(f"  Etiket sayısı: {len(meta_9x16['tags'])} | Site URL: {meta_9x16['url']}")

    if args.no_upload:
        db.record_blog_video(
            slug=slug,
            title=meta_9x16["title"],
            video_path=str(out_9x16),
            status="generated_local",
            duration_sec=dur,
        )
        return {
            "kind": "blog",
            "slug": slug,
            "name": raw_post["title"],
            "url": meta_9x16["url"],
            "title_9x16": meta_9x16["title"],
            "title_16x9": meta_16x9["title"],
            "video_9x16": str(out_9x16),
            "video_16x9": str(out_16x9),
            "cover_9x16": str(cover_9x16),
            "cover_16x9": str(cover_16x9),
            "duration_sec": dur,
        }

    import youtube_uploader
    import social_publisher

    up_9x16 = youtube_uploader.upload_video(
        video_path=out_9x16,
        title=meta_9x16["title"],
        description=meta_9x16["description"],
        tags=meta_9x16["tags"],
    )
    watch_url = f"https://www.youtube.com/watch?v={up_9x16['id']}"
    print(f"  [YOUTUBE BLOG 9:16 SHORTS OK] {watch_url}")

    up_16x9 = youtube_uploader.upload_video(
        video_path=out_16x9,
        title=meta_16x9["title"],
        description=meta_16x9["description"],
        tags=meta_16x9["tags"],
    )
    watch_16x9_url = f"https://www.youtube.com/watch?v={up_16x9['id']}"
    print(f"  [YOUTUBE BLOG 16:9 YATAY OK] {watch_16x9_url}")
    youtube_uploader.set_thumbnail(up_16x9["id"], cover_16x9)

    raw_post["youtubeVideoUrl"] = watch_url
    raw_post["youtube16x9Url"] = watch_16x9_url
    config.BLOG_POSTS_JSON.write_text(
        json.dumps(blog_posts, ensure_ascii=False, indent=2),
        encoding="utf-8",
    )
    print(f"  [BLOG-POSTS.JSON GÜNCELLENDİ] {slug} youtubeVideoUrl -> {watch_url} | youtube16x9Url -> {watch_16x9_url}")

    social_res = social_publisher.publish_all(
        adapted,
        out_9x16,
        out_16x9,
        cover_9x16=cover_9x16,
        cover_16x9=cover_16x9,
    )

    db.record_blog_video(
        slug=slug,
        title=meta_9x16["title"],
        video_path=watch_url,
        status="uploaded",
        duration_sec=dur,
        youtube_video_id=up_9x16["id"],
        youtube_url=watch_url,
        youtube_16x9_id=up_16x9["id"],
        youtube_16x9_url=watch_16x9_url,
        instagram_id=social_res.get("instagram_id"),
        facebook_reel_id=social_res.get("facebook_reel_id"),
        facebook_16x9_id=social_res.get("facebook_16x9_id"),
        tiktok_publish_id=social_res.get("tiktok_publish_id"),
    )
    return {"kind": "blog", "slug": slug, "watch_url": watch_url, "watch_16x9_url": watch_16x9_url}


def main() -> int:
    import sys
    if "--legacy-force" not in sys.argv:
        print(
            "[IPTAL EDİLDİ] Eski Python youtube_automation sistemi devre dışı bırakıldı. "
            "Lütfen yeni HyperFrames otomasyonunu kullanın: node scripts/daily-youtube-upload.mjs",
            file=sys.stderr,
        )
        return 1
    sys.argv = [a for a in sys.argv if a != "--legacy-force"]

    parser = argparse.ArgumentParser(description="Digi Güvenlik Günlük YouTube Shorts Otomasyonu")
    parser.add_argument("--mode", choices=["product", "blog", "both"], default=None, help="Çalışma modu: product, blog veya both")
    parser.add_argument("--slug", default=None, help="Belirli bir ürün slug'ı için video üret")
    parser.add_argument("--blog-slug", default=None, help="Belirli bir blog yazısı slug'ı için video üret")
    parser.add_argument("--count", type=int, default=3, help="Üretilecek video sayısı (varsayılan: 3)")
    parser.add_argument("--product-count", type=int, default=None, help="Üretilecek ürün video sayısı")
    parser.add_argument("--blog-count", type=int, default=None, help="Üretilecek blog video sayısı")
    parser.add_argument("--no-upload", action="store_true", help="YouTube'a yükleme, sadece MP4 üret")
    parser.add_argument("--reuse-local", action="store_true", help="Mevcut yerel MP4/kapak dosyaları varsa yeniden render etmeden kullan")
    parser.add_argument("--existing-video", action="store_true", help="Varsa ürünün mevcut yerel video.mp4 dosyasını YouTube'a yükle")
    parser.add_argument("--save-to-gallery", action="store_true", help="Yerel test için üretilen videoyu galeri klasörüne kopyala")
    parser.add_argument("--update-video-id", default=None, help="Mevcut YouTube video ID'sinin SEO/GEO başlık, açıklama ve etiketlerini güncelle")
    args = parser.parse_args()

    site_data = json.loads(config.SITE_DB_JSON.read_text(encoding="utf-8"))
    products = site_data.get("products", [])
    blog_posts = json.loads(config.BLOG_POSTS_JSON.read_text(encoding="utf-8") or "[]") if config.BLOG_POSTS_JSON.exists() else []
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

    mode = args.mode
    if mode is None:
        if args.slug and not args.blog_slug:
            mode = "product"
        elif args.blog_slug and not args.slug:
            mode = "blog"
        else:
            mode = "both"

    if mode in ("product", "both"):
        p_count = 1 if args.slug else (
            args.product_count if args.product_count is not None
            else (1 if mode == "both" else max(1, args.count))
        )
        used_p = set()
        for _ in range(p_count):
            remaining_p = [p for p in products if p.get("slug") not in used_p]
            product = db.get_next_pending_product(remaining_p, target_slug=args.slug)
            used_p.add(product["slug"])
            _process_product(product, site_data, args)

    if mode in ("blog", "both"):
        b_count = 1 if args.blog_slug else (
            args.blog_count if args.blog_count is not None
            else (1 if mode == "both" else max(1, args.count))
        )
        used_b = set()
        for _ in range(b_count):
            remaining_b = [b for b in blog_posts if b.get("slug") not in used_b]
            post = db.get_next_pending_blog(remaining_b, target_slug=args.blog_slug)
            used_b.add(post["slug"])
            _process_blog_post(post, blog_posts, args)

    return 0


if __name__ == "__main__":
    raise SystemExit(main())
