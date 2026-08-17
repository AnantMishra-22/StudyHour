import React from "react";
import Image from "next/image";
import Link from "next/link";
import { Typography } from "../ui/Typography";
import { LanguageChip } from "./LanguageChip";
import { Button } from "../ui/Button";

interface StoryEdition {
  id: string;
  language: string;
  languageCode: string;
}

export interface StoryCardProps {
  id: string;
  title: string;
  subtitle?: string;
  coverImage: string;
  editions: StoryEdition[];
  priceDisplay?: string;
}

export function StoryCard({ id, title, subtitle, coverImage, editions, priceDisplay }: StoryCardProps) {
  return (
    <div className="group flex flex-col">
      <Link href={`/stories/${id}`} className="relative block overflow-hidden mb-6 aspect-square bg-surface/50 rounded-lg">
        <Image
          src={`/${coverImage}`}
          alt={`Cover for ${title}`}
          fill
          className="object-cover transition-transform duration-700 group-hover:scale-105"
        />
      </Link>
      
      <div className="flex flex-col space-y-3">
        <Typography variant="label" className="text-muted text-[10px]">AUDIOBOOK COLLECTION</Typography>
        
        <div>
          <Link href={`/stories/${id}`}>
            <Typography variant="h3" className="mb-1 transition-colors group-hover:text-vermilion">
              {title}
            </Typography>
          </Link>
          {subtitle && (
            <Typography variant="body" className="text-muted mt-1">
              {subtitle}
            </Typography>
          )}
        </div>
        
        <div className="flex flex-wrap gap-4 pt-1">
          {editions.map((edition) => (
            <LanguageChip 
              key={edition.id} 
              languageCode={edition.languageCode} 
              languageName={edition.language} 
            />
          ))}
        </div>
        
        {priceDisplay && (
          <Typography variant="small" className="text-muted font-medium pt-2">
            {priceDisplay}
          </Typography>
        )}
        
        <div className="pt-4 flex items-center gap-4">
          <Link href={`/stories/${id}`} className="text-sm font-semibold tracking-wide hover:text-vermilion transition-colors border-b border-transparent hover:border-vermilion pb-0.5">
            EXPLORE STORY
          </Link>
          <Link href={`/stories/${id}#preview`} className="text-sm text-muted hover:text-foreground transition-colors pb-0.5">
            Preview
          </Link>
        </div>
      </div>
    </div>
  );
}
