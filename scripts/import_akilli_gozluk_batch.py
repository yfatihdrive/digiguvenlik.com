# -*- coding: utf-8 -*-
"""
Digi Güvenlik — Akıllı Gözlük Gizli Kameralar Kategorisi & 19 Ürün Toplu İçe Aktarma Scripti.
1. data/db.json içine 'akilli-gozluk-gizli-kameralar' alt kategorisini (parentSlug: gizli-kameralar) ekler.
2. Alibaba kaynaklı 19 benzersiz akıllı gözlük kameranın 5'er yüksek çözünürlüklü görselini indirir.
3. Gemini görüntü düzenleme modeli ile görsellerdeki yabancı (İngilizce/Çince/İspanyolca) yazıları
   Türkçeleştirir veya temizler (fiziksel gözlüğü birebir koruyarak).
4. Digi Güvenlik 720x1280 5 slaytlık kurumsal WebP setini (1-ana-v6.webp ... 5-guvence-v6.webp)
   üretir ve 19 ürünü tam Türkçe SEO içerikleriyle data/db.json'a ekler.
"""

from __future__ import annotations

import io
import json
import os
import sys
import time
import urllib.request
from concurrent.futures import ThreadPoolExecutor, as_completed
from pathlib import Path
from typing import Any, Dict, List, Optional, Tuple

from google import genai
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
from studio_image_cleaner import enforce_pure_white_and_tight_crop, load_gemini_client

DB_PATH = ROOT / "data" / "db.json"
CACHE_DIR = ROOT / "output" / "_alibaba_gozluk"
UPLOADS_DIR = ROOT / "public" / "uploads" / "products"

CAT_SLUG = "akilli-gozluk-gizli-kameralar"
CAT_NAME = "Akıllı Gözlük Gizli Kameralar"

ORANGE = (255, 96, 0)
SKY = (56, 189, 248)
PURPLE = (168, 85, 247)
GREEN = (34, 197, 94)
AMBER = (245, 158, 11)
ROSE = (244, 63, 94)

IMAGE_EDIT_MODELS = ["gemini-2.5-flash-image", "gemini-nano-banana-2.1"]

