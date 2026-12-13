import React from "react";
import Link from "next/link";
import { Star, ShieldCheck, MessageSquareQuote, ChevronRight } from "lucide-react";

export interface CategoryReviewItem {
  id: string;
  author: string;
  city: string;
  rating: number;
  date: string;
  comment: string;
  verified: boolean;
  productName: string;
  productSlug: string;
}

interface CategoryReviewsSectionProps {
  categoryName: string;
  averageRating: number;
  totalReviewCount: number;
  reviews: CategoryReviewItem[];
}

export default function CategoryReviewsSection({
  categoryName,
  averageRating,
  totalReviewCount,
  reviews,
}: CategoryReviewsSectionProps) {
  if (!reviews || reviews.length === 0) return null;

  return (
    <section
      id="musteri-yorumlari"
      aria-label={`${categoryName} Müşteri Yorumları`}
      className="hb-container pb-8 pt-2"
    >
      <div className="overflow-hidden rounded-2xl border border-[#E5E5E5] bg-white shadow-2xs">
        {/* Header & Rating Summary */}
        <div className="flex flex-col justify-between gap-4 border-b border-gray-100 bg-gradient-to-r from-slate-50 via-white to-orange-50/50 px-5 py-6 sm:px-8 md:flex-row md:items-center">
          <div>
            <div className="mb-1.5 inline-flex items-center gap-1.5 rounded-full bg-[#EBF7E5] px-3 py-1 text-[12.5px] font-bold text-[#2E7D32]">
              <ShieldCheck className="h-3.5 w-3.5" />
              Doğrulanmış Müşteri Değerlendirmeleri
            </div>
            <h2 className="text-[21px] font-extrabold tracking-[-0.02em] text-[#111827] sm:text-[25px]">
              {categoryName} Kullanıcı Yorumları
            </h2>
            <p className="mt-1 text-[14.5px] text-[#4B5563]">
              Bu kategorideki ürünleri satın alan müşterilerimizin gerçek teslimat, kurulum ve kullanım deneyimleri.
            </p>
          </div>

          <div className="flex items-center gap-4 rounded-xl border border-orange-100 bg-white px-5 py-3.5 shadow-2xs">
            <div className="text-center">
              <div className="text-[28px] font-black leading-none text-[#111827]">
                {averageRating.toFixed(1)}
              </div>
              <div className="mt-1 text-[11.5px] font-semibold text-[#6B7280]">
                5 üzerinden
              </div>
            </div>
            <div className="h-10 w-px bg-gray-200" />
            <div>
              <div className="flex items-center gap-0.5 text-[#FF6000]">
                {[1, 2, 3, 4, 5].map((i) => (
                  <Star
                    key={i}
                    className={`h-4 w-4 ${
                      i <= Math.round(averageRating)
                        ? "fill-[#FF6000] text-[#FF6000]"
                        : "text-gray-300"
                    }`}
                  />
                ))}
              </div>
              <p className="mt-1 text-[13px] font-bold text-[#374151]">
                {totalReviewCount.toLocaleString("tr-TR")}+ Değerlendirme
              </p>
            </div>
          </div>
        </div>

        {/* Review Cards */}
        <div className="grid grid-cols-1 gap-4 p-5 sm:p-8 md:grid-cols-2 lg:grid-cols-3">
          {reviews.map((rev) => (
            <article
              key={rev.id}
              className="flex flex-col justify-between rounded-xl border border-[#E5E7EB] bg-[#F9FAFB] p-4.5 transition hover:border-[#FF6000]/40 hover:bg-white"
            >
              <div>
                <div className="flex items-center justify-between gap-2">
                  <div className="flex items-center gap-0.5 text-[#FF6000]">
                    {[1, 2, 3, 4, 5].map((i) => (
                      <Star
                        key={i}
                        className={`h-3.5 w-3.5 ${
                          i <= rev.rating
                            ? "fill-[#FF6000] text-[#FF6000]"
                            : "text-gray-300"
                        }`}
                      />
                    ))}
                  </div>
                  <span className="text-[12px] font-medium text-[#6B7280]">
                    {rev.date}
                  </span>
                </div>

                <p className="mt-3 text-[14px] leading-[1.68] text-[#374151]">
                  <MessageSquareQuote className="mr-1.5 inline h-4 w-4 text-[#FF6000]/70" />
                  {rev.comment}
                </p>
              </div>

              <div className="mt-4 border-t border-gray-200/70 pt-3">
                <div className="flex items-center justify-between gap-2 text-[13px]">
                  <span className="font-bold text-[#111827]">
                    {rev.author}{" "}
                    <span className="font-normal text-[#6B7280]">({rev.city})</span>
                  </span>
                  {rev.verified && (
                    <span className="inline-flex items-center gap-1 text-[11.5px] font-bold text-[#2E7D32]">
                      <ShieldCheck className="h-3.5 w-3.5" /> Onaylı Alıcı
                    </span>
                  )}
                </div>
                <Link
                  href={`/urun/${rev.productSlug}`}
                  className="mt-1.5 inline-flex items-center gap-0.5 text-[12.5px] font-semibold text-[#FF6000] hover:underline"
                >
                  {rev.productName}
                  <ChevronRight className="h-3.5 w-3.5" />
                </Link>
              </div>
            </article>
          ))}
        </div>
      </div>
    </section>
  );
}
