# -*- coding: utf-8 -*-
"""
Digi Güvenlik — Gizli Kameralar Görsel Denetim ve Yenileme Scripti
1. --audit-only: gizli-kameralar (+ alt kategoriler, id < 405) ürün görsellerini
   gemini-3.5-flash-lite ile denetler, sonucu output/_audit_gizli_kameralar.json dosyasına yazar.
2. --fix: match=false olan ürünler için sıfırdan saf beyaz arka planlı 2 stüdyo görseli üretip
   5'er kurumsal 720x1280 -v6.webp slaytını oluşturur ve data/db.json dosyasını günceller.
"""

from __future__ import annotations

import argparse
import io
import json
import os
import re
import sys
import time
from concurrent.futures import ThreadPoolExecutor, as_completed
from pathlib import Path
from typing import Any, Dict, List, Optional, Tuple

from google.genai import types
from PIL import Image

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT / "scripts"))

from product_image_template import (
    build_slide_1_ana,
    build_slide_2_ozellikler,
    build_slide_3_detay,
    build_slide_4_kullanim,
    build_slide_5_guvence,
)
from studio_image_cleaner import (
    enforce_pure_white_and_tight_crop,
    load_gemini_client,
    load_gemini_text_model,
)

DB_PATH = ROOT / "data" / "db.json"
AUDIT_PATH = ROOT / "output" / "_audit_gizli_kameralar.json"
BACKUP_DIR = ROOT / "output" / "_backup_gizli_kameralar"
CLEAN_CACHE_DIR = ROOT / "output" / "_clean_studio_gizli"

ORANGE = (255, 96, 0)
SKY = (56, 189, 248)
PURPLE = (168, 85, 247)
GREEN = (34, 197, 94)
AMBER = (245, 158, 11)
ROSE = (244, 63, 94)

FORCE_KEEP_SLUGS = {
    "powerbank-gizli-wifi-online-kamera",
    "sarj-cihazi-wi-fi-online-gizli-kamera",
    "dunyanin-en-kucuk-ultra-micro-gizli-kamera",
}

FORCE_FIX_SLUGS = {
    "full-hd-cakmak-gizli-kamera",
    "isildak-gizli-wifi-ip-online-kamera",
    "1-hafta-kayit-yapan-gizli-kamera",
    "usb-bellek-gizli-kamera",
    "maket-ev-gizli-kamera",
    "tv-kumandasi-gizli-kamera",
    "oda-spreyi-gizli-kamera",
    "buat-kapagi-wifi-ip-gizli-kamera",
}


def get_target_products(db: Dict[str, Any]) -> List[Dict[str, Any]]:
    child_slugs = {
        c["slug"] for c in db["categories"] if c.get("parentSlug") == "gizli-kameralar"
    }
    child_slugs.add("gizli-kameralar")
    return [
        p
        for p in db["products"]
        if p.get("categorySlug") in child_slugs and int(p["id"]) < 405
    ]


def crop_product_area(img_path: Path) -> Image.Image:
    im = Image.open(img_path).convert("RGB")
    w, h = im.size
    if w == 720 and h == 1280:
        return im.crop((24, 120, w - 24, 890))
    return im


