import React from "react";

interface ContainerProps extends React.HTMLAttributes<HTMLDivElement> {
  as?: React.ElementType;
}

export function Container({ className = "", as: Component = "div", children, ...props }: ContainerProps) {
  return (
    <Component
      className={`mx-auto w-full max-w-7xl px-4 md:px-8 lg:px-12 ${className}`}
      {...props}
    >
      {children}
    </Component>
  );
}
