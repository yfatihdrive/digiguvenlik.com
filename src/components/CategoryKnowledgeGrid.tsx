"use client";

import React, { useMemo, useState } from "react";
import Link from "next/link";
import { BookOpen, ChevronRight, Plus, Minus, Search } from "lucide-react";
import { CategoryKnowledgeCard } from "@/lib/category-articles";
import { normalizeTurkish } from "@/lib/text";

interface CategoryKnowledgeGridProps {
  heading?: string;
  subheading?: string;
  cards: CategoryKnowledgeCard[];
}

export default function CategoryKnowledgeGrid({
  heading = "Akıllı Ses, Ortam Dinleme ve Tespit Bilgi Merkezi",
  subheading = "Nedir, nasıl kullanılır, fiyatları neye göre değişir, SIM kart uyumu, araç içi kullanım, RF tespit ve yasal çerçeve hakkında aradığınız tüm yanıtları tek tıkla inceleyin.",
  cards,
}: CategoryKnowledgeGridProps) {
  const [activeGroup, setActiveGroup] = useState<string>("Tümü");
  const [query, setQuery] = useState<string>("");
  const [openIds, setOpenIds] = useState<Record<string, boolean>>({});

  const groups = useMemo(() => {
    const seen = new Set<string>();
    const list: string[] = ["Tümü"];
    for (const c of cards) {
      if (!seen.has(c.group)) {
        seen.add(c.group);
        list.push(c.group);
      }
    }
    return list;
  }, [cards]);

  const normalizedQuery = useMemo(() => normalizeTurkish(query.trim()), [query]);

  const matchingIds = useMemo(() => {
    const set = new Set<string>();
    for (const c of cards) {
      const groupOk = activeGroup === "Tümü" || c.group === activeGroup;
      if (!groupOk) continue;
      if (!normalizedQuery) {
        set.add(c.id);
        continue;
      }
      const hay = normalizeTurkish(`${c.badge} ${c.title} ${c.content} ${c.group}`);
      if (hay.includes(normalizedQuery)) {
        set.add(c.id);
      }
    }
    return set;
  }, [cards, activeGroup, normalizedQuery]);

  const toggleCard = (id: string) => {
    setOpenIds((prev) => ({ ...prev, [id]: !prev[id] }));
  };

  if (!cards || cards.length === 0) return null;

  return (
    <section
      id="bilgi-merkezi"
      aria-label={heading}
      className="hb-container pb-10 pt-2"
    >
      <div className="overflow-hidden rounded-2xl border border-[#E5E5E5] bg-white shadow-2xs">
        {/* Header */}
        <div className="border-b border-gray-100 bg-gradient-to-r from-orange-50/75 via-white to-slate-50 px-5 py-6 sm:px-8 sm:py-7">
          <div className="flex flex-col justify-between gap-4 lg:flex-row lg:items-end">
            <div className="max-w-3xl">
              <div className="mb-2 inline-flex items-center gap-2 rounded-full border border-[#FF6000]/25 bg-white px-3.5 py-1 text-[13px] font-bold text-[#FF6000]">
                <BookOpen className="h-3.5 w-3.5" />
                {cards.length} Uzman Rehber Kartı
              </div>
              <h2 className="text-[22px] font-extrabold tracking-[-0.02em] text-[#111827] sm:text-[26px]">
                {heading}
              </h2>
              <p className="mt-1.5 text-[15px] leading-relaxed text-[#4B5563]">
                {subheading}
              </p>
            </div>

            {/* Search inside knowledge base */}
            <div className="relative w-full lg:w-72">
              <Search className="pointer-events-none absolute top-1/2 left-3.5 h-4 w-4 -translate-y-1/2 text-[#9B9B9B]" />
              <input
                type="search"
                value={query}
                onChange={(e) => setQuery(e.target.value)}
                placeholder="Rehberlerde ara (ör. fiyat, SIM, araç)..."
                aria-label="Rehber kartlarında ara"
                className="w-full rounded-xl border border-gray-200 bg-white py-2.5 pr-3.5 pl-10 text-[14.5px] text-[#212121] focus:border-[#FF6000] focus:outline-none"
              />
            </div>
          </div>

          {/* Group filter tabs */}
          <div className="mt-5 flex flex-wrap gap-2">
            {groups.map((grp) => {
              const isActive = activeGroup === grp;
              const count =
                grp === "Tümü"
                  ? cards.length
                  : cards.filter((c) => c.group === grp).length;
              return (
                <button
                  key={grp}
                  type="button"
                  onClick={() => setActiveGroup(grp)}
                  className={`cursor-pointer rounded-lg px-3.5 py-2 text-[13.5px] font-bold transition ${
                    isActive
                      ? "bg-[#FF6000] text-white shadow-2xs"
                      : "border border-gray-200 bg-white text-[#484848] hover:border-[#FF6000] hover:text-[#FF6000]"
                  }`}
                >
                  {grp}{" "}
                  <span className={isActive ? "text-orange-100" : "text-[#9B9B9B]"}>
                    ({count})
                  </span>
                </button>
              );
            })}
          </div>
        </div>

        {/* 3-column Accordion Grid */}
        <div className="p-5 sm:p-8">
          {matchingIds.size === 0 ? (
            <div className="rounded-xl border border-dashed border-gray-300 bg-[#F9FAFB] p-8 text-center">
              <p className="text-[15px] font-bold text-[#111827]">
                Aramanızla eşleşen rehber kartı bulunamadı.
              </p>
              <button
                type="button"
                onClick={() => {
                  setActiveGroup("Tümü");
                  setQuery("");
                }}
                className="mt-3 cursor-pointer rounded-lg bg-[#FF6000] px-4 py-2 text-[13.5px] font-bold text-white"
              >
                Tüm {cards.length} Rehberi Göster
              </button>
            </div>
          ) : (
            <div className="grid grid-cols-1 items-start gap-3.5 md:grid-cols-2 lg:grid-cols-3">
              {cards.map((card) => {
                const isVisible = matchingIds.has(card.id);
                const isOpen = Boolean(openIds[card.id]);
                return (
                  <details
                    key={card.id}
                    open={isOpen}
                    onToggle={(e) => {
                      const nextOpen = (e.currentTarget as HTMLDetailsElement).open;
                      setOpenIds((prev) =>
                        prev[card.id] === nextOpen ? prev : { ...prev, [card.id]: nextOpen }
                      );
                    }}
                    className={`group rounded-xl border transition ${
                      isOpen
                        ? "border-[#FF6000]/55 bg-orange-50/25 shadow-xs"
                        : "border-[#E5E7EB] bg-[#F9FAFB] hover:border-[#FF6000]/45 hover:bg-white"
                    } ${isVisible ? "" : "hidden"}`}
                  >
                    <summary
                      onClick={(e) => {
                        e.preventDefault();
                        toggleCard(card.id);
                      }}
                      className="flex cursor-pointer list-none items-start justify-between gap-3 p-4 select-none [&::-webkit-details-marker]:hidden"
                    >
                      <div className="min-w-0">
                        <span className="block text-[11px] font-extrabold tracking-wider text-[#FF6000] uppercase">
                          {card.badge}
                        </span>
                        <h3 className="mt-1 text-[15px] font-bold leading-snug text-[#111827] group-hover:text-[#FF6000]">
                          {card.title}
                        </h3>
                      </div>
                      <span
                        aria-hidden="true"
                        className={`mt-0.5 flex h-7 w-7 shrink-0 items-center justify-center rounded-full border transition ${
                          isOpen
                            ? "border-[#FF6000] bg-[#FF6000] text-white"
                            : "border-orange-200 bg-orange-50 text-[#FF6000] group-hover:bg-[#FF6000] group-hover:text-white"
                        }`}
                      >
                        {isOpen ? (
                          <Minus className="h-3.5 w-3.5" />
                        ) : (
                          <Plus className="h-3.5 w-3.5" />
                        )}
                      </span>
                    </summary>

                    <div className="border-t border-gray-100 px-4 pt-3 pb-4">
                      <p className="text-[14px] leading-[1.7] text-[#374151]">
                        {card.content}
                      </p>
                      {card.relatedLink && (
                        <div className="mt-3">
                          <Link
                            href={card.relatedLink.href}
                            className="inline-flex items-center gap-1 text-[13.5px] font-bold text-[#FF6000] hover:underline"
                          >
                            {card.relatedLink.label}
                            <ChevronRight className="h-3.5 w-3.5" />
                          </Link>
                        </div>
                      )}
                    </div>
                  </details>
                );
              })}
            </div>
          )}
        </div>
      </div>
    </section>
  );
}
