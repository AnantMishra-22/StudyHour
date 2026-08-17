import type { Metadata } from "next";
import { Inter, Playfair_Display } from "next/font/google";
import "./globals.css";

const inter = Inter({
  variable: "--font-inter",
  subsets: ["latin"],
});

const playfair = Playfair_Display({
  variable: "--font-playfair",
  subsets: ["latin"],
});

export const metadata: Metadata = {
  title: "StoryHour | Stories That Live Beyond Time",
  description: "Bringing Indian mythology, culture, and history to life through soulful audiobooks, skits, and puppet storytelling.",
};

export default function RootLayout({
  children,
}: Readonly<{
  children: React.ReactNode;
}>) {
  return (
    <html lang="en" className={`${inter.variable} ${playfair.variable}`}>
      <body
        className="antialiased min-h-screen bg-background text-foreground selection:bg-vermilion selection:text-white"
      >
        {children}
      </body>
    </html>
  );
}
