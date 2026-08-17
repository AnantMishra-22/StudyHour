"use client";

import React, { useState } from "react";
import Image from "next/image";
import Link from "next/link";
import { Container } from "@/components/ui/Container";
import { Section } from "@/components/ui/Section";
import { Typography } from "@/components/ui/Typography";
import { Button } from "@/components/ui/Button";
import { Eyebrow } from "@/components/storyhour/Editorial";
import { Play, ArrowRight } from "lucide-react";

export default function PerformancesClient({ performance, trailers, story }: any) {
  const [previewOpen, setPreviewOpen] = useState(false);
  
  // Find main trailer
  const mainTrailer = trailers.find((t: any) => t.languageCode === "en") || trailers[0];
  
  // Separate languages
  const liveLanguages = performance.availableLanguages.filter((l: string) => l !== "British Sign Language");
  const hasBSL = performance.availableLanguages.includes("British Sign Language");

  return (
    <>
      {/* EDITORIAL INTRO */}
      <Section padding="lg" className="border-b border-border/50 bg-sand">
        <Container>
          <div className="max-w-3xl py-12 md:py-24">
            <Eyebrow number="02">PERFORMANCES</Eyebrow>
            <Typography variant="display" className="mb-8 font-serif leading-tight text-foreground">
              Stories that step<br className="hidden md:block" /> off the page.
            </Typography>
            <Typography variant="large" className="text-muted max-w-xl leading-relaxed">
              Experience the magic of traditional puppetry and live narration. Our performances bring ancient epics to life on stage, making cultural heritage accessible, engaging, and unforgettable for audiences of all ages.
            </Typography>
          </div>
        </Container>
      </Section>

      {/* PERFORMANCE HERO FEATURE */}
      <Section padding="lg" className="border-b border-border/50">
        <Container>
          <div className="grid grid-cols-1 lg:grid-cols-12 gap-12 lg:gap-20 items-center">
            {/* Image Side */}
            <div className="lg:col-span-7 relative w-full aspect-[4/3] rounded-xl overflow-hidden shadow-sm bg-surface">
              <Image 
                src="/source-archive/images/Hanuman-2-1-scaled.jpg"
                alt="Hanuman Puppet on Stage"
                fill
                className="object-cover"
                priority
              />
            </div>

            {/* Content Side */}
            <div className="lg:col-span-5 flex flex-col justify-center">
              <div className="mb-6">
                <Typography variant="label" className="text-vermilion tracking-widest block mb-4 uppercase">
                  LIVE PUPPET SHOW
                </Typography>
                <Typography variant="h1" className="font-serif mb-4 text-[2.5rem] leading-tight text-foreground">
                  {performance.title.split(" (")[0]}
                </Typography>
                <Typography variant="body" className="text-muted leading-relaxed">
                  {performance.description}
                </Typography>
              </div>

              <div className="flex flex-col gap-4 mt-8">
                <Button size="lg" asChild>
                  <Link href="/contact?type=performance">Enquire About a Performance</Link>
                </Button>
                {mainTrailer && (
                  <Button variant="outline" size="lg" onClick={() => {
                    const trailerEl = document.getElementById('performance-trailer');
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

      {/* CULTURAL DETAIL / GALLERY */}
      <Section padding="xl" background="light" className="border-b border-border/50">
        <Container>
          <div className="flex flex-col md:flex-row gap-6 md:gap-12">
            <div className="md:w-1/2 relative aspect-square md:aspect-[4/5] rounded-xl overflow-hidden">
              <Image 
                src="/source-archive/images/Close-up-carving-Sitas-head.jpg"
                alt="Close up of traditional puppet carving"
                fill
                className="object-cover"
              />
            </div>
            <div className="md:w-1/2 flex flex-col gap-6 md:gap-12">
              <div className="relative aspect-video md:aspect-[4/3] rounded-xl overflow-hidden">
                <Image 
                  src="/source-archive/images/RAZ_8127-1-scaled.jpg"
                  alt="Stage performance"
                  fill
                  className="object-cover"
                />
              </div>
              <div className="relative aspect-video md:aspect-[4/3] rounded-xl overflow-hidden">
                <Image 
                  src="/source-archive/images/bad-girl-scaled.jpg"
                  alt="Puppet character detail"
                  fill
                  className="object-cover"
                />
              </div>
            </div>
          </div>
        </Container>
      </Section>

      {/* LANGUAGES */}
      <Section padding="xl" className="border-b border-border/50 text-center">
        <Container>
          <Typography variant="label" className="text-vermilion mb-8 block tracking-widest uppercase">
            Available Languages
          </Typography>
          
          <div className="flex flex-wrap justify-center gap-x-8 gap-y-4 mb-10 text-xl font-serif text-foreground max-w-3xl mx-auto">
            {liveLanguages.map((lang: string) => (
              <span key={lang} className={
                lang === "Hindi" ? "font-hindi" : 
                lang === "Gujarati" ? "font-sans" : 
                "font-serif"
              }>
                {lang === "Hindi" ? "हिन्दी" : lang}
              </span>
            ))}
          </div>

          {hasBSL && (
            <div className="mt-8 pt-8 border-t border-border/30 max-w-xl mx-auto">
              <Typography variant="body" className="text-muted">
                Additional accessibility media available in <span className="font-semibold text-foreground">British Sign Language</span>.
              </Typography>
            </div>
          )}
        </Container>
      </Section>

      {/* TRAILER PREVIEW */}
      {mainTrailer && (
        <Section id="performance-trailer" padding="xl" background="light" className="border-b border-border/50">
          <Container>
            <Typography variant="h2" className="mb-10 text-center md:text-left">Watch the Trailer</Typography>
            
            <div className="max-w-5xl mx-auto bg-surface border border-border/50 rounded-2xl overflow-hidden shadow-sm">
              <div className="grid grid-cols-1 md:grid-cols-5">
                <div className="md:col-span-3 relative aspect-video bg-black flex items-center justify-center group cursor-pointer" onClick={() => setPreviewOpen(true)}>
                  {!previewOpen ? (
                    <>
                      <Image 
                        src={mainTrailer.thumbnailUrl} 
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
                      src={`${mainTrailer.embedUrl}?autoplay=1`} 
                      title="YouTube video player" 
                      frameBorder="0" 
                      allow="accelerometer; autoplay; clipboard-write; encrypted-media; gyroscope; picture-in-picture" 
                      allowFullScreen
                      className="absolute inset-0 w-full h-full"
                    ></iframe>
                  )}
                </div>
                <div className="md:col-span-2 p-8 md:p-12 flex flex-col justify-center">
                  <span className="text-xs font-bold tracking-widest text-vermilion uppercase mb-3 block">Performance Trailer</span>
                  <Typography variant="h3" className="mb-4">
                    {mainTrailer.title}
                  </Typography>
                  <Typography variant="body" className="text-muted mb-6">
                    Get a glimpse of the handcrafted puppets, music, and dramatic storytelling that bring the epic to life on stage.
                  </Typography>
                </div>
              </div>
            </div>
          </Container>
        </Section>
      )}

      {/* CONNECTION TO STORY / CROSS-LINK */}
      {story && (
        <Section padding="xl" className="border-b border-border/50 text-center">
          <Container>
            <div className="max-w-2xl mx-auto">
              <Typography variant="label" className="text-vermilion mb-4 block tracking-widest uppercase">
                Prefer to listen?
              </Typography>
              <Typography variant="h2" className="mb-6 font-serif">
                Discover the {story.title} audiobook
              </Typography>
              
              <div className="flex items-center justify-center gap-6 text-sm font-medium text-muted mb-10">
                <span>English</span>
                <span className="font-hindi">हिन्दी</span>
                <span className="font-telugu">తెలుగు</span>
              </div>

              <Button variant="outline" size="lg" asChild>
                <Link href={`/stories/${story.slug}`}>Explore the Audiobook</Link>
              </Button>
            </div>
          </Container>
        </Section>
      )}

      {/* ENQUIRY CTA */}
      <Section padding="xl" background="light" className="text-center">
        <Container>
          <div className="max-w-xl mx-auto">
            <Typography variant="h2" className="mb-8 font-serif">
              Bring StoryHour to your audience.
            </Typography>
            <Typography variant="body" className="text-muted mb-10">
              We perform for schools, cultural festivals, and institutions. Reach out to discuss booking availability.
            </Typography>
            <Button size="lg" asChild>
              <Link href="/contact?type=performance" className="inline-flex items-center gap-2">
                Enquire About a Performance
                <ArrowRight className="w-4 h-4" />
              </Link>
            </Button>
          </div>
        </Container>
      </Section>
    </>
  );
}
