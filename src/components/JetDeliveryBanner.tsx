"use client";

import React, { useEffect, useMemo, useRef, useState } from "react";
import { RotateCcw, Volume2, VolumeX } from "lucide-react";

interface JetDeliveryBannerProps {
  variant?: "home" | "category";
  categoryName?: string;
}

const DEFAULT_DURATION = 16;
const WAVE_DELAYS = ["0ms", "140ms", "260ms", "90ms"];

export default function JetDeliveryBanner({
  categoryName,
}: JetDeliveryBannerProps) {
  const videoRef = useRef<HTMLVideoElement | null>(null);
  const userMutedRef = useRef(false);
  const [isPlaying, setIsPlaying] = useState(false);
  const [isMuted, setIsMuted] = useState(false);
  const [hasEnded, setHasEnded] = useState(false);
  const [currentTime, setCurrentTime] = useState(0);
  const [duration, setDuration] = useState(DEFAULT_DURATION);

  useEffect(() => {
    const video = videoRef.current;
    if (!video) return;

    let cancelled = false;
    let interactionCleanup: (() => void) | null = null;

    const attachFirstInteractionUnmute = () => {
      if (interactionCleanup) return;
      const handleFirstInteraction = () => {
        cleanup();
        if (cancelled || userMutedRef.current) return;
        const el = videoRef.current;
        if (!el) return;
        el.muted = false;
        el.volume = 1;
        setIsMuted(false);
        if (el.ended) {
          el.currentTime = 0;
          setHasEnded(false);
        } else {
          el.currentTime = 0;
          setCurrentTime(0);
        }
        el.play()
          .then(() => {
            if (!cancelled) {
              setIsPlaying(true);
              setIsMuted(false);
            }
          })
          .catch(() => {
            // Keep silent playback state if browser still refuses
          });
      };

      const cleanup = () => {
        window.removeEventListener("pointerdown", handleFirstInteraction, true);
        window.removeEventListener("touchstart", handleFirstInteraction, true);
        window.removeEventListener("keydown", handleFirstInteraction, true);
        interactionCleanup = null;
      };

      window.addEventListener("pointerdown", handleFirstInteraction, true);
      window.addEventListener("touchstart", handleFirstInteraction, true);
      window.addEventListener("keydown", handleFirstInteraction, true);
      interactionCleanup = cleanup;
    };

    const startPlayback = async () => {
      video.muted = false;
      video.volume = 1;
      try {
        await video.play();
        if (!cancelled) {
          setIsPlaying(true);
          setIsMuted(false);
          setHasEnded(false);
        }
      } catch {
        // Browser blocked unmuted autoplay; fall back to muted autoplay and auto-unmute on first user interaction
        video.muted = true;
        if (!cancelled) {
          setIsMuted(true);
        }
        try {
          await video.play();
          if (!cancelled) {
            setIsPlaying(true);
            setHasEnded(false);
          }
        } catch {
          if (!cancelled) {
            setIsPlaying(false);
          }
        }
        attachFirstInteractionUnmute();
      }
    };

    void startPlayback();

    return () => {
      cancelled = true;
      if (interactionCleanup) interactionCleanup();
      video.pause();
    };
  }, []);

  const progress = useMemo(() => {
    if (!duration || duration <= 0) return 0;
    return Math.min(100, Math.max(0, (currentTime / duration) * 100));
  }, [currentTime, duration]);

  const handleToggleSound = async () => {
    const video = videoRef.current;
    if (!video) return;

    if (hasEnded) {
      userMutedRef.current = false;
      video.currentTime = 0;
      video.muted = false;
      video.volume = 1;
      setHasEnded(false);
      setCurrentTime(0);
      setIsMuted(false);
      try {
        await video.play();
        setIsPlaying(true);
      } catch {
        setIsPlaying(false);
      }
      return;
    }

    if (isMuted || !isPlaying) {
      userMutedRef.current = false;
      video.muted = false;
      video.volume = 1;
      setIsMuted(false);
      try {
        await video.play();
        setIsPlaying(true);
      } catch {
        setIsPlaying(false);
      }
    } else {
      userMutedRef.current = true;
      video.muted = true;
      setIsMuted(true);
    }
  };

  const handleReplay = async () => {
    const video = videoRef.current;
    if (!video) return;
    userMutedRef.current = false;
    video.currentTime = 0;
    video.muted = false;
    video.volume = 1;
    setCurrentTime(0);
    setHasEnded(false);
    setIsMuted(false);
    try {
      await video.play();
      setIsPlaying(true);
    } catch {
      setIsPlaying(false);
    }
  };

  const label = categoryName
    ? `${categoryName} - Tüm Türkiye'ye Jet Hızı ile Teslimat Tanıtım Videosu`
    : "Tüm Türkiye'ye Jet Hızı ile Teslimat Tanıtım Videosu";

  return (
    <section
      aria-label={label}
      className="w-full px-0 sm:px-4 lg:px-6 2xl:px-10"
    >
      <div className="relative aspect-video w-full overflow-hidden bg-[#FF5E00] sm:rounded-2xl sm:border sm:border-orange-300/60 sm:shadow-lg sm:shadow-orange-500/15">
        {/* Full-width real animated MP4 video with embedded female Turkish voiceover */}
        <video
          ref={videoRef}
          src="/uploads/banners/jet-teslimat-banner.mp4?v=3"
          poster="/uploads/banners/jet-teslimat-banner-poster.webp?v=3"
          playsInline
          preload="auto"
          aria-label={label}
          onLoadedMetadata={(e) => {
            const el = e.currentTarget;
            if (Number.isFinite(el.duration) && el.duration > 0) {
              setDuration(el.duration);
            }
          }}
          onTimeUpdate={(e) => {
            setCurrentTime(e.currentTarget.currentTime);
          }}
          onPlay={() => {
            setIsPlaying(true);
            setHasEnded(false);
          }}
          onPause={() => {
            if (!videoRef.current?.ended) {
              setIsPlaying(false);
            }
          }}
          onVolumeChange={(e) => {
            setIsMuted(e.currentTarget.muted);
          }}
          onEnded={() => {
            setIsPlaying(false);
            setHasEnded(true);
            setCurrentTime(duration);
          }}
          className="block h-full w-full object-cover"
        />

        {/* Full-surface click overlay to toggle sound / replay */}
        <button
          type="button"
          onClick={handleToggleSound}
          aria-label={
            hasEnded
              ? "Tanıtım videosunu sesli tekrar izle"
              : isMuted
              ? "Türkçe seslendirmeyi aç"
              : "Türkçe seslendirmeyi kapat"
          }
          className="absolute inset-0 z-[5] cursor-pointer bg-transparent focus:outline-none focus-visible:ring-2 focus-visible:ring-white focus-visible:ring-inset"
        />

        {/* Floating bottom-right controls (sibling, not nested) */}
        <div className="pointer-events-none absolute right-2.5 bottom-2.5 z-10 flex items-center gap-2 sm:right-4 sm:bottom-4">
          {hasEnded ? (
            <button
              type="button"
              onClick={handleReplay}
              aria-label="Tanıtım videosunu tekrar izle"
              className="pointer-events-auto inline-flex cursor-pointer items-center gap-1.5 rounded-full bg-white/95 px-3.5 py-2 text-[12.5px] font-extrabold text-[#E64A00] shadow-lg transition hover:bg-white active:scale-95 sm:gap-2 sm:px-4 sm:py-2.5 sm:text-[13.5px]"
            >
              <RotateCcw className="h-4 w-4 shrink-0" />
              <span>Tekrar İzle</span>
            </button>
          ) : isMuted || !isPlaying ? (
            <button
              type="button"
              onClick={handleToggleSound}
              aria-label="Türkçe seslendirmeyi aç"
              className="jet-pulse-ring pointer-events-auto inline-flex cursor-pointer items-center gap-1.5 rounded-full bg-white/95 px-3.5 py-2 text-[12.5px] font-extrabold text-[#E64A00] shadow-lg transition hover:bg-white active:scale-95 sm:gap-2 sm:px-4 sm:py-2.5 sm:text-[13.5px]"
            >
              <Volume2 className="h-4 w-4 shrink-0" />
              <span className="sm:hidden">Sesi Aç</span>
              <span className="hidden sm:inline">Sesi Aç • Türkçe</span>
            </button>
          ) : (
            <button
              type="button"
              onClick={handleToggleSound}
              aria-label="Türkçe seslendirmeyi kapat"
              className="pointer-events-auto inline-flex cursor-pointer items-center gap-1.5 rounded-full bg-black/75 px-3.5 py-2 text-[12.5px] font-extrabold text-white shadow-lg backdrop-blur-md ring-1 ring-white/30 transition hover:bg-black/85 active:scale-95 sm:gap-2 sm:px-4 sm:py-2.5 sm:text-[13.5px]"
            >
              <span
                aria-hidden="true"
                className="flex h-3.5 items-end gap-0.5"
              >
                {WAVE_DELAYS.map((delay, idx) => (
                  <span
                    key={idx}
                    className="jet-wave-bar h-3.5 w-0.5 rounded-full bg-amber-300"
                    style={{ animationDelay: delay }}
                  />
                ))}
              </span>
              <VolumeX className="h-4 w-4 shrink-0" />
              <span>Sesi Kapat</span>
            </button>
          )}
        </div>

        {/* Thin bottom playback progress bar while playing */}
        {currentTime > 0 && !hasEnded && (
          <div
            aria-hidden="true"
            className="pointer-events-none absolute inset-x-0 bottom-0 z-10 h-[3px] bg-black/25"
          >
            <div
              className="h-full bg-gradient-to-r from-amber-200 via-white to-amber-300 transition-[width] duration-150"
              style={{ width: `${progress}%` }}
            />
          </div>
        )}
      </div>
    </section>
  );
}
