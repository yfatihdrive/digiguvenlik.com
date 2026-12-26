"use client";

import React, { useEffect, useMemo, useRef, useState } from "react";
import Link from "next/link";
import { ArrowRight, RotateCcw, Volume2, VolumeX } from "lucide-react";

interface JetDeliveryBannerProps {
  variant?: "home" | "category";
  categoryName?: string;
}

const DEFAULT_DURATION = 16;
const WAVE_DELAYS = ["0ms", "140ms", "260ms", "90ms"];
const JINGLE_VOLUME = 0.55;

function IsoBox({
  variant = "white",
  className = "",
}: {
  variant?: "white" | "dark";
  className?: string;
}) {
  const isDark = variant === "dark";
  return (
    <svg
      viewBox="0 0 120 110"
      fill="none"
      aria-hidden="true"
      className={className}
    >
      {/* Top face */}
      <polygon
        points="60,8 112,34 60,60 8,34"
        fill={isDark ? "#4A4A4F" : "#FFFFFF"}
      />
      {/* Left face */}
      <polygon
        points="8,34 60,60 60,104 8,78"
        fill={isDark ? "#232327" : "#D6DBE1"}
      />
      {/* Right face */}
      <polygon
        points="112,34 60,60 60,104 112,78"
        fill={isDark ? "#333338" : "#ECEFF3"}
      />
      {/* Packing tape */}
      <polygon
        points="31,22 83,48 92,43 40,17"
        fill={isDark ? "#66666E" : "#C5CCD5"}
        opacity="0.72"
      />
      <polygon
        points="83,48 83,70 92,65 92,43"
        fill={isDark ? "#1B1B1F" : "#B8C0CA"}
        opacity="0.65"
      />
      {/* Crisp highlight rim */}
      <polyline
        points="8,34 60,60 112,34"
        stroke={isDark ? "rgba(255,255,255,0.22)" : "rgba(255,255,255,0.9)"}
        strokeWidth="1.5"
      />
    </svg>
  );
}

