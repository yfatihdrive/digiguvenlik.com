# -*- coding: utf-8 -*-
"""Birleşik ücretsiz LLM (Groq / OpenRouter :free) + Gemini + $0 yerel Türkçe motor istemcisi."""

import base64
import io
import json
import queue
import re
import threading
import time
import urllib.error
import urllib.request
from pathlib import Path
from typing import Any, Dict, List, Optional
from PIL import Image, ImageDraw
import config
import local_writer

_GROQ_EXHAUSTED = False
_OPENROUTER_EXHAUSTED = False
_GEMINI_QUOTA_EXHAUSTED = False
_LAST_TEXT_PROVIDER = ""

_SECRET_PATTERN = re.compile(
    r"AIza[0-9A-Za-z\-_]+|AQ\.[0-9A-Za-z\-_]+|sk-or-v1-[0-9A-Za-z\-_]+|gsk_[0-9A-Za-z\-_]+"
)

_TR_ASCII_MAP = str.maketrans({
    "ü": "u",
    "Ü": "U",
    "ğ": "g",
    "Ğ": "G",
    "ş": "s",
    "Ş": "S",
    "ı": "i",
    "İ": "I",
    "ö": "o",
    "Ö": "O",
    "ç": "c",
    "Ç": "C",
})


def _ascii_header(val: str) -> str:
    return (val or "").translate(_TR_ASCII_MAP).encode("ascii", "ignore").decode("ascii").strip() or "BlogBot"


def _sanitize(msg: str) -> str:
    return _SECRET_PATTERN.sub("[REDACTED]", str(msg or ""))


def _is_quota_or_billing_error(exc: Exception) -> bool:
    txt = str(exc).lower()
    return (
        "401" in txt
        or "402" in txt
        or "403" in txt
        or "429" in txt
        or "resource_exhausted" in txt
        or "prepayment credits" in txt
        or "credits are depleted" in txt
        or "insufficient" in txt
        or "api_key_invalid" in txt
        or "invalid api key" in txt
        or "quota" in txt
        or "rate limit" in txt
        or "unauthorized" in txt
    )


def _has_active_gemini_key() -> bool:
    return bool(config.GEMINI_API_KEY) and not config.GEMINI_API_KEY.startswith("sk-or-")


def _is_valid_article_dict(obj: Any) -> bool:
    if not isinstance(obj, dict):
        return False
    return (
        bool(str(obj.get("title") or "").strip())
        and bool(str(obj.get("content_html") or "").strip())
        and isinstance(obj.get("faqs"), list)
        and len(obj.get("faqs")) > 0
    )


def _normalize_article_payload(data: Dict[str, Any], plan: Optional[Dict[str, Any]] = None) -> Dict[str, Any]:
    out = dict(data)
    for k in ("meta_title", "meta_description", "slug", "tldr_summary"):
        out[k] = str(out.get(k) or "").strip()
    out["tldr_summary"] = local_writer.sanitize_forbidden_cliches(out["tldr_summary"])
    if out.get("content_html"):
        out["content_html"] = local_writer.sanitize_forbidden_cliches(str(out["content_html"]))
    if isinstance(out.get("faqs"), list):
        out["faqs"] = [
            {
                "question": local_writer.sanitize_forbidden_cliches(str(f.get("question") or "")),
                "answer": local_writer.sanitize_forbidden_cliches(str(f.get("answer") or "")),
            }
            if isinstance(f, dict)
            else f
            for f in out["faqs"]
        ]

    fallback_specs: List[Dict[str, str]] = []
    slug_val = out.get("slug") or (plan.get("suggested_slug") if plan else "blog-gorsel") or "blog-gorsel"
    if plan is not None:
        fallback_specs = local_writer._build_image_prompts(
            str(plan.get("primary_keyword") or slug_val),
            slug_val,
            list(plan.get("products") or []),
        )
    while len(fallback_specs) < 3:
        idx = len(fallback_specs) + 1
        fallback_specs.append(
            {
                "prompt_en": f"Clean studio product overview for {slug_val} #{idx}",
                "alt_tr": f"{slug_val} görsel {idx}",
                "caption_tr": "",
                "filename_base": f"{slug_val}-{idx}",
            }
        )

    raw_specs = out.get("image_prompts")
    normalized_specs: List[Dict[str, str]] = []
    for i in range(3):
        fb = fallback_specs[i]
        cand = raw_specs[i] if isinstance(raw_specs, list) and i < len(raw_specs) and isinstance(raw_specs[i], dict) else {}
        prompt_en = str(cand.get("prompt_en") or cand.get("prompt") or fb["prompt_en"]).strip()
        alt_tr = str(cand.get("alt_tr") or cand.get("alt") or fb["alt_tr"]).strip()
        caption_tr = str(cand.get("caption_tr") or cand.get("caption") or fb["caption_tr"]).strip()
        filename_base = str(cand.get("filename_base") or fb["filename_base"]).strip()
        normalized_specs.append(
            {
                "prompt_en": prompt_en,
                "alt_tr": alt_tr,
                "caption_tr": caption_tr,
                "filename_base": filename_base,
            }
        )
    out["image_prompts"] = normalized_specs
    return out


def _extract_json_obj(raw: str) -> Dict[str, Any]:
    txt = (raw or "").strip()
    txt = re.sub(r"<think>.*?</think>", "", txt, flags=re.S | re.I).strip()
    if txt.startswith("```"):
        txt = re.sub(r"^```(?:json)?\s*", "", txt, flags=re.I)
        txt = re.sub(r"\s*```$", "", txt)
    try:
        obj = json.loads(txt)
        if isinstance(obj, dict):
            return obj
    except Exception:
        pass
    start = txt.find("{")
    end = txt.rfind("}")
    if start != -1 and end > start:
        obj = json.loads(txt[start : end + 1])
        if isinstance(obj, dict):
            return obj
    raise ValueError("Geçerli JSON nesnesi ayrıştırılamadı.")