def audit_one(client: Any, text_model: str, p: Dict[str, Any]) -> Dict[str, Any]:
    slug = p["slug"]
    name = p["name"]
    if slug in FORCE_KEEP_SLUGS:
        return {"id": p["id"], "slug": slug, "name": name, "match": True, "detected": "force-keep", "reason": "User confirmed good"}
    if slug in FORCE_FIX_SLUGS:
        return {"id": p["id"], "slug": slug, "name": name, "match": False, "detected": "force-fix", "reason": "User requested fix"}

    img_rel = (p.get("image") or "").lstrip("/")
    img_path = ROOT / "public" / img_rel
    if not img_path.exists():
        return {"id": p["id"], "slug": slug, "name": name, "match": False, "detected": "missing", "reason": "Image file missing"}

    cropped = crop_product_area(img_path)
    prompt = (
        f"You are auditing an e-commerce product image for a Turkish hidden camera store.\n"
        f"Product Name: '{name}' (Category: '{p.get('category', '')}').\n"
        "Look ONLY at the object shown in this image and return STRICT JSON: "
        '{"match": true/false, "detected": "short English description of what is shown", "reason": "short reason"}.\n'
        "Set match=false if:\n"
        "- The image shows a COMPLETELY WRONG object (e.g., balloons, Kindle e-reader, unrelated gadget, wrong type of clock/lighter/pen/etc.)\n"
        "- The image is a cartoon, stock collage, lifestyle party photo, or has prominent unrelated foreign brand text (like 'kindle' or 'VVAY-Lighter').\n"
        "Set match=true ONLY if the image clearly and accurately depicts the physical object named in the Product Name."
    )

    for attempt in range(1, 4):
        try:
            resp = client.models.generate_content(
                model=text_model,
                contents=[cropped, prompt],
                config=types.GenerateContentConfig(response_mime_type="application/json"),
            )
            raw = (resp.text or "").strip()
            m = re.search(r"\{.*\}", raw, flags=re.S)
            data = json.loads(m.group(0) if m else raw)
            return {
                "id": p["id"],
                "slug": slug,
                "name": name,
                "match": bool(data.get("match", True)),
                "detected": str(data.get("detected", "")),
                "reason": str(data.get("reason", "")),
            }
        except Exception as exc:
            if attempt < 3:
                time.sleep(1.5 * attempt)
            else:
                return {"id": p["id"], "slug": slug, "name": name, "match": True, "detected": "audit-error", "reason": str(exc)[:120]}


def run_audit(client: Any, text_model: str, db: Dict[str, Any]) -> Dict[str, Dict[str, Any]]:
    targets = get_target_products(db)
    existing: Dict[str, Dict[str, Any]] = {}
    if AUDIT_PATH.exists():
        try:
            for item in json.loads(AUDIT_PATH.read_text(encoding="utf-8")):
                existing[item["slug"]] = item
        except Exception:
            existing = {}

    to_audit = [p for p in targets if p["slug"] not in existing]
    print(f"Denetlenecek toplam gizli-kameralar ürünü: {len(targets)} (önbellekte: {len(existing)}, yeni: {len(to_audit)})")

    if to_audit:
        with ThreadPoolExecutor(max_workers=8) as pool:
            futs = {pool.submit(audit_one, client, text_model, p): p for p in to_audit}
            done = 0
            for fut in as_completed(futs):
                res = fut.result()
                existing[res["slug"]] = res
                done += 1
                if done % 25 == 0 or done == len(to_audit):
                    print(f"  Denetim ilerlemesi: {done}/{len(to_audit)}")

    # Force kuralları her zaman uygula
    for p in targets:
        s = p["slug"]
        if s in FORCE_KEEP_SLUGS:
            existing[s]["match"] = True
        elif s in FORCE_FIX_SLUGS:
            existing[s]["match"] = False

    ordered = [existing[p["slug"]] for p in targets]
    AUDIT_PATH.parent.mkdir(parents=True, exist_ok=True)
    AUDIT_PATH.write_text(json.dumps(ordered, ensure_ascii=False, indent=2), encoding="utf-8")

    fix_list = [x for x in ordered if not x["match"]]
    print(f"\nDenetim Özeti: Toplam={len(ordered)} | Korunan={len(ordered) - len(fix_list)} | Yenilenecek={len(fix_list)}")
    for x in fix_list[:20]:
        print(f"  [FIX] {x['id']} {x['slug']} -> {x['detected']} ({x['reason']})")
    if len(fix_list) > 20:
        print(f"  ... ve {len(fix_list) - 20} ürün daha.")
    return existing


def describe_object_from_name(client: Any, text_model: str, p: Dict[str, Any]) -> str:
    prompt = (
        f"Create a concise 2-sentence English visual description for a commercial e-commerce studio product photographer "
        f"to photograph this exact Turkish hidden camera product: '{p['name']}' (Category: '{p.get('category', '')}').\n"
        "Describe ONLY the everyday physical object named in the title (e.g., pocket lighter, LED emergency lantern/ışıldak, "
        "miniature architectural model house, black TV remote control, automatic room air freshener spray dispenser, "
        "white electrical junction box cover, USB flash drive, wall clock, desk clock, wristwatch, pen, keychain, etc.) "
        "with a tiny discreet pinhole camera lens subtly integrated into its body.\n"
        "Include color, material finish, shape, and proportions. Do NOT mention any brand names, text, or background."
    )
    for attempt in range(1, 4):
        try:
            resp = client.models.generate_content(model=text_model, contents=[prompt])
            txt = (resp.text or "").strip()
            if txt:
                return txt
        except Exception:
            if attempt < 3:
                time.sleep(1.5 * attempt)
    return f"A realistic modern {p['name']} with a tiny discreet pinhole camera lens subtly integrated into its body."


