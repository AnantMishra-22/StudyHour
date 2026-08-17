import React from "react";
import Image from "next/image";
import Link from "next/link";
import { Typography } from "../ui/Typography";
import { LanguageChip } from "./LanguageChip";
import { StoryCardProps } from "./StoryCard";

export function FeaturedStoryCard({ id, title, subtitle, coverImage, editions, priceDisplay }: StoryCardProps) {
  return (
    <div className="group grid grid-cols-1 md:grid-cols-2 gap-8 md:gap-16 items-center">
      <Link href={`/stories/${id}`} className="relative block overflow-hidden aspect-square bg-surface/50 rounded-lg md:order-2">
        <Image
          src={`/${coverImage}`}
          alt={`Cover for ${title}`}
          fill
          className="object-cover transition-transform duration-700 group-hover:scale-105"
        />
      </Link>
      
      <div className="flex flex-col space-y-6 md:order-1">
        <div>
          <Typography variant="label" className="text-vermilion mb-4 block">FEATURED COLLECTION</Typography>
          <Link href={`/stories/${id}`}>
            <Typography variant="display" className="mb-4 transition-colors group-hover:text-vermilion">
              {title}
            </Typography>
          </Link>
          {subtitle && (
            <Typography variant="large" className="text-muted">
              {subtitle}
            </Typography>
          )}
        </div>
        
        <div className="pt-2">
          <Typography variant="small" className="text-muted font-medium mb-3">AVAILABLE IN</Typography>
          <div className="flex flex-wrap gap-4">
            {editions.map((edition) => (
              <LanguageChip 
                key={edition.id} 
                languageCode={edition.languageCode} 
                languageName={edition.language} 
              />
            ))}
          </div>
        </div>
        
        {priceDisplay && (
          <Typography variant="small" className="text-muted font-medium pt-1">
            {priceDisplay}
          </Typography>
        )}
        
        <div className="pt-6 flex items-center gap-6">
          <Link href={`/stories/${id}`} className="text-sm font-semibold tracking-wide hover:text-vermilion transition-colors border-b border-transparent hover:border-vermilion pb-0.5">
            EXPLORE THE FULL STORY
          </Link>
        </div>
      </div>
    </div>
  );
}
