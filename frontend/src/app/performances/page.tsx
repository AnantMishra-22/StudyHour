import React from "react";
import { Metadata } from "next";
import { Header } from "@/components/layout/Header";
import { Footer } from "@/components/layout/Footer";
import PerformancesClient from "./PerformancesClient";

import performancesData from "../../../public/data/performances.json";
import trailersData from "../../../public/data/trailers.json";
import storiesData from "../../../public/data/stories.json";

export const metadata: Metadata = {
  title: "Live Performances | StoryHour",
  description: "Stories that step off the page. Experience StoryHour live through traditional puppetry and immersive narration.",
};

export default function PerformancesPage() {
  const performance = performancesData[0]; // Currently only one primary performance
  const relatedTrailers = trailersData.filter(t => t.relatedPerformanceId === performance.id);
  const relatedStory = storiesData.find(s => s.id === performance.relatedStoryId);

  return (
    <>
      <Header />
      <main>
        <PerformancesClient 
          performance={performance} 
          trailers={relatedTrailers} 
          story={relatedStory} 
        />
      </main>
      <Footer />
    </>
  );
}
