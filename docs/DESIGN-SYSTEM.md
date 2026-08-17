# StoryHour Global Design System

> Generated: 2026-08-17 (Refined)

## 1. Visual Direction
The StoryHour design system reflects a **contemporary cultural storytelling platform**. It is designed to feel editorial, cinematic, warm, and premium.
We rely heavily on authentic photography, rich typography, and deliberate whitespace rather than decorative clichés (e.g. no mandalas, paisley, or stereotypical fonts).

## 2. Typography
- **Display & Headings**: `Playfair Display` (Google Fonts). Used for large expressive typography that conveys the timelessness of the stories.
- **Body & UI**: `Inter` (Google Fonts). Highly legible sans-serif for reading comfort.
- **Hindi Script**: `Noto Sans Devanagari` (System fallback).
- **Telugu Script**: `Noto Sans Telugu` (System fallback).

### Scale
- **Display**: `clamp(3.5rem, 5vw + 1rem, 5.5rem)`
- **H1**: `clamp(2.5rem, 4vw + 1rem, 4.25rem)`
- **H2**: `clamp(2rem, 3vw + 0.5rem, 3.25rem)`
- **H3**: `clamp(1.5rem, 2vw + 0.5rem, 2.25rem)`

## 3. Color Palette
- **Background**: `#F7F2E8` — A warm, paper-like background.
- **Surface**: `#FCFAF5` — For slight elevation above the background (cards).
- **Foreground**: `#211E1A` — Soft black for text readability.
- **StoryHour Vermilion**: `#9E3028` — Primary brand accent, used for prominent interactions.
- **Vermilion Dark**: `#70201B` — Hover states for primary actions.
- **Deep Indigo**: `#29344D` — Secondary brand color, used for high-impact cinematic sections.
- **Near-Charcoal (Dark)**: `#111111` — Deep contrast color used for the Footer.
- **Muted Gold**: `#B38A47` — Subtle accent.
- **Sand**: `#E8DDCC` — Muted background accent.
- **Muted**: `#756F67` — Secondary text.
- **Border**: `#D9D0C4` — Soft dividers.

## 4. Layout & Spacing
- **Grid**: A fluid flex/grid system centered inside a max-width container (1280px).
- **Whitespace**: Editorial sections use generous vertical spacing (`py-16` to `py-32`) to separate concerns and create breathing room.
- **Corners**: Subtle rounding (`4px` to `8px` for most components, up to `16px` for large images) to soften the interface without making it bubbly.
- **Shadows**: Removed or minimal, prioritizing surface contrast and borders.
- **Section Tokens**: Standardized section treatments including `surface-page`, `surface-light`, `surface-sand`, `surface-indigo`, and `surface-dark`.

## 5. Reusable Components
1. **Primitives**: `Button`, `Badge`, `Typography`, `Container`, `Section`.
2. **Editorial**: `Eyebrow`, `NarrativeRule`, `ChapterLabel`, `PullQuote`.
3. **Domain Specific**: `StoryCard`, `FeaturedStoryCard`, `TrailerCard`, `LanguageChip`, `Header`, `Footer`.
