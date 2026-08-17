import React, { Suspense } from "react";
import { Metadata } from "next";
import { Header } from "@/components/layout/Header";
import { Footer } from "@/components/layout/Footer";
import WatchClient from "./WatchClient";

// Import data
import trailersData from "../../../public/data/trailers.json";
import storiesData from "../../../public/data/stories.json";
import performancesData from "../../../public/data/performances.json";

export const metadata: Metadata = {
  title: "Watch & Listen | StoryHour",
  description: "Step inside the story. Watch StoryHour audiobook previews and live performance trailers.",
};

export default function WatchPage() {
  return (
    <>
      <Header />
      <main>
        {/* We use Suspense because WatchClient uses useSearchParams */}
        <Suspense fallback={<div className="h-[50vh] w-full flex items-center justify-center">Loading Media...</div>}>
          <WatchClient 
            trailers={trailersData}
            stories={storiesData}
            performances={performancesData}
          />
        </Suspense>
      </main>
      <Footer />
    </>
  );
}
