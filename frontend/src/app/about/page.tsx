import React from "react";
import { Metadata } from "next";
import Image from "next/image";
import Link from "next/link";
import { Header } from "@/components/layout/Header";
import { Footer } from "@/components/layout/Footer";
import { Container } from "@/components/ui/Container";
import { Section } from "@/components/ui/Section";
import { Typography } from "@/components/ui/Typography";
import { Button } from "@/components/ui/Button";
import { Eyebrow } from "@/components/storyhour/Editorial";

export const metadata: Metadata = {
  title: "Our Story | StoryHour",
  description: "Bringing Indian mythology, culture, and history to life through soulful audiobooks, skits, and puppet storytelling.",
};

export default function AboutPage() {
  return (
    <>
      <Header />
      <main>
        {/* HERO */}
        <Section padding="xl" background="light" className="border-b border-border/50 pt-16 md:pt-24 pb-0 overflow-hidden">
          <Container>
            <div className="grid grid-cols-1 lg:grid-cols-2 gap-12 lg:gap-20 items-end">
              <div className="pb-12 md:pb-24">
                <Eyebrow number="04">OUR STORY</Eyebrow>
                <Typography variant="display" className="font-serif mb-6 text-foreground">
                  Rooted in Tradition.<br className="hidden md:block" />
                  Told for Today.
                </Typography>
                <Typography variant="large" className="text-muted leading-relaxed max-w-lg">
                  Bringing Indian mythology, culture, and history to life through soulful audiobooks, skits, and puppet storytelling — crafted for children and adults across generations.
                </Typography>
              </div>
              <div className="relative w-full aspect-[4/5] rounded-t-2xl overflow-hidden -mb-1 shadow-sm">
                <Image 
                  src="/source-archive/images/RAZ_8013-1-scaled.jpg" 
                  alt="Traditional puppet character" 
                  fill 
                  className="object-cover"
                  priority
                />
              </div>
            </div>
          </Container>
        </Section>

        {/* ORIGIN NARRATIVE */}
        <Section padding="xl" className="border-b border-border/50">
          <Container>
            <div className="max-w-3xl mx-auto space-y-16 md:space-y-24">
              
              <div>
                <Typography variant="label" className="text-vermilion tracking-widest block mb-4 uppercase">
                  Why StoryHour
                </Typography>
                <Typography variant="h2" className="font-serif mb-6">
                  Preserving Cultural Heritage
                </Typography>
                <div className="prose prose-lg text-muted">
                  <p>
                    StoryHourGlobal was born from a deep love for storytelling. Our mission is to share authentic stories rooted in Indian mythology, history, and traditions that have been passed down through generations.
                  </p>
                  <p>
                    In an increasingly digital world, we believe in the power of preserving cultural narratives and making them accessible worldwide to audiences of all backgrounds.
                  </p>
                </div>
              </div>

              <div>
                <Typography variant="label" className="text-vermilion tracking-widest block mb-4 uppercase">
                  Voice & Storytelling
                </Typography>
                <Typography variant="h2" className="font-serif mb-6">
                  Made To Be Heard
                </Typography>
                <div className="prose prose-lg text-muted">
                  <p>
                    We provide an audio-first experience, allowing you to listen anytime, anywhere. Our storytelling relies on immersive, carefully crafted audio.
                  </p>
                  <p>
                    Each story is brought to life with genuine emotion, distinct voice modulation, and performance-driven narration designed to captivate both children and adults.
                  </p>
                </div>
              </div>

              <div>
                <Typography variant="label" className="text-vermilion tracking-widest block mb-4 uppercase">
                  From Audio to Performance
                </Typography>
                <Typography variant="h2" className="font-serif mb-6">
                  Stepping Off the Page
                </Typography>
                <div className="prose prose-lg text-muted">
                  <p>
                    StoryHour extends beyond the digital medium. As an experienced storyteller, we perform and narrate our stories through live skits and traditional puppet shows.
                  </p>
                  <p>
                    By blending authentic stagecraft with live narration, we create unforgettable cultural experiences for schools, festivals, and communities across the United Kingdom and India.
                  </p>
                </div>
              </div>

            </div>
          </Container>
        </Section>

        {/* EDITORIAL PHOTOGRAPHY */}
        <Section padding="xl" background="light" className="border-b border-border/50">
          <Container>
            <div className="grid grid-cols-1 md:grid-cols-12 gap-6 md:gap-10 items-center">
              <div className="md:col-span-8 relative aspect-video rounded-xl overflow-hidden shadow-sm">
                <Image src="/source-archive/images/Grand-Finale-5-1-scaled.jpg" alt="Performance finale with team and puppets" fill className="object-cover" />
              </div>
              <div className="md:col-span-4 flex flex-col gap-6 md:gap-10">
                <div className="relative aspect-square md:aspect-[4/5] rounded-xl overflow-hidden shadow-sm">
                  <Image src="/source-archive/images/Close-up-carving-Sitas-head.jpg" alt="Puppet carving detail" fill className="object-cover" />
                </div>
                <div className="relative aspect-square md:aspect-[4/5] rounded-xl overflow-hidden shadow-sm">
                  <Image src="/source-archive/images/WhatsApp-Image-2026-01-19-at-17.23.19-1.jpeg" alt="Storytelling event with community" fill className="object-cover" />
                </div>
              </div>
            </div>
          </Container>
        </Section>

        {/* CROSS LINKS */}
        <Section padding="xl" className="text-center">
          <Container>
            <div className="max-w-2xl mx-auto">
              <Typography variant="h2" className="font-serif mb-8">
                Ready to experience the stories?
              </Typography>
              <div className="flex flex-col sm:flex-row justify-center gap-4">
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