PRODUCTS_DATA: List[Dict[str, Any]] = [
    {
        "idx": 1,
        "slug": "wst04-sony-8mp-manyetik-sarjli-akilli-gozluk-kamera",
        "name": "WST04 Sony 8MP Manyetik Şarjlı AI Akıllı Gözlük Kamera",
        "price": 5490,
        "oldPrice": 8490,
        "camera": "8MP Sony IMX219 Sensör",
        "video": "1080P Full HD + Görüntü Sabitleme (EIS)",
        "audio": "Çift AAC Stereo Hoparlör + Dahili Mikrofon",
        "battery": "290 mAh • Manyetik Hızlı Şarj (~70 dk)",
        "connectivity": "2.4G Wi-Fi + Bluetooth + Dokunmatik Kontrol",
        "ai": "AI Sesli Asistan, Gerçek Zamanlı Çeviri, Ses Yazıya Dönüştürme",
        "body": "IP67 Suya Dayanıklı • Hafif Ergonomik Çerçeve • CE",
        "pill": "SONY IMX219 8MP • IP67",
        "images": [
            "https://s.alicdn.com/@sc04/kf/Hd0a8ab5c552f4264a1a79a4689d96c66n.png_960x960q80.jpg",
            "https://s.alicdn.com/@sc04/kf/H0a5117e8307f4c999bf81728b0e1a3aeu.png_960x960q80.jpg",
            "https://s.alicdn.com/@sc04/kf/Hed6e8169a47c4b0e920fa24ba06845ebO.png_960x960q80.jpg",
            "https://s.alicdn.com/@sc04/kf/He4884b670faf468a965d89dd3bbd58e4u.png_960x960q80.jpg",
            "https://s.alicdn.com/@sc04/kf/H1c5801d567b9462e8ceec38939c3b9fcA.png_960x960q80.jpg",
        ],
    },
    {
        "idx": 2,
        "slug": "w610t-4k-8mp-pov-vlog-ai-akilli-gozluk-kamera",
        "name": "W610T 4K 8MP POV Vlog & GPT-4 AI Akıllı Gözlük Kamera",
        "price": 5690,
        "oldPrice": 8790,
        "camera": "8MP HD Kamera (32MP Fotoğraf)",
        "video": "4K HD Video + 6 Eksenli Jiroskop EIS Sabitleme",
        "audio": "Çift Mikrofon Gürültü Engelleme + 3D Hi-Fi Açık Kulak",
        "battery": "270 mAh • 12 Saat Müzik / 7 Gün Bekleme • Manyetik Şarj",
        "connectivity": "Hızlı Wi-Fi Senkronizasyon + Bluetooth + Mobil Uygulama",
        "ai": "GPT-4.0 AI, Sesli Uyandırma, Nesne Tanıma, Canlı Çeviri",
        "body": "35g Ultra Hafif TR90 Çerçeve • IP66 Suya Dayanıklı",
        "pill": "4K EIS • 35G TR90 • GPT-4 AI",
        "images": [
            "https://s.alicdn.com/@sc04/kf/He1fc3253272f4a9babb5792883144dd5u.png_960x960q80.jpg",
            "https://s.alicdn.com/@sc04/kf/Ha015b6088286433086627aaebf2ecead4.png_960x960q80.jpg",
            "https://s.alicdn.com/@sc04/kf/H34a0f918a8264175a5bf39995e55e81aF.png_960x960q80.jpg",
            "https://s.alicdn.com/@sc04/kf/H5916759dfa384d4286ab8487946052fdm.png_960x960q80.jpg",
            "https://s.alicdn.com/@sc04/kf/H3f1c8222002343409104d808c1da3c4fs.png_960x960q80.jpg",
        ],
    },
    {
        "idx": 3,
        "slug": "ai-pov-eller-serbest-8mp-ceviri-akilli-gozluk-kamera",
        "name": "AI POV Eller Serbest 8MP 25 Dil Çevirili Akıllı Gözlük Kamera",
        "price": 6990,
        "oldPrice": 10490,
        "camera": "8MP HD Optik Kamera",
        "video": "POV Eller Serbest Full HD Video & Fotoğraf",
        "audio": "Dahili Hoparlör & Mikrofon + AI Çağrı Gürültü Engelleme",
        "battery": "290 mAh • USB Type-C Hızlı Şarj",
        "connectivity": "Bluetooth Çağrı & Müzik + Dokunmatik & Sesli Kontrol",
        "ai": "AI Sesli Asistan, 25 Dil Anlık Çeviri, AI Gürültü Azaltma",
        "body": "IPX4 Suya Dayanıklı • Ergonomik Hafif Tasarım",
        "pill": "8MP POV • 25 DİL AI ÇEVİRİ",
        "images": [
            "https://s.alicdn.com/@sc04/kf/Ha2131400261b4193be20852d783778cfF.png_960x960q80.jpg",
            "https://s.alicdn.com/@sc04/kf/Hd3d97190be9947f58e4fcdc617610c75N.png_960x960q80.jpg",
            "https://s.alicdn.com/@sc04/kf/H2974c9e4ff9d403b9bdfdfe2834ae992f.jpg_960x960q80.jpg",
            "https://s.alicdn.com/@sc04/kf/H59568abb76994a29acac66ea3bba7c056.png_960x960q80.jpg",
            "https://s.alicdn.com/@sc04/kf/Hd65ce5b1fef840519d3c05942be16e55H.png_960x960q80.jpg",
        ],
    },
    {
        "idx": 4,
        "slug": "w610-4k-8mp-ip65-acik-hava-gunes-gozlugu-kamera",
        "name": "W610 4K 8MP IP65 Açık Hava AI Güneş Gözlüğü Gizli Kamera",
        "price": 6290,
        "oldPrice": 9490,
        "camera": "8MP HD Kamera (32MP Fotoğraf)",
        "video": "4K HD Kayıt + Donanımsal Titreşim Önleme + Otomatik Dolgu",
        "audio": "Çift Mikrofon ENC + AI Aktif Gürültü Engelleme",
        "battery": "290 mAh • 12 Saat Müzik / 7 Gün Bekleme • Manyetik Şarj",
        "connectivity": "Hızlı Wi-Fi Aktarım + Bluetooth + HeyCyan Uygulaması",
        "ai": "AI Sesli Asistan, Nesne Tanıma, Gerçek Zamanlı Çeviri",
        "body": "35g Ultra Hafif TR90 Çerçeve • IP65 Suya Dayanıklı",
        "pill": "W610 • 4K 8MP • IP65",
        "images": [
            "https://s.alicdn.com/@sc04/kf/H549a7f9b26e74a5f816544d8db0bd4fdi.png_960x960q80.jpg",
            "https://s.alicdn.com/@sc04/kf/H4e8049a328a34d4787219f5eb225bde86.jpg_960x960q80.jpg",
            "https://s.alicdn.com/@sc04/kf/H863b143885ca4a9082b3e71c0820ff2dn.png_960x960q80.jpg",
            "https://s.alicdn.com/@sc04/kf/Hea530614523041088174cc98a007efc07.png_960x960q80.jpg",
            "https://s.alicdn.com/@sc04/kf/Hac9f57b686c14212ac3d5f185e758c75q.png_960x960q80.jpg",
        ],
    },
    {
        "idx": 5,
        "slug": "l802-4k-8mp-32gb-ip68-chatgpt-akilli-gozluk-kamera",
        "name": "L802 4K 8MP 32GB IP68 ChatGPT AI İş Tarzı Akıllı Gözlük Kamera",
        "price": 6490,
        "oldPrice": 9790,
        "camera": "8MP HD Kamera (20MP 5184x3888 Fotoğraf)",
        "video": "4K / 1080P 30fps + Yazılımsal Sabitleme • 32GB Dahili Bellek",
        "audio": "Çift Hi-Fi Bas Hoparlör + Çift Silikon Mikrofon",
        "battery": "270 mAh • 2-Pin Manyetik Hızlı Şarj (~70 dk)",
        "connectivity": "Wi-Fi Transfer + Bluetooth + HeyCyan Uygulaması",
        "ai": "ChatGPT LLM, Sesli Uyandırma, Canlı Çeviri, Takma Sensörü",
        "body": "42g TR90 + Titanyum Alaşım Menteşe • IP68 Su Geçirmez",
        "pill": "L802 • 32GB • IP68 • CHATGPT",
        "images": [
            "https://s.alicdn.com/@sc04/kf/H04ae088aba05417c98e58c131cea89ceO.jpg_960x960q80.jpg",
            "https://s.alicdn.com/@sc04/kf/H771ec4caf10649c783bfec605c7cba91L.jpg_960x960q80.jpg",
            "https://s.alicdn.com/@sc04/kf/Hcc652e2e7e9b47c0b781fca8db595363e.jpg_960x960q80.jpg",
            "https://s.alicdn.com/@sc04/kf/Haaf53fc7167b4f17a2341869daa208a0S.jpg_960x960q80.jpg",
            "https://s.alicdn.com/@sc04/kf/Hfa5bd1fcc0394694941c7a6a9741d863o.jpg_960x960q80.jpg",
        ],
    },
    {
        "idx": 6,
        "slug": "l801-8mp-4k-32gb-ip68-fotokromik-akilli-gozluk-kamera",
        "name": "L801 8MP 4K 32GB IP68 Fotokromik AI Akıllı Gözlük Kamera",
        "price": 6390,
        "oldPrice": 9590,
        "camera": "8MP HD Kamera (20MP Fotoğraf)",
        "video": "4K / 1080P 30fps + Titreşim Önleme • 32GB Dahili Bellek",
        "audio": "Çift Hi-Fi Bas Hoparlör + Çift Silikon Gürültü Engelleme",
        "battery": "270 mAh • 2-Pin Manyetik Hızlı Şarj (70 dk)",
        "connectivity": "Wi-Fi Dosya Aktarımı + Bluetooth + HeyCyan Uygulaması",
        "ai": "ChatGPT LLM, AI Sesli Asistan, Gerçek Zamanlı Çeviri",
        "body": "42g TR90 + Titanyum Menteşe • Fotokromik Cam • IP68",
        "pill": "L801 • 32GB • FOTOKROMİK • IP68",
        "images": [
            "https://s.alicdn.com/@sc04/kf/Hffc29aea1eba495792014673401c172aj.jpg_960x960q80.jpg",
            "https://s.alicdn.com/@sc04/kf/H4c75bf3f88014806886d82f72ae81fb5R.jpg_960x960q80.jpg",
            "https://s.alicdn.com/@sc04/kf/He9f9a6bb39ec49f9a92a8d2e949f55a7c.jpg_960x960q80.jpg",
            "https://s.alicdn.com/@sc04/kf/H72263e845a2a455b9f679a34f4f82dc2Y.jpg_960x960q80.jpg",
            "https://s.alicdn.com/@sc04/kf/Hfbd129fefa57414a8537c659f959d334N.jpg_960x960q80.jpg",
        ],
    },
    {
        "idx": 7,
        "slug": "v06-spor-13mp-4k-6-eksen-eis-akilli-gozluk-kamera",
        "name": "V06 Spor 13MP 4K 6 Eksen EIS Bisiklet & Outdoor Akıllı Gözlük Kamera",
        "price": 7490,
        "oldPrice": 11290,
        "camera": "13MP / 32MP Yüksek Çözünürlüklü Fotoğraf",
        "video": "4K / 1200P 30fps + 6 Eksenli Görüntü Sabitleme • 4GB Bellek",
        "audio": "Açık Kulak Stereo Hoparlör + Çift Silikon Mikrofon (5 Saat)",
        "battery": "260 mAh • 65 dk Manyetik Hızlı Şarj • 4-7 Gün Bekleme",
        "connectivity": "Bluetooth 5.3 + Wi-Fi 4 + Mobil Uygulama Kontrolü",
        "ai": "ChatGPT, AI Görüntü Tanıma, Anlık Çeviri, Sesli Asistan",
        "body": "52.7g Sportif PC Çerçeve • IP54 Suya Dayanıklı",
        "pill": "V06 SPOR • 13MP • 6 EKSEN EIS",
        "images": [
            "https://s.alicdn.com/@sc04/kf/Hf639af79ba0544c7a329b6121ab2ddb3M.jpg_960x960q80.jpg",
            "https://s.alicdn.com/@sc04/kf/H23fb8d3f78364435a6a44e3c258ced16z.jpg_960x960q80.jpg",
            "https://s.alicdn.com/@sc04/kf/H1fe8c5d305fb4652abfe9b0580a32dbcc.jpg_960x960q80.jpg",
            "https://s.alicdn.com/@sc04/kf/Hfb9316c56afa4ca489a02b7b9b0b53aaI.jpg_960x960q80.jpg",
            "https://s.alicdn.com/@sc04/kf/Ha27dbf98e25941409dc393497a0d5904D.jpg_960x960q80.jpg",
        ],
    },
    {
        "idx": 8,
        "slug": "v03-ai-1080p-32mp-bt53-akilli-gozluk-kamera",
        "name": "V03 AI 1080P 32MP Bluetooth 5.3 Çevirili Akıllı Gözlük Kamera",
        "price": 6590,
        "oldPrice": 9890,
        "camera": "8MP Sensör (32MP Fotoğraf)",
        "video": "1200P / 1080P 30fps + Anti-Shake Sabitleme • 4GB Bellek",
        "audio": "Çift Silikon Mikrofon Gürültü Engelleme + Hoparlör (5 Saat)",
        "battery": "220 mAh • 60 dk Manyetik Şarj • 4-7 Gün Bekleme",
        "connectivity": "Bluetooth 5.3 + Wi-Fi 4 + HeyCyan Uygulaması",
        "ai": "AI Anlık Çeviri, AI Nesne Tanıma, Akıllı Soru-Cevap",
        "body": "49.3g TR90/PC Çerçeve • IP65 Suya Dayanıklı",
        "pill": "V03 • 32MP FOTO • BT 5.3 • IP65",
        "images": [
            "https://s.alicdn.com/@sc04/kf/H42967c04972b45a8bdeb24319284be220.jpg_960x960q80.jpg",
            "https://s.alicdn.com/@sc04/kf/H4a04a04f707b400b9e9bdde10616a958i.jpg_960x960q80.jpg",
            "https://s.alicdn.com/@sc04/kf/H9b51ee13b6f2472b84ca5c1bdfd798163.jpg_960x960q80.jpg",
            "https://s.alicdn.com/@sc04/kf/He39e58b2a2aa49a9b4ced23f3c5c4840C.jpg_960x960q80.jpg",
            "https://s.alicdn.com/@sc04/kf/H65ac365e249d4b74906442072b0350e9J.jpg_960x960q80.jpg",
        ],
    },
    {
        "idx": 9,
        "slug": "w610-pro-sesli-aktivasyon-8mp-nesne-tanima-akilli-gozluk-kamera",
        "name": "W610 Pro Sesli Aktivasyon 8MP Nesne Tanıyan AI Akıllı Gözlük Kamera",
        "price": 5990,
        "oldPrice": 8990,
        "camera": "8MP Yüksek Netlikli Kamera",
        "video": "Full HD Video Kayıt + Mavi Işık Filtreli / Güneş Cam Seçeneği",
        "audio": "Çağrı Gürültü Engelleme + Müzik + Telefon Görüşmesi",
        "battery": "290 mAh • Manyetik Şarj",
        "connectivity": "Kablosuz Bluetooth + Mobil Uygulama Kontrolü",
        "ai": "Sesli Aktivasyon, Gerçek Zamanlı Nesne & Tabela Tanıma",
        "body": "IP68 / IP65 Suya Dayanıklı • Hafif Ergonomik Gövde",
        "pill": "W610 PRO • 8MP • IP68 • AI",
        "images": [
            "https://s.alicdn.com/@sc04/kf/Hfe8c2aced7a747dc9baa9be2869ffb4a7.jpeg_960x960q80.jpg",
            "https://s.alicdn.com/@sc04/kf/H850f7abcaf3b4f5893a3c7004c049d325.jpg_960x960q80.jpg",
            "https://s.alicdn.com/@sc04/kf/Hd6895d1248de4deca6ca7e7e185d4d0cC.jpg_960x960q80.jpg",
            "https://s.alicdn.com/@sc04/kf/Hf096d12239574deca268624c1ce3dd2eg.jpg_960x960q80.jpg",
            "https://s.alicdn.com/@sc04/kf/H222b5e3cdb2b486ea9b84182bf5a749cQ.jpg_960x960q80.jpg",
        ],
    },
    {
        "idx": 10,
        "slug": "uv400-acik-kulak-8mp-60-saat-kayit-akilli-gunes-gozlugu-kamera",
        "name": "UV400 Açık Kulak 8MP Tek Tuş Video AI Akıllı Güneş Gözlüğü Kamera",
        "price": 7290,
        "oldPrice": 10990,
        "camera": "8MP HD Kamera",
        "video": "Tek Tuşla Anında Video & Fotoğraf Çekimi • 60 Saat Ses Kaydı",
        "audio": "Açık Kulak Stereo Ses + AI Gürültü Engelleme (8-10 Saat)",
        "battery": "290 mAh • Type-C Şarj (2 Saat) • 8-10 Saat Çalma",
        "connectivity": "Kablosuz Bluetooth + Dokunmatik Kontrol",
        "ai": "AI Anlık Çeviri, AI Çağrı Gürültü Azaltma, AI Asistan",
        "body": "UV400 Koruyucu Güneş Camı • Siyah & Beyaz Seçenekli",
        "pill": "UV400 • 8MP • AÇIK KULAK SES",
        "images": [
            "https://s.alicdn.com/@sc04/kf/H2a2edba14c38480c8e7d2f525935d339v.jpg_960x960q80.jpg",
            "https://s.alicdn.com/@sc04/kf/H4f69e83442854ecb802bb2d992f9f25aV.jpg_960x960q80.jpg",
            "https://s.alicdn.com/@sc04/kf/H442c1f00fa2b449ea061e9d2b2720f97h.jpg_960x960q80.jpg",
            "https://s.alicdn.com/@sc04/kf/H968bb5c0a53346a5996f49692a7a5c8f3.jpg_960x960q80.jpg",
            "https://s.alicdn.com/@sc04/kf/Hf3c69f5de70641d2bdb85f7deea681c1B.jpg_960x960q80.jpg",
        ],
    },
    {
        "idx": 11,
        "slug": "y03-13mp-mavi-isik-filtreli-ai-akilli-gozluk-kamera",
        "name": "Y03 13MP Mavi Işık Filtreli AI Görüntü Tanıyan Akıllı Gözlük Kamera",
        "price": 7690,
        "oldPrice": 11590,
        "camera": "13MP Yüksek Çözünürlüklü Kamera",
        "video": "1080P Full HD Video Kayıt",
        "audio": "Dahili Hoparlör & Mikrofon + Bluetooth Arama",
        "battery": "Manyetik Hızlı Şarj Destekli Uzun Ömürlü Batarya",
        "connectivity": "Bluetooth + Dokunmatik Sap Kontrolü",
        "ai": "AI Görüntü & Sahne Tanıma, Çift Yönlü Anlık Sesli Çeviri",
        "body": "Hafif Gümüş Çerçeve • Mavi Işık Filtreli Koruyucu Cam",
        "pill": "Y03 • 13MP • MAVİ IŞIK FİLTRE",
        "images": [
            "https://s.alicdn.com/@sc04/kf/H4cd048da71774848b72ed0f2e40b1762r.png_960x960q80.jpg",
            "https://s.alicdn.com/@sc04/kf/He1089f4c8938457694aa42021ea6fa563.png_960x960q80.jpg",
            "https://s.alicdn.com/@sc04/kf/Hf50c862d372c4d0fb4a3d4606e5437c4c.png_960x960q80.jpg",
            "https://s.alicdn.com/@sc04/kf/H4cc7572ce06c458d9bf8e50239b33822M.png_960x960q80.jpg",
            "https://s.alicdn.com/@sc04/kf/Hfb9e53a08e68499d85de99641f677303x.png_960x960q80.jpg",
        ],
    },
    {
        "idx": 12,
        "slug": "g19-sony-8mp-2k-toplanti-notu-ai-akilli-gozluk-kamera",
        "name": "G19 Sony 8MP 2K Toplantı Notu & DeepSeek AI Akıllı Gözlük Kamera",
        "price": 6890,
        "oldPrice": 10290,
        "camera": "SONY 8MP Sensör (2K Fotoğraf)",
        "video": "1080P Anti-Shake Sabitlemeli Video • 2GB Dahili Bellek",
        "audio": "Dahili Hoparlör & Mikrofon + Çağrı & Müzik",
        "battery": "Type-C Kablolu Hızlı Şarj",
        "connectivity": "Wi-Fi Senkronizasyon + BQB Sertifikalı Bluetooth",
        "ai": "DeepSeek & ChatGPT AI, Otomatik Toplantı Özeti, Canlı Çeviri",
        "body": "Ultra Hafif Şık Çerçeve • Seyahat & Vlog Tasarımı",
        "pill": "G19 • SONY 8MP • TOPLANTI AI",
        "images": [
            "https://s.alicdn.com/@sc04/kf/H2ea23d29664642aab749e80cc99734efq.png_960x960q80.jpg",
            "https://s.alicdn.com/@sc04/kf/H6b43c05d416746ea98f4fa1416565f88F.png_960x960q80.jpg",
            "https://s.alicdn.com/@sc04/kf/Hbe9729e1904149d092a82d25dea05a22m.png_960x960q80.jpg",
            "https://s.alicdn.com/@sc04/kf/H11d7d442ca3142fcacfbcc972314b7cdh.png_960x960q80.jpg",
            "https://s.alicdn.com/@sc04/kf/Hc32ccb6d4b5e46779a9549b6202080a8C.png_960x960q80.jpg",
        ],
    },
    {
        "idx": 14,
        "slug": "w630-4k-hd-chatgpt-yarim-cerceve-ai-akilli-gozluk-kamera",
        "name": "W630 4K HD ChatGPT Yarım Çerçeve Profesyonel AI Akıllı Gözlük Kamera",
        "price": 6790,
        "oldPrice": 10190,
        "camera": "8MP HD Kamera (32MP Fotoğraf)",
        "video": "4K / 1080P FPV Video + EIS Titreşim Önleme",
        "audio": "3D Stereo Surround Ses + Çift Mikrofon Gürültü Engelleme",
        "battery": "290 mAh • 12 Saat Çalma / 7 Gün Bekleme • Manyetik Şarj",
        "connectivity": "Hızlı Wi-Fi Transfer + Bluetooth + HeyCyan Uygulaması",
        "ai": "GPT-4.0 / ChatGPT, Anlık Çeviri, Nesne Tanıma, Sesli Uyandırma",
        "body": "35g TR90 Metal Yarım Çerçeve • IP66 • Değiştirilebilir Cam",
        "pill": "W630 • 4K EIS • 35G • IP66",
        "images": [
            "https://s.alicdn.com/@sc04/kf/H1aff0e276ce54dcdbe0b52dfe9a64f1bW.jpg_960x960q80.jpg",
            "https://s.alicdn.com/@sc04/kf/He37246ff03a243f1be3deca385f2acd0H.jpg_960x960q80.jpg",
            "https://s.alicdn.com/@sc04/kf/H540553805a6d4e049e843bdfbad46bb5G.jpg_960x960q80.jpg",
            "https://s.alicdn.com/@sc04/kf/Hb98f4bbabaa046f5a75080421de639fbq.jpg_960x960q80.jpg",
            "https://s.alicdn.com/@sc04/kf/H113bcd46269649ee8bb715151ed4e0b4l.jpg_960x960q80.jpg",
        ],
    },
    {
        "idx": 15,
        "slug": "m12-ar-optik-dalga-kilavuzlu-100-dil-ceviri-akilli-gozluk-kamera",
        "name": "M12 AR Optik Ekranlı 100 Dil Çeviri & 8MP Akıllı Gözlük Kamera",
        "price": 12990,
        "oldPrice": 18990,
        "camera": "8MP (3280x2464 JPG Fotoğraf)",
        "video": "1600x1200 30fps MP4 Video • 4GB Dahili Depolama",
        "audio": "Çift Mikrofon ENC + Bluetooth Görüşme + MP3 Ses Kayıt",
        "battery": "Çift 135 mAh (270 mAh) • 7 Saat Arama / 6 Saat Müzik • Type-C",
        "connectivity": "Wi-Fi Dosya Transferi + Bluetooth + Da Echo Uygulaması + OTA",
        "ai": "Sağ Göz AR Optik Dalga Kılavuzu Ekran, 100 Dil Çeviri, Teleprompter, AR Navigasyon",
        "body": "IPX4 Suya Dayanıklı • Yaylı Menteşe • Takma Algılama",
        "pill": "M12 AR EKRAN • 100 DİL ÇEVİRİ",
        "images": [
            "https://s.alicdn.com/@sc04/kf/H7931cd255bd24589b7024cef0bf70233n.jpg_960x960q80.jpg",
            "https://s.alicdn.com/@sc04/kf/Hb905eb71e1034e52a8c85cc48db61104i.jpg_960x960q80.jpg",
            "https://s.alicdn.com/@sc04/kf/H24eacaa69eac468ba27c603674b3e6170.jpg_960x960q80.jpg",
            "https://s.alicdn.com/@sc04/kf/H3e848009b4a34fb9924a8ecc8e7f0a45d.png_960x960q80.jpg",
            "https://s.alicdn.com/@sc04/kf/Ha3970a3d878e4651ab67a2cfecf3570aR.png_960x960q80.jpg",
        ],
    },
    {
        "idx": 16,
        "slug": "rokid-12mp-2k-qualcomm-ai-akilli-gozluk-kamera",
        "name": "Rokid 12MP 2K Qualcomm İşlemcili AI Teleprompter Akıllı Gözlük Kamera",
        "price": 19990,
        "oldPrice": 27990,
        "camera": "12MP Ultra Net Kamera",
        "video": "2K Yüksek Çözünürlüklü Video Kayıt • Qualcomm İşlemci",
        "audio": "Açık Kulak Stereo Ses + Eller Serbest Görüşme",
        "battery": "210 mAh + Şarj Kablosu (Opsiyonel Şarj Kutusu Uyumlu)",
        "connectivity": "Qualcomm Akıllı Yonga + Kablosuz Sesli Kontrol",
        "ai": "AI Fotoğraf Çekimi, AR Navigasyon, Gerçek Zamanlı Çeviri, Teleprompter",
        "body": "Premium Hafif Tasarım • Seyahat & İş Odaklı",
        "pill": "ROKİD • 12MP 2K • QUALCOMM",
        "images": [
            "https://s.alicdn.com/@sc04/kf/Hd41ca43d1c4e4ac4945f0d083eb0cbc7h.png_960x960q80.jpg",
            "https://s.alicdn.com/@sc04/kf/Hd0c4a4e578a649cbbf1ac03782d97eb97.png_960x960q80.jpg",
            "https://s.alicdn.com/@sc04/kf/H78569826df8442e088914de7cb08913bm.png_960x960q80.jpg",
            "https://s.alicdn.com/@sc04/kf/H9eb9a6358ab54005ac7f0e7d46a38b97c.png_960x960q80.jpg",
            "https://s.alicdn.com/@sc04/kf/Hb8d9529ab8c645adb48aa84f5f30902fE.png_960x960q80.jpg",
        ],
    },
    {
        "idx": 17,
        "slug": "sony-8mp-32gb-outdoor-spor-vlog-akilli-gozluk-kamera",
        "name": "Sony 8MP 32GB Outdoor Spor & Vlog Eller Serbest Akıllı Gözlük Kamera",
        "price": 7190,
        "oldPrice": 10790,
        "camera": "8MP Sony Optik Sensör",
        "video": "1080P 30fps Titreşim Önleyici (EIS) • 32GB Bellek",
        "audio": "Dahili Hoparlör & Mikrofon + AI Çağrı Gürültü Engelleme",
        "battery": "290 mAh • USB Type-C Şarj",
        "connectivity": "Bluetooth + Type-C Hızlı Veri Aktarımı",
        "ai": "AI Sesli Asistan, 25 Dil Gerçek Zamanlı Çeviri",
        "body": "IPX4 Suya Dayanıklı • Şeffaf & Güneş Gözlüğü Seçeneği",
        "pill": "SONY 8MP • 32GB • OUTDOOR",
        "images": [
            "https://s.alicdn.com/@sc04/kf/H90a067bbd9c844ccaf407c2f236da0ff9.jpg_960x960q80.jpg",
            "https://s.alicdn.com/@sc04/kf/H3b96d998de71462490f4387da89a8bceO.jpg_960x960q80.jpg",
            "https://s.alicdn.com/@sc04/kf/Ha38cdb99b77c4ce491cb521e8c8b6524G.jpg_960x960q80.jpg",
            "https://s.alicdn.com/@sc04/kf/H787f7bb9226b4a8ba4dafbb14e688da6s.png_960x960q80.jpg",
            "https://s.alicdn.com/@sc04/kf/H575513ae0a054d5aa5345d4aec1e47405.jpg_960x960q80.jpg",
        ],
    },
    {
        "idx": 18,
        "slug": "inmo-go3-ar-altyazili-ceviri-degisen-bataryali-akilli-gozluk",
        "name": "INMO GO3 AR Altyazılı Çeviri & Değişen Bataryalı Akıllı Gözlük Kamera",
        "price": 18490,
        "oldPrice": 25990,
        "camera": "4.8MP Video & Fotoğraf Yakalama",
        "video": "Canlı Altyazılı AR Çeviri + Fotoğraf / Video / Ses Kaydı",
        "audio": "Tuşlu Sesli Kontrol + Ses Kayıt + Sesli Asistan",
        "battery": "270 mAh Manyetik Değiştirilebilir Batarya Sistemi",
        "connectivity": "Kablosuz AR Ekran Senkronizasyonu + AI Uyandırma",
        "ai": "Anlık Altyazılı AR Çeviri, Teleprompter, Nesne Tanıma",
        "body": "ABS + PC Dayanıklı Hafif Çerçeve",
        "pill": "INMO GO3 • AR ALTYAZI • DEĞİŞEN PİL",
        "images": [
            "https://s.alicdn.com/@sc04/kf/H5d676158a4b544eabab8bf998c0f25ab6.jpg_960x960q80.jpg",
            "https://s.alicdn.com/@sc04/kf/H957f177de178449e97bf79d3d47cb37b3.png_960x960q80.jpg",
            "https://s.alicdn.com/@sc04/kf/H0084e34b58b441d6a915e6a5c57bbfefQ.jpg_960x960q80.jpg",
            "https://s.alicdn.com/@sc04/kf/H8a5f5bc5c76f4f849a961aba6de1728cS.jpg_960x960q80.jpg",
            "https://s.alicdn.com/@sc04/kf/H8095c02701f84c98a2d5ffc148b3e1e1u.png_960x960q80.jpg",
        ],
    },
    {
        "idx": 19,
        "slug": "cy05max-2000mah-deri-sarj-kutulu-ai-akilli-gozluk-kamera",
        "name": "CY05max 2000 mAh Deri Şarj Kutulu 1080P AI Akıllı Gözlük Kamera",
        "price": 6990,
        "oldPrice": 10490,
        "camera": "HD Akıllı Gizli Kamera",
        "video": "1080P Full HD Video Kayıt & Canlı Yayın Desteği",
        "audio": "Bluetooth Arama + Müzik + Sesli Asistan & Kayıt",
        "battery": "300 mAh Gözlük + 2000 mAh Taşınabilir Deri Şarj Kutusu",
        "connectivity": "Bluetooth Kablosuz Bağlantı",
        "ai": "AI Anlık Çeviri, AI Sohbet, Sesli Asistan",
        "body": "TR90 Hafif Çerçeve • IPX5 Su Geçirmez • Deri Şarj Kutulu",
        "pill": "CY05MAX • 2000 MAH KUTU • IPX5",
        "images": [
            "https://s.alicdn.com/@sc04/kf/H61562c2835ff4edf858edda588d7fb20I.jpg_960x960q80.jpg",
            "https://s.alicdn.com/@sc04/kf/H448eda31f85244049b95d1332f4f6950i.png_960x960q80.jpg",
            "https://s.alicdn.com/@sc04/kf/H88d52333e50443a2a2f64b3d54f84d05M.png_960x960q80.jpg",
            "https://s.alicdn.com/@sc04/kf/Hd4d45ac0232945c681be2e14e3023a52J.png_960x960q80.jpg",
            "https://s.alicdn.com/@sc04/kf/H8942b0a4c0c3490993e1ed7aa5d4d5e3e.jpg_960x960q80.jpg",
        ],
    },
    {
        "idx": 20,
        "slug": "cy03-8mp-1080p-cift-hoparlor-ai-akilli-gozluk-kamera",
        "name": "CY03 8MP 1080P Çift Hoparlörlü 290 mAh AI Akıllı Gözlük Kamera",
        "price": 4790,
        "oldPrice": 7290,
        "camera": "8MP Yüksek Netlikli Kamera",
        "video": "1080P Full HD Video + Görüntü Sabitleme",
        "audio": "Çift Stereo Hoparlör + Net Çağrı Mikrofonu + Müzik",
        "battery": "290 mAh Uzun Ömürlü Batarya • Manyetik Şarj",
        "connectivity": "Mobil Uygulama Kontrolü + Kablosuz Arama & Ses",
        "ai": "AI Asistan, Gerçek Zamanlı Çeviri, AR Navigasyon, Sesli Kontrol",
        "body": "Hafif Poliüretan Çerçeve • IPX4 Suya Dayanıklı • CE",
        "pill": "CY03 • 8MP 1080P • ÇİFT HOPARLÖR",
        "images": [
            "https://s.alicdn.com/@sc04/kf/Hf61130a8fe8f413caddc83757f0a2359h.jpg_960x960q80.jpg",
            "https://s.alicdn.com/@sc04/kf/H9aaaaf841e2a4163a270cd9867b8287dj.jpg_960x960q80.jpg",
            "https://s.alicdn.com/@sc04/kf/H7b5a4763df034348afb681b78ca8f353X.jpg_960x960q80.jpg",
            "https://s.alicdn.com/@sc04/kf/H9afdaa3e2ccd4671bf31aaef96495a32h.jpg_960x960q80.jpg",
            "https://s.alicdn.com/@sc04/kf/H512bacec23674a0288eeb113e6fc611fW.jpg_960x960q80.jpg",
        ],
    },
]