export default function JetDeliveryBanner({
  categoryName,
}: JetDeliveryBannerProps) {
  const videoRef = useRef<HTMLVideoElement | null>(null);
  const jingleRef = useRef<HTMLAudioElement | null>(null);
  const userMutedRef = useRef(false);
  const [isPlaying, setIsPlaying] = useState(false);
  const [isMuted, setIsMuted] = useState(false);
  const [hasEnded, setHasEnded] = useState(false);
  const [isJinglePlaying, setIsJinglePlaying] = useState(false);
  const [currentTime, setCurrentTime] = useState(0);
  const [duration, setDuration] = useState(DEFAULT_DURATION);

  const stopJingle = () => {
    const audio = jingleRef.current;
    if (!audio) return;
    audio.pause();
    audio.currentTime = 0;
    setIsJinglePlaying(false);
  };

  const playJingle = async () => {
    const audio = jingleRef.current;
    if (!audio) return;
    try {
      if (audio.ended || (Number.isFinite(audio.duration) && audio.currentTime >= audio.duration - 0.1)) {
        audio.currentTime = 0;
      }
      audio.volume = JINGLE_VOLUME;
      audio.muted = false;
      await audio.play();
      setIsJinglePlaying(true);
    } catch {
      setIsJinglePlaying(false);
    }
  };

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
        if (el.ended) {
          void playJingle();
          return;
        }
        el.muted = false;
        el.volume = 1;
        setIsMuted(false);
        el.currentTime = 0;
        setCurrentTime(0);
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
      jingleRef.current?.pause();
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
      if (isJinglePlaying) {
        userMutedRef.current = true;
        jingleRef.current?.pause();
        setIsJinglePlaying(false);
      } else {
        userMutedRef.current = false;
        await playJingle();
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
    stopJingle();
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
        {/* Background Novassis female broadcast voiceover jingle (plays once when video ends, then stops) */}
        <audio
          ref={jingleRef}
          src="/uploads/banners/novassis-jingle.mp3?v=2"
          preload="auto"
          onPlay={() => setIsJinglePlaying(true)}
          onPause={() => setIsJinglePlaying(false)}
          onEnded={() => {
            setIsJinglePlaying(false);
            userMutedRef.current = true;
          }}
        />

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
            if (!userMutedRef.current) {
              const audio = jingleRef.current;
              if (audio) {
                audio.currentTime = 0;
                audio.volume = JINGLE_VOLUME;
                audio.muted = false;
                audio
                  .play()
                  .then(() => setIsJinglePlaying(true))
                  .catch(() => setIsJinglePlaying(false));
              }
            }
          }}
          className={`block h-full w-full object-cover transition-opacity duration-500 ${
            hasEnded ? "pointer-events-none opacity-0" : "opacity-100"
          }`}
        />

        {/* Post-video animated Guarantee Banner ("Güvenle Alışveriş Yapın") */}
        {hasEnded && (
          <div
            role="region"
            aria-label="Güvenle Alışveriş Yapın - Tüm Ürünlerde 2 Yıl Resmi Garanti"
            className="nv-fade-up absolute inset-0 z-[4] overflow-hidden"
            style={{
              background:
                "linear-gradient(128deg, #E84400 0%, #FF6200 42%, #FF821A 70%, #E64900 100%)",
            }}
          >
            {/* Subtle radial glowing sunbeam aura */}
            <div
              aria-hidden="true"
              className="nv-rays-pulse pointer-events-none absolute inset-0"
              style={{
                background:
                  "radial-gradient(circle at 68% 52%, rgba(255, 224, 150, 0.52) 0%, rgba(255, 160, 48, 0.22) 32%, rgba(255, 98, 0, 0) 66%)",
              }}
            />
            {/* Diagonal soft light rays */}
            <div
              aria-hidden="true"
              className="pointer-events-none absolute inset-0 opacity-25"
              style={{
                background:
                  "conic-gradient(from 195deg at 68% 50%, rgba(255,255,255,0) 0deg, rgba(255,244,200,0.45) 14deg, rgba(255,255,255,0) 32deg, rgba(255,244,200,0.35) 56deg, rgba(255,255,255,0) 78deg, rgba(255,244,200,0.3) 128deg, rgba(255,255,255,0) 152deg, rgba(255,244,200,0.4) 210deg, rgba(255,255,255,0) 240deg, rgba(255,244,200,0.32) 315deg, rgba(255,255,255,0) 360deg)",
              }}
            />
            {/* Periodic glossy sheen sweep */}
            <div
              aria-hidden="true"
              className="jet-banner-sheen pointer-events-none absolute inset-y-0 left-0 w-1/3"
            />

            {/* Content grid */}
            <div className="relative z-[2] grid h-full w-full grid-cols-12 items-center px-[5%] py-[3%]">
              {/* Left Copy & CTA */}
              <div className="col-span-7 flex flex-col items-start justify-center gap-[0.9vw] sm:col-span-6 lg:gap-3.5">
                <h2
                  className="text-[clamp(18px,4.5vw,66px)] leading-[1.03] font-black italic tracking-[-0.025em] text-white"
                  style={{ textShadow: "0 6px 24px rgba(130, 28, 0, 0.35)" }}
                >
                  Güvenle
                  <br />
                  Alışveriş Yapın
                </h2>

                <span className="inline-flex max-w-full items-center rounded-full bg-white px-[2vw] py-[0.55vw] text-[clamp(8.5px,1.45vw,21px)] font-extrabold tracking-tight text-[#D94800] shadow-lg shadow-orange-900/20 sm:px-5 sm:py-2">
                  TÜM ÜRÜNLERDE 2 YIL RESMİ GARANTİ
                </span>

                <span className="hidden items-center rounded-full bg-[#1C1C1E]/95 px-[1.6vw] py-[0.45vw] text-[clamp(8px,1.18vw,16.5px)] font-semibold text-white shadow-md sm:inline-flex sm:px-4 sm:py-1.5">
                  Orijinal ürün • Faturalı satış • Satış sonrası destek
                </span>

                <Link
                  href="/urunler"
                  className="group relative z-20 mt-[0.5vw] inline-flex cursor-pointer items-center gap-1.5 rounded-full bg-white px-[2.4vw] py-[0.8vw] text-[clamp(10px,1.45vw,19px)] font-extrabold text-[#18181B] shadow-xl shadow-orange-900/25 transition duration-200 hover:-translate-y-0.5 hover:bg-amber-50 hover:shadow-2xl active:scale-95 sm:gap-2.5 sm:px-6 sm:py-3"
                >
                  <span>Ürünleri İncele</span>
                  <ArrowRight className="nv-arrow-slide h-[1.15em] w-[1.15em] shrink-0 text-[#E54800] transition-transform group-hover:translate-x-1" />
                </Link>
              </div>

              {/* Right Animated 3D Guarantee Scene */}
              <div className="relative col-span-5 h-full sm:col-span-6">
                {/* Floating white box (top-left) */}
                <IsoBox
                  variant="white"
                  className="nv-float-box-a absolute top-[6%] left-[0%] w-[24%] drop-shadow-[0_14px_18px_rgba(120,30,0,0.3)]"
                />

                {/* Floating dark box (top-right) */}
                <IsoBox
                  variant="dark"
                  className="nv-float-box-b absolute top-[4%] right-[16%] w-[21%] drop-shadow-[0_14px_18px_rgba(60,15,0,0.35)]"
                />

                {/* Floating signed invoice document (mid-upper right) */}
                <div className="nv-doc-float absolute top-[20%] right-[2%] w-[25%] drop-shadow-[0_16px_22px_rgba(110,25,0,0.28)]">
                  <svg viewBox="0 0 110 138" fill="none" aria-hidden="true" className="h-auto w-full">
                    <path
                      d="M12 6 H76 L102 32 V126 A8 8 0 0 1 94 134 H12 A8 8 0 0 1 4 126 V14 A8 8 0 0 1 12 6 Z"
                      fill="#FFFFFF"
                    />
                    <path d="M76 6 L102 32 H82 A6 6 0 0 1 76 26 Z" fill="#E2E8F0" />
                    <rect x="18" y="38" width="54" height="6" rx="3" fill="#CBD5E1" />
                    <rect x="18" y="54" width="68" height="6" rx="3" fill="#CBD5E1" />
                    <rect x="18" y="70" width="60" height="6" rx="3" fill="#CBD5E1" />
                    <rect x="18" y="86" width="44" height="6" rx="3" fill="#CBD5E1" />
                    {/* Signature wave */}
                    <path
                      d="M20 116 C28 106, 33 122, 41 112 C48 104, 54 119, 62 114"
                      stroke="#334155"
                      strokeWidth="3"
                      strokeLinecap="round"
                    />
                    {/* Check circle */}
                    <circle cx="80" cy="112" r="13" fill="#FFF1E6" stroke="#FF6000" strokeWidth="2.5" />
                    <path
                      d="M74 112 L78.5 116.5 L86.5 108"
                      stroke="#FF6000"
                      strokeWidth="2.8"
                      strokeLinecap="round"
                      strokeLinejoin="round"
                    />
                  </svg>
                </div>

                {/* Large background white package behind seal */}
                <IsoBox
                  variant="white"
                  className="nv-float-box-c absolute right-[4%] bottom-[16%] w-[36%] opacity-95 drop-shadow-[0_18px_24px_rgba(110,25,0,0.3)]"
                />

                {/* Small floating dark box (mid-left under shield) */}
                <IsoBox
                  variant="dark"
                  className="nv-float-box-d absolute bottom-[26%] left-[2%] w-[19%] drop-shadow-[0_14px_18px_rgba(60,15,0,0.35)]"
                />

                {/* Centerpiece 3D Metallic Shield with Checkmark */}
                <div className="nv-shield-float absolute top-[15%] left-[13%] w-[52%] drop-shadow-[0_26px_32px_rgba(100,20,0,0.42)]">
                  <svg viewBox="0 0 220 260" fill="none" aria-hidden="true" className="h-auto w-full">
                    <defs>
                      <linearGradient id="nvShieldOuter" x1="0" y1="0" x2="220" y2="260" gradientUnits="userSpaceOnUse">
                        <stop offset="0%" stopColor="#FFFFFF" />
                        <stop offset="48%" stopColor="#CBD5E1" />
                        <stop offset="100%" stopColor="#64748B" />
                      </linearGradient>
                      <linearGradient id="nvShieldInner" x1="30" y1="20" x2="190" y2="240" gradientUnits="userSpaceOnUse">
                        <stop offset="0%" stopColor="#525866" />
                        <stop offset="45%" stopColor="#272C36" />
                        <stop offset="100%" stopColor="#14171F" />
                      </linearGradient>
                      <linearGradient id="nvShieldGloss" x1="0" y1="0" x2="140" y2="140" gradientUnits="userSpaceOnUse">
                        <stop offset="0%" stopColor="#FFFFFF" stopOpacity="0.34" />
                        <stop offset="100%" stopColor="#FFFFFF" stopOpacity="0" />
                      </linearGradient>
                    </defs>
                    {/* Outer metallic rim */}
                    <path
                      d="M110 8 L206 42 C206 130 184 202 110 250 C36 202 14 130 14 42 Z"
                      fill="url(#nvShieldOuter)"
                    />
                    {/* Inner dark bevel */}
                    <path
                      d="M110 24 L190 52 C190 126 172 186 110 230 C48 186 30 126 30 52 Z"
                      fill="url(#nvShieldInner)"
                    />
                    {/* Diagonal glass highlight */}
                    <path
                      d="M110 24 L190 52 C190 88 182 118 168 144 L42 98 C34 84 30 68 30 52 Z"
                      fill="url(#nvShieldGloss)"
                    />
                    {/* Bold 3D white checkmark */}
                    <path
                      d="M66 130 L96 160 L158 96"
                      stroke="#FFFFFF"
                      strokeWidth="22"
                      strokeLinecap="round"
                      strokeLinejoin="round"
                    />
                    <path
                      d="M66 130 L96 160 L158 96"
                      stroke="#E2E8F0"
                      strokeWidth="12"
                      strokeLinecap="round"
                      strokeLinejoin="round"
                      opacity="0.35"
                    />
                  </svg>
                </div>

                {/* Floating Warranty Seal Rosette */}
                <div className="nv-seal-float absolute bottom-[12%] left-[44%] w-[26%] drop-shadow-[0_14px_20px_rgba(110,25,0,0.35)]">
                  <svg viewBox="0 0 120 145" fill="none" aria-hidden="true" className="h-auto w-full">
                    {/* Ribbons */}
                    <path d="M40 94 L28 138 L52 126 L60 138 L62 96 Z" fill="#F97316" />
                    <path d="M80 94 L92 138 L68 126 L60 138 L58 96 Z" fill="#EA580C" />
                    {/* Outer silver-white scalloped circle */}
                    <circle cx="60" cy="58" r="46" fill="#FFFFFF" />
                    <circle cx="60" cy="58" r="39" fill="#FFF3E8" stroke="#FF6B00" strokeWidth="4" />
                    {/* Tiny stars */}
                    <circle cx="60" cy="28" r="2.6" fill="#FF6B00" />
                    <circle cx="44" cy="34" r="2.2" fill="#FF6B00" />
                    <circle cx="76" cy="34" r="2.2" fill="#FF6B00" />
                    {/* Checkmark */}
                    <path
                      d="M42 59 L55 72 L80 45"
                      stroke="#FF6000"
                      strokeWidth="9"
                      strokeLinecap="round"
                      strokeLinejoin="round"
                    />
                  </svg>
                </div>

                {/* Foreground floating white box (bottom-left) */}
                <IsoBox
                  variant="white"
                  className="nv-float-box-b absolute bottom-[-6%] left-[-8%] w-[34%] drop-shadow-[0_16px_22px_rgba(110,25,0,0.32)]"
                />

                {/* Foreground floating dark box (bottom-right) */}
                <IsoBox
                  variant="dark"
                  className="nv-float-box-a absolute right-[-6%] bottom-[-6%] w-[30%] drop-shadow-[0_18px_24px_rgba(60,15,0,0.38)]"
                />
              </div>
            </div>
          </div>
        )}

        {/* Full-surface click overlay to toggle sound while video is playing */}
        {!hasEnded && (
          <button
            type="button"
            onClick={handleToggleSound}
            aria-label={
              isMuted
                ? "Türkçe seslendirmeyi aç"
                : "Türkçe seslendirmeyi kapat"
            }
            className="absolute inset-0 z-[5] cursor-pointer bg-transparent focus:outline-none focus-visible:ring-2 focus-visible:ring-white focus-visible:ring-inset"
          />
        )}

        {/* Floating bottom-right controls (sibling, not nested) */}
        <div className="pointer-events-none absolute right-2.5 bottom-2.5 z-20 flex items-center gap-2 sm:right-4 sm:bottom-4">
          {hasEnded ? (
            <>
              <button
                type="button"
                onClick={handleToggleSound}
                aria-label={isJinglePlaying ? "Marka cıngılını kapat" : "Marka cıngılını aç"}
                className={`pointer-events-auto inline-flex cursor-pointer items-center gap-1.5 rounded-full px-3.5 py-2 text-[12px] font-extrabold shadow-lg transition active:scale-95 sm:gap-2 sm:px-4 sm:py-2.5 sm:text-[13.5px] ${
                  isJinglePlaying
                    ? "bg-black/75 text-white ring-1 ring-white/30 backdrop-blur-md hover:bg-black/85"
                    : "jet-pulse-ring bg-white/95 text-[#D94800] hover:bg-white"
                }`}
              >
                {isJinglePlaying ? (
                  <>
                    <span aria-hidden="true" className="flex h-3.5 items-end gap-0.5">
                      {WAVE_DELAYS.map((delay, idx) => (
                        <span
                          key={idx}
                          className="jet-wave-bar h-3.5 w-0.5 rounded-full bg-amber-300"
                          style={{ animationDelay: delay }}
                        />
                      ))}
                    </span>
                    <VolumeX className="h-4 w-4 shrink-0" />
                    <span className="hidden sm:inline">Cıngılı Kapat</span>
                  </>
                ) : (
                  <>
                    <Volume2 className="h-4 w-4 shrink-0" />
                    <span>Cıngılı Aç</span>
                  </>
                )}
              </button>
              <button
                type="button"
                onClick={handleReplay}
                aria-label="Tanıtım videosunu tekrar izle"
                className="pointer-events-auto inline-flex cursor-pointer items-center gap-1.5 rounded-full bg-white/95 px-3.5 py-2 text-[12px] font-extrabold text-[#D94800] shadow-lg transition hover:bg-white active:scale-95 sm:gap-2 sm:px-4 sm:py-2.5 sm:text-[13.5px]"
              >
                <RotateCcw className="h-4 w-4 shrink-0" />
                <span>Tekrar İzle</span>
              </button>
            </>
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
