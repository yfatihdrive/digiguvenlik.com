"use client";

import React, { useState, useEffect, useRef, useCallback } from "react";
import {
  X,
  Gift,
  Copy,
  Check,
  Volume2,
  VolumeX,
  Sparkles,
  ShoppingCart,
  RotateCw,
  ShieldCheck,
} from "lucide-react";
import { useShop } from "@/context/ShopContext";

interface WheelSlice {
  label: string;
  amount: number;
  code: string | null;
  color: string;
  textColor: string;
}

interface PersistedWheelState {
  spinCount: number;
  bestSlice: WheelSlice | null;
}

interface PrizeMilestone {
  tierAmount: number;
  sliceIndex: number;
  spinsRequired: number;
  cumulativeSpin: number;
}

// Progressive engagement schedule (2 -> 3 -> 5 -> 10 -> 15 spins per tier):
// 2nd -> 100 TL, 5th (+3) -> 200 TL, 10th (+5) -> 300 TL, 20th (+10) -> 400 TL, 35th (+15) -> 500 TL
const PRIZE_MILESTONES: PrizeMilestone[] = [
  { tierAmount: 100, sliceIndex: 0, spinsRequired: 2, cumulativeSpin: 2 },
  { tierAmount: 200, sliceIndex: 2, spinsRequired: 3, cumulativeSpin: 5 },
  { tierAmount: 300, sliceIndex: 4, spinsRequired: 5, cumulativeSpin: 10 },
  { tierAmount: 400, sliceIndex: 6, spinsRequired: 10, cumulativeSpin: 20 },
  { tierAmount: 500, sliceIndex: 8, spinsRequired: 15, cumulativeSpin: 35 },
];

const MAX_SPINS = PRIZE_MILESTONES[PRIZE_MILESTONES.length - 1].cumulativeSpin;

// 10 balanced slices (36° each): 5 prize tiers alternating with 5 motivational retry slices
const SLICES: WheelSlice[] = [
  { label: "100 TL", amount: 100, code: "DIGI100", color: "#0284C7", textColor: "#FFFFFF" },
  { label: "Tekrar Dene", amount: 0, code: null, color: "#334155", textColor: "#E2E8F0" },
  { label: "200 TL", amount: 200, code: "DIGI200", color: "#FF6000", textColor: "#FFFFFF" },
  { label: "Az Kaldı!", amount: 0, code: null, color: "#1E293B", textColor: "#FDE047" },
  { label: "300 TL", amount: 300, code: "DIGI300", color: "#16A34A", textColor: "#FFFFFF" },
  { label: "Tekrar Çevir", amount: 0, code: null, color: "#334155", textColor: "#E2E8F0" },
  { label: "400 TL", amount: 400, code: "DIGI400", color: "#0F766E", textColor: "#FFFFFF" },
  { label: "Şansını Dene", amount: 0, code: null, color: "#1E293B", textColor: "#FDE047" },
  { label: "500 TL", amount: 500, code: "DIGI500", color: "#DC2626", textColor: "#FFFFFF" },
  { label: "Çok Yaklaştın", amount: 0, code: null, color: "#475569", textColor: "#FDE047" },
];

const NON_FINAL_RETRY_INDICES = [1, 3, 5, 7] as const;

function getTargetSliceIndex(nextSpin: number): number {
  const exactMilestone = PRIZE_MILESTONES.find((m) => m.cumulativeSpin === nextSpin);
  if (exactMilestone) return exactMilestone.sliceIndex;

  const rightBeforeMilestone = PRIZE_MILESTONES.some(
    (m) => m.cumulativeSpin === nextSpin + 1
  );
  if (rightBeforeMilestone) return 9; // "Çok Yaklaştın"

  return NON_FINAL_RETRY_INDICES[(nextSpin - 1) % NON_FINAL_RETRY_INDICES.length];
}

const PRIZE_TIERS = [100, 200, 300, 400, 500] as const;

const STORAGE_KEY_STATE = "digiguvenlik_wheel_state_v3";
const STORAGE_KEY_DISMISSED = "digiguvenlik_wheel_dismissed_v1";

function polarToCartesian(cx: number, cy: number, r: number, angleDeg: number) {
  const rad = ((angleDeg - 90) * Math.PI) / 180;
  return {
    x: cx + r * Math.cos(rad),
    y: cy + r * Math.sin(rad),
  };
}