ARTICLE_JSON_SCHEMA = {
    "type": "object",
    "properties": {
        "title": {"type": "string"},
        "meta_title": {"type": "string"},
        "meta_description": {"type": "string"},
        "slug": {"type": "string"},
        "tldr_summary": {"type": "string"},
        "content_html": {"type": "string"},
        "faqs": {
            "type": "array",
            "items": {
                "type": "object",
                "properties": {
                    "question": {"type": "string"},
                    "answer": {"type": "string"},
                },
                "required": ["question", "answer"],
            },
        },
        "image_prompts": {
            "type": "array",
            "items": {
                "type": "object",
                "properties": {
                    "prompt_en": {"type": "string"},
                    "alt_tr": {"type": "string"},
                    "caption_tr": {"type": "string"},
                    "filename_base": {"type": "string"},
                },
                "required": ["prompt_en", "alt_tr", "caption_tr", "filename_base"],
            },
        },
    },
    "required": [
        "title",
        "meta_title",
        "meta_description",
        "slug",
        "tldr_summary",
        "content_html",
        "faqs",
        "image_prompts",
    ],
}


def _get_client():
    from google import genai
    if not _has_active_gemini_key():
        raise RuntimeError("GEMINI_API_KEY ortam değişkeni tanımlı değil.")
    return genai.Client(api_key=config.GEMINI_API_KEY)


def _openai_compat_json_call(
    base_url: str,
    api_key: str,
    prompt_text: str,
    model_name: str,
    required_keys: Optional[List[str]] = None,
    extra_headers: Optional[Dict[str, str]] = None,
    timeout_s: int = 85,
) -> Dict[str, Any]:
    if not api_key:
        raise RuntimeError("API anahtarı tanımlı değil.")
    schema_hint = ""
    if required_keys:
        schema_hint = (
            f"\n\nYALNIZCA geçerli JSON nesnesi döndür; şu anahtarlar zorunludur: {', '.join(required_keys)}."
        )
    headers = {
        "Authorization": f"Bearer {api_key}",
        "Content-Type": "application/json",
        "Accept": "application/json",
        "User-Agent": "Mozilla/5.0 (X11; Linux x86_64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/131.0.0.0 Safari/537.36",
    }
    if extra_headers:
        for hk, hv in extra_headers.items():
            headers[hk] = _ascii_header(hv) if hk.lower() == "x-title" else hv

    def _send(use_json_format: bool, use_reasoning_effort: bool) -> Dict[str, Any]:
        full_prompt = prompt_text + schema_hint
        if base_url.rstrip("/") == config.GROQ_BASE_URL:
            est_prompt_tokens = max(500, int(len(full_prompt) / 2.4))
            max_tokens = max(2000, min(3800, 7400 - est_prompt_tokens))
        else:
            max_tokens = 3400
        payload: Dict[str, Any] = {
            "model": model_name,
            "messages": [{"role": "user", "content": full_prompt}],
            "temperature": 0.4,
            "max_tokens": max_tokens,
        }
        if use_json_format:
            payload["response_format"] = {"type": "json_object"}
        if use_reasoning_effort and "gpt-oss" in model_name.lower():
            payload["reasoning_effort"] = "low"
        req = urllib.request.Request(
            f"{base_url.rstrip('/')}/chat/completions",
            data=json.dumps(payload).encode("utf-8"),
            headers=headers,
            method="POST",
        )
        with urllib.request.urlopen(req, timeout=timeout_s) as resp:
            data = json.loads(resp.read().decode("utf-8"))
        content = data["choices"][0]["message"]["content"]
        if isinstance(content, list):
            content = "".join(
                part.get("text", "") if isinstance(part, dict) else str(part)
                for part in content
            )
        return _extract_json_obj(str(content))

    try:
        return _send(use_json_format=True, use_reasoning_effort=True)
    except urllib.error.HTTPError as exc:
        body = ""
        try:
            body = exc.read().decode("utf-8", errors="ignore")[:300]
        except Exception:
            pass
        if exc.code == 400:
            try:
                return _send(use_json_format=False, use_reasoning_effort=False)
            except urllib.error.HTTPError as exc2:
                body2 = ""
                try:
                    body2 = exc2.read().decode("utf-8", errors="ignore")[:300]
                except Exception:
                    pass
                raise RuntimeError(f"HTTP {exc2.code}: {_sanitize(body2)}") from exc2
        raise RuntimeError(f"HTTP {exc.code}: {_sanitize(body)}") from exc


