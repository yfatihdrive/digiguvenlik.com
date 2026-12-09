"use client";

import React, { useState } from "react";
import { Play, X, ExternalLink } from "lucide-react";

interface BlogYoutubePlayerProps {
  youtubeUrl?: string;
  title: string;
}

function extractYouTubeId(url?: string): string | null {
  if (!url) return null;
  const match = url.match(
    /(?:youtube\.com\/(?:watch\?v=|shorts\/|embed\/)|youtu\.be\/)([a-zA-Z0-9_-]{11})/
  );
  return match ? match[1] : null;
}

function YouTubeLogo({ className = "h-6 w-9" }: { className?: string }) {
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

export default function BlogYoutubePlayer({
  youtubeUrl,
  title,
}: BlogYoutubePlayerProps) {
  const videoId = extractYouTubeId(youtubeUrl);
  const [isOpen, setIsOpen] = useState(false);

  if (!videoId) return null;

  return (
    <div className="my-5">
      <div className="flex flex-wrap items-center justify-between gap-3 rounded-2xl border border-red-200 bg-gradient-to-r from-red-50 via-white to-orange-50 px-4 py-3 shadow-2xs">
        <button
          type="button"
          onClick={() => setIsOpen((prev) => !prev)}
          className="inline-flex cursor-pointer items-center gap-3 text-left transition hover:opacity-90"
        >
          <YouTubeLogo className="h-7 w-10 shrink-0 drop-shadow-xs" />
          <div>
            <div className="flex flex-wrap items-center gap-2">
              <span className="text-[15px] font-extrabold text-[#212121]">
                Makaleyi Canlı İzle / Dinle
              </span>
              <span className="rounded-full bg-red-600 px-2.5 py-0.5 text-[11px] font-bold text-white">
                60 sn Video Özet • YouTube
              </span>
            </div>
            <p className="text-[12px] text-[#555555]">
              {isOpen
                ? "Videoyu kapatmak için tekrar tıklayın"
                : "Tıklayın — makalenin sesli YouTube özetini sayfa içinde izleyin"}
            </p>
          </div>
          <span className="ml-1 inline-flex h-8 w-8 shrink-0 items-center justify-center rounded-full bg-red-600 text-white shadow-xs">
            {isOpen ? <X className="h-4 w-4" /> : <Play className="h-4 w-4 fill-current" />}
          </span>
        </button>

        <a
          href={`https://www.youtube.com/watch?v=${videoId}`}
          target="_blank"
          rel="noopener noreferrer"
          className="inline-flex items-center gap-1.5 rounded-xl border border-gray-200 bg-white px-3 py-1.5 text-[12px] font-bold text-[#333333] transition hover:border-red-300 hover:text-red-600"
        >
          <span>YouTube&apos;da Aç</span>
          <ExternalLink className="h-3.5 w-3.5" />
        </a>
      </div>

      {isOpen && (
        <div className="mt-3 overflow-hidden rounded-2xl border border-gray-200 bg-black shadow-md">
          <div className="aspect-video w-full">
            <iframe
              src={`https://www.youtube.com/embed/${videoId}?autoplay=1&rel=0&modestbranding=1`}
              title={`${title} — YouTube Video Özet`}
              className="h-full w-full"
              allow="accelerometer; autoplay; clipboard-write; encrypted-media; gyroscope; picture-in-picture; web-share"
              allowFullScreen
            />
          </div>
        </div>
      )}
    </div>
  );
}
