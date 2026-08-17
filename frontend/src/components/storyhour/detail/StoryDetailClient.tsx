"use client";

import React, { useState, useEffect } from "react";
import Image from "next/image";
import Link from "next/link";
import { useRouter, useSearchParams, usePathname } from "next/navigation";
import { Container } from "@/components/ui/Container";
import { Section } from "@/components/ui/Section";
import { Typography } from "@/components/ui/Typography";
import { Button } from "@/components/ui/Button";
import { Play } from "lucide-react";
import { StoryCard } from "@/components/storyhour/StoryCard";

interface Edition {
  id: string;
  language: string;
  languageCode: string;
  format: string;
  title: string;
  sourceDescription: string;
  price: { amount: number | null; currency: string | null };
  cta: string;
  primaryImageUrl: string;
}

interface Story {
  id: string;
  slug: string;
  title: string;
  subtitle: string | null;
  description: string;
  category: string;
  editions: Edition[];
  relatedPerformanceIds: string[];
}

interface Trailer {
  id: string;
  youtubeId: string;
  title: string;
  languageCode: string;
  thumbnailUrl: string;
  embedUrl?: string;
}

interface Performance {
  id: string;
  slug: string;
  title: string;
  description: string;
}

interface StoryDetailClientProps {
  story: Story;
  trailers: Trailer[];
  performance: Performance | null;
  moreStories: Story[];
}

