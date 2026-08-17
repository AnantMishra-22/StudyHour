"use client";

import React, { useState, useEffect } from "react";
import Link from "next/link";
import { useSearchParams } from "next/navigation";
import { Container } from "@/components/ui/Container";
import { Section } from "@/components/ui/Section";
import { Typography } from "@/components/ui/Typography";
import { Button } from "@/components/ui/Button";
import { Eyebrow } from "@/components/storyhour/Editorial";
import { Mail, CheckCircle2, AlertCircle } from "lucide-react";

type InquiryType = "General Inquiry" | "Audiobooks" | "Performance Booking" | "Collaboration";

export default function ContactClient({ contactData }: { contactData: any }) {
  const searchParams = useSearchParams();
  
  // Parse context from URL
  const queryType = searchParams.get("type");
  const queryPerformance = searchParams.get("performance");

  let initialType: InquiryType = "General Inquiry";
  if (queryType === "performance") initialType = "Performance Booking";
  else if (queryType === "audiobook") initialType = "Audiobooks";
  else if (queryType === "collaboration") initialType = "Collaboration";

  // Format performance slug to readable name
  const formatSlug = (slug: string) => {
    if (slug === "ramayana-puppet-show") return "Ramayana Puppet Show";
    if (slug === "ramayana") return "Ramayana";
    if (slug === "indian-independence") return "A Brief History of Indian Independence";
    if (slug === "taathamma-kathalu") return "Taathamma Kathalu";
    return slug.split('-').map(word => word.charAt(0).toUpperCase() + word.slice(1)).join(' ');
  };

  const contextMessage = queryPerformance 
    ? `I am interested in enquiring about the ${formatSlug(queryPerformance)}.`
    : "";

  const [formData, setFormData] = useState({
    name: "",
    email: "",
    type: initialType,
    message: contextMessage
  });

  const [status, setStatus] = useState<"idle" | "submitting" | "success" | "error">("idle");

  const handleChange = (e: React.ChangeEvent<HTMLInputElement | HTMLTextAreaElement | HTMLSelectElement>) => {
    setFormData(prev => ({
      ...prev,
      [e.target.name]: e.target.value
    }));
  };

  const handleSubmit = (e: React.FormEvent) => {
    e.preventDefault();
    setStatus("submitting");

    // Mock API submission
    setTimeout(() => {
      // Fake successful response
      setStatus("success");
      setFormData({ name: "", email: "", type: "General Inquiry", message: "" });
    }, 1500);
  };

  return (
    <>
      <Section padding="xl" className="pt-16 md:pt-24 min-h-[85vh] flex items-center">
        <Container>
          <div className="grid grid-cols-1 lg:grid-cols-12 gap-12 lg:gap-20">
            
            {/* LEFT: INFORMATION */}
            <div className="lg:col-span-5 flex flex-col justify-center">
              <div className="mb-12">
                <Eyebrow number="05">LET&apos;S CONNECT</Eyebrow>
                <Typography variant="display" className="font-serif mb-6 text-foreground leading-tight">
                  Start a conversation<br className="hidden md:block" /> through stories.
                </Typography>
                <Typography variant="large" className="text-muted leading-relaxed">
                  Whether you are looking to book a live puppet show, enquire about our audiobooks, or explore collaborations, we would love to hear from you.
                </Typography>
              </div>

              <div className="space-y-8">
                <div>
                  <Typography variant="small" className="text-vermilion tracking-widest uppercase block mb-3">
                    Email
                  </Typography>
                  <a href={`mailto:${contactData.email}`} className="text-xl font-serif font-medium text-foreground hover:text-vermilion transition-colors inline-flex items-center gap-3">
                    <Mail className="w-5 h-5 text-muted" />
                    {contactData.email}
                  </a>
                </div>

                <div>
                  <Typography variant="small" className="text-vermilion tracking-widest uppercase block mb-3">
                    Social
                  </Typography>
                  <div className="flex flex-col gap-4">
                    {contactData.social.instagram?.url && (
                      <a href={contactData.social.instagram.url} target="_blank" rel="noopener noreferrer" className="text-lg font-serif font-medium text-foreground hover:text-vermilion transition-colors inline-flex items-center gap-3 w-fit" aria-label="Visit StoryHour on Instagram">
                        @{contactData.social.instagram.handle}
                      </a>
                    )}
                    {contactData.social.youtube?.url && (
                      <a href={contactData.social.youtube.url} target="_blank" rel="noopener noreferrer" className="text-lg font-serif font-medium text-foreground hover:text-vermilion transition-colors inline-flex items-center gap-3 w-fit" aria-label="Visit StoryHour on YouTube">
                        {contactData.social.youtube.channelName}
                      </a>
                    )}
                    {/* Facebook is unverified URL, omit or render text */}
                    {contactData.social.facebook?.name && !contactData.social.facebook?.url && (
                      <span className="text-lg font-serif font-medium text-foreground inline-flex items-center gap-3 w-fit">
                        {contactData.social.facebook.name}
                      </span>
                    )}
                  </div>
                </div>
              </div>
            </div>

            {/* RIGHT: CONTACT FORM */}
            <div className="lg:col-span-7 flex flex-col justify-center">
              <div className="bg-surface border border-border/50 rounded-2xl p-8 md:p-12 shadow-sm">
                
                {status === "success" ? (
                  <div className="flex flex-col items-center justify-center text-center py-12 px-4 h-full min-h-[400px]">
                    <div className="w-16 h-16 bg-green-500/10 rounded-full flex items-center justify-center mb-6">
                      <CheckCircle2 className="w-8 h-8 text-green-600" />
                    </div>
                    <Typography variant="h2" className="mb-4">Message Sent Successfully</Typography>
                    <Typography variant="body" className="text-muted mb-8 max-w-md">
                      Thank you for reaching out to StoryHour. We have received your inquiry and will get back to you shortly.
                    </Typography>
                    <Button onClick={() => setStatus("idle")}>
                      Send Another Message
                    </Button>
                    <p className="text-xs text-muted/50 mt-8">
                      Note: Form submission is currently mocked for the frontend preview. Backend integration is required for production delivery.
                    </p>
                  </div>
                ) : (
                  <form onSubmit={handleSubmit} className="flex flex-col gap-6">
                    <Typography variant="h3" className="font-serif mb-2">Send an Enquiry</Typography>
                    
                    {queryPerformance && (
                      <div className="bg-vermilion/5 border border-vermilion/20 rounded-lg p-4 mb-2 flex items-start gap-3">
                        <div className="mt-0.5">
                          <CheckCircle2 className="w-4 h-4 text-vermilion" />
                        </div>
                        <Typography variant="small" className="text-foreground font-medium">
                          Enquiring about: <span className="font-serif italic text-vermilion">{formatSlug(queryPerformance)}</span>
                        </Typography>
                      </div>
                    )}

                    <div className="grid grid-cols-1 md:grid-cols-2 gap-6">
                      <div className="flex flex-col gap-2">
                        <label htmlFor="name" className="text-sm font-semibold tracking-wide uppercase text-muted">Your Name</label>
                        <input 
                          type="text" 
                          id="name" 
                          name="name" 
                          required
                          value={formData.name}
                          onChange={handleChange}
                          className="px-4 py-3 bg-background border border-border/60 rounded-md focus:outline-none focus:ring-2 focus:ring-vermilion focus:border-transparent transition-all"
                          placeholder="Jane Doe"
                        />
                      </div>
                      <div className="flex flex-col gap-2">
                        <label htmlFor="email" className="text-sm font-semibold tracking-wide uppercase text-muted">Email Address</label>
                        <input 
                          type="email" 
                          id="email" 
                          name="email" 
                          required
                          value={formData.email}
                          onChange={handleChange}
                          className="px-4 py-3 bg-background border border-border/60 rounded-md focus:outline-none focus:ring-2 focus:ring-vermilion focus:border-transparent transition-all"
                          placeholder="jane@example.com"
                        />
                      </div>
                    </div>

                    <div className="flex flex-col gap-2">
                      <label htmlFor="type" className="text-sm font-semibold tracking-wide uppercase text-muted">Inquiry Type</label>
                      <select 
                        id="type" 
                        name="type" 
                        required
                        value={formData.type}
                        onChange={handleChange}
                        className="px-4 py-3 bg-background border border-border/60 rounded-md focus:outline-none focus:ring-2 focus:ring-vermilion focus:border-transparent transition-all appearance-none cursor-pointer"
                      >
                        <option value="General Inquiry">General Inquiry</option>
                        <option value="Audiobooks">Audiobooks</option>
                        <option value="Performance Booking">Performance Booking</option>
                        <option value="Collaboration">Collaboration</option>
                      </select>
                    </div>

                    <div className="flex flex-col gap-2">
                      <label htmlFor="message" className="text-sm font-semibold tracking-wide uppercase text-muted">Message</label>
                      <textarea 
                        id="message" 
                        name="message" 
                        required
                        rows={5}
                        value={formData.message}
                        onChange={handleChange}
                        className="px-4 py-3 bg-background border border-border/60 rounded-md focus:outline-none focus:ring-2 focus:ring-vermilion focus:border-transparent transition-all resize-none"
                        placeholder="How can we help you?"
                      ></textarea>
                    </div>

                    {status === "error" && (
                      <div className="flex items-center gap-2 text-red-600 bg-red-50 p-3 rounded-md text-sm">
                        <AlertCircle className="w-4 h-4 shrink-0" />
                        <span id="form-error">There was a problem sending your message. Please try again.</span>
                      </div>
                    )}

                    <div className="mt-4">
                      <Button 
                        type="submit" 
                        size="lg" 
                        className="w-full md:w-auto min-w-[200px]"
                        disabled={status === "submitting"}
                        aria-disabled={status === "submitting"}
                      >
                        {status === "submitting" ? "Sending..." : "Send Message"}
                      </Button>
                    </div>
                  </form>
                )}

              </div>
            </div>

          </div>
        </Container>
      </Section>
    </>
  );
}
