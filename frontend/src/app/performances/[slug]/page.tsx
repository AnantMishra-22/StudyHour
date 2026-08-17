import React from "react";
import { notFound } from "next/navigation";
import { Metadata } from "next";
import { Header } from "@/components/layout/Header";
import { Footer } from "@/components/layout/Footer";
import PerformanceDetailClient from "@/components/storyhour/detail/PerformanceDetailClient";

// Import data
import performancesData from "../../../../public/data/performances.json";
import trailersData from "../../../../public/data/trailers.json";
import storiesData from "../../../../public/data/stories.json";

interface PageProps {
  params: {
    slug: string;
  };
}

// Generate static params for all performances
export function generateStaticParams() {
  return performancesData.map((perf) => ({
    slug: perf.slug,
  }));
}

// Generate SEO metadata
export async function generateMetadata({ params }: PageProps): Promise<Metadata> {
  const { slug } = await params;
  const performance = performancesData.find((p) => p.slug === slug);
  
  if (!performance) {
    return {
      title: "Performance Not Found | StoryHour",
    };
  }
  
  return {
    title: `${performance.title} | StoryHour Live`,
    description: performance.description,
    openGraph: {
      title: `${performance.title} | StoryHour Live`,
      description: performance.description,
      type: "website",
    },
  };
}

export default async function PerformanceDetailPage({ params }: PageProps) {
  const { slug } = await params;
  const performance = performancesData.find((p) => p.slug === slug);
  
  if (!performance) {
    notFound();
  }

  // Find related trailers for this performance
  const performanceTrailers = trailersData.filter(t => t.relatedPerformanceId === performance.id);
  
  // Find related story
  const relatedStory = performance.relatedStoryId 
    ? storiesData.find(s => s.id === performance.relatedStoryId) || null 
    : null;

  return (
    <>
      <Header />
      <main>
        <PerformanceDetailClient 
          performance={performance} 
          trailers={performanceTrailers} 
          story={relatedStory} 
        />
      </main>
      <Footer />
    </>
  );
}
