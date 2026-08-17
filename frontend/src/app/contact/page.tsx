import React, { Suspense } from "react";
import { Metadata } from "next";
import { Header } from "@/components/layout/Header";
import { Footer } from "@/components/layout/Footer";
import ContactClient from "./ContactClient";
import siteData from "../../../public/data/site.json";

export const metadata: Metadata = {
  title: "Contact Us | StoryHour",
  description: "Start a conversation through stories. Enquire about audiobooks, live performances, or collaboration with StoryHour.",
};

export default function ContactPage() {
  return (
    <>
      <Header />
      <main>
        {/* We use Suspense because ContactClient uses useSearchParams for pre-filling context */}
        <Suspense fallback={<div className="h-[50vh] w-full flex items-center justify-center">Loading...</div>}>
          <ContactClient contactData={siteData.contact} />
        </Suspense>
      </main>
      <Footer />
    </>
  );
}