def generate_studio_view(client: Any, desc: str, angle_hint: str, cache_path: Path) -> Image.Image:
    if cache_path.exists() and cache_path.stat().st_size > 0:
        return Image.open(cache_path).convert("RGB")

    studio_prompt = (
        f"Professional commercial e-commerce studio product photograph of: {desc} "
        f"Camera angle: {angle_hint}. Isolated on a 100% pure uniform solid white (#FFFFFF) seamless "
        "studio background, centered and LARGE filling 85% of the frame, crisp balanced commercial studio "
        "lighting, ultra-sharp photorealistic product photography, completely clean unmarked surface. "
        "Ensure clear, crisp 3D edge definition and a subtle soft natural studio contact shadow underneath "
        "so white or light-colored products stand out sharply and completely against the pure solid white "
        "(#FFFFFF) seamless studio background — never blend product edges into the background. "
        "ZERO text, ZERO watermarks, ZERO logos, ZERO hands, ZERO borders, ZERO props."
    )

    last_err: Optional[Exception] = None
    for attempt in range(1, 4):
        try:
            resp = client.models.generate_content(
                model="gemini-2.5-flash-image",
                contents=[studio_prompt],
                config=types.GenerateContentConfig(response_modalities=["IMAGE"]),
            )
            parts = (
                resp.candidates[0].content.parts
                if (resp.candidates and resp.candidates[0].content and resp.candidates[0].content.parts)
                else []
            )
            for part in parts:
                if part.inline_data and part.inline_data.data:
                    raw = Image.open(io.BytesIO(part.inline_data.data)).convert("RGB")
                    cleaned = enforce_pure_white_and_tight_crop(raw)
                    cache_path.parent.mkdir(parents=True, exist_ok=True)
                    cleaned.save(cache_path, format="PNG")
                    return cleaned
            raise RuntimeError("Gemini görsel parçası döndürmedi.")
        except Exception as exc:
            last_err = exc
            if attempt < 3:
                time.sleep(2.5 * attempt)
    raise RuntimeError(f"Görsel üretim hatası ({cache_path.name}): {last_err}")