export function StoryDetailClient({ story, trailers, performance, moreStories }: StoryDetailClientProps) {
  const router = useRouter();
  const pathname = usePathname();
  const searchParams = useSearchParams();

  // Determine initial language from query param or fallback to first edition's language (usually English)
  const queryLang = searchParams.get("language");
  const defaultEdition = story.editions.find(e => e.languageCode === "en") || story.editions[0];
  
  const [selectedLang, setSelectedLang] = useState<string>(
    queryLang && story.editions.some(e => e.languageCode === queryLang) 
      ? queryLang 
      : defaultEdition.languageCode
  );

  // Sync state with URL changes (e.g. back button)
  useEffect(() => {
    if (queryLang && story.editions.some(e => e.languageCode === queryLang) && queryLang !== selectedLang) {
      setSelectedLang(queryLang);
    }
  }, [queryLang, story.editions, selectedLang]);

  const handleLanguageChange = (langCode: string) => {
    setSelectedLang(langCode);
    const params = new URLSearchParams(searchParams.toString());
    params.set("language", langCode);
    router.replace(`${pathname}?${params.toString()}`, { scroll: false });
  };

  const selectedEdition = story.editions.find(e => e.languageCode === selectedLang) || defaultEdition;
  const selectedTrailer = trailers.find(t => t.languageCode === selectedLang);

  const [previewOpen, setPreviewOpen] = useState(false);

  // Fallback map for local image paths instead of external WP URLs
  const getLocalImage = (url: string) => {
    if (url.includes("17.28.53")) return "/source-archive/images/WhatsApp-Image-2026-01-19-at-17.28.53.jpeg";
    if (url.includes("17.30.26")) return "/source-archive/images/WhatsApp-Image-2026-01-19-at-17.30.26.jpeg"; // Hindi cover
    if (url.includes("17.28.56")) return "/source-archive/images/WhatsApp-Image-2026-01-19-at-17.28.56.jpeg"; // Telugu cover
    if (url.includes("17.23.30")) return "/source-archive/images/WhatsApp-Image-2026-01-19-at-17.23.30.jpeg"; // Independence English
    if (url.includes("17.23.33")) return "/source-archive/images/WhatsApp-Image-2026-01-19-at-17.23.33.jpeg"; // Independence Hindi
    if (url.includes("SamthaluClosingCover")) return "/source-archive/products/SamthaluClosingCover-scaled.jpg"; // Taathamma
    // Fallback
    return "/source-archive/images/WhatsApp-Image-2026-01-19-at-17.28.53.jpeg";
  };

  const localImageUrl = getLocalImage(selectedEdition.primaryImageUrl);

  return (
    <>
      <Section padding="lg" background="light" className="border-b border-border/50 pt-8 md:pt-16">
        <Container>
          {/* Breadcrumb */}
          <div className="mb-8 md:mb-12">
            <nav className="flex items-center text-sm font-medium text-muted gap-2">
              <Link href="/stories" className="hover:text-foreground transition-colors">Stories</Link>
              <span>/</span>
              <span className="text-foreground">{story.title}</span>
            </nav>
          </div>

          <div className="grid grid-cols-1 lg:grid-cols-12 gap-12 lg:gap-20 items-start">
            {/* LEFT: ARTWORK */}
            <div className="lg:col-span-5 relative w-full aspect-square rounded-lg overflow-hidden bg-surface shadow-sm">
              <Image 
                src={localImageUrl}
                alt={`Cover for ${selectedEdition.title}`}
                fill
                className="object-cover transition-opacity duration-500"
                priority
              />
            </div>

            {/* RIGHT: METADATA & ACTIONS */}
            <div className="lg:col-span-7 flex flex-col justify-center min-h-full">
              <div className="mb-6">
                <Typography variant="label" className="text-vermilion tracking-widest block mb-4 uppercase">
                  {story.category}
                </Typography>
                <Typography variant="display" className="mb-2">
                  {story.title}
                </Typography>
                {story.subtitle && (
                  <Typography variant="h3" className="text-muted font-normal">
                    {story.subtitle}
                  </Typography>
                )}
              </div>

              <div className="mb-8">
                <span className="inline-block border border-border/60 text-muted px-3 py-1 rounded-full text-xs font-semibold tracking-wider uppercase mb-6 bg-white/50">
                  {selectedEdition.format}
                </span>
                
                {story.editions.length > 1 && (
                  <div className="mb-4">
                    <Typography variant="small" className="text-muted font-medium mb-3 block uppercase tracking-wider">
                      Available in:
                    </Typography>
                    <div className="flex flex-wrap gap-6 border-b border-border/30 pb-4">
                      {story.editions.map((edition) => (
                        <button
                          key={edition.id}
                          onClick={() => handleLanguageChange(edition.languageCode)}
                          className={`text-base tracking-wide transition-all pb-1 border-b-2 ${
                            edition.languageCode === "hi" ? "font-hindi" : 
                            edition.languageCode === "te" ? "font-telugu" : "font-sans"
                          } ${
                            selectedLang === edition.languageCode
                              ? "border-vermilion text-vermilion font-semibold"
                              : "border-transparent text-muted hover:text-foreground"
                          }`}
                          aria-pressed={selectedLang === edition.languageCode}
                        >
                          {edition.language}
                        </button>
                      ))}
                    </div>
                  </div>
                )}
              </div>

              <div className="mb-10">
                {selectedEdition.price.amount !== null ? (
                  <Typography variant="h2" className="font-sans font-medium">
                    ${selectedEdition.price.amount} {selectedEdition.price.currency}
                  </Typography>
                ) : (
                  <Typography variant="h3" className="text-muted">Price unavailable</Typography>
                )}
              </div>

              <div className="flex flex-col sm:flex-row gap-4 mb-10">
                <Button size="lg" className="w-full sm:w-auto" disabled>
                  {selectedEdition.price.amount !== null ? "Buy Audiobook" : "Learn More"}
                </Button>
                {selectedTrailer && (
                  <Button variant="outline" size="lg" className="w-full sm:w-auto" onClick={() => {
                    const previewEl = document.getElementById('preview');
                    if (previewEl) {
                      previewEl.scrollIntoView({ behavior: 'smooth' });
                    }
                  }}>
                    Listen to Preview
                  </Button>
                )}
              </div>
              <Typography variant="small" className="text-muted/60 italic">
                * Purchasing is disabled in this development preview.
              </Typography>
            </div>
          </div>
        </Container>
      </Section>

      {/* ABOUT THIS STORY */}
      <Section padding="xl">
        <Container>
          <div className="max-w-3xl">
            <Typography variant="h2" className="mb-8">About this story</Typography>
            <div className="prose prose-lg text-muted">
              {/* Using the normalized description from the main story object or the edition source description? 
                  The prompt says: "Use only source-backed normalized description. If the source description is long: use a readable editorial text column. Maximum readable measure approximately: 60-75 characters per line."
                  The main story has a `description`, let's use that. */}
              <p className="max-w-[75ch] leading-relaxed text-[1.125rem]">
                {story.description}
              </p>
            </div>
          </div>
        </Container>
      </Section>

      {/* LISTEN TO PREVIEW */}
      {selectedTrailer && (
        <Section id="preview" padding="xl" background="light" className="border-t border-border/50">
          <Container>
            <Typography variant="h2" className="mb-8">Listen to a preview</Typography>
            
            <div className="max-w-4xl bg-surface border border-border/50 rounded-xl overflow-hidden shadow-sm">
              <div className="grid grid-cols-1 md:grid-cols-5">
                <div className="md:col-span-3 relative aspect-video bg-black flex items-center justify-center group cursor-pointer" onClick={() => setPreviewOpen(true)}>
                  {!previewOpen ? (
                    <>
                      <Image 
                        src={selectedTrailer.thumbnailUrl} 
                        alt="Video thumbnail"
                        fill
                        className="object-cover opacity-60 group-hover:opacity-80 transition-opacity"
                      />
                      <div className="relative z-10 w-16 h-16 bg-white/20 backdrop-blur-md rounded-full flex items-center justify-center group-hover:scale-110 group-hover:bg-vermilion transition-all">
                        <Play className="w-6 h-6 text-white ml-1" fill="currentColor" />
                      </div>
                    </>
                  ) : (
                    <iframe 
                      width="100%" 
                      height="100%" 
                      src={`${selectedTrailer.embedUrl}?autoplay=1`} 
                      title="YouTube video player" 
                      frameBorder="0" 
                      allow="accelerometer; autoplay; clipboard-write; encrypted-media; gyroscope; picture-in-picture" 
                      allowFullScreen
                      className="absolute inset-0 w-full h-full"
                    ></iframe>
                  )}
                </div>
                <div className="md:col-span-2 p-8 flex flex-col justify-center">
                  <span className="text-xs font-bold tracking-widest text-vermilion uppercase mb-3">Audiobook Preview</span>
                  <Typography variant="h3" className="mb-2">
                    {selectedTrailer.title}
                  </Typography>
                  <Typography variant="body" className="text-muted">
                    Language: <span className="font-medium text-foreground">{selectedTrailer.languageCode === "hi" ? "हिन्दी" : selectedTrailer.languageCode === "te" ? "తెలుగు" : "English"}</span>
                  </Typography>
                </div>
              </div>
            </div>
          </Container>
        </Section>
      )}

      {/* AVAILABLE LANGUAGES / EDITIONS */}
      {story.editions.length > 1 && (
        <Section padding="xl" className="border-t border-border/50">
          <Container>
            <Typography variant="h2" className="mb-8">Available editions</Typography>
            <div className="grid grid-cols-1 md:grid-cols-2 lg:grid-cols-3 gap-6">
              {story.editions.map((edition) => (
                <div key={edition.id} className="border border-border/50 rounded-lg p-6 bg-surface">
                  <Typography variant="h3" className="mb-1">{edition.language}</Typography>
                  <Typography variant="small" className="text-muted mb-4 block uppercase tracking-wider">{edition.format}</Typography>
                  <div className="flex items-end justify-between mt-6">
                    {edition.price.amount !== null ? (
                      <span className="font-semibold text-lg">${edition.price.amount} {edition.price.currency}</span>
                    ) : (
                      <span className="text-muted">Unavailable</span>
                    )}
                    <button 
                      onClick={() => handleLanguageChange(edition.languageCode)}
                      className="text-vermilion text-sm font-semibold hover:underline"
                    >
                      Select Edition
                    </button>
                  </div>
                </div>
              ))}
            </div>
          </Container>
        </Section>
      )}

      {/* RELATED PERFORMANCE */}
      {performance && (
        <Section padding="none" className="bg-indigo text-white mt-8">
          <div className="grid grid-cols-1 lg:grid-cols-2">
            <div className="relative aspect-[4/3] lg:aspect-auto min-h-[50vh]">
              <Image 
                src="/source-archive/images/RAZ_8127-1-scaled.jpg"
                alt="Puppet Show Performance"
                fill
                className="object-cover"
              />
            </div>
            <div className="flex flex-col justify-center px-6 py-16 md:p-16 lg:p-24 xl:p-32">
              <span className="text-xs font-serif text-vermilion tracking-widest mb-4">THE STORY, BROUGHT TO THE STAGE</span>
              <Typography variant="h2" className="mb-6">{performance.title}</Typography>
              <Typography variant="large" className="text-white/80 mb-10 max-w-md">
                Experience the epic live. Traditional craftsmanship meets immersive storytelling in a culturally rich stage performance.
              </Typography>
              
              <div className="flex flex-wrap gap-4">
                <Button variant="primary" asChild>
                  <Link href="/performances">Explore the Puppet Show</Link>
                </Button>
                <Button variant="outline" className="border-white/30 text-white hover:bg-white/10" asChild>
                  <Link href="/watch">Watch Trailer</Link>
                </Button>
              </div>
            </div>
          </div>
        </Section>
      )}

      {/* MORE STORIES */}
      {moreStories && moreStories.length > 0 && (
        <Section padding="xl" background="light" className="border-t border-border/50">
          <Container>
            <Typography variant="h2" className="mb-12">More from StoryHour</Typography>
            <div className="grid grid-cols-1 md:grid-cols-3 gap-10">
              {moreStories.slice(0, 3).map((moreStory) => {
                // Determine image for related stories
                let image = "source-archive/images/WhatsApp-Image-2026-01-19-at-17.28.53.jpeg";
                if (moreStory.id === "indian-independence") image = "source-archive/images/WhatsApp-Image-2026-01-19-at-17.23.30.jpeg";
                if (moreStory.id === "taathamma-kathalu") image = "source-archive/products/SamthaluClosingCover-scaled.jpg";

                const getPriceDisplay = (editions: Edition[]) => {
                  const prices = editions
                    .map(e => e.price?.amount)
                    .filter((amount): amount is number => amount !== null && amount !== undefined);
                  if (prices.length === 0) return undefined;
                  const minPrice = Math.min(...prices);
                  return `From $${minPrice.toFixed(2)} USD`;
                };

                return (
                  <StoryCard 
                    key={moreStory.id}
                    id={moreStory.id}
                    title={moreStory.title}
                    subtitle={moreStory.subtitle || undefined}
                    coverImage={image}
                    editions={moreStory.editions}
                    priceDisplay={getPriceDisplay(moreStory.editions)}
                  />
                );
              })}
            </div>
          </Container>
        </Section>
      )}
    </>
  );
}
