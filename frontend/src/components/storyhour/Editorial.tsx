import React from "react";
import { Typography } from "../ui/Typography";

export function Eyebrow({ children, number }: { children: React.ReactNode; number?: string }) {
  return (
    <div className="flex items-center gap-4 mb-6">
      {number && (
        <span className="text-xs font-serif text-vermilion tracking-widest">{number}</span>
      )}
      <Typography variant="label" className="text-foreground tracking-[0.15em]">
        {children}
      </Typography>
    </div>
  );
}

export function NarrativeRule() {
  return (
    <div className="flex items-center justify-center py-12">
      <div className="h-px w-12 bg-border"></div>
      <div className="mx-4 text-vermilion/40 text-xl font-serif">&sim;</div>
      <div className="h-px w-12 bg-border"></div>
    </div>
  );
}

export function ChapterLabel({ number, title }: { number: string | number; title: string }) {
  return (
    <div className="flex flex-col items-center justify-center text-center py-8">
      <span className="text-[10px] uppercase tracking-[0.2em] text-muted mb-2">CHAPTER {number}</span>
      <Typography variant="h3" className="font-serif italic text-foreground">
        {title}
      </Typography>
    </div>
  );
}

export function PullQuote({ children, author }: { children: React.ReactNode; author?: string }) {
  return (
    <figure className="my-12 px-6 md:px-12 border-l-2 border-vermilion/30 py-2">
      <blockquote className="text-2xl md:text-3xl font-serif leading-relaxed text-foreground mb-4">
        "{children}"
      </blockquote>
      {author && (
        <figcaption className="text-sm font-medium tracking-wider text-muted uppercase">
          — {author}
        </figcaption>
      )}
    </figure>
  );
}
