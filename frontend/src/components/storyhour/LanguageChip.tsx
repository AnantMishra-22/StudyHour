import React from "react";

interface LanguageChipProps {
  languageCode: string;
  languageName: string;
}

export function LanguageChip({ languageCode, languageName }: LanguageChipProps) {
  // Use a specific font based on the language
  let fontClass = "";
  if (languageCode === "hi") fontClass = "font-hindi font-medium";
  else if (languageCode === "te") fontClass = "font-telugu font-medium";
  else fontClass = "font-sans";

  return (
    <span className={`${fontClass} text-sm text-foreground/90 border-b border-border hover:border-vermilion hover:text-vermilion transition-colors cursor-default pb-0.5`}>
      {languageName}
    </span>
  );
}