def _openrouter_image_call(prompt_text: str, model_name: str, timeout_s: int = 45) -> Image.Image:
    if not config.ACTIVE_OPENROUTER_KEY:
        raise RuntimeError("OPENROUTER_API_KEY tanımlı değil.")
    payload = {
        "model": model_name,
        "messages": [{"role": "user", "content": prompt_text}],
        "modalities": ["image", "text"],
    }
    req = urllib.request.Request(
        f"{config.OPENROUTER_BASE_URL}/chat/completions",
        data=json.dumps(payload).encode("utf-8"),
        headers={
            "Authorization": f"Bearer {config.ACTIVE_OPENROUTER_KEY}",
            "Content-Type": "application/json",
            "Accept": "application/json",
            "User-Agent": "Mozilla/5.0 (X11; Linux x86_64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/131.0.0.0 Safari/537.36",
            "HTTP-Referer": config.SITE_URL,
            "X-Title": _ascii_header(config.SITE_NAME),
        },
        method="POST",
    )
    try:
        with urllib.request.urlopen(req, timeout=timeout_s) as resp:
            data = json.loads(resp.read().decode("utf-8"))
    except urllib.error.HTTPError as exc:
        body = ""
        try:
            body = exc.read().decode("utf-8", errors="ignore")[:300]
        except Exception:
            pass
        raise RuntimeError(f"HTTP {exc.code}: {_sanitize(body)}") from exc

    msg = data["choices"][0]["message"]
    imgs = msg.get("images") or []
    if not imgs:
        raise RuntimeError("OpenRouter görsel çıktısı boş döndü.")
    first = imgs[0]
    url = first.get("image_url", {}).get("url", "") if isinstance(first, dict) else str(first)
    if url.startswith("data:image") and "," in url:
        b64_part = url.split(",", 1)[1]
        raw_bytes = base64.b64decode(b64_part)
        return Image.open(io.BytesIO(raw_bytes))
    if url.startswith("http"):
        with urllib.request.urlopen(url, timeout=20) as ir:
            return Image.open(io.BytesIO(ir.read()))
    raise RuntimeError("OpenRouter görsel URL biçimi tanınamadı.")


def _with_retry(
    fn,
    label: str,
    max_attempts: int = 3,
    call_timeout_s: int = 45,
    on_quota_error=None,
):
    delay = 2.0
    last_err = None
    for attempt in range(1, max_attempts + 1):
        res_q: queue.Queue = queue.Queue(maxsize=1)

        def _worker():
            try:
                res_q.put((True, fn(attempt)))
            except Exception as e:
                res_q.put((False, e))

        t = threading.Thread(target=_worker, daemon=True)
        t.start()
        try:
            ok, payload = res_q.get(timeout=call_timeout_s)
            if ok:
                return payload
            raise payload
        except Exception as exc:
            if isinstance(exc, queue.Empty):
                exc = TimeoutError(f"{call_timeout_s}s zaman aşımı")
            last_err = exc
            err_name = type(exc).__name__
            safe_msg = _sanitize(str(exc))
            print(f"  [API Retry {attempt}/{max_attempts}] {label}: {err_name} - {safe_msg[:180]}")
            if _is_quota_or_billing_error(exc):
                if on_quota_error is not None:
                    on_quota_error()
                raise RuntimeError(f"{label} quota/auth/billing exhausted: {err_name}") from exc
            if attempt < max_attempts:
                time.sleep(delay)
                delay *= 2
    raise RuntimeError(f"{label} {max_attempts} denemede başarısız: {type(last_err).__name__}")


def _mark_groq_exhausted() -> None:
    global _GROQ_EXHAUSTED
    _GROQ_EXHAUSTED = True
    print("  [SAĞLAYICI GEÇİŞİ] Groq kotası/anahtarı kullanılamıyor; sonraki ücretsiz katmana geçiliyor.")


def _mark_openrouter_exhausted() -> None:
    global _OPENROUTER_EXHAUSTED
    _OPENROUTER_EXHAUSTED = True
    print("  [SAĞLAYICI GEÇİŞİ] OpenRouter kotası/anahtarı kullanılamıyor; sonraki ücretsiz katmana geçiliyor.")


def _mark_gemini_exhausted() -> None:
    global _GEMINI_QUOTA_EXHAUSTED
    _GEMINI_QUOTA_EXHAUSTED = True
    print("  [SAĞLAYICI GEÇİŞİ] Gemini kredisi/kotası kapalı; $0 yerel Türkçe içerik motoruna geçiliyor.")


def _is_auth_or_billing_error(exc: Exception) -> bool:
    txt = str(exc).lower()
    return (
        "401" in txt
        or "402" in txt
        or "403" in txt
        or "resource_exhausted" in txt
        or "prepayment credits" in txt
        or "credits are depleted" in txt
        or "insufficient" in txt
        or "api_key_invalid" in txt
        or "invalid api key" in txt
        or "unauthorized" in txt
    )


def _try_groq_json(prompt_text: str, required_keys: Optional[List[str]], label: str, timeout_s: int = 85) -> Dict[str, Any]:
    global _GROQ_EXHAUSTED
    models = config.GROQ_TEXT_MODELS
    last_err = None
    for model_name in models:
        try:
            print(f"    -> Kullanılan Groq ücretsiz model: {model_name}")
            return _openai_compat_json_call(
                base_url=config.GROQ_BASE_URL,
                api_key=config.GROQ_API_KEY,
                prompt_text=prompt_text,
                model_name=model_name,
                required_keys=required_keys,
                extra_headers={"X-Title": config.SITE_NAME},
                timeout_s=timeout_s,
            )
        except Exception as exc:
            last_err = exc
            safe_msg = _sanitize(str(exc))
            print(f"  [Groq Model Geçişi] {model_name}: {type(exc).__name__} - {safe_msg[:180]}")
            if _is_auth_or_billing_error(exc):
                _mark_groq_exhausted()
                raise
    _GROQ_EXHAUSTED = True
    raise RuntimeError(f"{label} tüm Groq modellerinde başarısız: {type(last_err).__name__}")


def _try_openrouter_json(prompt_text: str, required_keys: Optional[List[str]], label: str, timeout_s: int = 85) -> Dict[str, Any]:
    global _OPENROUTER_EXHAUSTED
    models = config.OPENROUTER_TEXT_MODELS

    def _call(attempt: int):
        model_name = models[(attempt - 1) % len(models)]
        print(f"    -> Kullanılan OpenRouter ücretsiz model: {model_name}")
        return _openai_compat_json_call(
            base_url=config.OPENROUTER_BASE_URL,
            api_key=config.ACTIVE_OPENROUTER_KEY,
            prompt_text=prompt_text,
            model_name=model_name,
            required_keys=required_keys,
            extra_headers={"HTTP-Referer": config.SITE_URL, "X-Title": config.SITE_NAME},
            timeout_s=timeout_s,
        )

    try:
        return _with_retry(
            _call,
            label,
            max_attempts=max(2, len(models)),
            call_timeout_s=timeout_s + 5,
            on_quota_error=_mark_openrouter_exhausted,
        )
    except Exception:
        _OPENROUTER_EXHAUSTED = True
        raise


