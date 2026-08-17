import React from "react";
import { Header } from "@/components/layout/Header";
import { Footer } from "@/components/layout/Footer";
import { Container } from "@/components/ui/Container";
import { Section } from "@/components/ui/Section";
import { Typography } from "@/components/ui/Typography";
import { Button } from "@/components/ui/Button";
import { Badge } from "@/components/ui/Badge";
import { LanguageChip } from "@/components/storyhour/LanguageChip";
import { StoryCard } from "@/components/storyhour/StoryCard";
import { FeaturedStoryCard } from "@/components/storyhour/FeaturedStoryCard";
import { TrailerCard } from "@/components/storyhour/TrailerCard";
import { Eyebrow, NarrativeRule, ChapterLabel, PullQuote } from "@/components/storyhour/Editorial";

export default function DesignSystemPage() {
  return (
    <>
      <Header />
      <main>
        <Section background="light" padding="md">
          <Container>
            <Typography variant="display" className="mb-2">Design System</Typography>
            <Typography variant="large" className="text-muted max-w-2xl">
              Typography, colors, components, and layout primitives.
            </Typography>
          </Container>
        </Section>

        {/* Colors */}
        <Section padding="md">
          <Container>
            <Typography variant="h2" className="mb-6 border-b border-border pb-2">Colors</Typography>
            <div className="grid grid-cols-2 md:grid-cols-5 gap-4">
              {[
                { name: "Background", class: "bg-background", text: "text-foreground" },
                { name: "Surface", class: "bg-surface", text: "text-foreground" },
                { name: "Foreground", class: "bg-foreground", text: "text-white" },
                { name: "Vermilion", class: "bg-vermilion", text: "text-white" },
                { name: "Vermilion Dark", class: "bg-vermilion-dark", text: "text-white" },
                { name: "Indigo", class: "bg-indigo", text: "text-white" },
                { name: "Gold", class: "bg-gold", text: "text-white" },
                { name: "Sand", class: "bg-sand", text: "text-foreground" },
                { name: "Muted", class: "bg-muted", text: "text-white" },
                { name: "Border", class: "bg-border", text: "text-foreground" },
              ].map((color) => (
                <div key={color.name} className="flex flex-col gap-1">
                  <div className={`h-16 w-full rounded-md shadow-sm border border-border ${color.class}`} />
                  <Typography variant="small" className="font-medium">{color.name}</Typography>
                </div>
              ))}
            </div>
          </Container>
        </Section>

        {/* Typography */}
        <Section padding="md" background="light">
          <Container>
            <Typography variant="h2" className="mb-6 border-b border-border pb-2">Typography</Typography>
            <div className="flex flex-col gap-6">
              <div>
                <Typography variant="label" className="text-muted mb-1 block">Display (Playfair)</Typography>
                <Typography variant="display">Stories That Live Beyond Time</Typography>
              </div>
              <div>
                <Typography variant="label" className="text-muted mb-1 block">H1 (Playfair)</Typography>
                <Typography variant="h1">Listen to Timeless Tales</Typography>
              </div>
              <div>
                <Typography variant="label" className="text-muted mb-1 block">H2 (Playfair)</Typography>
                <Typography variant="h2">From Headphones to the Stage</Typography>
              </div>
              <div>
                <Typography variant="label" className="text-muted mb-1 block">H3 (Playfair)</Typography>
                <Typography variant="h3">The Ramayana Epic</Typography>
              </div>
              <div>
                <Typography variant="label" className="text-muted mb-1 block">Large Body (Inter)</Typography>
                <Typography variant="large">Bringing Indian mythology, culture, and history to life through soulful audiobooks, skits, and puppet storytelling.</Typography>
              </div>
              <div>
                <Typography variant="label" className="text-muted mb-1 block">Body (Inter)</Typography>
                <Typography variant="body">The design system typography is calibrated for extended reading. The editorial approach relies on negative space, contrast, and precise typographic scales rather than ornamental decorations.</Typography>
              </div>
              <div>
                <Typography variant="label" className="text-muted mb-1 block">Small Body (Inter)</Typography>
                <Typography variant="small">Supporting information, metadata, and fine print rely on smaller variations of the sans-serif stack to maintain clear visual hierarchy.</Typography>
              </div>
            </div>
          </Container>
        </Section>

        {/* UI Components */}
        <Section padding="md">
          <Container>
            <Typography variant="h2" className="mb-6 border-b border-border pb-2">UI Components</Typography>
            
            <div className="space-y-8">
              <div>
                <Typography variant="h3" className="mb-4">Buttons</Typography>
                <div className="flex flex-wrap items-center gap-4">
                  <Button variant="primary">Primary Action</Button>
                  <Button variant="secondary">Secondary Action</Button>
                  <Button variant="outline">Outline Action</Button>
                  <Button variant="ghost">Ghost Action</Button>
                  <Button variant="link">Link Action</Button>
                </div>
              </div>

              <div>
                <Typography variant="h3" className="mb-4">Badges & Chips</Typography>
                <div className="flex flex-wrap items-center gap-4">
                  <Badge variant="default">Default Badge</Badge>
                  <Badge variant="sand">Sand Badge</Badge>
                  <Badge variant="vermilion">Vermilion Badge</Badge>
                  <Badge variant="outline">Outline Badge</Badge>
                </div>
                <div className="flex flex-wrap items-center gap-6 mt-4">
                  <LanguageChip languageCode="en" languageName="English" />
                  <LanguageChip languageCode="hi" languageName="हिन्दी" />
                  <LanguageChip languageCode="te" languageName="తెలుగు" />
                </div>
              </div>
            </div>
          </Container>
        </Section>

        {/* Editorial Primitives */}
        <Section padding="md" background="sand">
          <Container>
            <Typography variant="h2" className="mb-6 border-b border-border/20 pb-2">Editorial Primitives</Typography>
            <div className="space-y-8 bg-page p-8 rounded-lg">
              <Eyebrow number="01">STORYTELLING</Eyebrow>
              <NarrativeRule />
              <ChapterLabel number="1" title="The Beginning" />
              <PullQuote author="Design Principle">
                Stories drawn from mythology, history and tradition, carefully preserved and passed down through generations.
              </PullQuote>
            </div>
          </Container>
        </Section>

        {/* StoryHour Components */}
        <Section padding="md" background="light">
          <Container>
            <Typography variant="h2" className="mb-6 border-b border-border pb-2">StoryHour Components</Typography>
            
            <div className="space-y-12">
              <div>
                <Typography variant="h3" className="mb-4">Story Card (Standard)</Typography>
                <div className="max-w-sm">
                  <StoryCard 
                    id="ramayana"
                    title="Ramayana"
                    subtitle="An Ancient Indian Epic"
                    coverImage="source-archive/images/WhatsApp-Image-2026-01-19-at-17.28.53.jpeg"
                    editions={[
                      { id: "en", language: "English", languageCode: "en" },
                      { id: "hi", language: "हिन्दी", languageCode: "hi" },
                      { id: "te", language: "తెలుగు", languageCode: "te" }
                    ]}
                  />
                </div>
              </div>

              <div>
                <Typography variant="h3" className="mb-4">Story Card (Featured)</Typography>
                <FeaturedStoryCard 
                  id="ramayana"
                  title="Ramayana"
                  subtitle="An Ancient Indian Epic, fully dramatized."
                  coverImage="source-archive/images/WhatsApp-Image-2026-01-19-at-17.28.53.jpeg"
                  editions={[
                    { id: "en", language: "English", languageCode: "en" },
                    { id: "hi", language: "हिन्दी", languageCode: "hi" },
                    { id: "te", language: "తెలుగు", languageCode: "te" }
                  ]}
                />
              </div>

              <div>
                <Typography variant="h3" className="mb-4">Trailer Card</Typography>
                <div className="max-w-md">
                  <TrailerCard 
                    youtubeId="4up2VdHiO5I"
                    title="Ramayana : Prologue"
                    thumbnailUrl="https://img.youtube.com/vi/4up2VdHiO5I/hqdefault.jpg"
                    language="English"
                    contentType="audiobook-preview"
                  />
                </div>
              </div>
            </div>
          </Container>
        </Section>
      </main>
      <Footer />
    </>
  );
}
