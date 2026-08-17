import React from "react";
import { Slot } from "@radix-ui/react-slot";

export interface ButtonProps extends React.ButtonHTMLAttributes<HTMLButtonElement> {
  variant?: "primary" | "secondary" | "outline" | "ghost" | "link";
  size?: "sm" | "md" | "lg" | "icon";
  asChild?: boolean;
}

const Button = React.forwardRef<HTMLButtonElement, ButtonProps>(
  ({ className = "", variant = "primary", size = "md", asChild = false, ...props }, ref) => {
    const Comp = asChild ? Slot : "button";
    
    const baseClasses = "inline-flex items-center justify-center whitespace-nowrap rounded-md text-sm font-medium transition-colors focus-visible:outline-none focus-visible:ring-1 focus-visible:ring-vermilion disabled:pointer-events-none disabled:opacity-50";
    
    // Variant classes
    const variants = {
      primary: "bg-vermilion text-white hover:bg-vermilion-dark",
      secondary: "border border-border bg-transparent hover:bg-surface text-foreground",
      outline: "border border-border bg-transparent hover:bg-surface text-foreground",
      ghost: "hover:bg-surface text-foreground hover:text-vermilion",
      link: "text-foreground hover:text-vermilion underline-offset-4 hover:underline",
    };
    
    // Size classes
    const sizes = {
      sm: "h-8 px-3 text-xs",
      md: "h-10 px-4 py-2",
      lg: "h-12 px-8 text-base",
      icon: "h-9 w-9",
    };
    
    const combinedClasses = `${baseClasses} ${variants[variant]} ${sizes[size]} ${className}`;
    
    return (
      <Comp
        className={combinedClasses}
        ref={ref}
        {...props}
      />
    );
  }
);
Button.displayName = "Button";

export { Button };