def _build_compact_groq_prompt(plan: Dict[str, Any]) -> str:
    """Groq 8.000 TPM limitine rahatça sığan, tüm SEO/GEO kalite kurallarını içeren kısa Türkçe istem."""
    cat = plan["category"]
    cat_name = str(cat["name"]).strip()
    cat_url = f"{config.SITE_URL}/kategori/{cat['slug']}"
    prods: List[Dict[str, Any]] = []
    for p in list(plan.get("products") or [])[:4]:
        hl_raw = local_writer._safe_json_list(p.get("highlights_json"))
        sp_raw = local_writer._safe_json_list(p.get("specs_json"))
        highlights = [str(h).strip()[:70] for h in hl_raw[:2] if str(h).strip()]
        specs = []
        for s in sp_raw[:3]:
            if isinstance(s, dict) and s.get("label") and s.get("value"):
                specs.append(f"{s['label']}: {s['value']}"[:60])
        prods.append(
            {
                "name": str(p.get("name") or "").strip()[:90],
                "url": f"{config.SITE_URL}/urun/{p['slug']}",
                "price_tl": int(round(float(p.get("price") or 0))),
                "hl": highlights,
                "specs": specs,
            }
        )
    ext_unique = [
        {"title": s["title"], "url": s["url"]}
        for s in local_writer._pick_unique_sources(plan)
    ]
    forbidden_titles = [str(t)[:70] for t in list(plan.get("forbidden_titles") or [])[-8:]]
    sec_kws = ", ".join(str(k) for k in list(plan.get("secondary_keywords") or [])[:4])
    kw = str(plan["primary_keyword"]).strip()

    return (
        f"Sen {config.SITE_NAME} ({config.SITE_URL}) için kıdemli Türkçe SEO/GEO teknik yazarısın.\n"
        f"Konu türü: {plan.get('topic_type', 'kategori_rehberi')}\n"
        f"Kategori: {cat_name} ({cat_url})\n"
        f"Ana anahtar kelime (BİREBİR kullan): {kw}\n"
        f"İkincil kelimeler: {sec_kws}\n"
        f"Önerilen slug: {plan['suggested_slug']}\n"
        f"ÜRÜNLER (yalnızca bu gerçek fiyat/özellikleri kullan, asla uydurma):\n"
        f"{json.dumps(prods, ensure_ascii=False)}\n"
        f"DIŞ KAYNAKLAR:\n{json.dumps(ext_unique, ensure_ascii=False)}\n"
        f"KULLANILMIŞ BAŞLIKLAR (tekrar etme): {json.dumps(forbidden_titles, ensure_ascii=False)}\n\n"
        f"ZORUNLU KURALLAR:\n"
        f"1. Toplam kelime sayısı (tldr_summary + content_html düz metin + faqs) KESİNLİKLE 980–1060 kelime (her <h2> altında en az 2 detaylı <p> paragraf; 950 kelimenin altında kesinlikle kalma!).\n"
        f"2. '{kw}' ifadesini BİREBİR: title, meta_title, ilk <p> (ilk 100 kelime) ve en az bir <h2> içinde geçir.\n"
        f"3. meta_title <= 58 karakter, meta_description 145–156 karakter.\n"
        f"4. content_html: 4–5 <h2>, <h3>, <p>, <ul><li>, 1 karşılaştırma <table>, [[INLINE_IMAGE:1]], [[INLINE_IMAGE:2]]. <h1> kullanma.\n"
        f"5. Linkler: en az 3 farklı ürün <a href=\"URL\"> linki, kategori <a href=\"{cat_url}\">{cat_name}</a> linki ve DIŞ KAYNAKLAR listesinden en az 3 adet <a href=\"URL\" target=\"_blank\" rel=\"noopener noreferrer\"> linki.\n"
        f"6. KVKK ve yasal kullanım sınırı notu ekle. Fiyatları gerçek değerle yaz.\n"
        f"7. Yasaklı AI klişeleri: Sonuç olarak, Günümüz dünyasında, Bu makalede, Buraya tıklayın, gelin yakından bakalım, merak edilen tüm detaylar.\n"
        f"8. Yalnızca geçerli JSON döndür: title, meta_title, meta_description, slug, tldr_summary, content_html, "
        f"faqs (3–4 adet {{question, answer}}), image_prompts (3 adet {{prompt_en, alt_tr, caption_tr, filename_base}})."
    )