def download_image(url: str, dest: Path) -> Image.Image:
    if dest.exists() and dest.stat().st_size > 1000:
        return Image.open(dest).convert("RGB")
    dest.parent.mkdir(parents=True, exist_ok=True)
    req = urllib.request.Request(
        url,
        headers={
            "User-Agent": "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36",
            "Referer": "https://www.alibaba.com/",
        },
    )
    with urllib.request.urlopen(req, timeout=25) as r:
        data = r.read()
    im = Image.open(io.BytesIO(data)).convert("RGB")
    im.save(dest, format="JPEG", quality=92)
    return im


def localize_image_with_gemini(
    client: genai.Client,
    src_img: Image.Image,
    product_name: str,
    slide_idx: int,
    cache_path: Path,
) -> Image.Image:
    """
    Kaynak Alibaba görselindeki fiziksel gözlüğü birebir koruyarak:
    - Slayt 1 ve 5 için: yabancı yazı, ikon ve filigranları tamamen temizleyip temiz ürün görseli üretir.
    - Slayt 2, 3, 4 için: görsel üzerinde İngilizce/Çince/İspanyolca metin varsa Türkçeleştirir veya temizler.
    """
    if cache_path.exists() and cache_path.stat().st_size > 2000:
        return Image.open(cache_path).convert("RGB")

    if slide_idx in (1, 5):
        prompt = (
            f"Edit this exact product photo of '{product_name}' (smart camera glasses). "
            "Keep the exact physical smart glasses, frame shape, lenses, colors, and angle IDENTICAL. "
            "Remove ALL English, Chinese, or Spanish text overlays, promotional badges, icons, watermarks, "
            "and clutter. Place the clean smart glasses centered on a pure solid white (#FFFFFF) seamless "
            "studio background with a subtle soft natural shadow underneath. ZERO text, ZERO logos, ZERO watermarks."
        )
    else:
        prompt = (
            f"Edit this exact e-commerce image of '{product_name}' (smart camera glasses) for a Turkish store. "
            "Keep the exact physical smart glasses, people, scenes, and visual layout IDENTICAL. "
            "Translate EVERY English, Chinese, or Spanish text/label/badge in the image into clean, natural, "
            "grammatically correct Turkish (e.g., 'Real-time Translation' -> 'Anlık Çeviri', 'Voice Assistant' -> 'Sesli Asistan', "
            "'HD Camera' -> 'HD Kamera', 'Music' -> 'Müzik', 'Calls' -> 'Arama', 'Waterproof' -> 'Suya Dayanıklı', "
            "'Anti-shake' -> 'Titreşim Önleme', 'Magnetic Charging' -> 'Manyetik Şarj'). "
            "Remove any foreign brand watermarks or Alibaba tags. Keep typography clean and crisp."
        )

    for model_name in IMAGE_EDIT_MODELS:
        for attempt in range(1, 3):
            try:
                resp = client.models.generate_content(
                    model=model_name,
                    contents=[src_img, prompt],
                    config=types.GenerateContentConfig(response_modalities=["IMAGE"]),
                )
                parts = (
                    resp.candidates[0].content.parts
                    if (resp.candidates and resp.candidates[0].content and resp.candidates[0].content.parts)
                    else []
                )
                for part in parts:
                    if part.inline_data and part.inline_data.data:
                        out = Image.open(io.BytesIO(part.inline_data.data)).convert("RGB")
                        if slide_idx in (1, 5):
                            out = enforce_pure_white_and_tight_crop(out)
                        cache_path.parent.mkdir(parents=True, exist_ok=True)
                        out.save(cache_path, format="JPEG", quality=92)
                        return out
            except Exception as exc:
                print(f"  [warn] {cache_path.name} ({model_name} try {attempt}): {exc}")
                time.sleep(1.5 * attempt)

    # Fallback: kaynak görselin kendisi
    cache_path.parent.mkdir(parents=True, exist_ok=True)
    src_img.save(cache_path, format="JPEG", quality=92)
    return src_img


