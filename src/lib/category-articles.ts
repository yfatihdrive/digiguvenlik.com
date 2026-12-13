import fs from "fs";
import path from "path";

export interface CategoryArticleImage {
  url: string;
  alt: string;
  caption?: string;
  width: number;
  height: number;
}

export type CategoryArticleParagraph =
  | string
  | {
      text?: string;
      segments?: Array<{
        text: string;
        href?: string;
      }>;
    };

export interface CategoryArticleComparisonTable {
  heading: string;
  description?: string;
  columns: string[];
  rows: string[][];
}

export interface CategoryKnowledgeCard {
  id: string;
  group: string;
  badge: string;
  title: string;
  content: string;
  relatedLink?: {
    label: string;
    href: string;
  };
}

export interface CategoryArticleProductPick {
  slug: string;
  title: string;
  summary: string;
  highlights: string[];
}

export interface CategoryArticleSection {
  id: string;
  heading: string;
  paragraphs?: CategoryArticleParagraph[];
  bullets?: string[];
  image?: CategoryArticleImage;
  productPicks?: CategoryArticleProductPick[];
}

export interface CategoryArticleFaq {
  question: string;
  answer: string;
}

export interface CategoryArticleLink {
  label: string;
  href: string;
  type: "product" | "category" | "blog" | "legal";
}

export interface CategoryArticle {
  slug: string;
  primaryKeyword: string;
  secondaryKeywords: string[];
  seoTitle: string;
  metaDescription: string;
  h1: string;
  ogImage: string;
  ogImageAlt: string;
  updatedAt: string;
  introParagraphs: CategoryArticleParagraph[];
  heroImage: CategoryArticleImage;
  sections: CategoryArticleSection[];
  faqs: CategoryArticleFaq[];
  closing: {
    heading: string;
    paragraphs: CategoryArticleParagraph[];
    ctaPrimaryLabel: string;
    ctaPrimaryHref: string;
    ctaSecondaryLabel: string;
    ctaSecondaryHref: string;
  };
  internalLinks: CategoryArticleLink[];
  images: CategoryArticleImage[];
  summary?: string;
  tldr?: string[];
  comparisonTable?: CategoryArticleComparisonTable;
  knowledgeCards?: CategoryKnowledgeCard[];
}

const CATEGORIES_CONTENT_DIR = path.join(process.cwd(), "content", "categories");

export function getCategoryArticle(slug: string): CategoryArticle | null {
  try {
    const safeSlug = path.basename(slug);
    const filePath = path.join(CATEGORIES_CONTENT_DIR, `${safeSlug}.json`);
    if (!fs.existsSync(filePath)) {
      return null;
    }
    const raw = fs.readFileSync(filePath, "utf-8");
    return JSON.parse(raw) as CategoryArticle;
  } catch {
    return null;
  }
}

export function getAllCategoryArticles(): CategoryArticle[] {
  try {
    if (!fs.existsSync(CATEGORIES_CONTENT_DIR)) {
      return [];
    }
    const files = fs
      .readdirSync(CATEGORIES_CONTENT_DIR)
      .filter((f) => f.endsWith(".json"));
    const items: CategoryArticle[] = [];
    for (const file of files) {
      const raw = fs.readFileSync(path.join(CATEGORIES_CONTENT_DIR, file), "utf-8");
      items.push(JSON.parse(raw) as CategoryArticle);
    }
    return items;
  } catch {
    return [];
  }
}
