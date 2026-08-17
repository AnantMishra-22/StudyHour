"use client";

import React, { useState, useEffect, useCallback, useRef } from "react";
import Image from "next/image";
import Link from "next/link";
import { useRouter, useSearchParams, usePathname } from "next/navigation";
import { Container } from "@/components/ui/Container";
import { Section } from "@/components/ui/Section";
import { Typography } from "@/components/ui/Typography";
import { Eyebrow } from "@/components/storyhour/Editorial";
import { Play, X, ArrowRight } from "lucide-react";
import { Button } from "@/components/ui/Button";

type MediaType = "all" | "audiobook" | "performance";

export default function WatchClient({ trailers, stories, performances }: any) {
  const router = useRouter();
  const pathname = usePathname();
  const searchParams = useSearchParams();

  // URL state sync
  const queryType = (searchParams.get("type") as MediaType) || "all";
  const queryLang = searchParams.get("language") || "all";

  const [typeFilter, setTypeFilter] = useState<MediaType>(queryType);
  const [langFilter, setLangFilter] = useState<string>(queryLang);
  
  // Modal state
  const [playingVideo, setPlayingVideo] = useState<any | null>(null);
  const modalRef = useRef<HTMLDivElement>(null);
  const closeButtonRef = useRef<HTMLButtonElement>(null);
  const previousFocusRef = useRef<HTMLElement | null>(null);

  // Sync state to URL without causing unneeded reloads
  useEffect(() => {
    if (queryType !== typeFilter) setTypeFilter(["all", "audiobook", "performance"].includes(queryType) ? queryType : "all");
    if (queryLang !== langFilter) setLangFilter(queryLang);
  }, [queryType, queryLang]);

  const updateFilters = (newType: MediaType, newLang: string) => {
    setTypeFilter(newType);
    setLangFilter(newLang);
    const params = new URLSearchParams();
    if (newType !== "all") params.set("type", newType);
    if (newLang !== "all") params.set("language", newLang);
    
    const queryString = params.toString();
    router.replace(`${pathname}${queryString ? `?${queryString}` : ""}`, { scroll: false });
  };

  const handleTypeChange = (newType: MediaType) => {
    updateFilters(newType, "all"); // Reset language when type changes
  };

  const handleLangChange = (newLang: string) => {
    updateFilters(typeFilter, newLang);
  };

  // Filter Data
  const audiobooks = trailers.filter((t: any) => t.contentType === "audiobook-preview");
  const performanceTrailers = trailers.filter((t: any) => t.contentType === "performance-trailer");

  // Determine what to show based on filters
  const showAudiobooks = typeFilter === "all" || typeFilter === "audiobook";
  const showPerformances = typeFilter === "all" || typeFilter === "performance";

  let filteredAudiobooks = audiobooks;
  let filteredPerformances = performanceTrailers;

  if (langFilter !== "all") {
    filteredAudiobooks = audiobooks.filter((t: any) => t.languageCode === langFilter);
    filteredPerformances = performanceTrailers.filter((t: any) => t.languageCode === langFilter);
  }

  // Derive languages dynamically based on current main type filter
  let activeTrailersForLangs = [];
  if (typeFilter === "audiobook") activeTrailersForLangs = audiobooks;
  else if (typeFilter === "performance") activeTrailersForLangs = performanceTrailers;
  else activeTrailersForLangs = trailers;

  const availableLanguages = Array.from(new Set(activeTrailersForLangs.map((t: any) => t.languageCode))) as string[];
  
  const getLanguageName = (code: string) => {
    if (code === "hi") return "हिन्दी";
    if (code === "te") return "తెలుగు";
    const found = trailers.find((t: any) => t.languageCode === code);
    return found ? found.language : code;
  };

  const isEmpty = (showAudiobooks && filteredAudiobooks.length === 0 && showPerformances && filteredPerformances.length === 0) || (!showAudiobooks && !showPerformances);

  // Modal Handlers
  const openModal = (video: any, triggerElement: HTMLElement) => {
    previousFocusRef.current = triggerElement;
    setPlayingVideo(video);
    document.body.style.overflow = "hidden"; // Prevent background scrolling
  };

  const closeModal = useCallback(() => {
    setPlayingVideo(null);
    document.body.style.overflow = "auto";
    if (previousFocusRef.current) {
      previousFocusRef.current.focus();
    }
  }, []);

  // Trap focus and handle Escape
  useEffect(() => {
    const handleKeyDown = (e: KeyboardEvent) => {
      if (!playingVideo) return;
      if (e.key === "Escape") {
        closeModal();
      }
      // Simple focus trap
      if (e.key === "Tab") {
        if (document.activeElement === closeButtonRef.current) {
          e.preventDefault();
          closeButtonRef.current?.focus(); // Force focus back to close button since it's the only tabbable element
        }
      }
    };

    window.addEventListener("keydown", handleKeyDown);
    return () => window.removeEventListener("keydown", handleKeyDown);
  }, [playingVideo, closeModal]);

  // Focus close button on mount
  useEffect(() => {
    if (playingVideo && closeButtonRef.current) {
      closeButtonRef.current.focus();
    }
  }, [playingVideo]);

  // Helper to render a card
  const renderCard = (trailer: any, index: number, isAudiobook: boolean) => {
    const entityTitle = isAudiobook 
      ? stories.find((s: any) => s.id === trailer.relatedStoryId)?.title?.toUpperCase() || "STORY"
      : performances.find((p: any) => p.id === trailer.relatedPerformanceId)?.title?.split(" (")[0].toUpperCase() || "PERFORMANCE";
    
    const entityLink = isAudiobook
      ? `/stories/${stories.find((s: any) => s.id === trailer.relatedStoryId)?.slug}`
      : `/performances/${performances.find((p: any) => p.id === trailer.relatedPerformanceId)?.slug}`;

    const linkText = isAudiobook ? "Explore Story" : "Explore Performance";
    const mediaTypeLabel = isAudiobook ? "Audiobook Preview" : "Performance Trailer";
    const langDisplay = trailer.languageCode === "hi" ? "हिन्दी" : trailer.languageCode === "te" ? "తెలుగు" : trailer.language;
    
    // Check if it's BSL
    const isBSL = trailer.language === "British Sign Language";

    return (
      <div key={trailer.id} className="flex flex-col">
        <button 
          className="relative w-full aspect-video bg-black rounded-xl overflow-hidden group cursor-pointer text-left focus:outline-none focus-visible:ring-2 focus-visible:ring-vermilion focus-visible:ring-offset-2"
          onClick={(e) => openModal(trailer, e.currentTarget)}
          aria-label={`Play ${trailer.title} ${mediaTypeLabel}`}
        >
          <Image 
            src={trailer.thumbnailUrl} 
            alt="" // Decorative, text is adjacent
            fill
            className="object-cover opacity-70 group-hover:opacity-90 transition-opacity"
          />
          <div className="absolute inset-0 flex items-center justify-center">
            <div className="w-14 h-14 bg-white/20 backdrop-blur-md rounded-full flex items-center justify-center group-hover:scale-110 group-hover:bg-vermilion transition-all shadow-lg">
              <Play className="w-6 h-6 text-white ml-1" fill="currentColor" />
            </div>
          </div>
        </button>
        
        <div className="mt-4 flex flex-col grow">
          <Typography variant="small" className="text-muted tracking-widest uppercase mb-1">
            {entityTitle}
          </Typography>
          <Typography variant="body" className="font-serif font-semibold text-lg leading-tight mb-2">
            {trailer.title}
          </Typography>
          <Typography variant="small" className="text-muted mb-4">
            <span className={trailer.languageCode === "hi" ? "font-hindi" : trailer.languageCode === "te" ? "font-telugu" : ""}>{langDisplay}</span> · {mediaTypeLabel}
          </Typography>
          
          <div className="mt-auto">
            <Link 
              href={entityLink} 
              className="inline-flex items-center text-sm font-medium text-vermilion hover:underline focus:outline-none focus-visible:ring-2 focus-visible:ring-vermilion rounded-sm"
            >
              {linkText} <ArrowRight className="w-4 h-4 ml-1" />
            </Link>
          </div>
        </div>
      </div>
    );
  };

  return (
    <>
      <Section padding="lg" background="light" className="border-b border-border/50 pt-12 md:pt-24">
        <Container>
          <div className="max-w-3xl mb-12">
            <Eyebrow number="03">WATCH & LISTEN</Eyebrow>
            <Typography variant="display" className="font-serif mb-6">
              Step inside the story.
            </Typography>
            <Typography variant="large" className="text-muted leading-relaxed">
              Discover verified audio previews and live performance trailers. 
              Immerse yourself in authentic cultural storytelling before you book or listen.
            </Typography>
          </div>

          {/* FILTERS */}
          <div className="flex flex-col gap-6 mb-12 md:mb-16">
            {/* Primary Type Filter */}
            <div className="flex flex-wrap gap-2 border-b border-border/40 pb-4">
              <button 
                onClick={() => handleTypeChange("all")}
                className={`px-5 py-2.5 rounded-full text-sm font-medium transition-colors ${typeFilter === "all" ? "bg-foreground text-background" : "bg-surface hover:bg-border/30 text-muted hover:text-foreground"}`}
                aria-pressed={typeFilter === "all"}
              >
                All Media
              </button>
              <button 
                onClick={() => handleTypeChange("audiobook")}
                className={`px-5 py-2.5 rounded-full text-sm font-medium transition-colors ${typeFilter === "audiobook" ? "bg-foreground text-background" : "bg-surface hover:bg-border/30 text-muted hover:text-foreground"}`}
                aria-pressed={typeFilter === "audiobook"}
              >
                Audiobook Previews
              </button>
              <button 
                onClick={() => handleTypeChange("performance")}
                className={`px-5 py-2.5 rounded-full text-sm font-medium transition-colors ${typeFilter === "performance" ? "bg-foreground text-background" : "bg-surface hover:bg-border/30 text-muted hover:text-foreground"}`}
                aria-pressed={typeFilter === "performance"}
              >
                Performance Trailers
              </button>
            </div>

            {/* Language Filter */}
            <div className="flex overflow-x-auto pb-2 scrollbar-hide -mx-4 px-4 md:mx-0 md:px-0">
              <div className="flex flex-nowrap gap-2 min-w-max">
                <button 
                  onClick={() => handleLangChange("all")}
                  className={`px-4 py-1.5 rounded-full text-xs font-semibold uppercase tracking-wider transition-colors border ${langFilter === "all" ? "bg-vermilion border-vermilion text-white" : "bg-transparent border-border/60 text-muted hover:text-foreground hover:border-border"}`}
                  aria-pressed={langFilter === "all"}
                >
                  All Languages
                </button>
                {availableLanguages.map(code => (
                  <button 
                    key={code}
                    onClick={() => handleLangChange(code)}
                    className={`px-4 py-1.5 rounded-full text-sm transition-colors border whitespace-nowrap ${langFilter === code ? "bg-vermilion border-vermilion text-white" : "bg-transparent border-border/60 text-muted hover:text-foreground hover:border-border"} ${code === "hi" ? "font-hindi" : code === "te" ? "font-telugu" : ""}`}
                    aria-pressed={langFilter === code}
                  >
                    {getLanguageName(code)}
                  </button>
                ))}
              </div>
            </div>
          </div>

          {/* CONTENT GRID */}
          {isEmpty ? (
            <div className="py-20 text-center bg-surface border border-border/40 rounded-xl">
              <Typography variant="h3" className="mb-4">No media found for this filter.</Typography>
              <Button variant="outline" onClick={() => updateFilters("all", "all")}>Clear filters</Button>
            </div>
          ) : (
            <div className="space-y-16">
              {/* Audiobooks Section */}
              {showAudiobooks && filteredAudiobooks.length > 0 && (
                <div>
                  <Typography variant="h3" className="font-serif mb-8 flex items-center gap-4">
                    Audiobook Previews
                    <span className="h-px bg-border/40 grow"></span>
                  </Typography>
                  <div className="grid grid-cols-1 sm:grid-cols-2 lg:grid-cols-3 gap-x-8 gap-y-12">
                    {filteredAudiobooks.map((trailer: any, i: number) => renderCard(trailer, i, true))}
                  </div>
                </div>
              )}

              {/* Performances Section */}
              {showPerformances && filteredPerformances.length > 0 && (
                <div>
                  <Typography variant="h3" className="font-serif mb-8 flex items-center gap-4">
                    Performance Trailers
                    <span className="h-px bg-border/40 grow"></span>
                  </Typography>
                  <div className="grid grid-cols-1 sm:grid-cols-2 lg:grid-cols-3 gap-x-8 gap-y-12">
                    {filteredPerformances.map((trailer: any, i: number) => renderCard(trailer, i, false))}
                  </div>
                </div>
              )}
            </div>
          )}
        </Container>
      </Section>

      {/* MODAL PLAYER */}
      {playingVideo && (
        <div 
          className="fixed inset-0 z-50 flex items-center justify-center p-4 sm:p-6 md:p-12 bg-black/90 backdrop-blur-sm"
          role="dialog"
          aria-modal="true"
          aria-labelledby="modal-title"
          ref={modalRef}
          onClick={(e) => {
            if (e.target === modalRef.current) closeModal();
          }}
        >
          <div className="relative w-full max-w-6xl bg-black rounded-xl overflow-hidden shadow-2xl flex flex-col max-h-full">
            {/* Header */}
            <div className="flex items-center justify-between p-4 bg-zinc-900 text-white shrink-0">
              <h2 id="modal-title" className="text-lg font-serif font-medium truncate pr-4">
                {playingVideo.title}
              </h2>
              <button 
                ref={closeButtonRef}
                onClick={closeModal}
                className="p-2 bg-white/10 hover:bg-vermilion rounded-full transition-colors focus:outline-none focus-visible:ring-2 focus-visible:ring-white shrink-0"
                aria-label="Close video player"
              >
                <X className="w-5 h-5" />
              </button>
            </div>
            
            {/* Video Container (16:9) */}
            <div className="relative w-full aspect-video bg-black shrink-0">
              <iframe 
                width="100%" height="100%" 
                src={`${playingVideo.embedUrl}?autoplay=1`} 
                title={`${playingVideo.title} video player`}
                frameBorder="0" 
                allow="accelerometer; autoplay; clipboard-write; encrypted-media; gyroscope; picture-in-picture" 
                allowFullScreen
                className="absolute inset-0 w-full h-full"
              ></iframe>
            </div>
          </div>
        </div>
      )}
    </>
  );
}