def fix_one(client: Any, text_model: str, p: Dict[str, Any]) -> Tuple[int, List[str]]:
    slug = p["slug"]
    cache_dir = CLEAN_CACHE_DIR / slug
    cache_dir.mkdir(parents=True, exist_ok=True)

    desc_path = cache_dir / "desc.txt"
    if desc_path.exists() and desc_path.stat().st_size > 0:
        desc = desc_path.read_text(encoding="utf-8").strip()
    else:
        desc = describe_object_from_name(client, text_model, p)
        desc_path.write_text(desc, encoding="utf-8")

    v0 = generate_studio_view(client, desc, "front three-quarter main studio view", cache_dir / "view_0.png")
    v1 = generate_studio_view(client, desc, "alternate angle and hardware detail close-up view", cache_dir / "view_1.png")

    old_rel = (p.get("image") or "").lstrip("/")
    if old_rel:
        rel_dir = Path(old_rel).parent.as_posix()
    else:
        rel_dir = f"uploads/products/{slug}"
    out_dir = ROOT / "public" / rel_dir
    out_dir.mkdir(parents=True, exist_ok=True)

    # Slayt kartlarını ürünün kendi specs/highlights verilerinden oluştur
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
            val = str(highlights[i % max(1, len(highlights))])[:65] if highlights else "Yüksek kaliteli gizli kamera donanımı."
        features.append((lbl, val, accents[i % len(accents)]))

    detail_cards: List[Tuple[str, str]] = []
    for i in range(3):
        hl = str(highlights[i]) if i < len(highlights) else f"{p['name']} ile yüksek netlikte güvenli kayıt."
        detail_cards.append((f"DONANIM DETAYI {i+1}", hl[:95]))

    steps = [
        ("KARTI TAK", "Uyumlu microSD hafıza kartını gizli yuvaya yerleştirin."),
        ("GÜCÜ AÇ", "Cihazı şarj edin veya 220V/USB güç bağlantısını yapın."),
        ("KAYDET & İZLE", "Tek tuşla kaydı başlatın veya uygulamadan izleyin."),
    ]
    uses = [
        ("EV & SALON", "Ev ortamında doğal görünümle güvenli izleme."),
        ("OFİS & ÇALIŞMA", "Masa ve çalışma odasında dikkat çekmeyen koruma."),
        ("DEPO & MAĞAZA", "Stok ve kasa çevresinde kesintisiz takip."),
        ("GÜNLÜK GÜVENLİK", "Her ortamda pratik ve güvenilir kontrol."),
    ]

    build_slide_1_ana(v0, p.get("category", "Gizli Kameralar"), p["name"], out_dir / "1-ana-v6.webp")
    build_slide_2_ozellikler(v1, "TEKNİK ÖZELLİKLER", p["name"], features, out_dir / "2-ozellikler-v6.webp")
    build_slide_3_detay(v1, p["name"], "ÖZGÜN TASARIM & FULL HD", detail_cards, out_dir / "3-detay-v6.webp")
    build_slide_4_kullanim(v0, p["name"], steps, uses, out_dir / "4-kullanim-v6.webp")
    build_slide_5_guvence(v0, out_dir / "5-guvence-v6.webp")

    new_urls = [
        f"/{rel_dir}/1-ana-v6.webp",
        f"/{rel_dir}/2-ozellikler-v6.webp",
        f"/{rel_dir}/3-detay-v6.webp",
        f"/{rel_dir}/4-kullanim-v6.webp",
        f"/{rel_dir}/5-guvence-v6.webp",
    ]
    return p["id"], new_urls


def main() -> None:
    parser = argparse.ArgumentParser()
    parser.add_argument("--audit-only", action="store_true")
    parser.add_argument("--fix", action="store_true")
    args = parser.parse_args()

    client = load_gemini_client()
    text_model = load_gemini_text_model()
    db = json.loads(DB_PATH.read_text(encoding="utf-8"))

    audit_map = run_audit(client, text_model, db)
    if args.audit_only or not args.fix:
        return

    targets = [p for p in get_target_products(db) if not audit_map[p["slug"]]["match"]]
    print(f"\nToplam {len(targets)} uyumsuz ürün görseli yenileniyor...")

    results: Dict[int, List[str]] = {}
    errors: List[str] = []
    with ThreadPoolExecutor(max_workers=4) as pool:
        futs = {pool.submit(fix_one, client, text_model, p): p for p in targets}
        for fut in as_completed(futs):
            p = futs[fut]
            try:
                pid, urls = fut.result()
                results[pid] = urls
                print(f"[FIXED] {pid} {p['slug']}")
            except Exception as exc:
                errors.append(f"{p['id']} {p['slug']}: {exc}")
                print(f"[ERR] {p['id']} {p['slug']}: {exc}")

    if errors:
        print("\nUYARI — Bazı ürünlerde hata oluştu:")
        for e in errors:
            print(" ", e)

    fixed_slugs: List[str] = []
    for p in db["products"]:
        if p["id"] in results:
            urls = results[p["id"]]
            p["image"] = urls[0]
            p["images"] = urls
            fixed_slugs.append(p["slug"])

    tmp_path = DB_PATH.with_suffix(".json.tmp")
    with open(tmp_path, "w", encoding="utf-8", newline="\n") as f:
        f.write(json.dumps(db, ensure_ascii=False, indent=2))
    os.replace(tmp_path, DB_PATH)

    BACKUP_DIR.mkdir(parents=True, exist_ok=True)
    (BACKUP_DIR / "fixed_slugs.json").write_text(
        json.dumps(fixed_slugs, ensure_ascii=False, indent=2), encoding="utf-8"
    )
    print(f"\nTamamlandı! {len(fixed_slugs)} ürün görseli -v6.webp ile güncellendi.")


if __name__ == "__main__":
    main()
