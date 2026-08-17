import React from "react";

interface SectionProps extends React.HTMLAttributes<HTMLElement> {
  as?: React.ElementType;
  padding?: "none" | "sm" | "md" | "lg" | "xl";
  background?: "page" | "light" | "sand" | "indigo" | "dark" | "vermilion";
}

export function Section({
  className = "",
  as: Component = "section",
  padding = "lg",
  background = "page",
  children,
  ...props
}: SectionProps) {
  const paddings = {
    none: "",
    sm: "py-8 md:py-12",
    md: "py-12 md:py-16 lg:py-24",
    lg: "py-16 md:py-24 lg:py-32",
    xl: "py-24 md:py-32 lg:py-48",
  };

  const backgrounds = {
    page: "bg-background text-foreground",
    light: "bg-surface text-foreground",
    sand: "bg-sand text-foreground",
    indigo: "bg-indigo text-white",
    dark: "bg-[#111111] text-white", // Near-charcoal dark surface
    vermilion: "bg-vermilion text-white",
  };

  return (
    <Component
      className={`${paddings[padding]} ${backgrounds[background]} ${className}`}
      {...props}
    >
      {children}
    </Component>
  );
}
