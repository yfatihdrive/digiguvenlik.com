"use client";

import React, { useState } from "react";
import {
  Flame,
  ChevronLeft,
  ChevronRight,
  Maximize2,
  Play,
} from "lucide-react";
import { useShop } from "@/context/ShopContext";

interface ProductGalleryProps {
  images: string[];
  imageAlts?: string[];
  videoUrl?: string;
  name: string;
  slug: string;
  isBestseller: boolean;
  discountPercent: number;
}

function extractYouTubeId(url: string): string | null {
  if (!url) return null;
  const match = url.match(
    /(?:youtube\.com\/(?:watch\?v=|shorts\/|embed\/)|youtu\.be\/)([a-zA-Z0-9_-]{11})/
  );
  return match ? match[1] : null;
}

function YouTubeLogo({ className = "h-7 w-10" }: { className?: string }) {
  return (
    <svg
      viewBox="0 0 28 20"
      fill="none"
      xmlns="http://www.w3.org/2000/svg"
      className={className}
      aria-hidden="true"
    >
      <rect width="28" height="20" rx="5.5" fill="#FF0000" />
      <path d="M11.5 5.8L18.8 10L11.5 14.2V5.8Z" fill="#FFFFFF" />
    </svg>
  );
}

export default function ProductGallery({
  images,
  imageAlts,
  videoUrl,
  name,
  slug,
  isBestseller,
  discountPercent,
}: ProductGalleryProps) {
  const { openLightbox } = useShop();
  const validImages = images.length > 0 ? images : [];
  const trimmedVideoUrl = videoUrl?.trim() || "";
  const youtubeId = extractYouTubeId(trimmedVideoUrl);
  const hasVideo = trimmedVideoUrl.length > 0;
  const totalCount = validImages.length + (hasVideo ? 1 : 0);
  const [activeIndex, setActiveIndex] = useState(0);
  const [isPlayingYouTube, setIsPlayingYouTube] = useState(false);

  // Video varsa 1. sırada (index 0), görseller hemen ardından (index 1..N) gelir
  const isVideoActive = hasVideo && activeIndex === 0;
  const safeImageIndex = hasVideo
    ? validImages.length > 0
      ? Math.max(0, Math.min(activeIndex - 1, validImages.length - 1))
      : 0
    : validImages.length > 0
      ? Math.min(activeIndex, validImages.length - 1)
      : 0;
  const currentSrc = validImages[safeImageIndex] || "";
  const currentAlt =
    imageAlts?.[safeImageIndex] || `${name} — Ürün Görseli ${safeImageIndex + 1}`;

  const goPrev = (e: React.MouseEvent) => {
    e.stopPropagation();
    if (totalCount <= 1) return;
    setIsPlayingYouTube(false);
    setActiveIndex((prev) => (prev === 0 ? totalCount - 1 : prev - 1));
  };

  const goNext = (e: React.MouseEvent) => {
    e.stopPropagation();
    if (totalCount <= 1) return;
    setIsPlayingYouTube(false);
    setActiveIndex((prev) => (prev === totalCount - 1 ? 0 : prev + 1));
  };

  const handleMainImageClick = () => {
    if (isVideoActive || validImages.length === 0) return;
    const nextImgIdx =
      validImages.length > 1 ? (safeImageIndex + 1) % validImages.length : 0;
    setActiveIndex(hasVideo ? nextImgIdx + 1 : nextImgIdx);
    openLightbox({
      images: validImages,
      imageAlts,
      title: name,
      slug,
      index: nextImgIdx,
    });
  };

  const handleThumbClick = (idx: number) => {
    setActiveIndex(idx);
    if (hasVideo && idx === 0) {
      setIsPlayingYouTube(true);
      return;
    }
    setIsPlayingYouTube(false);
    const imgIdx = hasVideo ? idx - 1 : idx;
    openLightbox({
      images: validImages,
      imageAlts,
      title: name,
      slug,
      index: imgIdx,
    });
  };

  return (
    <div className="space-y-3">
      {/* Main 9:16 Mobile-Friendly Portrait Stage */}
      <div
        onClick={isVideoActive ? undefined : handleMainImageClick}
        title={
          isVideoActive
            ? `${name} — Ürün Tanıtım Videosu`
            : "Görseli değiştirmek, 9:16 öne çıkarmak ve yeni sayfada açmak için tıklayın"
        }
        className={`group relative mx-auto flex aspect-[9/16] max-h-[680px] w-full items-center justify-center overflow-hidden rounded-2xl border border-[#E5E5E5] bg-white shadow-2xs transition hover:border-[#FF6000] ${
          isVideoActive ? "cursor-default bg-black" : "cursor-pointer"
        }`}
      >
        <div className="absolute top-3 left-3 z-10 flex flex-col gap-1.5">
          {isBestseller && (
            <span className="inline-flex items-center gap-1 rounded bg-[#FF6000] px-2.5 py-1 text-[14px] font-bold text-white uppercase shadow-2xs">
              <Flame className="h-3.5 w-3.5 fill-white" /> En Çok Satan
            </span>
          )}
          <span className="inline-flex items-center rounded bg-[#FA0000] px-2.5 py-1 text-[14px] font-bold text-white shadow-2xs">
            %{discountPercent} İndirim
          </span>
        </div>

        {/* Top-Right Fullscreen Popup Indicator */}
        {!isVideoActive && (
          <div className="absolute top-3 right-3 z-10 flex items-center gap-1.5">
            <span className="flex h-8 w-8 items-center justify-center rounded-lg bg-black/65 text-white backdrop-blur-xs transition group-hover:bg-[#FF6000]">
              <Maximize2 className="h-4 w-4" />
            </span>
          </div>
        )}

        {totalCount > 1 && (
          <>
            <button
              type="button"
              onClick={goPrev}
              aria-label="Önceki görsel"
              className="absolute left-3 top-1/2 z-20 flex h-10 w-10 -translate-y-1/2 cursor-pointer items-center justify-center rounded-full border border-gray-200 bg-white/95 text-[#212121] shadow-md transition hover:border-[#FF6000] hover:text-[#FF6000]"
            >
              <ChevronLeft className="h-5 w-5" />
            </button>
            <button
              type="button"
              onClick={goNext}
              aria-label="Sonraki görsel"
              className="absolute right-3 top-1/2 z-20 flex h-10 w-10 -translate-y-1/2 cursor-pointer items-center justify-center rounded-full border border-gray-200 bg-white/95 text-[#212121] shadow-md transition hover:border-[#FF6000] hover:text-[#FF6000]"
            >
              <ChevronRight className="h-5 w-5" />
            </button>
            <span className="pointer-events-none absolute right-3 bottom-3 z-20 rounded-full bg-black/65 px-3 py-1 text-[13px] font-bold text-white">
              {activeIndex + 1} / {totalCount}
            </span>
          </>
        )}

        {isVideoActive ? (
          youtubeId ? (
            isPlayingYouTube ? (
              <iframe
                key={youtubeId}
                src={`https://www.youtube.com/embed/${youtubeId}?autoplay=1&rel=0&playsinline=1&modestbranding=1`}
                title={`${name} — YouTube Ürün Videosu`}
                allow="accelerometer; autoplay; clipboard-write; encrypted-media; gyroscope; picture-in-picture; web-share"
                referrerPolicy="strict-origin-when-cross-origin"
                allowFullScreen
                className="h-full w-full border-0 bg-black"
              />
            ) : (
              <button
                type="button"
                onClick={() => setIsPlayingYouTube(true)}
                aria-label={`${name} — YouTube Videosunu Oynat`}
                className="group/yt relative flex h-full w-full cursor-pointer items-center justify-center bg-black"
              >
                {validImages[0] && (
                  <img
                    width={720}
                    height={1280}
                    fetchPriority="high"
                    loading="eager"
                    src={validImages[0]}
                    alt={`${name} — YouTube Video Kapağı`}
                    className="h-full w-full object-contain opacity-90 transition duration-300 group-hover/yt:scale-[1.02] group-hover/yt:opacity-75"
                  />
                )}
                <div className="pointer-events-none absolute inset-0 flex flex-col items-center justify-center bg-black/25 transition group-hover/yt:bg-black/35">
                  <div className="rounded-2xl bg-black/55 p-3 shadow-2xl ring-2 ring-white/30 backdrop-blur-xs transition-transform duration-200 group-hover/yt:scale-110">
                    <YouTubeLogo className="h-14 w-20" />
                  </div>
                  <span className="mt-3 inline-flex items-center gap-1.5 rounded-full bg-[#FF0000] px-4 py-1.5 text-[13px] font-extrabold text-white shadow-lg">
                    YouTube Videoyu İzle
                  </span>
                </div>
                <span className="pointer-events-none absolute bottom-3 left-3 z-10 inline-flex items-center gap-1.5 rounded-full bg-black/75 px-3 py-1 text-[12px] font-bold text-white backdrop-blur-xs">
                  <YouTubeLogo className="h-4 w-5.5" />
                  <span>YouTube Tanıtım Videosu</span>
                </span>
              </button>
            )
          ) : (
            <video
              key={trimmedVideoUrl}
              src={trimmedVideoUrl}
              controls
              playsInline
              preload="metadata"
              poster={validImages[0]}
              aria-label={`${name} — Ürün Tanıtım Videosu`}
              className="h-full w-full bg-black object-contain"
            />
          )
        ) : (
          <img
            width={720}
            height={1280}
            fetchPriority="high"
            loading="eager"
            src={currentSrc}
            alt={currentAlt}
            title={currentAlt}
            className="h-full w-full object-contain transition-all duration-200 group-hover:scale-[1.02]"
          />
        )}
      </div>

      {/* Mobile-Friendly 9:16 Thumbnail Strip (Video first with YouTube badge) */}
      {totalCount > 1 && (
        <div
          className={`grid gap-2 ${
            hasVideo ? "grid-cols-6" : "grid-cols-5"
          }`}
        >
          {hasVideo && (
            <button
              type="button"
              onClick={() => handleThumbClick(0)}
              aria-label={`${name} — Ürün Tanıtım Videosu`}
              title={youtubeId ? "YouTube Tanıtım Videosunu İzle" : "Ürün Tanıtım Videosunu İzle"}
              className={`relative aspect-[9/16] cursor-pointer overflow-hidden rounded-xl border-2 bg-black transition ${
                isVideoActive
                  ? "border-[#FF0000] ring-2 ring-[#FF0000]/30"
                  : "border-[#E5E5E5] opacity-90 hover:border-[#FF0000] hover:opacity-100"
              }`}
            >
              {validImages[0] && (
                <img
                  src={validImages[0]}
                  alt={`${name} — Video Kapak`}
                  width={135}
                  height={240}
                  loading="lazy"
                  className="h-full w-full object-cover opacity-55"
                />
              )}
              <div className="absolute inset-0 flex flex-col items-center justify-center bg-black/30">
                {youtubeId ? (
                  <YouTubeLogo className="h-5 w-7 drop-shadow-md" />
                ) : (
                  <span className="flex h-7 w-7 items-center justify-center rounded-full bg-[#FF6000] shadow-md">
                    <Play className="ml-0.5 h-3.5 w-3.5 fill-white text-white" />
                  </span>
                )}
                <span className="mt-1 rounded bg-black/80 px-1.5 py-0.5 text-[10px] font-extrabold tracking-wide text-white">
                  VİDEO
                </span>
              </div>
            </button>
          )}
          {validImages.map((imgSrc, idx) => {
            const thumbIdx = hasVideo ? idx + 1 : idx;
            const isActive = activeIndex === thumbIdx;
            const thumbAlt =
              imageAlts?.[idx] || `${name} — Görsel ${idx + 1}`;
            return (
              <button
                key={idx}
                type="button"
                onClick={() => handleThumbClick(thumbIdx)}
                className={`relative aspect-[9/16] cursor-pointer overflow-hidden rounded-xl border-2 bg-white transition ${
                  isActive
                    ? "border-[#FF6000] ring-2 ring-[#FF6000]/25"
                    : "border-[#E5E5E5] opacity-80 hover:border-gray-400 hover:opacity-100"
                }`}
              >
                <img
                  src={imgSrc}
                  alt={thumbAlt}
                  title={thumbAlt}
                  width={135}
                  height={240}
                  loading="lazy"
                  className="h-full w-full object-cover"
                />
              </button>
            );
          })}
        </div>
      )}
    </div>
  );
}
