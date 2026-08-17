import React from "react";
import { Metadata } from "next";
import { Header } from "@/components/layout/Header";
import { Footer } from "@/components/layout/Footer";
import StoriesCatalogue from "./StoriesCatalogue";
import storiesData from "../../../public/data/stories.json";

export const metadata: Metadata = {
  title: "Stories & Audiobooks | StoryHour",
  description: "Discover stories that have travelled across generations—and hear them told anew. Browse our curated library of audiobooks in English, Hindi, and Telugu.",
};

export default function StoriesPage() {
  return (
    <>
      <Header />
      <main>
        <StoriesCatalogue initialStories={storiesData} />
      </main>
      <Footer />
    </>
  );
}