function describeSlice(cx: number, cy: number, r: number, startAngle: number, endAngle: number) {
  const start = polarToCartesian(cx, cy, r, endAngle);
  const end = polarToCartesian(cx, cy, r, startAngle);
  const largeArc = endAngle - startAngle <= 180 ? "0" : "1";
  return `M ${cx} ${cy} L ${start.x} ${start.y} A ${r} ${r} 0 ${largeArc} 0 ${end.x} ${end.y} Z`;
}

export default function SpinWheelCoupon() {
  const { activeCoupon, applyWheelCoupon, showToast } = useShop();

  const [open, setOpen] = useState(false);
  const [spinning, setSpinning] = useState(false);
  const [rotation, setRotation] = useState(0);
  const [spinCount, setSpinCount] = useState(0);
  const [bestSlice, setBestSlice] = useState<WheelSlice | null>(null);
  const [lastSpinStatus, setLastSpinStatus] = useState<"idle" | "won" | "retry">("idle");
  const [lastWonSlice, setLastWonSlice] = useState<WheelSlice | null>(null);
  const [copied, setCopied] = useState(false);
  const [soundEnabled, setSoundEnabled] = useState(true);
  const [pointerBounce, setPointerBounce] = useState(false);

  const audioCtxRef = useRef<AudioContext | null>(null);
  const tickTimersRef = useRef<number[]>([]);

  const getAudioCtx = useCallback(() => {
    if (typeof window === "undefined") return null;
    if (!audioCtxRef.current) {
      const AC =
        window.AudioContext ||
        (window as unknown as { webkitAudioContext: typeof AudioContext })
          .webkitAudioContext;
      if (AC) audioCtxRef.current = new AC();
    }
    if (audioCtxRef.current && audioCtxRef.current.state === "suspended") {
      audioCtxRef.current.resume().catch(() => {});
    }
    return audioCtxRef.current;
  }, []);

  // Crisp mechanical wheel peg click sound (Web Audio API)
  const playTick = useCallback(
    (pitchFactor = 1) => {
      if (!soundEnabled) return;
      const ctx = getAudioCtx();
      if (!ctx) return;
      const now = ctx.currentTime;
      const osc = ctx.createOscillator();
      const gain = ctx.createGain();
      osc.type = "triangle";
      osc.frequency.setValueAtTime(680 * pitchFactor, now);
      osc.frequency.exponentialRampToValueAtTime(190, now + 0.045);
      gain.gain.setValueAtTime(0.18, now);
      gain.gain.exponentialRampToValueAtTime(0.001, now + 0.05);
      osc.connect(gain);
      gain.connect(ctx.destination);
      osc.start(now);
      osc.stop(now + 0.055);
    },
    [soundEnabled, getAudioCtx]
  );

  // Celebratory ascending victory fanfare chime
  const playWinFanfare = useCallback(() => {
    if (!soundEnabled) return;
    const ctx = getAudioCtx();
    if (!ctx) return;
    const notes = [523.25, 659.25, 783.99, 1046.5]; // C5 E5 G5 C6
    notes.forEach((freq, i) => {
      const now = ctx.currentTime + i * 0.11;
      const osc = ctx.createOscillator();
      const gain = ctx.createGain();
      osc.type = "sine";
      osc.frequency.setValueAtTime(freq, now);
      gain.gain.setValueAtTime(0.001, now);
      gain.gain.linearRampToValueAtTime(0.22, now + 0.02);
      gain.gain.exponentialRampToValueAtTime(0.001, now + 0.38);
      osc.connect(gain);
      gain.connect(ctx.destination);
      osc.start(now);
      osc.stop(now + 0.4);
    });
  }, [soundEnabled, getAudioCtx]);

  // Soft playful nudge chime for retry slices
  const playTryAgainTone = useCallback(() => {
    if (!soundEnabled) return;
    const ctx = getAudioCtx();
    if (!ctx) return;
    const notes = [440, 392]; // A4 -> G4 gentle cue
    notes.forEach((freq, i) => {
      const now = ctx.currentTime + i * 0.12;
      const osc = ctx.createOscillator();
      const gain = ctx.createGain();
      osc.type = "triangle";
      osc.frequency.setValueAtTime(freq, now);
      gain.gain.setValueAtTime(0.001, now);
      gain.gain.linearRampToValueAtTime(0.14, now + 0.02);
      gain.gain.exponentialRampToValueAtTime(0.001, now + 0.24);
      osc.connect(gain);
      gain.connect(ctx.destination);
      osc.start(now);
      osc.stop(now + 0.26);
    });
  }, [soundEnabled, getAudioCtx]);

  // Restore previous state & trigger 10-second auto-open for new visitors
  useEffect(() => {
    try {
      const saved = localStorage.getItem(STORAGE_KEY_STATE);
      if (saved) {
        const parsed = JSON.parse(saved) as PersistedWheelState;
        const count = Math.max(0, Math.min(MAX_SPINS, Number(parsed.spinCount) || 0));
        setSpinCount(count);
        if (parsed.bestSlice && parsed.bestSlice.code && parsed.bestSlice.amount > 0) {
          setBestSlice(parsed.bestSlice);
          setLastWonSlice(parsed.bestSlice);
        }
        if (count > 0 || parsed.bestSlice) {
          return; // Already spun before, don't auto-popup
        }
      }
      const dismissed = sessionStorage.getItem(STORAGE_KEY_DISMISSED);
      if (dismissed) return;
    } catch {
      // ignore
    }

    const timer = window.setTimeout(() => {
      setOpen(true);
    }, 10000); // 10 seconds stay trigger

    return () => window.clearTimeout(timer);
  }, []);

  useEffect(() => {
    if (!open) return;
    const onKey = (e: KeyboardEvent) => {
      if (e.key === "Escape" && !spinning) {
        setOpen(false);
        try {
          sessionStorage.setItem(STORAGE_KEY_DISMISSED, "1");
        } catch {
          // ignore
        }
      }
    };
    window.addEventListener("keydown", onKey);
    return () => window.removeEventListener("keydown", onKey);
  }, [open, spinning]);

  useEffect(() => {
    return () => {
      tickTimersRef.current.forEach((id) => window.clearTimeout(id));
    };
  }, []);

  const handleClose = () => {
    if (spinning) return;
    setOpen(false);
    try {
      sessionStorage.setItem(STORAGE_KEY_DISMISSED, "1");
    } catch {
      // ignore
    }
  };

  const handleSpin = () => {
    if (spinning || spinCount >= MAX_SPINS) return;
    getAudioCtx(); // Unlock audio on user gesture
    setSpinning(true);
    setCopied(false);

    const nextSpin = spinCount + 1;
    const targetIdx = getTargetSliceIndex(nextSpin);
    const sliceDeg = 360 / SLICES.length; // 36 deg
    const targetCenter = targetIdx * sliceDeg + sliceDeg / 2;
    const jitter = (Math.random() - 0.5) * 14; // within ±7° of slice center
    const desiredMod = (360 - targetCenter + jitter + 360) % 360;
    const currentMod = ((rotation % 360) + 360) % 360;
    const delta = (desiredMod - currentMod + 360) % 360;
    const fullSpins = 6 * 360; // 6 full exciting rotations
    const finalRotation = rotation + fullSpins + delta;

    setRotation(finalRotation);

    // Schedule synchronized decelerating peg ticks over 4.7 seconds
    tickTimersRef.current.forEach((id) => window.clearTimeout(id));
    tickTimersRef.current = [];

    const totalTicks = 44;
    const durationMs = 4650;
    for (let i = 0; i < totalTicks; i++) {
      const progress = i / totalTicks;
      const tMs = Math.round(durationMs * (1 - Math.pow(1 - progress, 2.35)));
      const tid = window.setTimeout(() => {
        playTick(0.92 + (1 - progress) * 0.25);
        setPointerBounce(true);
        window.setTimeout(() => setPointerBounce(false), 60);
      }, tMs);
      tickTimersRef.current.push(tid);
    }

    const doneTid = window.setTimeout(() => {
      const landedSlice = SLICES[targetIdx];
      let nextBest = bestSlice;

      if (landedSlice.amount > 0 && landedSlice.code) {
        if (!nextBest || landedSlice.amount > nextBest.amount) {
          nextBest = landedSlice;
        }
        setLastWonSlice(landedSlice);
        setLastSpinStatus("won");
        playWinFanfare();
      } else {
        setLastSpinStatus("retry");
        playTryAgainTone();
      }

      setSpinCount(nextSpin);
      setBestSlice(nextBest);
      setSpinning(false);

      try {
        const payload: PersistedWheelState = {
          spinCount: nextSpin,
          bestSlice: nextBest,
        };
        localStorage.setItem(STORAGE_KEY_STATE, JSON.stringify(payload));
      } catch {
        // ignore
      }
    }, 4850);
    tickTimersRef.current.push(doneTid);
  };

  const handleCopyCode = async (code: string) => {
    try {
      await navigator.clipboard.writeText(code);
    } catch {
      const el = document.createElement("textarea");
      el.value = code;
      document.body.appendChild(el);
      el.select();
      document.execCommand("copy");
      document.body.removeChild(el);
    }
    setCopied(true);
    showToast(`Kupon kodu kopyalandı: ${code}`, "success");
    window.setTimeout(() => setCopied(false), 2500);
  };

  const handleApplyToCart = (slice: WheelSlice) => {
    if (!slice.code || slice.amount <= 0) return;
    applyWheelCoupon(slice.code, slice.amount);
    showToast(
      `${slice.code} (${slice.amount} TL İndirim) sepet ve siparişlerinize otomatik uygulandı!`,
      "success"
    );
    setOpen(false);
  };

  const sliceDeg = 360 / SLICES.length;
  const canSpinMore = spinCount < MAX_SPINS;
  const isMaxPrizeUnlocked = (bestSlice?.amount ?? 0) >= 500 || spinCount >= MAX_SPINS;

  const nextMilestoneIndex = PRIZE_MILESTONES.findIndex((m) => spinCount < m.cumulativeSpin);
  const nextMilestone = nextMilestoneIndex >= 0 ? PRIZE_MILESTONES[nextMilestoneIndex] : null;
  const prevCumulative = nextMilestoneIndex > 0 ? PRIZE_MILESTONES[nextMilestoneIndex - 1].cumulativeSpin : 0;
  const stageSpins = nextMilestone ? spinCount - prevCumulative : 0;
  const stageRequired = nextMilestone ? nextMilestone.spinsRequired : 0;
  const stageRemaining = nextMilestone ? stageRequired - stageSpins : 0;
  const stageProgressPct = nextMilestone
    ? Math.min(100, Math.round((stageSpins / stageRequired) * 100))
    : 100;

  const getNextMilestoneHint = () => {
    if (!nextMilestone) return "Tebrikler! En yüksek 500 TL indirimi kazandın!";
    if (spinCount === 0) return "Şansını dene, 500 TL'ye varan indirim kazan!";
    if (stageRemaining === 1) {
      return `Son 1 çevirme! ${nextMilestone.tierAmount} TL indirim kapıda!`;
    }
    if (stageRemaining <= 3) {
      return `Çok yaklaştın! ${nextMilestone.tierAmount} TL ödüle sadece ${stageRemaining} çevirme kaldı!`;
    }
    return `Devam et! ${nextMilestone.tierAmount} TL indirim için ${stageRemaining} çevirme daha yap!`;
  };

  return (
    <>
      {/* Compact Floating Bottom-Left Gift Trigger Pill */}
      <button
        type="button"
        onClick={() => setOpen(true)}
        className="fixed bottom-3 left-3 z-40 flex cursor-pointer items-center gap-2 rounded-full border border-amber-300/70 bg-gradient-to-r from-[#D44B00] via-[#ff7b1c] to-[#e04800] px-3 py-2 text-white shadow-[0_6px_20px_rgba(255,96,0,0.45)] transition hover:scale-105 sm:bottom-5 sm:left-5 sm:px-3.5 sm:py-2.5"
      >
        <span className="flex h-6 w-6 items-center justify-center rounded-full bg-white/20">
          <Gift className="h-4 w-4 animate-bounce text-amber-200" />
        </span>
        <div className="text-left leading-tight">
          <p className="text-[10px] font-extrabold tracking-wide uppercase text-amber-100">
            {activeCoupon
              ? "Kuponun Aktif!"
              : bestSlice
                ? `${bestSlice.label} Hazır!`
                : "Şansını Dene"}
          </p>
          <p className="text-[12px] font-black text-white">
            {activeCoupon
              ? `${activeCoupon.code} (-${activeCoupon.discount} TL)`
              : bestSlice && canSpinMore
                ? "Çarkı Çevir (500 TL)"
                : "Çarkı Çevir"}
          </p>
        </div>
      </button>

      {/* Spin Wheel Modal */}
      {open && (
        <div
          className="fixed inset-0 z-[90] flex items-center justify-center bg-black/70 p-3 backdrop-blur-xs"
          onClick={handleClose}
        >
          <div
            role="dialog"
            aria-modal="true"
            aria-label="Çarkı Çevir Kuponu Kap"
            onClick={(e) => e.stopPropagation()}
            className="relative max-h-[92vh] w-full max-w-md overflow-y-auto rounded-3xl border-2 border-[#FF6000]/40 bg-gradient-to-b from-[#111827] via-[#1a2234] to-[#111827] text-white shadow-2xl"
          >
            {/* Header Bar */}
            <div className="flex items-center justify-between border-b border-white/10 px-5 py-3.5">
              <div className="flex items-center gap-2">
                <span className="flex h-8 w-8 items-center justify-center rounded-xl bg-[#D44B00] text-white shadow-md">
                  <Gift className="h-4 w-4" />
                </span>
                <div>
                  <h3 className="text-[16px] leading-tight font-extrabold text-white">
                    Çarkı Çevir, Kuponu Kap!
                  </h3>
                  <p className="text-[11.5px] font-medium text-amber-300">
                    100 TL • 200 TL • 300 TL • 400 TL • 500 TL Anında İndirim
                  </p>
                </div>
              </div>

              <div className="flex items-center gap-1.5">
                <button
                  type="button"
                  onClick={() => setSoundEnabled((s) => !s)}
                  title={soundEnabled ? "Sesi Kapat" : "Sesi Aç"}
                  className="flex h-8 w-8 cursor-pointer items-center justify-center rounded-full bg-white/10 text-white transition hover:bg-white/20"
                >
                  {soundEnabled ? (
                    <Volume2 className="h-4 w-4 text-amber-300" />
                  ) : (
                    <VolumeX className="h-4 w-4 text-gray-400" />
                  )}
                </button>
                <button
                  type="button"
                  onClick={handleClose}
                  disabled={spinning}
                  aria-label="Kapat"
                  className="flex h-8 w-8 cursor-pointer items-center justify-center rounded-full bg-white/10 text-white transition hover:bg-white/20 disabled:opacity-40"
                >
                  <X className="h-4 w-4" />
                </button>
              </div>
            </div>

            {/* Body: Milestone Bar + Wheel + Result */}
            <div className="flex flex-col items-center px-5 py-4">
              {/* Compact Milestone Progress Bar */}
              <div className="mb-3.5 w-full rounded-2xl border border-white/10 bg-white/5 px-3 py-2">
                <div className="mb-1.5 flex items-center justify-between text-[11px] font-bold text-gray-300">
                  <span>İndirim Kademeleri</span>
                  <span className="text-amber-300">
                    {nextMilestone
                      ? `Hedef ${nextMilestone.tierAmount}₺: ${stageSpins}/${stageRequired}`
                      : "Tüm Ödüller Açıldı! 🏆"}
                  </span>
                </div>
                <div className="mb-2 h-1.5 w-full overflow-hidden rounded-full bg-white/10">
                  <div
                    className="h-full rounded-full bg-gradient-to-r from-[#D44B00] to-amber-300 transition-all duration-300"
                    style={{ width: `${stageProgressPct}%` }}
                  />
                </div>
                <div className="grid grid-cols-5 gap-1.5">
                  {PRIZE_TIERS.map((tier) => {
                    const unlocked = (bestSlice?.amount ?? 0) >= tier;
                    const isCurrentBest = bestSlice?.amount === tier;
                    return (
                      <div
                        key={tier}
                        className={`rounded-lg py-1 text-center text-[11px] font-extrabold transition ${
                          isCurrentBest
                            ? "border border-amber-300 bg-[#D44B00] text-white shadow-sm"
                            : unlocked
                              ? "border border-emerald-400/50 bg-emerald-500/20 text-emerald-300"
                              : "border border-white/10 bg-white/5 text-gray-400"
                        }`}
                      >
                        {tier}₺
                      </div>
                    );
                  })}
                </div>
              </div>

              {/* Wheel Container */}
              <div className="relative flex items-center justify-center">
                {/* Top Golden Pointer Arrow */}
                <div
                  className={`absolute -top-3 left-1/2 z-20 -translate-x-1/2 transition-transform duration-75 ${
                    pointerBounce ? "-rotate-12 scale-110" : "rotate-0"
                  }`}
                >
                  <svg width="36" height="40" viewBox="0 0 36 40" fill="none">
                    <path
                      d="M18 38L4 10C2.5 6.8 4.8 3 8.4 3H27.6C31.2 3 33.5 6.8 32 10L18 38Z"
                      fill="#FACC15"
                      stroke="#FFFFFF"
                      strokeWidth="2.5"
                    />
                    <circle cx="18" cy="12" r="4" fill="#B45309" />
                  </svg>
                </div>

                {/* Outer Glowing Rim */}
                <div className="relative rounded-full border-[6px] border-amber-400/90 bg-[#0b101b] p-2 shadow-[0_0_35px_rgba(255,96,0,0.45)]">
                  <div
                    style={{
                      transform: `rotate(${rotation}deg)`,
                      transition: spinning
                        ? "transform 4.8s cubic-bezier(0.12, 0.85, 0.18, 1)"
                        : "none",
                    }}
                    className="h-[248px] w-[248px] sm:h-[272px] sm:w-[272px]"
                  >
                    <svg viewBox="0 0 300 300" className="h-full w-full drop-shadow-lg">
                      {SLICES.map((slice, idx) => {
                        const startAngle = idx * sliceDeg;
                        const endAngle = startAngle + sliceDeg;
                        const midAngle = startAngle + sliceDeg / 2;
                        const textPos = polarToCartesian(150, 150, 100, midAngle);
                        const isPrize = slice.amount > 0;
                        const words = !isPrize ? slice.label.split(" ") : [slice.label];

                        return (
                          <g key={idx}>
                            <path
                              d={describeSlice(150, 150, 146, startAngle, endAngle)}
                              fill={slice.color}
                              stroke="#FFFFFF"
                              strokeWidth="2"
                            />
                            <text
                              x={textPos.x}
                              y={textPos.y}
                              fill={slice.textColor}
                              fontSize={isPrize ? "14" : "10"}
                              fontWeight="900"
                              textAnchor="middle"
                              dominantBaseline="middle"
                              transform={`rotate(${midAngle}, ${textPos.x}, ${textPos.y})`}
                            >
                              {words.length === 2 ? (
                                <>
                                  <tspan x={textPos.x} dy="-5">
                                    {words[0]}
                                  </tspan>
                                  <tspan x={textPos.x} dy="11">
                                    {words[1]}
                                  </tspan>
                                </>
                              ) : (
                                slice.label
                              )}
                            </text>
                          </g>
                        );
                      })}
                      {/* Rim Peg Dots */}
                      {SLICES.map((_, idx) => {
                        const peg = polarToCartesian(150, 150, 142, idx * sliceDeg);
                        return (
                          <circle
                            key={`peg-${idx}`}
                            cx={peg.x}
                            cy={peg.y}
                            r="4"
                            fill="#FDE047"
                            stroke="#78350F"
                            strokeWidth="1"
                          />
                        );
                      })}
                    </svg>
                  </div>

                  {/* Center Spin Hub Button */}
                  <button
                    type="button"
                    onClick={handleSpin}
                    disabled={spinning || !canSpinMore}
                    className="absolute top-1/2 left-1/2 z-10 flex h-16 w-16 -translate-x-1/2 -translate-y-1/2 cursor-pointer flex-col items-center justify-center rounded-full border-4 border-white bg-gradient-to-b from-[#FF7A1A] to-[#D94600] text-white shadow-[0_6px_18px_rgba(0,0,0,0.5)] transition hover:scale-105 active:scale-95 disabled:cursor-not-allowed disabled:opacity-60"
                  >
                    <span className="text-[11px] font-black tracking-wide">
                      {spinning ? "..." : canSpinMore ? "ÇEVİR" : "BİTTİ"}
                    </span>
                  </button>
                </div>
              </div>

              {/* Retry / Encouraging Banner */}
              {!spinning && lastSpinStatus === "retry" && canSpinMore && (
                <div className="mt-4 w-full rounded-xl border border-amber-400/40 bg-amber-500/15 px-3.5 py-2.5 text-center">
                  <p className="text-[13px] font-extrabold text-amber-300">
                    Çok yaklaştın! Tekrar çevir, bir sonraki büyük indirimi yakala!
                  </p>
                  <p className="mt-0.5 text-[11.5px] text-amber-100/90">
                    {getNextMilestoneHint()}
                  </p>
                </div>
              )}

              {/* Primary Spin Button when user can still spin */}
              {canSpinMore && (
                <div className="mt-4 w-full space-y-1.5 text-center">
                  <button
                    type="button"
                    onClick={handleSpin}
                    disabled={spinning}
                    className="flex w-full cursor-pointer items-center justify-center gap-2 rounded-2xl bg-gradient-to-r from-[#D44B00] to-[#ff8524] py-3 text-[15px] font-black text-white shadow-lg shadow-orange-600/35 transition hover:brightness-110 disabled:opacity-60"
                  >
                    {bestSlice ? (
                      <RotateCw className={`h-4.5 w-4.5 ${spinning ? "animate-spin" : ""}`} />
                    ) : (
                      <Sparkles className="h-4.5 w-4.5" />
                    )}
                    <span>
                      {spinning
                        ? "Çark Dönüyor... Bol Şans!"
                        : bestSlice
                          ? "Daha Yüksek İndirim İçin Tekrar Çevir!"
                          : "ÇARKI ÇEVİR & KUPONU KAP!"}
                    </span>
                  </button>
                  {bestSlice ? (
                    <p className="flex items-center justify-center gap-1 text-[11.5px] font-semibold text-emerald-300">
                      <ShieldCheck className="h-3.5 w-3.5" />
                      <span>
                        Mevcut {bestSlice.label} kuponun güvende — istersen daha büyüğünü dene!
                      </span>
                    </p>
                  ) : (
                    <p className="text-[11.5px] text-gray-300">
                      {lastSpinStatus === "idle"
                        ? "Kazandığınız indirim kodu tüm ürünlerde anında geçerlidir."
                        : getNextMilestoneHint()}
                    </p>
                  )}
                </div>
              )}

              {/* Winner / Unlocked Coupon Box */}
              {bestSlice && bestSlice.code && (
                <div className="mt-4 w-full space-y-2.5 rounded-2xl border border-emerald-400/40 bg-emerald-500/10 p-3.5 text-center">
                  <p className="text-[12px] font-extrabold tracking-wide text-amber-300 uppercase">
                    {isMaxPrizeUnlocked
                      ? "🏆 Tebrikler! En Büyük Ödül 500 TL İndirim Açıldı!"
                      : lastSpinStatus === "won" && lastWonSlice?.amount === bestSlice.amount
                        ? `🎉 Tebrikler! ${bestSlice.label} İndirim Kazandınız!`
                        : `🎁 Güvendeki Kuponun: ${bestSlice.label} İndirim`}
                  </p>
                  <p className="text-[24px] leading-none font-black text-white">
                    {bestSlice.label} İNDİRİM
                  </p>

                  {/* Copyable Coupon Code Box */}
                  <div className="flex items-center justify-between gap-2 rounded-xl border-2 border-dashed border-amber-400/80 bg-[#0b101b] px-3.5 py-2">
                    <span className="font-mono text-[18px] font-black tracking-widest text-amber-300">
                      {bestSlice.code}
                    </span>
                    <button
                      type="button"
                      onClick={() => handleCopyCode(bestSlice.code!)}
                      className="inline-flex cursor-pointer items-center gap-1.5 rounded-lg bg-white/15 px-3 py-1.5 text-[12.5px] font-bold text-white transition hover:bg-white/25"
                    >
                      {copied ? (
                        <>
                          <Check className="h-4 w-4 text-emerald-400" />
                          <span>Kopyalandı</span>
                        </>
                      ) : (
                        <>
                          <Copy className="h-4 w-4" />
                          <span>Kodu Kopyala</span>
                        </>
                      )}
                    </button>
                  </div>

                  {/* One-Click Apply to Cart & Orders */}
                  <button
                    type="button"
                    onClick={() => handleApplyToCart(bestSlice)}
                    className="flex w-full cursor-pointer items-center justify-center gap-2 rounded-xl bg-[#25D366] py-2.5 text-[14.5px] font-black text-white shadow-lg shadow-emerald-600/35 transition hover:bg-[#1ebe5d]"
                  >
                    <ShoppingCart className="h-4.5 w-4.5" />
                    <span>Sepete &amp; Siparişe Otomatik Uygula (-{bestSlice.label})</span>
                  </button>
                </div>
              )}
            </div>
          </div>
        </div>
      )}
    </>
  );
}
