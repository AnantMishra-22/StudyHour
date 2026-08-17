import React from "react";
import Image from "next/image";
import { Typography } from "../ui/Typography";
import { Play } from "lucide-react";

interface TrailerCardProps {
  youtubeId: string;
  title: string;
  thumbnailUrl: string;
  language: string;
  contentType: string;
}

export function TrailerCard({ title, thumbnailUrl, language, contentType }: TrailerCardProps) {
  const formattedType = contentType === "audiobook-preview" ? "Audiobook Preview" : "Performance Trailer";
  
  // Extract main title and subtitle
  // Expected formats like "Ramayana : Prologue" -> Main: "Ramayana", Sub: "Prologue"
  const splitTitle = title.split(" : ");
  const mainTitle = splitTitle[0].trim().toUpperCase();
  const subTitle = splitTitle.length > 1 ? splitTitle[1].trim() : title;
  
  return (
    <div className="group cursor-pointer flex flex-col">
      <div className="relative aspect-video w-full overflow-hidden mb-4 bg-surface rounded-sm">
        <Image
          src={thumbnailUrl}
          alt={`Thumbnail for ${title}`}
          fill
          className="object-cover transition-transform duration-700 group-hover:scale-105"
          unoptimized 
        />
        <div className="absolute inset-0 bg-black/10 transition-colors group-hover:bg-black/30 flex items-center justify-center">
          <div className="flex h-14 w-14 items-center justify-center rounded-full bg-vermilion/90 text-white shadow-lg backdrop-blur-sm transition-transform group-hover:scale-110 group-hover:bg-vermilion">
            <Play className="h-5 w-5 fill-current ml-1" />
          </div>
        </div>
      </div>
      
      <div className="flex flex-col space-y-1">
        <Typography variant="label" className="text-vermilion tracking-widest">{mainTitle}</Typography>
        <Typography variant="h3" className="font-serif group-hover:text-vermilion transition-colors mt-1 mb-1 line-clamp-2">
          {subTitle}
        </Typography>
        <span className="text-sm text-muted">
          {language} <span className="mx-1.5 opacity-50">&middot;</span> {formattedType}
        </span>
      </div>
    </div>
  );
}
