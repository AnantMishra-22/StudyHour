import React from "react";
import Link from "next/link";
import Image from "next/image";
import { Container } from "../ui/Container";
import { Search, Menu } from "lucide-react";
import { Button } from "../ui/Button";

export function Header() {
  return (
    <header className="sticky top-0 z-50 w-full border-b border-border/30 bg-background/95 backdrop-blur supports-[backdrop-filter]:bg-background/80">
      <Container>
        <div className="flex h-20 items-center justify-between">
          <div className="flex items-center gap-6 md:gap-10">
            <Link href="/" className="flex items-center space-x-2">
              <Image 
                src="/brand/logo.png" 
                alt="StoryHour Logo" 
                width={160} 
                height={50}
                className="h-10 md:h-12 w-auto object-contain"
                priority
              />
            </Link>
            <nav className="hidden md:flex gap-8">
              <Link
                href="/stories"
                className="text-sm font-medium transition-colors hover:text-vermilion"
              >
                Stories
              </Link>
              <Link
                href="/performances"
                className="text-sm font-medium transition-colors hover:text-vermilion"
              >
                Performances
              </Link>
              <Link
                href="/watch"
                className="text-sm font-medium transition-colors hover:text-vermilion"
              >
                Watch
              </Link>
              <Link
                href="/about"
                className="text-sm font-medium transition-colors hover:text-vermilion"
              >
                About
              </Link>
              <Link
                href="/contact"
                className="text-sm font-medium transition-colors hover:text-vermilion"
              >
                Contact
              </Link>
            </nav>
          </div>
          
          <div className="flex items-center gap-4">
            <Button variant="ghost" size="icon" className="hidden md:flex" aria-label="Search">
              <Search className="h-5 w-5" />
            </Button>
            <Button variant="ghost" size="icon" className="md:hidden" aria-label="Menu">
              <Menu className="h-6 w-6" />
            </Button>
          </div>
        </div>
      </Container>
    </header>
  );
}
