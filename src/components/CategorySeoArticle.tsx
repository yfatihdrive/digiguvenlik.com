import React from "react";
import Link from "next/link";
import {
  BookOpen,
  CheckCircle2,
  ChevronRight,
  HelpCircle,
  ShieldCheck,
  Sparkles,
  Truck,
  Award,
} from "lucide-react";
import { Product } from "@/lib/types";
import {
  CategoryArticle,
  CategoryArticleParagraph,
} from "@/lib/category-articles";

interface CategorySeoArticleProps {
  article: CategoryArticle;
  products: Product[];
}

function ParagraphBlock({ para }: { para: CategoryArticleParagraph }) {
  if (typeof para === "string") {
    if (!para.trim()) return null;
    return (
      <p className="text-[16px] leading-[1.78] text-[#374151]">{para}</p>
    );
  }
  if (para.segments && para.segments.length > 0) {
    return (
      <p className="text-[16px] leading-[1.78] text-[#374151]">
        {para.segments.map((seg, i) =>
          seg.href ? (
            <Link
              key={i}
              href={seg.href}
              className="font-semibold text-[#FF6000] underline decoration-[#FF6000]/40 underline-offset-4 transition hover:text-[#d94f00] hover:decoration-[#FF6000]"
            >
              {seg.text}
            </Link>
          ) : (
            <React.Fragment key={i}>{seg.text}</React.Fragment>
          )
        )}
      </p>
    );
  }
  if (!para.text?.trim()) return null;
  return (
    <p className="text-[16px] leading-[1.78] text-[#374151]">{para.text}</p>
  );
}