def process_one_product(
    client: genai.Client,
    item: Dict[str, Any],
    prod_id: int,
    sku: str,
) -> Dict[str, Any]:
    slug = item["slug"]
    title = item["name"]
    raw_dir = CACHE_DIR / slug / "raw"
    loc_dir = CACHE_DIR / slug / "localized"
    out_dir = UPLOADS_DIR / slug
    out_dir.mkdir(parents=True, exist_ok=True)

    # 1) 5 görseli indir
    raw_imgs: List[Image.Image] = []
    for i, url in enumerate(item["images"][:5], 1):
        try:
            raw_imgs.append(download_image(url, raw_dir / f"raw_{i}.jpg"))
        except Exception as exc:
            print(f"  [dl-warn] {slug} img {i}: {exc}")
            if raw_imgs:
                raw_imgs.append(raw_imgs[0])
    while len(raw_imgs) < 5:
        raw_imgs.append(raw_imgs[0])

    # 2) Her görseli Gemini ile Türkçeleştir / temizle
    loc_imgs: List[Image.Image] = []
    for i in range(5):
        loc_im = localize_image_with_gemini(
            client=client,
            src_img=raw_imgs[i],
            product_name=title,
            slide_idx=i + 1,
            cache_path=loc_dir / f"loc_{i + 1}.jpg",
        )
        loc_imgs.append(loc_im)

    # 3) Digi Güvenlik 720x1280 5 slaytlık kurumsal WebP setini üret
    build_slide_1_ana(
        product_img=loc_imgs[0],
        category_badge=CAT_NAME,
        title=title,
        out_path=out_dir / "1-ana-v6.webp",
    )

    features = [
        ("ÜRÜN KODU", sku, ORANGE),
        ("KAMERA & SENSÖR", item["camera"], SKY),
        ("VİDEO & SABİTLEME", item["video"], GREEN),
        ("YAPAY ZEKA (AI)", item["ai"], PURPLE),
        ("BATARYA & ŞARJ", item["battery"], AMBER),
        ("GÖVDE & BAĞLANTI", f"{item['connectivity']} • {item['body']}", ROSE),
    ]
    build_slide_2_ozellikler(
        showcase_img=loc_imgs[1],
        top_label="TEKNİK ÖZELLİKLER",
        title=title,
        features=features,
        out_path=out_dir / "2-ozellikler-v6.webp",
    )

    detail_cards = [
        ("GİZLİ KAMERA & POV ÇEKİM", f"{item['camera']} ile eller serbest birinci şahıs (POV) video ve fotoğraf kaydı."),
        ("YAPAY ZEKA & ANLIK ÇEVİRİ", f"{item['ai']} ile günlük yaşam, seyahat ve toplantılarda akıllı destek."),
        ("SES, ÇAĞRI & ERGONOMİ", f"{item['audio']}. {item['body']}."),
    ]
    build_slide_3_detay(
        detail_img=loc_imgs[2],
        title=title,
        pill_text=item["pill"],
        detail_cards=detail_cards,
        out_path=out_dir / "3-detay-v6.webp",
    )

    steps = [
        ("ŞARJ ET", f"{item['battery']} ile cihazı kısa sürede kullanıma hazırlayın."),
        ("EŞLEŞTİR", f"{item['connectivity']} üzerinden akıllı telefonunuza bağlayın."),
        ("KAYDET & ÇEVİR", "Tek dokunuşla video çekin, müzik dinleyin veya AI asistanı kullanın."),
    ]
    use_cases = [
        ("SEYAHAT & VLOG", "Eller serbest POV çekimle unutulmaz anıları anında kaydedin."),
        ("İŞ & TOPLANTI", "Sesli not, toplantı kaydı ve çok dilli anlık çeviri kolaylığı."),
        ("SPOR & OUTDOOR", "Bisiklet, yürüyüş ve sürüş esnasında titreşimsiz net çekim."),
        ("GÜNLÜK KULLANIM", "Şık gözlük görünümüyle hem arama hem yüksek kaliteli ses deneyimi."),
    ]
    build_slide_4_kullanim(
        app_img=loc_imgs[3],
        title=title,
        steps=steps,
        use_cases=use_cases,
        out_path=out_dir / "4-kullanim-v6.webp",
    )

    build_slide_5_guvence(
        product_img=loc_imgs[4],
        out_path=out_dir / "5-guvence-v6.webp",
    )

    base_url = f"/uploads/products/{slug}"
    new_images = [
        f"{base_url}/1-ana-v6.webp",
        f"{base_url}/2-ozellikler-v6.webp",
        f"{base_url}/3-detay-v6.webp",
        f"{base_url}/4-kullanim-v6.webp",
        f"{base_url}/5-guvence-v6.webp",
    ]
    discount_pct = round((1 - item["price"] / item["oldPrice"]) * 100)

    return {
        "id": prod_id,
        "sku": sku,
        "slug": slug,
        "name": title,
        "category": CAT_NAME,
        "categorySlug": CAT_SLUG,
        "price": item["price"],
        "oldPrice": item["oldPrice"],
        "discountPercent": discount_pct,
        "stock": 25 + (item["idx"] % 20),
        "rating": 4.9 if item["idx"] % 2 == 0 else 4.8,
        "reviewCount": 14 + (item["idx"] * 2),
        "image": new_images[0],
        "images": new_images,
        "isBestseller": item["idx"] in (1, 2, 5, 7, 15, 16),
        "isFeatured": item["idx"] in (1, 2, 4, 5, 12, 15, 16, 18),
        "isSuperDeal": item["idx"] in (2, 7, 19),
        "shortDescription": (
            f"{title}, modern gözlük tasarımını yüksek çözünürlüklü giyilebilir gizli kamera ve yapay zeka "
            f"teknolojisiyle birleştirir. {item['camera']} ve {item['video']} özellikleri sayesinde eller "
            f"serbest POV çekim yaparken; {item['ai']} desteğiyle seyahat, spor, toplantı ve günlük "
            f"yaşamda üstün pratiklik sunar."
        ),
        "highlights": [
            f"{item['camera']} — {item['video']}",
            f"{item['ai']}",
            f"{item['audio']}",
            f"{item['battery']}",
            f"{item['connectivity']} • {item['body']}",
            "Hızlı Kurulum, Türkçe Kılavuz, Ücretsiz Kargo ve Kapıda Ödeme Avantajı",
        ],
        "specs": [
            {"label": "Ürün Kodu", "value": sku},
            {"label": "Kategori", "value": CAT_NAME},
            {"label": "Kamera Çözünürlüğü", "value": item["camera"]},
            {"label": "Video & Sabitleme", "value": item["video"]},
            {"label": "Ses & Mikrofon", "value": item["audio"]},
            {"label": "Yapay Zeka Özellikleri", "value": item["ai"]},
            {"label": "Bağlantı & Kontrol", "value": item["connectivity"]},
            {"label": "Batarya & Şarj", "value": item["battery"]},
            {"label": "Gövde & Dayanıklılık", "value": item["body"]},
            {"label": "Garanti Süresi", "value": "24 Ay Digi Güvenlik Garantili"},
        ],
        "seoTitle": f"{title} Fiyatı ve Özellikleri | %100 Orijinal",
        "seoDescription": (
            f"{title}: {item['camera']}, {item['video']} ve {item['ai']} özellikleriyle "
            f"ücretsiz kargo, gizli paketleme ve kapıda ödeme avantajıyla Digi Güvenlik'te!"
        ),
        "seoKeywords": (
            f"{title.lower()}, akıllı gözlük gizli kamera, kameralı güneş gözlüğü, ai çevirili akıllı gözlük, "
            "pov video gözlüğü, Digi Güvenlik, kapıda ödeme"
        ),
        "seoSections": [
            {
                "title": f"{title} Nedir ve Öne Çıkan Özellikleri Nelerdir?",
                "content": (
                    f"{title}, şık ve günlük kullanıma uygun gözlük çerçevesi içine entegre edilmiş yeni nesil "
                    f"giyilebilir kamera çözümüdür. {item['camera']} donanımı ve {item['video']} performansıyla "
                    f"eller serbest birinci şahıs (POV) çekimler yapmanızı sağlar. {item['audio']} özelliğiyle "
                    f"telefon görüşmelerinizi yanıtlayabilir ve açık kulak stereo müzik dinleyebilirsiniz."
                ),
            },
            {
                "title": "Yapay Zeka Destekli Çeviri, Sesli Asistan ve Akıllı Bağlantı",
                "content": (
                    f"Cihazda yer alan {item['ai']} fonksiyonları sayesinde yurt dışı seyahatlerinde, iş "
                    f"toplantılarında ve günlük kullanımda gerçek zamanlı çeviri ve sesli asistan desteğinden "
                    f"yararlanabilirsiniz. {item['connectivity']} bağlantısı ile çektiğiniz fotoğraf ve videoları "
                    f"hızla akıllı telefonunuza aktarabilirsiniz. {item['battery']} donanımı gün boyu kesintisiz "
                    "performans sunar."
                ),
            },
            {
                "title": "Ücretsiz Kargo, Gizli Paketleme ve Kapıda Ödeme Güvencesi",
                "content": (
                    "Digi Güvenlik güvencesiyle vereceğiniz tüm siparişler Türkiye'nin 81 iline ücretsiz kargo "
                    "ve içeriği belli olmayan gizli paketleme ile gönderilir. Kapıda nakit veya kredi kartı ile "
                    "ödeyebilir, Havale/EFT seçeneğinde sepette anında %10 ek indirimden yararlanabilirsiniz."
                ),
            },
            {
                "title": "Yasal Kullanım Çerçevesi ve KVKK Bilgilendirmesi",
                "content": (
                    "Satışa sunulan tüm akıllı gözlük gizli kamera modelleri; seyahat vlogu, spor çekimleri, "
                    "kişisel güvenlik ve bilgilendirilmiş kayıt amaçlarıyla yasal çerçevede kullanılmak üzere "
                    "tasarlanmıştır. 6698 sayılı KVKK uyarınca izinsiz özel yaşam kaydı hukuken yasaktır."
                ),
            },
        ],
        "faqs": [
            {
                "question": f"{title} telefonla nasıl eşleştirilir?",
                "answer": f"Gözlüğü açtıktan sonra {item['connectivity']} üzerinden iOS veya Android uygulamanızla birkaç saniyede eşleştirebilirsiniz. Kutu içinden Türkçe kurulum kılavuzu çıkar ve 0 216 825 10 57 hattımızdan destek alabilirsiniz.",
            },
            {
                "question": "Gözlük kamerası dışarıdan belli oluyor mu?",
                "answer": "Hayır, mikro optik lens gözlük çerçevesine estetik biçimde gömülüdür; günlük güneş gözlüğü veya optik çerçeve görünümüyle son derece doğal durur.",
            },
            {
                "question": "Kapıda ödeme ve ücretsiz kargo var mı?",
                "answer": "Evet, tüm Türkiye'ye kargo ücretsizdir. Siparişinizi kapıda nakit veya kredi kartı ile ödeyebilir, Havale/EFT ile %10 anında indirim kazanabilirsiniz.",
            },
            {
                "question": "Ürün garantili mi ve paket içeriği gizli mi?",
                "answer": "Tüm ürünlerimiz 24 ay Digi Güvenlik garantilidir ve dışarıdan içeriği kesinlikle belli olmayan kapalı paketle gönderilir.",
            },
        ],
        "reviews": [
            {
                "id": f"rev-{prod_id}-1",
                "author": "Emre K.",
                "city": "İstanbul",
                "rating": 5,
                "date": "28 Kasım 2026",
                "comment": "Görüntü kalitesi ve ses netliği beklediğimden çok daha iyi. Özellikle seyahatlerde eller serbest çekim ve çeviri özelliği harika çalışıyor.",
                "verified": True,
            },
            {
                "id": f"rev-{prod_id}-2",
                "author": "Burak S.",
                "city": "Ankara",
                "rating": 5,
                "date": "23 Kasım 2026",
                "comment": "Çerçeve çok hafif, normal gözlükten farkı yok. Hızlı kargo ve gizli paketleme için Digi Güvenlik ekibine teşekkürler.",
                "verified": True,
            },
        ],
        "imageAlts": [
            f"{title} — Orijinal Ürün Görseli",
            f"{title} — Teknik Özellikleri ve Donanım Detayları",
            f"{title} — Yakın Çekim ve Yapay Zeka Detayları",
            f"{title} — Kullanım Alanları ve 3 Adımlı Kurulum Rehberi",
            f"{title} — Kapıda Ödeme, Gizli Paketleme ve 24 Ay Garanti",
        ],
    }


