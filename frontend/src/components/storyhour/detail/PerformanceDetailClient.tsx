"use client";

import React, { useState } from "react";
import Image from "next/image";
import Link from "next/link";
import { Container } from "@/components/ui/Container";
import { Section } from "@/components/ui/Section";
import { Typography } from "@/components/ui/Typography";
import { Button } from "@/components/ui/Button";
import { Play } from "lucide-react";
import { StoryCard } from "@/components/storyhour/StoryCard";

export default function PerformanceDetailClient({ performance, trailers, story }: any) {
  const [selectedTrailerLang, setSelectedTrailerLang] = useState<string>("all");
  const [previewOpenId, setPreviewOpenId] = useState<string | null>(null);

  // Languages for live performance
  const liveLanguages = performance.availableLanguages.filter((l: string) => l !== "British Sign Language");
  const hasBSL = performance.availableLanguages.includes("British Sign Language");

  // Filter trailers
  const featuredTrailer = trailers.find((t: any) => t.languageCode === "en") || trailers[0];
  const otherTrailers = trailers.filter((t: any) => t.id !== featuredTrailer?.id);

  const filteredOtherTrailers = selectedTrailerLang === "all" 
    ? otherTrailers 
    : otherTrailers.filter((t: any) => t.languageCode === selectedTrailerLang);

  // Available languages from trailers list for filtering
  const trailerLanguages = Array.from(new Set(otherTrailers.map((t: any) => t.languageCode))) as string[];

  const getLanguageName = (code: string) => {
    if (code === "hi") return "हिन्दी";
    if (code === "te") return "తెలుగు";
    const found = trailers.find((t: any) => t.languageCode === code);
    return found ? found.language : code;
  };

  // Build gallery array based on verified images. 
  // We'll use specific images if available.
  const gallery = [
    { src: "/source-archive/images/thumbnails-english-main.jpg", type: "landscape" },
    { src: "/source-archive/images/Close-up-carving-Sitas-head.jpg", type: "portrait" },
    { src: "/source-archive/images/bad-girl-scaled.jpg", type: "portrait" },
    { src: "/source-archive/images/RAZ_8127-1-scaled.jpg", type: "landscape" },
  ];

  return (
    <>
      <Section padding="lg" background="light" className="border-b border-border/50 pt-8 md:pt-16">
        <Container>
          {/* Breadcrumb */}
          <div className="mb-8 md:mb-12">
            <nav className="flex items-center text-sm font-medium text-muted gap-2">
              <Link href="/performances" className="hover:text-foreground transition-colors">Performances</Link>
              <span>/</span>
              <span className="text-foreground">{performance.title.split(" (")[0]}</span>
            </nav>
          </div>

          <div className="grid grid-cols-1 lg:grid-cols-12 gap-12 lg:gap-20 items-start">
            {/* LEFT: ARTWORK */}
            <div className="lg:col-span-6 relative w-full aspect-[4/3] rounded-lg overflow-hidden bg-surface shadow-sm">
              <Image 
                src="/source-archive/images/RAZ_8013-1-scaled.jpg"
                alt={`Cover for ${performance.title}`}
                fill
                className="object-cover"
                priority
              />
            </div>

            {/* RIGHT: METADATA & ACTIONS */}
            <div className="lg:col-span-6 flex flex-col justify-center min-h-full">
              <div className="mb-6">
                <Typography variant="label" className="text-vermilion tracking-widest block mb-4 uppercase">
                  PUPPET PERFORMANCE
                </Typography>
                <Typography variant="display" className="mb-4 font-serif">
                  {performance.title.split(" (")[0]}
                </Typography>
                <Typography variant="body" className="text-muted leading-relaxed max-w-lg mb-8">
                  {performance.description}
                </Typography>
              </div>

              <div className="mb-10">
                <Typography variant="small" className="text-muted font-medium mb-3 block uppercase tracking-wider">
                  Available in:
                </Typography>
                <div className="flex flex-wrap gap-x-4 gap-y-2 mb-2 text-foreground font-serif">
                  {liveLanguages.map((lang: string, idx: number) => (
                    <span key={lang} className={lang === "Hindi" ? "font-hindi" : lang === "Gujarati" ? "font-sans" : ""}>
                      {lang === "Hindi" ? "हिन्दी" : lang}
                      {idx < liveLanguages.length - 1 && <span className="mx-2 text-muted">·</span>}
                    </span>
                  ))}
                </div>
                {hasBSL && (
                  <Typography variant="small" className="text-muted italic mt-4 block">
                    * Additional media available in British Sign Language
                  </Typography>
                )}
              </div>

              <div className="flex flex-col sm:flex-row gap-4">
                <Button size="lg" asChild className="w-full sm:w-auto">
                  <Link href={`/contact?type=performance&performance=${performance.slug}`}>
                    Enquire About a Performance
                  </Link>
                </Button>
                {featuredTrailer && (
                  <Button variant="outline" size="lg" className="w-full sm:w-auto" onClick={() => {
                    const trailerEl = document.getElementById('trailers');
                    if (trailerEl) trailerEl.scrollIntoView({ behavior: 'smooth' });
                  }}>
                    Watch Trailer
                  </Button>
                )}
              </div>
            </div>
          </div>
        </Container>
      </Section>

      {/* PERFORMANCE GALLERY */}
      <Section padding="xl" className="border-b border-border/50">
        <Container>
          <div className="max-w-3xl mb-12">
            <Typography variant="h2" className="mb-6">A glimpse of the stage</Typography>
            <Typography variant="large" className="text-muted">
              Handcrafted puppets, expressive narration, and traditional craftsmanship come together in an unforgettable cultural experience.
            </Typography>
          </div>

          <div className="grid grid-cols-1 md:grid-cols-2 gap-6 lg:gap-10">
            {/* Large Landscape */}
            <div className="md:col-span-2 relative aspect-video md:aspect-[21/9] rounded-xl overflow-hidden bg-surface">
              <Image src={gallery[0].src} alt="Performance scene" fill className="object-cover" />
            </div>
            
            {/* Two-up Portrait */}
            <div className="relative aspect-square md:aspect-[4/5] rounded-xl overflow-hidden bg-surface">
              <Image src={gallery[1].src} alt="Puppet detail" fill className="object-cover" />
            </div>
            <div className="relative aspect-square md:aspect-[4/5] rounded-xl overflow-hidden bg-surface">
              <Image src={gallery[2].src} alt="Puppet character" fill className="object-cover" />
            </div>

            {/* Large Stage */}
            <div className="md:col-span-2 relative aspect-video rounded-xl overflow-hidden bg-surface mt-4">
              <Image src={gallery[3].src} alt="Stage performance" fill className="object-cover object-top" />
            </div>
          </div>
        </Container>
      </Section>

      {/* WATCH THE PERFORMANCE TRAILERS */}
      {featuredTrailer && (
        <Section id="trailers" padding="xl" background="light" className="border-b border-border/50">
          <Container>
            <Typography variant="h2" className="mb-12">Performance Trailers</Typography>
            
            {/* Featured Trailer */}
            <div className="mb-16">
              <Typography variant="label" className="text-vermilion tracking-widest block mb-6 uppercase">
                FEATURED
              </Typography>
              <div className="max-w-4xl bg-surface border border-border/50 rounded-2xl overflow-hidden shadow-sm">
                <div className="grid grid-cols-1 md:grid-cols-5">
                  <div className="md:col-span-3 relative aspect-video bg-black flex items-center justify-center group cursor-pointer" onClick={() => setPreviewOpenId(featuredTrailer.id)}>
                    {previewOpenId !== featuredTrailer.id ? (
                      <>
                        <Image 
                          src={featuredTrailer.thumbnailUrl} 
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
                        width="100%" height="100%" 
                        src={`${featuredTrailer.embedUrl}?autoplay=1`} 
                        title="YouTube video player" 
                        frameBorder="0" 
                        allow="accelerometer; autoplay; clipboard-write; encrypted-media; gyroscope; picture-in-picture" 
                        allowFullScreen
                        className="absolute inset-0 w-full h-full"
                      ></iframe>
                    )}
                  </div>
                  <div className="md:col-span-2 p-8 md:p-12 flex flex-col justify-center">
                    <Typography variant="h3" className="mb-4">{featuredTrailer.title}</Typography>
                    <Typography variant="body" className="text-muted">
                      Language: <span className="font-medium text-foreground">{featuredTrailer.language}</span>
                    </Typography>
                  </div>
                </div>
              </div>
            </div>

            {/* Other Languages */}
            {otherTrailers.length > 0 && (
              <div>
                <Typography variant="label" className="text-vermilion tracking-widest block mb-6 uppercase">
                  OTHER LANGUAGES
                </Typography>
                
                {/* Language Filter */}
                <div className="flex flex-wrap gap-4 mb-8">
                  <button 
                    onClick={() => setSelectedTrailerLang("all")}
                    className={`px-4 py-2 rounded-full text-sm transition-colors border ${selectedTrailerLang === "all" ? "bg-vermilion text-white border-vermilion" : "border-border/50 text-muted hover:text-foreground bg-white"}`}
                  >
                    All
                  </button>
                  {trailerLanguages.map(code => (
                    <button 
                      key={code}
                      onClick={() => setSelectedTrailerLang(code)}
                      className={`px-4 py-2 rounded-full text-sm transition-colors border ${selectedTrailerLang === code ? "bg-vermilion text-white border-vermilion" : "border-border/50 text-muted hover:text-foreground bg-white"} ${code === "hi" ? "font-hindi" : code === "te" ? "font-telugu" : ""}`}
                    >
                      {getLanguageName(code)}
                    </button>
                  ))}
                </div>

                <div className="grid grid-cols-1 md:grid-cols-2 lg:grid-cols-3 gap-8">
                  {filteredOtherTrailers.map((trailer: any) => (
                    <div key={trailer.id} className="bg-surface border border-border/50 rounded-xl overflow-hidden shadow-sm flex flex-col">
                      <div className="relative aspect-video bg-black flex items-center justify-center group cursor-pointer shrink-0" onClick={() => setPreviewOpenId(trailer.id)}>
                        {previewOpenId !== trailer.id ? (
                          <>
                            <Image 
                              src={trailer.thumbnailUrl} 
                              alt="Video thumbnail"
                              fill
                              className="object-cover opacity-60 group-hover:opacity-80 transition-opacity"
                            />
                            <div className="relative z-10 w-12 h-12 bg-white/20 backdrop-blur-md rounded-full flex items-center justify-center group-hover:scale-110 group-hover:bg-vermilion transition-all">
                              <Play className="w-5 h-5 text-white ml-1" fill="currentColor" />
                            </div>
                          </>
                        ) : (
                          <iframe 
                            width="100%" height="100%" 
                            src={`${trailer.embedUrl}?autoplay=1`} 
                            title="YouTube video player" 
                            frameBorder="0" 
                            allow="accelerometer; autoplay; clipboard-write; encrypted-media; gyroscope; picture-in-picture" 
                            allowFullScreen
                            className="absolute inset-0 w-full h-full"
                          ></iframe>
                        )}
                      </div>
                      <div className="p-6 grow flex flex-col justify-center">
                        <Typography variant="body" className="font-semibold mb-2 line-clamp-1" title={trailer.title}>
                          {trailer.title}
                        </Typography>
                        <span className="text-sm text-muted">
                          {trailer.languageCode === "hi" ? "हिन्दी" : trailer.languageCode === "te" ? "తెలుగు" : trailer.language}
                        </span>
                      </div>
                    </div>
                  ))}
                </div>
              </div>
            )}
          </Container>
        </Section>
      )}

      {/* ENQUIRY SECTION */}
      <Section padding="xl" className="border-b border-border/50 text-center">
        <Container>
          <div className="max-w-2xl mx-auto">
            <Typography variant="h2" className="mb-6 font-serif">
              Interested in bringing this performance to your audience?
            </Typography>
            <Button size="lg" asChild className="mt-4">
              <Link href={`/contact?type=performance&performance=${performance.slug}`}>
                Enquire About the {performance.title.split(" (")[0]}
              </Link>
            </Button>
          </div>
        </Container>
      </Section>

      {/* RELATED STORY */}
      {story && (
        <Section padding="xl" background="light">
          <Container>
            <div className="max-w-4xl mx-auto flex flex-col md:flex-row items-center gap-12 bg-surface p-8 md:p-12 rounded-2xl border border-border/50 shadow-sm">
              <div className="w-full md:w-1/3 relative aspect-square rounded-lg overflow-hidden shrink-0">
                <Image 
                  src="/source-archive/images/WhatsApp-Image-2026-01-19-at-17.28.53.jpeg" 
                  alt={story.title} 
                  fill 
                  className="object-cover"
                />
              </div>
              <div className="w-full md:w-2/3">
                <Typography variant="label" className="text-vermilion tracking-widest block mb-4 uppercase">
                  Hear the story another way.
                </Typography>
                <Typography variant="h2" className="mb-4">
                  Discover the {story.title} audiobook
                </Typography>
                <Typography variant="body" className="text-muted mb-8">
                  Available in: 
                  <span className="font-semibold text-foreground mx-1">English</span>, 
                  <span className="font-semibold text-foreground font-hindi mx-1">हिन्दी</span>, 
                  and <span className="font-semibold text-foreground font-telugu mx-1">తెలుగు</span>.
                </Typography>
                <Button variant="outline" size="lg" asChild>
                  <Link href={`/stories/${story.slug}`}>
                    Explore {story.title} Audiobooks
                  </Link>
                </Button>
              </div>
            </div>
          </Container>
        </Section>
      )}
    </>
  );
}