export default function CategorySeoArticle({
  article,
  products,
}: CategorySeoArticleProps) {
  const productBySlug = new Map(products.map((p) => [p.slug, p]));

  return (
    <section
      aria-label={`${article.h1} Kapsamlı Rehber`}
      className="hb-container pb-14 pt-4"
    >
      <article className="overflow-hidden rounded-2xl border border-[#E5E5E5] bg-white shadow-2xs">
        {/* Üst Rehber Başlığı */}
        <div className="border-b border-gray-100 bg-gradient-to-r from-orange-50/70 via-white to-slate-50 px-5 py-6 sm:px-8 sm:py-8">
          <div className="mb-2 inline-flex items-center gap-2 rounded-full border border-[#FF6000]/25 bg-white px-3.5 py-1 text-[13px] font-bold text-[#FF6000]">
            <BookOpen className="h-3.5 w-3.5" />
            Uzman Satın Alma ve Kullanım Rehberi
          </div>
          <h2 className="text-[22px] font-extrabold tracking-[-0.02em] text-[#111827] sm:text-[28px]">
            {article.h1}: Kapsamlı Teknik ve Seçim Rehberi
          </h2>
          <p className="mt-1.5 text-[14px] text-[#6B7280]">
            Güncelleme: {article.updatedAt} • Novassistek Teknik İçerik Ekibi
          </p>
        </div>

        <div className="space-y-10 px-5 py-7 sm:px-8 sm:py-10">
          {/* 0) Hızlı Özet (TL;DR) */}
          {article.tldr && article.tldr.length > 0 && (
            <div className="rounded-xl border border-slate-200 bg-slate-50/80 p-5">
              <h3 className="mb-3 flex items-center gap-2 text-[15px] font-extrabold uppercase tracking-wide text-[#111827]">
                <Sparkles className="h-4 w-4 text-[#FF6000]" />
                Öne Çıkan Bilgiler ve Hızlı Özet
              </h3>
              <ul className="space-y-2">
                {article.tldr.map((item, idx) => (
                  <li
                    key={idx}
                    className="flex items-start gap-2.5 text-[15px] leading-relaxed text-[#374151]"
                  >
                    <CheckCircle2 className="mt-0.5 h-4 w-4 shrink-0 text-[#FF6000]" />
                    <span>{item}</span>
                  </li>
                ))}
              </ul>
            </div>
          )}

          {/* 1) Giriş + İlk Görsel (eager) */}
          <div className="grid grid-cols-1 items-start gap-8 lg:grid-cols-12">
            <div className="space-y-4 lg:col-span-7">
              {article.introParagraphs.map((para, idx) => (
                <ParagraphBlock key={idx} para={para} />
              ))}
            </div>
            <figure className="overflow-hidden rounded-xl border border-gray-200 bg-gray-50 lg:col-span-5">
              <img
                src={article.heroImage.url}
                alt={article.heroImage.alt}
                width={article.heroImage.width}
                height={article.heroImage.height}
                className="h-auto w-full object-cover"
              />
              {article.heroImage.caption && (
                <figcaption className="border-t border-gray-100 bg-white px-4 py-2.5 text-[13px] font-medium text-[#4B5563]">
                  {article.heroImage.caption}
                </figcaption>
              )}
            </figure>
          </div>

          {/* 2) İçindekiler */}
          <nav
            aria-label="İçindekiler"
            className="rounded-xl border border-orange-100 bg-orange-50/45 p-5 sm:p-6"
          >
            <h3 className="mb-3 text-[16px] font-extrabold uppercase tracking-wide text-[#111827]">
              İçindekiler
            </h3>
            <ol className="grid grid-cols-1 gap-2 sm:grid-cols-2 lg:grid-cols-3">
              {article.sections.map((sec, idx) => (
                <li key={sec.id}>
                  <a
                    href={`#${sec.id}`}
                    className="flex items-center gap-1.5 text-[15px] font-semibold text-[#374151] transition hover:text-[#FF6000]"
                  >
                    <ChevronRight className="h-4 w-4 shrink-0 text-[#FF6000]" />
                    <span>
                      {idx + 1}. {sec.heading}
                    </span>
                  </a>
                </li>
              ))}
              {article.comparisonTable && article.comparisonTable.rows.length > 0 && (
                <li>
                  <a
                    href="#karsilastirma-tablosu"
                    className="flex items-center gap-1.5 text-[15px] font-semibold text-[#374151] transition hover:text-[#FF6000]"
                  >
                    <ChevronRight className="h-4 w-4 shrink-0 text-[#FF6000]" />
                    <span>
                      {article.sections.length + 1}. {article.comparisonTable.heading}
                    </span>
                  </a>
                </li>
              )}
              <li>
                <a
                  href="#sss"
                  className="flex items-center gap-1.5 text-[15px] font-semibold text-[#374151] transition hover:text-[#FF6000]"
                >
                  <ChevronRight className="h-4 w-4 shrink-0 text-[#FF6000]" />
                  <span>
                    {article.sections.length + (article.comparisonTable?.rows.length ? 2 : 1)}. Sık Sorulan Sorular
                  </span>
                </a>
              </li>
            </ol>
          </nav>

          {/* 3) Ana H2 Bölümleri */}
          {article.sections.map((sec) => (
            <section
              key={sec.id}
              id={sec.id}
              className="scroll-mt-28 space-y-5 border-t border-gray-100 pt-8"
            >
              <h2 className="text-[21px] font-extrabold tracking-[-0.015em] text-[#111827] sm:text-[25px]">
                {sec.heading}
              </h2>

              {sec.paragraphs && sec.paragraphs.length > 0 && (
                <div className="space-y-4">
                  {sec.paragraphs.map((para, pIdx) => (
                    <ParagraphBlock key={pIdx} para={para} />
                  ))}
                </div>
              )}

              {sec.bullets && sec.bullets.length > 0 && (
                <ul className="grid grid-cols-1 gap-3 sm:grid-cols-2">
                  {sec.bullets.map((b, bIdx) => (
                    <li
                      key={bIdx}
                      className="flex items-start gap-2.5 rounded-xl border border-gray-100 bg-[#F9FAFB] p-3.5 text-[15px] leading-relaxed text-[#374151]"
                    >
                      <CheckCircle2 className="mt-0.5 h-4 w-4 shrink-0 text-[#FF6000]" />
                      <span>{b}</span>
                    </li>
                  ))}
                </ul>
              )}

              {sec.image && (
                <figure className="overflow-hidden rounded-xl border border-gray-200 bg-gray-50">
                  <img
                    src={sec.image.url}
                    alt={sec.image.alt}
                    width={sec.image.width}
                    height={sec.image.height}
                    loading="lazy"
                    className="h-auto w-full object-cover"
                  />
                  {sec.image.caption && (
                    <figcaption className="border-t border-gray-100 bg-white px-4 py-2.5 text-[13px] font-medium text-[#4B5563]">
                      {sec.image.caption}
                    </figcaption>
                  )}
                </figure>
              )}

              {/* Öne Çıkan Gerçek Ürün Kartları */}
              {sec.productPicks && sec.productPicks.length > 0 && (
                <div className="grid grid-cols-1 gap-5 pt-2 md:grid-cols-2">
                  {sec.productPicks.map((pick) => {
                    const realProduct = productBySlug.get(pick.slug);
                    const imgSrc = realProduct?.image || "";
                    const imgAlt = realProduct?.name || pick.title;
                    return (
                      <div
                        key={pick.slug}
                        className="flex flex-col gap-4 rounded-xl border border-[#E5E7EB] bg-[#F9FAFB] p-4 transition hover:border-[#FF6000]/50 sm:flex-row"
                      >
                        {imgSrc && (
                          <Link
                            href={`/urun/${pick.slug}`}
                            className="shrink-0 self-center overflow-hidden rounded-lg border border-gray-200 bg-white sm:self-start"
                          >
                            <img
                              src={imgSrc}
                              alt={imgAlt}
                              width={120}
                              height={213}
                              loading="lazy"
                              className="h-[190px] w-[108px] object-contain"
                            />
                          </Link>
                        )}
                        <div className="flex flex-1 flex-col justify-between space-y-2.5">
                          <div>
                            <h3 className="text-[17px] font-bold leading-snug text-[#111827]">
                              <Link
                                href={`/urun/${pick.slug}`}
                                className="transition hover:text-[#FF6000]"
                              >
                                {pick.title}
                              </Link>
                            </h3>
                            <p className="mt-1.5 text-[14.5px] leading-relaxed text-[#4B5563]">
                              {pick.summary}
                            </p>
                            <ul className="mt-2 space-y-1">
                              {pick.highlights.map((hl, hi) => (
                                <li
                                  key={hi}
                                  className="flex items-start gap-1.5 text-[13.5px] text-[#374151]"
                                >
                                  <span className="mt-1.5 h-1.5 w-1.5 shrink-0 rounded-full bg-[#FF6000]" />
                                  <span>{hl}</span>
                                </li>
                              ))}
                            </ul>
                          </div>
                          <div>
                            <Link
                              href={`/urun/${pick.slug}`}
                              className="inline-flex items-center gap-1 text-[14px] font-bold text-[#FF6000] hover:underline"
                            >
                              Güncel fiyat ve teknik detaylar
                              <ChevronRight className="h-4 w-4" />
                            </Link>
                          </div>
                        </div>
                      </div>
                    );
                  })}
                </div>
              )}
            </section>
          ))}

          {/* 3.5) Karşılaştırma Tablosu */}
          {article.comparisonTable && article.comparisonTable.rows.length > 0 && (
            <section
              id="karsilastirma-tablosu"
              className="scroll-mt-28 space-y-4 border-t border-gray-100 pt-8"
            >
              <h2 className="text-[21px] font-extrabold tracking-[-0.015em] text-[#111827] sm:text-[25px]">
                {article.comparisonTable.heading}
              </h2>
              {article.comparisonTable.description && (
                <p className="text-[15.5px] leading-relaxed text-[#4B5563]">
                  {article.comparisonTable.description}
                </p>
              )}
              <div className="overflow-x-auto rounded-xl border border-gray-200">
                <table className="w-full min-w-[640px] border-collapse text-left text-[14.5px]">
                  <thead className="bg-[#111827] text-white">
                    <tr>
                      {article.comparisonTable.columns.map((col, ci) => (
                        <th
                          key={ci}
                          scope="col"
                          className="px-4 py-3.5 font-bold whitespace-nowrap"
                        >
                          {col}
                        </th>
                      ))}
                    </tr>
                  </thead>
                  <tbody className="divide-y divide-gray-200 bg-white">
                    {article.comparisonTable.rows.map((row, ri) => (
                      <tr
                        key={ri}
                        className={ri % 2 === 1 ? "bg-[#F9FAFB]" : "bg-white"}
                      >
                        {row.map((cell, ci) => (
                          <td
                            key={ci}
                            className={`px-4 py-3.5 align-top leading-relaxed ${
                              ci === 0
                                ? "font-bold text-[#111827]"
                                : "text-[#374151]"
                            }`}
                          >
                            {cell}
                          </td>
                        ))}
                      </tr>
                    ))}
                  </tbody>
                </table>
              </div>
            </section>
          )}

          {/* 4) Ek Görseller (varsa bölüm dışı kalanlar) */}
          {(() => {
            const usedUrls = new Set<string>([article.heroImage.url]);
            article.sections.forEach((s) => {
              if (s.image) usedUrls.add(s.image.url);
            });
            const extraImages = article.images.filter((im) => !usedUrls.has(im.url));
            if (extraImages.length === 0) return null;
            return (
              <section className="space-y-4 border-t border-gray-100 pt-8">
                <h2 className="text-[20px] font-extrabold text-[#111827]">
                  Görsel Karşılaştırma ve Kullanım Sahneleri
                </h2>
                <div className="grid grid-cols-1 gap-5 md:grid-cols-2">
                  {extraImages.map((im) => (
                    <figure
                      key={im.url}
                      className="overflow-hidden rounded-xl border border-gray-200 bg-gray-50"
                    >
                      <img
                        src={im.url}
                        alt={im.alt}
                        width={im.width}
                        height={im.height}
                        loading="lazy"
                        className="h-auto w-full object-cover"
                      />
                      {im.caption && (
                        <figcaption className="border-t border-gray-100 bg-white px-4 py-2.5 text-[13px] font-medium text-[#4B5563]">
                          {im.caption}
                        </figcaption>
                      )}
                    </figure>
                  ))}
                </div>
              </section>
            );
          })()}

          {/* 5) Sık Sorulan Sorular */}
          <section
            id="sss"
            className="scroll-mt-28 space-y-4 border-t border-gray-100 pt-8"
          >
            <div className="flex items-center gap-2">
              <HelpCircle className="h-6 w-6 text-[#FF6000]" />
              <h2 className="text-[21px] font-extrabold text-[#111827] sm:text-[25px]">
                Sık Sorulan Sorular
              </h2>
            </div>
            <div className="grid grid-cols-1 gap-4 md:grid-cols-2">
              {article.faqs.map((faq, fIdx) => (
                <div
                  key={fIdx}
                  className="rounded-xl border border-gray-200 bg-[#F9FAFB] p-5"
                >
                  <h3 className="text-[16px] font-bold text-[#111827]">
                    {faq.question}
                  </h3>
                  <p className="mt-2 text-[14.5px] leading-relaxed text-[#4B5563]">
                    {faq.answer}
                  </p>
                </div>
              ))}
            </div>
          </section>

          {/* 6) Kapanış & Güven CTA */}
          <section className="rounded-2xl bg-[#111827] p-6 text-white sm:p-8">
            <div className="grid grid-cols-1 items-center gap-6 lg:grid-cols-12">
              <div className="space-y-3 lg:col-span-8">
                <div className="inline-flex items-center gap-1.5 rounded-full bg-[#FF6000]/20 px-3 py-1 text-[13px] font-bold text-[#FF8A40]">
                  <Sparkles className="h-3.5 w-3.5" />
                  Novassistek Güvencesi
                </div>
                <h2 className="text-[22px] font-extrabold text-white sm:text-[26px]">
                  {article.closing.heading}
                </h2>
                <div className="space-y-2.5 text-[15.5px] leading-relaxed text-gray-200">
                  {article.closing.paragraphs.map((para, pIdx) => {
                    if (typeof para === "string") {
                      return <p key={pIdx}>{para}</p>;
                    }
                    return (
                      <p key={pIdx}>
                        {para.segments
                          ? para.segments.map((seg, si) =>
                              seg.href ? (
                                <Link
                                  key={si}
                                  href={seg.href}
                                  className="font-semibold text-[#FF8A40] underline underline-offset-4 hover:text-white"
                                >
                                  {seg.text}
                                </Link>
                              ) : (
                                <React.Fragment key={si}>{seg.text}</React.Fragment>
                              )
                            )
                          : para.text}
                      </p>
                    );
                  })}
                </div>
                <div className="flex flex-wrap gap-3 pt-2 text-[13.5px] font-semibold text-gray-200">
                  <span className="inline-flex items-center gap-1.5">
                    <Truck className="h-4 w-4 text-[#FF6000]" /> Aynı Gün Hızlı & Ücretsiz Kargo
                  </span>
                  <span className="inline-flex items-center gap-1.5">
                    <ShieldCheck className="h-4 w-4 text-[#FF6000]" /> Kapıda Nakit / Kartla Ödeme
                  </span>
                  <span className="inline-flex items-center gap-1.5">
                    <Award className="h-4 w-4 text-[#FF6000]" /> 2 Yıl Resmi Garanti
                  </span>
                </div>
              </div>
              <div className="flex flex-col gap-3 lg:col-span-4">
                <Link
                  href={article.closing.ctaPrimaryHref}
                  className="inline-flex items-center justify-center rounded-xl bg-[#FF6000] px-5 py-3.5 text-center text-[15px] font-extrabold text-white transition hover:bg-[#e55600]"
                >
                  {article.closing.ctaPrimaryLabel}
                </Link>
                <Link
                  href={article.closing.ctaSecondaryHref}
                  className="inline-flex items-center justify-center rounded-xl border border-white/25 bg-white/10 px-5 py-3 text-center text-[14.5px] font-bold text-white transition hover:bg-white/20"
                >
                  {article.closing.ctaSecondaryLabel}
                </Link>
              </div>
            </div>
          </section>
        </div>
      </article>
    </section>
  );
}
