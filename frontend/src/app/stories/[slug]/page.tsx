import React, { Suspense } from "react";
import { notFound } from "next/navigation";
import { Metadata } from "next";
import { Header } from "@/components/layout/Header";
import { Footer } from "@/components/layout/Footer";
import { StoryDetailClient } from "@/components/storyhour/detail/StoryDetailClient";

// Import data
import storiesData from "../../../../public/data/stories.json";
import trailersData from "../../../../public/data/trailers.json";
import performancesData from "../../../../public/data/performances.json";

interface PageProps {
  params: {
    slug: string;
  };
}

// Generate static params for all stories
export function generateStaticParams() {
  return storiesData.map((story) => ({
    slug: story.slug,
  }));
}

// Generate SEO metadata
export async function generateMetadata({ params }: PageProps): Promise<Metadata> {
  const { slug } = await params;
  const story = storiesData.find((s) => s.slug === slug);
  
  if (!story) {
    return {
      title: "Story Not Found | StoryHour",
    };
  }
  
  return {
    title: `${story.title} | StoryHour`,
    description: story.shortDescription || story.description,
    openGraph: {
      title: `${story.title} | StoryHour`,
      description: story.shortDescription || story.description,
      type: "website",
    },
  };
}

export default async function StoryDetailPage({ params }: PageProps) {
  const { slug } = await params;
  const story = storiesData.find((s) => s.slug === slug);
  
  if (!story) {
    notFound();
  }

  // Find related trailers for this story
  const storyTrailers = trailersData.filter(t => t.relatedStoryId === story.id && t.contentType === "audiobook-preview");
  
  // Find related performance (if any)
  const performanceId = story.relatedPerformanceIds?.[0];
  const performance = performanceId ? performancesData.find(p => p.id === performanceId) || null : null;

  // Find more stories (exclude current)
  const moreStories = storiesData.filter(s => s.id !== story.id);

  return (
    <>
      <Header />
      <main>
        {/* We use Suspense around the client component because it uses useSearchParams */}
        <Suspense fallback={<div className="h-[75vh] w-full flex items-center justify-center">Loading...</div>}>
          <StoryDetailClient 
            story={story} 
            trailers={storyTrailers} 
            performance={performance} 
            moreStories={moreStories} 
          />
        </Suspense>
      </main>
      <Footer />
    </>
  );
}