def generate_article_json(prompt_text: str, plan: Optional[Dict[str, Any]] = None) -> Dict[str, Any]:
    """
    Ücretsiz öncelikli 3 katmanlı metin üretimi:
    1. Groq Free API (GROQ_API_KEY)
    2. OpenRouter :free API (OPENROUTER_API_KEY)
    3. Gemini API (GEMINI_API_KEY)
    4. $0 Yerel Türkçe SEO/GEO motoru (local_writer.py)
    """
    global _LAST_TEXT_PROVIDER
    if config.FORCE_LOCAL:
        if plan is None:
            raise RuntimeError("BLOG_FORCE_LOCAL açık ancak yerel fallback için plan verilmedi.")
        print("    -> [$0 ÜCRETSİZ YEREL MOTOR] BLOG_FORCE_LOCAL ile Türkçe SEO/GEO makale üretiliyor...")
        _LAST_TEXT_PROVIDER = "local"
        return _normalize_article_payload(local_writer.generate_local_article_json(plan), plan)

    if config.USE_GROQ and not _GROQ_EXHAUSTED:
        try:
            groq_prompt = (
                _build_compact_groq_prompt(plan)
                if (plan is not None and len(prompt_text) > 7000)
                else prompt_text
            )
            data = _try_groq_json(groq_prompt, ARTICLE_JSON_SCHEMA["required"], "Groq Metin Üretimi")
            if _is_valid_article_dict(data):
                _LAST_TEXT_PROVIDER = "groq"
                return _normalize_article_payload(data, plan)
            raise ValueError("Groq çıktısında zorunlu alanlar (title/content_html/faqs) eksik.")
        except Exception as exc:
            print(f"  [Groq Fallback] {_sanitize(str(exc))[:180]}")

    if config.USE_OPENROUTER and not _OPENROUTER_EXHAUSTED:
        try:
            data = _try_openrouter_json(prompt_text, ARTICLE_JSON_SCHEMA["required"], "OpenRouter Metin Üretimi")
            if _is_valid_article_dict(data):
                _LAST_TEXT_PROVIDER = "openrouter"
                return _normalize_article_payload(data, plan)
            raise ValueError("OpenRouter çıktısında zorunlu alanlar (title/content_html/faqs) eksik.")
        except Exception as exc:
            print(f"  [OpenRouter Fallback] {_sanitize(str(exc))[:180]}")

    if _has_active_gemini_key() and not _GEMINI_QUOTA_EXHAUSTED:
        try:
            client = _get_client()
            models = config.TEXT_MODEL_FALLBACKS

            def _call(attempt: int):
                model_name = models[(attempt - 1) % len(models)]
                print(f"    -> Kullanılan Gemini metin modeli: {model_name}")
                interaction = client.interactions.create(
                    model=model_name,
                    input=prompt_text,
                    response_format={
                        "type": "text",
                        "mime_type": "application/json",
                        "schema": ARTICLE_JSON_SCHEMA,
                    },
                )
                raw = interaction.output_text or ""
                return json.loads(raw)

            data = _with_retry(
                _call,
                "Gemini Metin Üretimi",
                max_attempts=max(3, len(models)),
                call_timeout_s=90,
                on_quota_error=_mark_gemini_exhausted,
            )
            if _is_valid_article_dict(data):
                _LAST_TEXT_PROVIDER = "gemini"
                return _normalize_article_payload(data, plan)
            raise ValueError("Gemini çıktısında zorunlu alanlar (title/content_html/faqs) eksik.")
        except Exception as exc:
            print(f"  [Gemini Fallback] {_sanitize(str(exc))[:180]}")

    if plan is not None:
        print("    -> [$0 ÜCRETSİZ YEREL MOTOR] Türkçe SEO/GEO makale üretiliyor...")
        _LAST_TEXT_PROVIDER = "local"
        return _normalize_article_payload(local_writer.generate_local_article_json(plan), plan)
    raise RuntimeError("Hiçbir LLM sağlayıcısı yanıt vermedi ve yerel fallback için plan verilmedi.")


