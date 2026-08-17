import React from "react";
import Image from "next/image";
import Link from "next/link";
import { Header } from "@/components/layout/Header";
import { Footer } from "@/components/layout/Footer";
import { Container } from "@/components/ui/Container";
import { Section } from "@/components/ui/Section";
import { Typography } from "@/components/ui/Typography";
import { Button } from "@/components/ui/Button";
import { StoryCard } from "@/components/storyhour/StoryCard";
import { TrailerCard } from "@/components/storyhour/TrailerCard";

// Using relative imports for static JSON data for build time access
import siteData from "../../public/data/site.json";
import storiesData from "../../public/data/stories.json";
import performancesData from "../../public/data/performances.json";
import trailersData from "../../public/data/trailers.json";

export default function HomePage() {
  const { homepageContent } = siteData;
  const ramayanaStory = storiesData.find(s => s.id === "ramayana");
  const independenceStory = storiesData.find(s => s.id === "indian-independence");
  const taathammaStory = storiesData.find(s => s.id === "taathamma-kathalu");
  const puppetShow = performancesData.find(p => p.id === "ramayana-puppet-show");

  return (
    <>
      <Header />
      <main>
        {/* HERO SECTION */}
        <Section padding="lg" className="bg-sand">
          <Container>
            <div className="grid grid-cols-1 lg:grid-cols-12 gap-12 items-center min-h-[75vh] py-12">
              <div className="lg:col-span-6 lg:pr-8">
                <Typography variant="label" className="text-vermilion mb-6 block tracking-[0.15em]">
                  CULTURAL STORYTELLING
                </Typography>
                <Typography variant="display" className="mb-6 text-foreground">
                  {homepageContent.contentGroups.brandProposition.headline}
                </Typography>
                <Typography variant="large" className="mb-10 text-muted max-w-lg">
                  {homepageContent.contentGroups.brandProposition.body}
                </Typography>
                
                <div className="flex flex-wrap gap-4 mb-10">
                  <Button size="lg" asChild>
                    <Link href="#stories">Explore Stories</Link>
                  </Button>
                  <Button variant="outline" size="lg" asChild>
                    <Link href="#watch">Watch a Preview</Link>
                  </Button>
                </div>

                <div className="flex items-center gap-6 text-sm font-medium text-muted border-t border-border/50 pt-6">
                  <span>English</span>
                  <span className="font-hindi">हिन्दी</span>
                  <span className="font-telugu">తెలుగు</span>
                </div>
              </div>
              <div className="lg:col-span-6 relative aspect-[4/3] w-full rounded-lg overflow-hidden">
                <Image 
                  src="/source-archive/images/Grand-Finale-5-1-scaled.jpg"
                  alt="StoryHour Live Performance"
                  fill
                  className="object-cover"
                  priority
                />
              </div>
            </div>
          </Container>
        </Section>

        {/* FEATURED STORIES */}
        <Section id="stories" padding="lg">
          <Container>
            <div className="flex flex-col md:flex-row md:items-end justify-between mb-12 gap-6">
              <div>
                <Typography variant="h2">Listen to Timeless Tales</Typography>
              </div>
              <Button variant="link" asChild className="self-start md:self-auto px-0">
                <Link href="/stories">View All Stories →</Link>
              </Button>
            </div>

            <div className="grid grid-cols-1 md:grid-cols-2 lg:grid-cols-3 gap-10 lg:gap-12">
              {ramayanaStory && (
                <StoryCard 
                  id={ramayanaStory.id}
                  title={ramayanaStory.title}
                  coverImage="source-archive/images/WhatsApp-Image-2026-01-19-at-17.28.53.jpeg"
                  editions={[
                    { id: "en", language: "English", languageCode: "en" },
                    { id: "hi", language: "हिन्दी", languageCode: "hi" },
                    { id: "te", language: "తెలుగు", languageCode: "te" }
                  ]}
                />
              )}
              {independenceStory && (
                <StoryCard 
                  id={independenceStory.id}
                  title={independenceStory.title}
                  coverImage="source-archive/images/WhatsApp-Image-2026-01-19-at-17.23.30.jpeg"
                  editions={[
                    { id: "en", language: "English", languageCode: "en" },
                    { id: "hi", language: "हिन्दी", languageCode: "hi" }
                  ]}
                />
              )}
              {taathammaStory && (
                <StoryCard 
                  id={taathammaStory.id}
                  title={taathammaStory.title}
                  coverImage="source-archive/products/SamthaluClosingCover-scaled.jpg"
                  editions={[
                    { id: "te", language: "తెలుగు", languageCode: "te" }
                  ]}
                />
              )}
            </div>
          </Container>
        </Section>

        {/* STORYHOUR PHILOSOPHY */}
        <Section background="light" padding="lg" className="border-y border-border/50">
          <Container>
            <div className="mb-12">
              <div className="flex items-center gap-4 mb-2">
                <span className="text-xs font-serif text-vermilion tracking-widest">01</span>
                <Typography variant="label" className="text-foreground tracking-[0.15em]">
                  PHILOSOPHY
                </Typography>
              </div>
            </div>
            <div className="grid grid-cols-1 md:grid-cols-3 gap-12 lg:gap-16">
              <div>
                <Typography variant="label" className="text-vermilion mb-4 block">ROOTED IN CULTURE</Typography>
                <Typography variant="body" className="text-muted">Stories drawn from mythology, history and tradition, carefully preserved and passed down through generations.</Typography>
              </div>
              <div>
                <Typography variant="label" className="text-vermilion mb-4 block">MADE TO BE HEARD</Typography>
                <Typography variant="body" className="text-muted">Expressive narration and performance bring stories to life through an immersive audio experience.</Typography>
              </div>
              <div>
                <Typography variant="label" className="text-vermilion mb-4 block">ACROSS GENERATIONS</Typography>
                <Typography variant="body" className="text-muted">Thoughtfully crafted tales designed to be shared and experienced together by children, families, and adults.</Typography>
              </div>
            </div>
          </Container>
        </Section>

        {/* PERFORMANCE FEATURE */}
        <Section padding="none" className="bg-indigo text-white">
          <div className="grid grid-cols-1 lg:grid-cols-2">
            <div className="relative aspect-[4/3] lg:aspect-auto min-h-[50vh]">
              <Image 
                src="/source-archive/images/Hanuman-2-1-scaled.jpg"
                alt="Hanuman Puppet on Stage"
                fill
                className="object-cover"
              />
            </div>
            <div className="flex flex-col justify-center px-6 py-16 md:p-16 lg:p-24 xl:p-32">
              <Typography variant="h2" className="mb-6">From Headphones to the Stage</Typography>
              <Typography variant="large" className="text-white/80 mb-8 max-w-md">
                Experience the {puppetShow?.title} live. Traditional craftsmanship meets immersive storytelling in a culturally rich stage performance.
              </Typography>
              
              <div className="flex flex-wrap gap-x-6 gap-y-2 mb-10 text-sm font-medium text-white/70">
                <span>English</span>
                <span className="font-hindi">हिन्दी</span>
                <span className="font-telugu">తెలుగు</span>
              </div>

              <div className="flex flex-wrap gap-4">
                <Button variant="primary" asChild>
                  <Link href="/performances">Explore Performance</Link>
                </Button>
                <Button variant="outline" className="border-white/30 text-white hover:bg-white/10" asChild>
                  <Link href="#watch">Watch Trailer</Link>
                </Button>
              </div>
            </div>
          </div>
        </Section>

        {/* EXPLORE BY LANGUAGE */}
        <Section padding="xl" className="border-b border-border/50 text-center overflow-hidden">
          <Container>
            <Typography variant="label" className="text-vermilion mb-6 block tracking-widest">EXPLORE AUDIOBOOKS BY LANGUAGE</Typography>
            <div className="flex flex-col md:flex-row items-center justify-center gap-12 md:gap-24 lg:gap-32 mt-12">
              <Link href="/stories?language=en" className="group flex flex-col items-center">
                <Typography variant="display" className="font-sans mb-3 group-hover:text-vermilion transition-colors group-focus-visible:text-vermilion group-focus-visible:underline underline-offset-8">English</Typography>
                <span className="text-sm text-muted uppercase tracking-wider group-hover:text-foreground transition-colors">2 Stories</span>
              </Link>
              <Link href="/stories?language=hi" className="group flex flex-col items-center">
                <Typography variant="display" className="font-hindi mb-3 group-hover:text-vermilion transition-colors group-focus-visible:text-vermilion group-focus-visible:underline underline-offset-8">हिन्दी</Typography>
                <span className="text-sm text-muted uppercase tracking-wider group-hover:text-foreground transition-colors">2 Stories</span>
              </Link>
              <Link href="/stories?language=te" className="group flex flex-col items-center">
                <Typography variant="display" className="font-telugu mb-3 group-hover:text-vermilion transition-colors group-focus-visible:text-vermilion group-focus-visible:underline underline-offset-8">తెలుగు</Typography>
                <span className="text-sm text-muted uppercase tracking-wider group-hover:text-foreground transition-colors">2 Stories</span>
              </Link>
            </div>
          </Container>
        </Section>

        {/* JOURNEY / ABOUT PREVIEW */}
        <Section padding="xl" background="light">
          <Container>
            <div className="grid grid-cols-1 md:grid-cols-2 gap-16 items-center">
              <div>
                <Typography variant="h2" className="mb-6 max-w-md">
                  Rooted in Tradition. Told for Today.
                </Typography>
                <Typography variant="body" className="text-muted mb-8 max-w-md">
                  The StoryHour journey began with a vision to preserve rich cultural heritage through the power of narration and live puppetry. We bring ancient epics and historical narratives to a modern audience.
                </Typography>
                <Button variant="outline" asChild>
                  <Link href="/about">Our Story</Link>
                </Button>
              </div>
              <div className="relative aspect-[4/5] rounded-lg overflow-hidden">
                <Image 
                  src="/source-archive/images/RAZ_8013-1-scaled.jpg"
                  alt="StoryHour Live Performance"
                  fill
                  className="object-cover"
                />
              </div>
            </div>
          </Container>
        </Section>

        {/* WATCH & LISTEN */}
        <Section id="watch" padding="lg">
          <Container>
            <div className="flex flex-col md:flex-row md:items-end justify-between mb-12 gap-6">
              <div>
                <Typography variant="h2">Watch & Listen</Typography>
              </div>
              <Button variant="link" asChild className="self-start md:self-auto px-0 text-foreground">
                <Link href="/watch">View All Previews →</Link>
              </Button>
            </div>

            <div className="grid grid-cols-1 md:grid-cols-2 lg:grid-cols-3 gap-8">
              {trailersData.slice(0, 3).map((trailer) => {
                // If title is Amuq (likely artifact), fallback to a verified clean title
                const displayTitle = trailer.title.includes("Amuq") 
                  ? "Ramayana : Hindi Audiobook Preview" 
                  : trailer.title;
                  
                return (
                  <TrailerCard
                    key={trailer.id}
                    youtubeId={trailer.youtubeId}
                    title={displayTitle}
                    thumbnailUrl={trailer.thumbnailUrl}
                    language={trailer.language}
                    contentType={trailer.contentType}
                  />
                );
              })}
            </div>
          </Container>
        </Section>

        {/* CLOSING CTA */}
        <Section padding="xl" background="light" className="text-center border-t border-border/50">
          <Container>
            <div className="max-w-2xl mx-auto">
              <Typography variant="h2" className="mb-6">Keep the Stories Alive</Typography>
              <Typography variant="large" className="text-muted mb-10">
                Discover stories that have travelled across generations—and hear them told anew.
              </Typography>
              <div className="flex flex-wrap justify-center gap-4">
                <Button size="lg" asChild>
                  <Link href="/stories">Explore Stories</Link>
                </Button>
                <Button variant="outline" size="lg" asChild>
                  <Link href="/performances">Discover Performances</Link>
                </Button>
              </div>
            </div>
          </Container>
        </Section>
      </main>
      <Footer />
    </>
  );
}