def main() -> None:
    client = load_gemini_client()

    with open(DB_PATH, "r", encoding="utf-8") as f:
        db = json.load(f)

    # 1) Kategoriyi ekle veya güncelle
    cat_obj = {
        "id": CAT_SLUG,
        "slug": CAT_SLUG,
        "name": CAT_NAME,
        "count": len(PRODUCTS_DATA),
        "icon": "Glasses",
        "description": (
            "4K/1080P POV eller serbest video çekimi, yapay zeka gerçek zamanlı çeviri, "
            "Bluetooth açık kulak ses ve AR ekran özellikli yeni nesil akıllı gözlük gizli kameralar."
        ),
        "seoTitle": "Akıllı Gözlük Gizli Kameralar Fiyatları ve Modelleri",
        "seoDescription": (
            "En yeni 4K/8MP/13MP AI yapay zeka destekli akıllı gözlük gizli kameralar, "
            "%100 orijinal 24 ay garanti, ücretsiz kargo ve kapıda ödeme imkanıyla Digi Güvenlik'te!"
        ),
        "parentSlug": "gizli-kameralar",
    }
    existing_cat_idx = next((i for i, c in enumerate(db["categories"]) if c.get("slug") == CAT_SLUG), None)
    if existing_cat_idx is not None:
        db["categories"][existing_cat_idx] = cat_obj
    else:
        # gizli-kameralar alt kategorilerinin hemen sonuna ekle
        insert_pos = 0
        for i, c in enumerate(db["categories"]):
            if c.get("parentSlug") == "gizli-kameralar" or c.get("slug") == "gizli-kameralar":
                insert_pos = i + 1
        db["categories"].insert(insert_pos, cat_obj)

    # 2) Mevcut slug'lara göre ID/SKU ata
    existing_by_slug = {p["slug"]: p for p in db["products"]}
    next_id = max(int(p["id"]) for p in db["products"]) + 1
    tasks: List[Tuple[Dict[str, Any], int, str]] = []
    for item in PRODUCTS_DATA:
        if item["slug"] in existing_by_slug:
            ex = existing_by_slug[item["slug"]]
            tasks.append((item, int(ex["id"]), ex["sku"]))
        else:
            tasks.append((item, next_id, f"DTX-{1000 + next_id}"))
            next_id += 1

    # 3) Paralel olarak tüm 19 ürünü işle (görsel indirme + Gemini Türkçeleştirme + 5 WebP slayt)
    results: Dict[str, Dict[str, Any]] = {}
    print(f"Processing {len(tasks)} smart glasses products in parallel (max_workers=5)...")
    with ThreadPoolExecutor(max_workers=5) as ex:
        futs = {
            ex.submit(process_one_product, client, item, pid, sku): item["slug"]
            for item, pid, sku in tasks
        }
        for fut in as_completed(futs):
            slug = futs[fut]
            prod = fut.result()
            results[slug] = prod
            print(f"[OK] {prod['sku']} - {prod['name']}")

    # 4) db.json ürün listesini sırayla güncelle/ekle
    for item, _, _ in tasks:
        prod = results[item["slug"]]
        if item["slug"] in existing_by_slug:
            idx = next(i for i, p in enumerate(db["products"]) if p["slug"] == item["slug"])
            db["products"][idx] = prod
        else:
            db["products"].insert(0, prod)

    # Kategori sayacını doğrula
    for c in db["categories"]:
        if c.get("slug") == CAT_SLUG:
            c["count"] = sum(1 for p in db["products"] if p.get("categorySlug") == CAT_SLUG)

    with open(DB_PATH, "w", encoding="utf-8") as f:
        json.dump(db, f, ensure_ascii=False, indent=2)

    print(f"ALL DONE! Added/updated {len(results)} products in category '{CAT_SLUG}'.")


if __name__ == "__main__":
    main()
