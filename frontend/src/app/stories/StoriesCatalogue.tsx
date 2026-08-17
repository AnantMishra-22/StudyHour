"use client";

import React, { useState, useEffect, Suspense } from "react";
import { useSearchParams, useRouter, usePathname } from "next/navigation";
import { Container } from "@/components/ui/Container";
import { Section } from "@/components/ui/Section";
import { Typography } from "@/components/ui/Typography";
import { Eyebrow } from "@/components/storyhour/Editorial";
import { Search, X } from "lucide-react";
import { StoryCard } from "@/components/storyhour/StoryCard";
import { FeaturedStoryCard } from "@/components/storyhour/FeaturedStoryCard";
import { Button } from "@/components/ui/Button";

interface Edition {
  id: string;
  language: string;
  languageCode: string;
  price?: { amount: number | null; currency: string | null };
}

interface Story {
  id: string;
  title: string;
  subtitle?: string | null;
  category: string;
  editions: Edition[];
}

function CatalogueInner({ initialStories }: { initialStories: Story[] }) {
  const router = useRouter();
  const pathname = usePathname();
  const searchParams = useSearchParams();
  
  const [searchQuery, setSearchQuery] = useState("");
  
  const activeLang = searchParams.get("language") || "all";

  // Filter function
  const filteredStories = initialStories.filter((story) => {
    // Search match
    const searchLower = searchQuery.toLowerCase();
    const matchesSearch = 
      !searchQuery || 
      story.title.toLowerCase().includes(searchLower) ||
      (story.subtitle && story.subtitle.toLowerCase().includes(searchLower)) ||
      story.category.toLowerCase().includes(searchLower) ||
      story.editions.some(e => e.language.toLowerCase().includes(searchLower));

    // Language match
    const matchesLang = 
      activeLang === "all" || 
      story.editions.some(e => e.languageCode === activeLang);

    return matchesSearch && matchesLang;
  });

  const setLanguage = (langCode: string) => {
    const params = new URLSearchParams(searchParams);
    if (langCode === "all") {
      params.delete("language");
    } else {
      params.set("language", langCode);
    }
    router.push(`${pathname}?${params.toString()}`);
  };

  const clearFilters = () => {
    setSearchQuery("");
    setLanguage("all");
  };

  const getPriceDisplay = (editions: Edition[]) => {
    const prices = editions
      .map(e => e.price?.amount)
      .filter((amount): amount is number => amount !== null && amount !== undefined);
      
    if (prices.length === 0) return undefined;
    const minPrice = Math.min(...prices);
    // Currency is assumed USD based on data
    return `From $${minPrice.toFixed(2)} USD`;
  };

  const getPrimaryImage = (storyId: string) => {
    if (storyId === "ramayana") return "source-archive/images/WhatsApp-Image-2026-01-19-at-17.28.53.jpeg";
    if (storyId === "indian-independence") return "source-archive/images/WhatsApp-Image-2026-01-19-at-17.23.30.jpeg";
    if (storyId === "taathamma-kathalu") return "source-archive/products/SamthaluClosingCover-scaled.jpg";
    return "source-archive/images/WhatsApp-Image-2026-01-19-at-17.28.53.jpeg";
  };

  return (
    <>
      <Section padding="lg" className="border-b border-border/50">
        <Container>
          <div className="max-w-3xl mb-12">
            <Eyebrow number="01">STORIES</Eyebrow>
            <Typography variant="display" className="mb-6">
              Stories to hear, share and remember.
            </Typography>
            <Typography variant="large" className="text-muted max-w-xl">
              Discover stories drawn from mythology, history and tradition. Carefully preserved and passed down through generations.
            </Typography>
          </div>

          <div className="flex flex-col md:flex-row gap-8 items-start md:items-center justify-between mt-16 pt-8 border-t border-border/40">
            
            <div className="flex overflow-x-auto pb-2 md:pb-0 gap-8 w-full md:w-auto scrollbar-hide">
              <button 
                onClick={() => setLanguage("all")}
                className={`text-sm tracking-widest uppercase transition-colors whitespace-nowrap border-b-2 pb-1 ${activeLang === "all" ? "border-vermilion text-vermilion font-semibold" : "border-transparent text-muted hover:text-foreground"}`}
              >
                All
              </button>
              <button 
                onClick={() => setLanguage("en")}
                className={`text-sm tracking-widest uppercase transition-colors whitespace-nowrap border-b-2 pb-1 ${activeLang === "en" ? "border-vermilion text-vermilion font-semibold" : "border-transparent text-muted hover:text-foreground"}`}
              >
                English
              </button>
              <button 
                onClick={() => setLanguage("hi")}
                className={`text-sm tracking-widest transition-colors whitespace-nowrap font-hindi border-b-2 pb-1 ${activeLang === "hi" ? "border-vermilion text-vermilion font-semibold" : "border-transparent text-muted hover:text-foreground"}`}
              >
                हिन्दी
              </button>
              <button 
                onClick={() => setLanguage("te")}
                className={`text-sm tracking-widest transition-colors whitespace-nowrap font-telugu border-b-2 pb-1 ${activeLang === "te" ? "border-vermilion text-vermilion font-semibold" : "border-transparent text-muted hover:text-foreground"}`}
              >
                తెలుగు
              </button>
            </div>

            <div className="relative w-full md:w-64 shrink-0">
              <Search className="absolute left-3 top-1/2 -translate-y-1/2 h-4 w-4 text-muted" />
              <input 
                type="text" 
                placeholder="Search stories"
                value={searchQuery}
                onChange={(e) => setSearchQuery(e.target.value)}
                className="w-full pl-10 pr-4 py-2 bg-surface border border-border/50 rounded-md text-sm focus:outline-none focus:ring-1 focus:ring-vermilion transition-shadow placeholder:text-muted/70"
                aria-label="Search stories"
              />
              {searchQuery && (
                <button 
                  onClick={() => setSearchQuery("")}
                  className="absolute right-3 top-1/2 -translate-y-1/2 text-muted hover:text-foreground"
                  aria-label="Clear search"
                >
                  <X className="h-4 w-4" />
                </button>
              )}
            </div>

          </div>
        </Container>
      </Section>

      <Section padding="lg" background="light" className="min-h-[50vh]">
        <Container>
          <div className="mb-10">
            <Typography variant="small" className="text-muted tracking-widest uppercase font-medium">
              {filteredStories.length} {filteredStories.length === 1 ? 'Story' : 'Stories'}
            </Typography>
          </div>

          {filteredStories.length === 0 ? (
            <div className="py-24 text-center max-w-md mx-auto">
              <Typography variant="h3" className="mb-4">No stories found</Typography>
              <Typography variant="body" className="text-muted mb-8">
                We couldn't find any stories matching your current filters in this language yet.
              </Typography>
              <Button onClick={clearFilters} variant="outline">
                Clear filters
              </Button>
            </div>
          ) : (
            <div className="grid grid-cols-1 md:grid-cols-2 lg:grid-cols-3 gap-12">
              {filteredStories.map((story, index) => {
                // If it's the first item and we're showing all or not heavily filtered, 
                // we might want it featured, but the user requested a specific grid:
                // "Ramayana: large featured story, Indian Independence: standard, Taathamma: standard"
                // OR "a balanced three-column editorial grid if that looks cleaner."
                // Given standard grid is 3 cols, a featured card spans 2 cols if possible, 
                // but let's just stick to standard StoryCards in a clean 3-col grid for now to avoid awkward gaps.
                
                return (
                  <StoryCard
                    key={story.id}
                    id={story.id}
                    title={story.title}
                    subtitle={story.subtitle || undefined}
                    coverImage={getPrimaryImage(story.id)}
                    editions={story.editions}
                    priceDisplay={getPriceDisplay(story.editions)}
                  />
                );
              })}
            </div>
          )}
        </Container>
      </Section>
    </>
  );
}

export default function StoriesCatalogue({ initialStories }: { initialStories: Story[] }) {
  return (
    <Suspense fallback={<div className="h-96 w-full flex items-center justify-center">Loading catalogue...</div>}>
      <CatalogueInner initialStories={initialStories} />
    </Suspense>
  );
}
