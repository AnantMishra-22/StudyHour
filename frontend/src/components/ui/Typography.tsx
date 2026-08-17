import React from "react";

export type TypographyVariant =
  | "display"
  | "h1"
  | "h2"
  | "h3"
  | "large"
  | "body"
  | "small"
  | "label";

interface TypographyProps extends React.HTMLAttributes<HTMLElement> {
  variant?: TypographyVariant;
  as?: React.ElementType;
}

export function Typography({
  variant = "body",
  className = "",
  as,
  children,
  ...props
}: TypographyProps) {
  // Map variants to default HTML elements if not overridden
  const defaultElements: Record<TypographyVariant, React.ElementType> = {
    display: "h1",
    h1: "h1",
    h2: "h2",
    h3: "h3",
    large: "p",
    body: "p",
    small: "p",
    label: "span",
  };

  const Component = as || defaultElements[variant];

  // The CSS classes are defined in globals.css using clamp()
  const variantClasses = `text-${variant}`;

  return (
    <Component className={`${variantClasses} ${className}`} {...props}>
      {children}
    </Component>
  );
}
