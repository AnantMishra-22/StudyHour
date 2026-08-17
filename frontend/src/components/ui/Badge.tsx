import React from "react";

export interface BadgeProps extends React.HTMLAttributes<HTMLSpanElement> {
  variant?: "default" | "outline" | "sand" | "vermilion";
}

export function Badge({ className = "", variant = "default", ...props }: BadgeProps) {
  const baseClasses = "inline-flex items-center rounded-full px-2.5 py-0.5 text-xs font-medium transition-colors focus:outline-none focus:ring-2 focus:ring-vermilion focus:ring-offset-2";
  
  const variants = {
    default: "bg-surface text-foreground border border-border",
    outline: "text-foreground border border-border",
    sand: "bg-sand text-foreground",
    vermilion: "bg-vermilion text-white",
  };
  
  return (
    <span className={`${baseClasses} ${variants[variant]} ${className}`} {...props} />
  );
}