def refine_article_json(
    article: Dict[str, Any],
    plan: Dict[str, Any],
    issues: List[str],
    current_word_count: int,
) -> Dict[str, Any]:
    """Kalite kapısını geçemeyen taslağı Groq -> OpenRouter -> Gemini -> yerel motor sırasıyla revize eder."""
    if config.FORCE_LOCAL:
        print("    -> [$0 ÜCRETSİZ YEREL MOTOR] Taslak kalite kapısına göre revize ediliyor...")
        return local_writer.refine_local_article_json(article, plan, issues, current_word_count)

    only_word_shortage = (
        current_word_count < config.MIN_WORDS
        and len(issues) == 1
        and "Kelime sayısı" in issues[0]
    )

    if only_word_shortage:
        deficit = max(110, 1020 - current_word_count)
        upper = deficit + 45
        prod_facts = [
            {
                "name": p["name"],
                "url": f"{config.SITE_URL}/urun/{p['slug']}",
                "price_tl": int(p["price"]),
                "highlights": json.loads(p.get("highlights_json") or "[]")[:4],
                "specs": json.loads(p.get("specs_json") or "[]")[:6],
            }
            for p in plan["products"]
        ]
        add_prompt = f"""Aşağıdaki konu ve gerçek ürün verileri için mevcut Türkçe makaleye eklenecek YENİ bir teknik HTML bölümü yaz.

KONU / ANA ANAHTAR KELİME: {plan['primary_keyword']}
Mevcut başlıklar (bunları tekrar etme): {', '.join(re.findall(r'<h2[^>]*>(.*?)</h2>', article.get('content_html', ''), flags=re.S | re.I))}

GERÇEK ÜRÜN VERİLERİ (Yalnızca bunları kullan, fiyat/özellik uydurma):
{json.dumps(prod_facts, ensure_ascii=False)}

KURALLAR:
1. Uzunluk: Üreteceğin "extra_html" düz metni KESİNLİKLE {deficit} ile {upper} kelime arasında olmalıdır (bütçeyi tam tuttur!).
2. Yapı: 1 veya 2 adet yeni <h2> soru başlığı ("... nasıl konumlandırılır?", "... batarya ve kayıt ömrü nasıl yönetilir?" gibi), her <h2> altında 2–3 kısa <p> paragraf ve bir <ul><li> madde listesi kullan.
3. Yalnızca <h2>, <h3>, <p>, <ul>, <li>, <strong> etiketleri kullan. <h1> kullanma.
4. "Sonuç olarak", "Günümüz dünyasında", "Bu makalede", "Buraya tıklayın" gibi yasaklı AI kalıplarını ASLA kullanma.
5. JSON içinde yalnızca {{"extra_html": "..."}} döndür."""

        extra_html = ""
        if config.USE_GROQ and not _GROQ_EXHAUSTED:
            try:
                data = _try_groq_json(add_prompt, ["extra_html"], "Groq Eklemeli Genişletme", timeout_s=55)
                extra_html = str(data.get("extra_html") or "").strip()
            except Exception as exc:
                print(f"  [Groq Revizyon Fallback] {_sanitize(str(exc))[:180]}")

        if not extra_html and config.USE_OPENROUTER and not _OPENROUTER_EXHAUSTED:
            try:
                data = _try_openrouter_json(add_prompt, ["extra_html"], "OpenRouter Eklemeli Genişletme", timeout_s=55)
                extra_html = str(data.get("extra_html") or "").strip()
            except Exception as exc:
                print(f"  [OpenRouter Revizyon Fallback] {_sanitize(str(exc))[:180]}")

        if not extra_html and _has_active_gemini_key() and not _GEMINI_QUOTA_EXHAUSTED:
            try:
                client = _get_client()
                models = config.TEXT_MODEL_FALLBACKS

                def _add_call(attempt: int):
                    model_name = models[(attempt - 1) % len(models)]
                    print(f"    -> Eklemeli genişletme modeli ({deficit}-{upper} kelime): {model_name}")
                    interaction = client.interactions.create(
                        model=model_name,
                        input=add_prompt,
                        response_format={
                            "type": "text",
                            "mime_type": "application/json",
                            "schema": {
                                "type": "object",
                                "properties": {"extra_html": {"type": "string"}},
                                "required": ["extra_html"],
                            },
                        },
                    )
                    data = json.loads(interaction.output_text or "{}")
                    return str(data.get("extra_html") or "").strip()

                extra_html = _with_retry(
                    _add_call,
                    "Gemini Eklemeli Kelime Genişletme",
                    max_attempts=3,
                    call_timeout_s=60,
                    on_quota_error=_mark_gemini_exhausted,
                )
            except Exception as exc:
                print(f"  [Gemini Revizyon Fallback] {_sanitize(str(exc))[:180]}")

        if extra_html:
            merged = dict(article)
            orig_html = merged.get("content_html", "")
            last_h2 = orig_html.rfind("<h2")
            if last_h2 > 0:
                merged["content_html"] = orig_html[:last_h2] + "\n" + extra_html + "\n" + orig_html[last_h2:]
            else:
                merged["content_html"] = orig_html + "\n" + extra_html
            merged_wc = local_writer._word_count(
                merged.get("tldr_summary", ""),
                merged.get("content_html", ""),
                list(merged.get("faqs") or []),
            )
            if merged_wc < config.MIN_WORDS or merged_wc > config.MAX_WORDS:
                merged = local_writer.refine_local_article_json(merged, plan, issues, merged_wc)
            return _normalize_article_payload(merged, plan)
        print("    -> [$0 ÜCRETSİZ YEREL MOTOR] Kelime eksikliği yerel olarak tamamlanıyor...")
        return _normalize_article_payload(local_writer.refine_local_article_json(article, plan, issues, current_word_count), plan)

    prod_links = [
        {"name": p["name"], "url": f"{config.SITE_URL}/urun/{p['slug']}", "price_tl": int(p["price"])}
        for p in plan["products"]
    ]
    cat_url = f"{config.SITE_URL}/kategori/{plan['category']['slug']}"
    word_delta = 1015 - current_word_count
    word_instruction = (
        f"Mevcut kelime sayısı {current_word_count}. Hedef: KESİNLİKLE 980–1060 kelime! "
        f"Eksik kalan yaklaşık {max(80, word_delta)} kelimeyi mevcut <h2> bölümlerinin altındaki paragraflara ve yeni somut teknik uygulama alt başlıklarına (<h3> + <ul>) ekle."
        if current_word_count < config.MIN_WORDS
        else f"Mevcut kelime sayısı {current_word_count}. Hedef: 980–1060 kelime aralığına sığdır."
    )

    rev_prompt = f"""Aşağıdaki Türkçe SEO/GEO blog makalesi taslağını incele ve YALNIZCA belirtilen kalite kontrol hatalarını düzelt. Mevcut teknik doğruluğu, gerçek fiyatları ve yapıyı koru.

TESPİT EDİLEN HATALAR:
{chr(10).join('- ' + x for x in issues)}

DÜZELTME TALİMATLARI:
1. {word_instruction}
2. "{plan['primary_keyword']}" ifadesini title, meta_title, content_html içindeki ilk 100 kelimede ve en az bir <h2> başlıkta BİREBİR geçir.
3. meta_title KESİNLİKLE <= 58 karakter, meta_description KESİNLİKLE 145–156 karakter olsun.
4. content_html içinde şu ürünlerden EN AZ 3 FARKLI TANESİNE <a href="URL">...</a> linki koy:
{json.dumps(prod_links, ensure_ascii=False)}
5. Kategori linki (<a href="{cat_url}">{plan['category']['name']}</a>) mutlaka bulunsun.
6. Dış kaynaklardan en az 2 tanesine <a href="URL" target="_blank" rel="noopener noreferrer">...</a> linki bulunsun:
{json.dumps(plan['external_sources'], ensure_ascii=False)}
7. Yapay zekâ klişelerini ("Sonuç olarak", "Günümüz dünyasında", "Bu makalede" vb.) tamamen kaldır.

DÜZELTİLECEK MEVCUT JSON:
{json.dumps(article, ensure_ascii=False)}

Çıktıyı şemaya uygun tam JSON olarak döndür."""

    def _finalize_revised(data: Dict[str, Any]) -> Dict[str, Any]:
        wc = local_writer._word_count(
            data.get("tldr_summary", ""),
            data.get("content_html", ""),
            list(data.get("faqs") or []),
        )
        if wc < config.MIN_WORDS or wc > config.MAX_WORDS:
            data = local_writer.refine_local_article_json(data, plan, issues, wc)
        return _normalize_article_payload(data, plan)

    if config.USE_GROQ and not _GROQ_EXHAUSTED:
        compact_art = {k: v for k, v in article.items() if k != "image_prompts"}
        groq_rev_prompt = rev_prompt.replace(
            json.dumps(article, ensure_ascii=False),
            json.dumps(compact_art, ensure_ascii=False),
        )
        if len(groq_rev_prompt) <= 11000:
            try:
                data = _try_groq_json(groq_rev_prompt, ARTICLE_JSON_SCHEMA["required"], "Groq Metin Revizyonu")
                if _is_valid_article_dict(data):
                    return _finalize_revised(data)
            except Exception as exc:
                print(f"  [Groq Revizyon Fallback] {_sanitize(str(exc))[:180]}")
        else:
            print("  [Groq Revizyon] Taslak revizyon istemi 11k karakteri aştı; yerel cerrahi düzeltme uygulanıyor.")
            return _normalize_article_payload(
                local_writer.refine_local_article_json(article, plan, issues, current_word_count),
                plan,
            )

    if config.USE_OPENROUTER and not _OPENROUTER_EXHAUSTED:
        try:
            data = _try_openrouter_json(rev_prompt, ARTICLE_JSON_SCHEMA["required"], "OpenRouter Metin Revizyonu")
            if _is_valid_article_dict(data):
                return _finalize_revised(data)
        except Exception as exc:
            print(f"  [OpenRouter Revizyon Fallback] {_sanitize(str(exc))[:180]}")

    if _has_active_gemini_key() and not _GEMINI_QUOTA_EXHAUSTED:
        try:
            client = _get_client()
            models = config.TEXT_MODEL_FALLBACKS

            def _call(attempt: int):
                model_name = models[(attempt - 1) % len(models)]
                print(f"    -> Gemini revizyon modeli: {model_name}")
                interaction = client.interactions.create(
                    model=model_name,
                    input=rev_prompt,
                    response_format={
                        "type": "text",
                        "mime_type": "application/json",
                        "schema": ARTICLE_JSON_SCHEMA,
                    },
                )
                raw = interaction.output_text or ""
                return json.loads(raw)

            data = _with_retry(
                _call,
                "Gemini Metin Revizyonu",
                max_attempts=3,
                call_timeout_s=90,
                on_quota_error=_mark_gemini_exhausted,
            )
            if _is_valid_article_dict(data):
                return _finalize_revised(data)
        except Exception as exc:
            print(f"  [Gemini Revizyon Fallback] {_sanitize(str(exc))[:180]}")

    print("    -> [$0 ÜCRETSİZ YEREL MOTOR] Taslak kalite kapısına göre revize ediliyor...")
    return _normalize_article_payload(local_writer.refine_local_article_json(article, plan, issues, current_word_count), plan)


