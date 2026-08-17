# StoryHour Homepage Design Notes

> Generated: 2026-08-17

## Section Order & Architecture
The homepage follows a deliberate narrative structure to introduce StoryHour to new and returning users:
1. **Header**: Minimal editorial header featuring the authentic StoryHour logo and clean navigation (without faux ecommerce cart).
2. **Hero**: Visually striking introduction combining the brand tagline ("Stories That Live Beyond Time") with a subtle background image from the puppet stage (`thumbnails-english-main.jpg`). Language scripts are exposed prominently.
3. **Featured Stories**: Showcases the 3 main stories. Instead of duplicating entries per language, a unified `StoryCard` consolidates the available languages as chips.
4. **StoryHour Philosophy**: Compresses the 6 legacy principles into 3 strong editorial pillars: *Rooted In Culture*, *Made To Be Heard*, and *Across Generations*.
5. **Performance Feature**: A cinematic, asymmetric section highlighting the Ramayana Puppet Show using `Hanuman-2-1-scaled.jpg`. Deep indigo background distinguishes this live arts aspect from the audiobooks.
6. **Explore by Language**: A dedicated multilingual router celebrating the typography of English, Hindi (Devanagari), and Telugu natively.
7. **Journey / About**: An editorial split-section combining the founder's message with authentic live photography (`RAZ_8127-1-scaled.jpg`).
8. **Watch & Listen**: A focused media grid of 3 verified YouTube trailers, designed to be non-blocking (render thumbnail first, play action implied).
9. **Closing CTA**: A quiet, restrained footer-adjacent section reinforcing the core mission.
10. **Footer**: Clean utility area exposing only verified contact data (`info@storyhourglobal.com` and verified social links).

## Responsive Decisions
- **Desktop (1440px+)**: Uses a max-width container (`max-w-7xl`) to prevent the design from stretching infinitely. Large typography relies on `clamp()` for fluid scaling.
- **Tablet (768px-1024px)**: Grids drop from 3 columns down to 2.
- **Mobile (390px)**: 
  - All cards and content blocks stack vertically (1 column).
  - The hero text remains large but adapts via fluid typography.
  - Spacing variables compress (e.g. padding drops from `py-24` to `py-16`).

## Asset Selection
- **Hero Image**: `source-archive/images/thumbnails-english-main.jpg` (Puppet Stage setup, used as a subtle multiply overlay).
- **Featured Stories**: `WhatsApp-Image-2026-01-19-at-17.28.53.jpeg` (Ramayana), `WhatsApp-Image-2026-01-19-at-17.23.30.jpeg` (Independence), and `SamthaluClosingCover-scaled.jpg` (Taathamma Kathalu).
- **Performance Image**: `Hanuman-2-1-scaled.jpg` (High-resolution puppet in action).
- **Journey Image**: `RAZ_8127-1-scaled.jpg` (Authentic storyteller stage action).

## Content Exclusions & Verifications
- **Commerce Elements**: "Add to Cart" and "Shop Now" have been intentionally omitted from the homepage in favor of "Explore Story" and "Watch Preview" to emphasize the editorial and cultural experience.
- **Legacy Text**: The "Coming Soon" H1 was ignored. The "Journey" section text is truncated and noted for the owner to complete.
- **Testimonials/Claims**: The BBC logo and incomplete testimonial are not rendered on the homepage per the documentation rules (awaiting owner confirmation).
- **Contact Data**: The legacy Los Angeles address is excluded.
