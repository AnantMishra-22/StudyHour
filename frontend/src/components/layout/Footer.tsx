import React from "react";
import Link from "next/link";
import Image from "next/image";
import { Container } from "../ui/Container";
import siteData from "../../../public/data/site.json";

export function Footer() {
  const currentYear = new Date().getFullYear();

  return (
    <footer className="bg-[#111111] text-white py-16 md:py-24">
      <Container>
        <div className="grid gap-12 md:grid-cols-12 mb-16 border-b border-white/10 pb-16">
          <div className="md:col-span-5">
            <Link href="/" className="mb-6 inline-block">
              {/* Using a brightened or white logo for the dark background */}
              <Image 
                src="/brand/logo.png" 
                alt="StoryHour Logo" 
                width={160} 
                height={50}
                className="h-10 w-auto object-contain brightness-0 invert opacity-90 hover:opacity-100 transition-opacity"
              />
            </Link>
            <p className="max-w-md text-sm text-white/60 leading-relaxed">
              Bringing Indian mythology, culture, and history to life through soulful audiobooks, skits, and puppet storytelling. Rooted in tradition, made for today.
            </p>
          </div>
          
          <div className="md:col-span-3 md:col-start-7">
            <h3 className="mb-6 text-xs font-semibold tracking-[0.2em] text-white/40 uppercase">Explore</h3>
            <ul className="space-y-4">
              <li>
                <Link href="/stories" className="text-sm text-white/70 transition-colors hover:text-white">
                  Stories
                </Link>
              </li>
              <li>
                <Link href="/performances" className="text-sm text-white/70 transition-colors hover:text-white">
                  Performances
                </Link>
              </li>
              <li>
                <Link href="/watch" className="text-sm text-white/70 transition-colors hover:text-white">
                  Watch
                </Link>
              </li>
              <li>
                <Link href="/about" className="text-sm text-white/70 transition-colors hover:text-white">
                  About
                </Link>
              </li>
            </ul>
          </div>
          
          <div className="md:col-span-3">
            <h3 className="mb-6 text-xs font-semibold tracking-[0.2em] text-white/40 uppercase">Connect</h3>
            <ul className="space-y-4">
              <li>
                <a href={`mailto:${siteData.contact.email}`} className="text-sm text-white/70 transition-colors hover:text-white">
                  {siteData.contact.email}
                </a>
              </li>
              {siteData.contact.social.instagram?.url && (
                <li>
                  <a href={siteData.contact.social.instagram.url} target="_blank" rel="noopener noreferrer" className="text-sm text-white/70 transition-colors hover:text-white">
                    Instagram
                  </a>
                </li>
              )}
              {siteData.contact.social.youtube?.url && (
                <li>
                  <a href={siteData.contact.social.youtube.url} target="_blank" rel="noopener noreferrer" className="text-sm text-white/70 transition-colors hover:text-white">
                    YouTube
                  </a>
                </li>
              )}
            </ul>
          </div>
        </div>
        
        <div className="flex flex-col items-center justify-between sm:flex-row">
          <p className="text-xs text-white/40">
            &copy; {currentYear} {siteData.brand.name}. All rights reserved.
          </p>
          <div className="mt-4 flex space-x-6 sm:mt-0">
            <Link href="/privacy" className="text-xs text-white/40 transition-colors hover:text-white">
              Privacy Policy
            </Link>
            <Link href="/terms" className="text-xs text-white/40 transition-colors hover:text-white">
              Terms of Service
            </Link>
          </div>
        </div>
      </Container>
    </footer>
  );
}