def _compress_to_webp_under_limit(im: Image.Image, out_path: Path, max_kb: int = config.MAX_IMAGE_KB) -> Dict[str, Any]:
    """Görseli 1200x675 (16:9) boyutuna getirir ve <= max_kb altında WebP olarak kaydeder."""
    target_w, target_h = 1200, 675
    im = im.convert("RGB")
    src_w, src_h = im.size
    src_ratio = src_w / max(1, src_h)
    tgt_ratio = target_w / target_h
    if src_ratio > tgt_ratio:
        new_w = int(src_h * tgt_ratio)
        left = (src_w - new_w) // 2
        im = im.crop((left, 0, left + new_w, src_h))
    elif src_ratio < tgt_ratio:
        new_h = int(src_w / tgt_ratio)
        top = (src_h - new_h) // 2
        im = im.crop((0, top, src_w, top + new_h))
    im = im.resize((target_w, target_h), Image.Resampling.LANCZOS)

    out_path.parent.mkdir(parents=True, exist_ok=True)
    for quality in (82, 74, 65, 55, 45):
        buf = io.BytesIO()
        im.save(buf, format="WEBP", quality=quality, method=6)
        size_kb = len(buf.getvalue()) / 1024.0
        if size_kb <= max_kb or quality == 45:
            out_path.write_bytes(buf.getvalue())
            return {"width": target_w, "height": target_h, "size_kb": round(size_kb, 1)}
    return {"width": target_w, "height": target_h, "size_kb": 0.0}


