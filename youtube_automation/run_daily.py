# -*- coding: utf-8 -*-
"""
Günlük YouTube Shorts video üretici ve yükleyici CLI.

Örnekler:
  python youtube_automation/run_daily.py --slug mouse-ses-ses izleme-cihazi --no-upload --save-to-gallery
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
    parser = argparse.ArgumentParser(description="Novassistek Günlük YouTube Shorts Otomasyonu")
    parser.add_argument("--slug", default=None, help="Belirli bir ürün slug'ı için video üret")
    parser.add_argument("--count", type=int, default=10, help="Üretilecek video sayısı (varsayılan: 10)")
    parser.add_argument("--no-upload", action="store_true", help="YouTube'a yükleme, sadece MP4 üret")
    parser.add_argument("--shorts-only", action="store_true", help="Günlük YouTube kotasını 2x verimli kullanmak için sadece Full HD 9:16 Shorts üret ve yükle")
    parser.add_argument("--with-social", action="store_true", help="--shorts-only ile birlikte Instagram/Facebook/TikTok paylaşımını da çalıştır")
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

    start_stats = db.get_progress_stats(products)
    print(
        f"[DURUM BAŞLANGIÇ] Toplam: {start_stats['total']} | YouTube: {start_stats['youtube_embedded']} | "
        f"Yerel MP4: {start_stats['local_only']} | Videosuz: {start_stats['no_video']} | Bekleyen: {start_stats['pending']}"
    )

    targets = 1 if args.slug else max(1, args.count)
    processed_slugs = set()
    uploaded_in_run = 0

    for step_idx in range(targets):
        try:
            product = db.get_next_pending_product(
                products,
                target_slug=args.slug,
                exclude_slugs=processed_slugs,
            )
        except RuntimeError as exc:
            print(f"[BİTTİ] {exc}")
            break

        slug = product["slug"]
        processed_slugs.add(slug)
        print(f"\n=== [{step_idx + 1}/{targets}] {slug} ===")
        out_9x16 = config.OUTPUT_DIR / f"{slug}.mp4"
        out_16x9 = config.OUTPUT_DIR / f"{slug}_16x9.mp4"
        cover_9x16 = config.OUTPUT_DIR / f"{slug}_cover_9x16.jpg"
        cover_16x9 = config.OUTPUT_DIR / f"{slug}_cover_16x9.jpg"
        video_builder.build_cover_image(product, format_type="9:16", out_jpg=cover_9x16)
        if not args.shorts_only:
            video_builder.build_cover_image(product, format_type="16:9", out_jpg=cover_16x9)
        meta_9x16 = video_builder.build_youtube_metadata(product, format_type="9:16")
        meta_16x9 = None if args.shorts_only else video_builder.build_youtube_metadata(product, format_type="16:9")

        local_rel_vid = (product.get("videoUrl") or "").strip()
        local_vid_path = (
            config.PUBLIC_DIR / local_rel_vid.lstrip("/")
            if local_rel_vid.startswith("/uploads/")
            else None
        )

        if args.shorts_only:
            with tempfile.TemporaryDirectory() as tmp:
                dur = video_builder.build_product_video(product, out_9x16, Path(tmp))
            print(f"[V2 SHORTS OK] {slug} -> 1080x1920 ({out_9x16.stat().st_size // 1024} KB, {dur}s)")
        elif args.existing_video and local_vid_path and local_vid_path.exists():
            out_9x16 = local_vid_path
            dur = round(video_builder._probe_audio_duration(out_9x16), 2)
            with tempfile.TemporaryDirectory() as tmp:
                # 16:9 versiyonu yine ~55-60 sn özgün olarak üret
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
                f"[VİDEOLAR OK] {slug} -> 9:16 ({out_9x16.stat().st_size // 1024} KB) & "
                f"16:9 ({out_16x9.stat().st_size // 1024} KB) ({dur}s)"
            )

        print(f"  Başlık (9:16): {meta_9x16['title']}")
        if meta_16x9:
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
        else:
            import youtube_uploader

            try:
                up_9x16 = youtube_uploader.upload_video(
                    video_path=out_9x16,
                    title=meta_9x16["title"],
                    description=meta_9x16["description"],
                    tags=meta_9x16["tags"],
                )
            except Exception as exc:
                err_txt = str(exc)
                if "invalid_grant" in err_txt or type(exc).__name__ == "RefreshError":
                    print(
                        "[YOUTUBE OAUTH HATASI] YOUTUBE_REFRESH_TOKEN süresi dolmuş veya geçersiz. "
                        "Lütfen Google Cloud OAuth Consent Screen'i 'In production' yapıp "
                        "`python youtube_automation/auth_setup.py` ile yeni token alın ve "
                        "GitHub Secrets > YOUTUBE_REFRESH_TOKEN değerini güncelleyin."
                    )
                    return 2
                if "quotaExceeded" in err_txt or "uploadLimitExceeded" in err_txt:
                    print(
                        f"[YOUTUBE KOTA DOLDU] Bugünkü yükleme limiti doldu ({slug}); "
                        f"şimdiye kadar yüklenen {uploaded_in_run} video kaydedilerek çıkılıyor."
                    )
                    break
                raise

            watch_url = f"https://www.youtube.com/watch?v={up_9x16['id']}"
            uploaded_in_run += 1
            print(f"  [YOUTUBE 9:16 SHORTS OK] {watch_url} (Shorts: {up_9x16['url']})")

            up_16x9_id = None
            watch_16x9_url = None
            if not args.shorts_only and meta_16x9 is not None:
                try:
                    up_16x9 = youtube_uploader.upload_video(
                        video_path=out_16x9,
                        title=meta_16x9["title"],
                        description=meta_16x9["description"],
                        tags=meta_16x9["tags"],
                    )
                    up_16x9_id = up_16x9["id"]
                    watch_16x9_url = f"https://www.youtube.com/watch?v={up_16x9_id}"
                    print(f"  [YOUTUBE 16:9 YATAY OK] {watch_16x9_url}")
                    youtube_uploader.set_thumbnail(up_16x9_id, cover_16x9)
                except Exception as exc:
                    err_txt = str(exc)
                    if "quotaExceeded" in err_txt or "uploadLimitExceeded" in err_txt:
                        print(f"  [YOUTUBE KOTA UYARI] 16:9 yükleme atlandı ({slug}), 9:16 kaydediliyor.")
                    else:
                        print(f"  [YOUTUBE 16:9 UYARI] {type(exc).__name__}: {exc}")

            # Site veritabanında 9:16 YouTube linkini kullan & yerel video.mp4'ü sil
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

            social_res = {}
            if (not args.shorts_only) or args.with_social:
                import social_publisher

                social_res = social_publisher.publish_all(
                    product,
                    out_9x16,
                    out_16x9 if out_16x9.exists() else out_9x16,
                    cover_9x16=cover_9x16,
                    cover_16x9=cover_16x9 if cover_16x9.exists() else None,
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
                youtube_16x9_id=up_16x9_id,
                youtube_16x9_url=watch_16x9_url,
                instagram_id=social_res.get("instagram_id"),
                facebook_reel_id=social_res.get("facebook_reel_id"),
                facebook_16x9_id=social_res.get("facebook_16x9_id"),
                tiktok_publish_id=social_res.get("tiktok_publish_id"),
            )

    end_stats = db.get_progress_stats(products)
    print(
        f"\n[DURUM BİTİŞ] Bu çalışmada yüklenen: {uploaded_in_run} | "
        f"YouTube: {end_stats['youtube_embedded']} | Yerel MP4: {end_stats['local_only']} | "
        f"Videosuz: {end_stats['no_video']} | Bekleyen: {end_stats['pending']}"
    )
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