def _build_product_composite_webp(prod_image_rel: str, out_path: Path, accent_idx: int = 0) -> Dict[str, Any]:
    """Ürün gerçek görselinden telifsiz, temiz 1200x675 WebP blog görseli üretir (hibrit veya fallback)."""
    src_path = config.REPO_ROOT / "public" / prod_image_rel.lstrip("/")
    palettes = [
        ((15, 23, 42), (30, 41, 59), (255, 96, 0)),
        ((24, 34, 52), (37, 99, 235), (248, 250, 252)),
        ((241, 245, 249), (226, 232, 240), (255, 96, 0)),
    ]
    c1, c2, acc = palettes[accent_idx % len(palettes)]
    bg = Image.new("RGB", (1200, 675), c1)
    draw = ImageDraw.Draw(bg)
    draw.rectangle([0, 0, 1200, 10], fill=acc)
    draw.rounded_rectangle([80, 55, 1120, 620], radius=32, fill=(255, 255, 255))

    if src_path.exists():
        prod_im = Image.open(src_path).convert("RGB")
        prod_im.thumbnail((540, 520), Image.Resampling.LANCZOS)
        bg.paste(prod_im, ((1200 - prod_im.width) // 2, (675 - prod_im.height) // 2))

    return _compress_to_webp_under_limit(bg, out_path)


def generate_article_images(
    slug: str,
    image_specs: List[Dict[str, str]],
    products: List[Dict[str, Any]],
    out_dir: Path,
) -> List[Dict[str, Any]]:
    """
    Her makale için en az 3 WebP (<150 KB) görsel hazırlar.
    Yalnızca açık OpenRouter görsel modeli veya aktif Gemini kotası varsa uzak API dener;
    aksi halde doğrudan $0 gerçek ürün stüdyo kompozisyonlarını üretir.
    """
    tpl = (config.PROMPTS_DIR / "image_prompt.txt").read_text(encoding="utf-8")
    can_try_openrouter_img = bool(
        not config.FORCE_LOCAL
        and config.USE_OPENROUTER
        and not _OPENROUTER_EXHAUSTED
        and config.OPENROUTER_IMAGE_MODELS
    )
    can_try_gemini_img = bool(
        not config.FORCE_LOCAL
        and _LAST_TEXT_PROVIDER not in ("groq", "local")
        and _has_active_gemini_key()
        and not _GEMINI_QUOTA_EXHAUSTED
    )
    use_remote_images = can_try_openrouter_img or can_try_gemini_img
    client = _get_client() if (use_remote_images and can_try_gemini_img and not can_try_openrouter_img) else None

    padded_specs: List[Dict[str, str]] = [s for s in (image_specs or []) if isinstance(s, dict)][:3]
    while len(padded_specs) < 3:
        idx_p = len(padded_specs)
        p_name = str(products[idx_p % len(products)]["name"]) if products else slug
        padded_specs.append(
            {
                "prompt_en": f"Clean studio product overview for {p_name}",
                "alt_tr": f"{p_name} stüdyo görünümü",
                "caption_tr": "",
                "filename_base": f"{slug}-{idx_p+1}",
            }
        )

    results: List[Dict[str, Any]] = []
    image_api_disabled = not use_remote_images

    for idx, spec in enumerate(padded_specs[:3]):
        base = re.sub(r"[^a-z0-9\-]+", "-", (spec.get("filename_base") or f"{slug}-{idx+1}").lower()).strip("-")
        if not base:
            base = f"{slug}-gorsel-{idx+1}"
        fname = f"{base}.webp"
        out_path = out_dir / fname

        meta_dim = None
        if idx != 1 and not image_api_disabled:
            prompt_en = str(
                spec.get("prompt_en")
                or spec.get("prompt")
                or spec.get("alt_tr")
                or f"Studio product image for {slug}"
            ).strip()
            full_prompt = tpl.replace("{IMAGE_PROMPT}", prompt_en)
            try:
                def _img_call(attempt_i: int):
                    if can_try_openrouter_img:
                        or_m = config.OPENROUTER_IMAGE_MODELS[(attempt_i - 1) % len(config.OPENROUTER_IMAGE_MODELS)]
                        print(f"    -> OpenRouter görsel modeli: {or_m}")
                        return _openrouter_image_call(full_prompt, or_m)
                    img_models = [config.IMAGE_MODEL, "gemini-3.1-flash-lite-image"]
                    img_m = img_models[(attempt_i - 1) % len(img_models)]
                    interaction = client.interactions.create(
                        model=img_m,
                        input=full_prompt,
                        response_format=[{"type": "image"}],
                    )
                    out_img = getattr(interaction, "output_image", None)
                    if out_img and getattr(out_img, "data", None):
                        raw_bytes = out_img.data if isinstance(out_img.data, bytes) else base64.b64decode(out_img.data)
                        return Image.open(io.BytesIO(raw_bytes))
                    for out in getattr(interaction, "outputs", []) or []:
                        if getattr(out, "type", "") == "image" and getattr(out, "data", None):
                            raw_bytes = out.data if isinstance(out.data, bytes) else base64.b64decode(out.data)
                            return Image.open(io.BytesIO(raw_bytes))
                    raise RuntimeError("Görsel çıktısı boş döndü.")

                pil_img = _with_retry(
                    _img_call,
                    f"Görsel Üretimi (#{idx+1})",
                    max_attempts=2,
                    call_timeout_s=25,
                    on_quota_error=_mark_openrouter_exhausted if can_try_openrouter_img else _mark_gemini_exhausted,
                )
                meta_dim = _compress_to_webp_under_limit(pil_img, out_path)
                source_type = "openrouter_image" if can_try_openrouter_img else "gemini_image"
            except Exception as exc:
                image_api_disabled = True
                print(f"  [Görsel Fallback #{idx+1}] Gerçek ürün görseline geçiliyor ({type(exc).__name__})")
                prod_img_rel = products[idx % len(products)]["image"]
                meta_dim = _build_product_composite_webp(prod_img_rel, out_path, idx)
                source_type = "product_studio_webp"
        else:
            prod_img_rel = products[idx % len(products)]["image"]
            meta_dim = _build_product_composite_webp(prod_img_rel, out_path, idx)
            source_type = "product_studio_webp"

        results.append(
            {
                "filename": fname,
                "url": f"/uploads/blog/{slug}/{fname}",
                "local_path": str(out_path),
                "alt": spec.get("alt_tr", f"{slug} bilgilendirme görseli {idx+1}"),
                "caption": spec.get("caption_tr", ""),
                "width": meta_dim["width"],
                "height": meta_dim["height"],
                "size_kb": meta_dim["size_kb"],
                "is_featured": idx == 0,
                "source": source_type,
            }
        )

    return results
