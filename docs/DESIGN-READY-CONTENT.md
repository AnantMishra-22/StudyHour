# StoryHour — Design-Ready Content & Asset Guide

> Generated: 2026-08-17 10:11 UTC  
> **Status**: FROZEN SOURCE OF TRUTH (Approved for UI/Frontend Development)  
> All data in `data/*.json` has been validated, normalized, and verified.

---

## 1. Approved Brand Identity

- **Brand Name**: StoryHourGlobal / StoryHour UK
- **Tagline**: *"Stories That Live Beyond Time"*
- **Core Mission**: Bringing Indian mythology, culture, and history to life through soulful audiobooks, skits, and puppet storytelling — crafted for children and adults across generations.
- **Primary Logo**: `source-archive/brand/tp-logo.png` (500×500 PNG)
- **Wordmark Banner**: `source-archive/brand/story-hour-logo-1.png` (1920×1200 PNG)
- **Favicon**: `source-archive/brand/cropped-tp-logo.png` (512×512 PNG)
- **Vector Logo Status**: `vectorLogoAvailable: false` (SVG reconstruction can be handled during UI phase)
- **Contact Email**: `info@storyhourglobal.com`
- **Social Profiles**:
  - Instagram: `https://www.instagram.com/storyhourglobal` (`@storyhourglobal`)
  - YouTube: `https://www.youtube.com/@StoryHourUK` (`StoryHour UK`)
  - Facebook: `Neelima Penumarthy` (profile link pending owner confirmation)

---

## 2. Core Stories & Language Editions (3 Stories, 6 Editions)

### 1. Ramayana (`ramayana`) — *Indian Mythology*
- **Description**: The Ramayana is one of India’s most revered epics, passed down through generations. Carefully written and narrated, each version captures the emotion, values, and cultural depth of the epic — perfect for families, students, and anyone seeking to experience Indian mythology through storytelling.
- **Themes**: Devotion, Duty, Courage, Righteousness, Mythology
- **Editions**:
  1. **English Audiobook** (`ramayana-english`): $84.99 USD — Cover: `source-archive/images/WhatsApp-Image-2026-01-19-at-17.28.53.jpeg` (1600×1600)
  2. **Hindi Audiobook** (`ramayana-hindi`): $74.99 USD — Cover: `source-archive/images/WhatsApp-Image-2026-01-19-at-17.30.26.jpeg` (1600×1600)
  3. **Telugu Audiobook** (`ramayana-telugu`): $64.99 USD — Cover: `source-archive/images/WhatsApp-Image-2026-01-19-at-17.28.56.jpeg` (1600×1600)

### 2. A Brief History of Indian Independence (`indian-independence`) — *Indian History*
- **Description**: Spanning from the Mughal era to Mahatma Gandhi, this audiobook explains how India came under colonial rule and how its people fought to regain independence. Designed to make history accessible through engaging storytelling.
- **Themes**: Independence, Freedom Struggle, History, Gandhi
- **Editions**:
  1. **English Audiobook** (`indian-independence-english`): $54.99 USD — Cover: `source-archive/images/WhatsApp-Image-2026-01-19-at-17.23.30.jpeg` (1080×1080)
  2. **Hindi Audiobook** (`indian-independence-hindi`): $34.99 USD — Cover: `source-archive/images/WhatsApp-Image-2026-01-19-at-17.23.33.jpeg` (1080×1080)

### 3. Taathamma Kathalu (`taathamma-kathalu`) — *Telugu Folk Stories*
- **Description**: Short Telugu stories inspired by age-old proverbs (*samethalu*) passed down through generations. Told in a warm, grandmotherly storytelling style reflecting everyday life, values, humor, and wisdom.
- **Themes**: Folk Wisdom, Proverbs, Samethalu, Family, Telugu Culture
- **Edition**:
  1. **Telugu Audiobook** (`taathamma-kathalu-telugu`): Price `null` (enquiry/store setup pending) — Cover: `source-archive/products/SamthaluClosingCover-scaled.jpg` (2560×2560)

---

## 3. Performances (1 Live Production)

### Ramayana — An Ancient Indian Epic (Puppet Show) (`ramayana-puppet-show`)
- **Entity Type**: Performance (`puppet-show`)
- **Related Story**: `ramayana`
- **Languages Available**: English, Hindi, German, French, Italian, Gujarati, Spanish, British Sign Language
- **Booking Status**: Enquiry-based (`price: { amount: null, currency: null }`)
- **Media Accreditations**: Profiled on BBC (2019)
- **Hero Image / Banner**: `source-archive/images/thumbnails-english-main.jpg` (1920×1080)

---

## 4. Trailers & Video Embeds (11 Verified Embeds)

| Video ID | Title | Content Type | Related Entity | Language | Code |
|---|---|---|---|---|---|
| `4up2VdHiO5I` | Ramayana : Prologue | `audiobook-preview` | `ramayana` | English | `en` |
| `arzOYkbxwX8` | Ramayan : Amuq | `audiobook-preview` | `ramayana` | Hindi | `hi` |
| `gR3TuESZXos` | Ramayanam : Peetika | `audiobook-preview` | `ramayana` | Telugu | `te` |
| `NiT5Xqojmew` | Diwali Puppet Show - English Trailer | `performance-trailer` | `ramayana-puppet-show` | English | `en` |
| `vcZeX0jPYg4` | British Sign Language - Ramayana Puppet Show Trailer | `performance-trailer` | `ramayana-puppet-show` | British Sign Language | `bfi` |
| `AzC0gAwdnB8` | Ramayana Puppet Show - ITALIAN TRAILER | `performance-trailer` | `ramayana-puppet-show` | Italian | `it` |
| `1otr4iUMGbU` | Ramayana Puppet Show - HINDI TRAILER | `performance-trailer` | `ramayana-puppet-show` | Hindi | `hi` |
| `HsydAAzQ9_A` | Ramayana Puppet Show - GERMAN TRAILER | `performance-trailer` | `ramayana-puppet-show` | German | `de` |
| `cO8Ge_EA5aI` | Ramayana Puppet Show - SPANISH TRAILER | `performance-trailer` | `ramayana-puppet-show` | Spanish | `es` |
| `nwtBvM8RuR0` | Ramayana Puppet Show - FRENCH TRAILER | `performance-trailer` | `ramayana-puppet-show` | French | `fr` |
| `_LKCR7skLgc` | Ramayana Puppet Show - GUJARATI TRAILER | `performance-trailer` | `ramayana-puppet-show` | Gujarati | `gu` |

---

## 5. Authentic Media Summary (46 Unique Curated Visual Assets)

All items documented with dimensions and recommended UI placements in [`data/media-authentic.json`](file:///c:/Users/anant/Downloads/StudyHour/data/media-authentic.json):

- **Brand Assets (4)**: Primary logo, wordmark banner, and square favicon icons.
- **Story Cover Artworks (6)**: Master high-res cover files for all 6 editions in [`data/story-artwork.json`](file:///c:/Users/anant/Downloads/StudyHour/data/story-artwork.json).
- **Puppet Characters & Stage Craft (8)**: Close-up carving of Sita, Hanuman on stage, stage setup banners, and puppet portraits.
- **Live Performance Photography (6)**: Grand Finale ensemble shot, atmospheric stage portraits (`RAZ_8013`, `RAZ_8127`), and live performance scenes.
- **Event & Community Outreach (7)**: Traditional lamp lighting ceremony, performances at Spanish School London and Kendriya Vidyalaya Uppal, and community events.
- **People & Audience (2)**: Real community attendees and young participants.
- **Historical Story Art (12)**: Archival educational imagery supporting the Indian Independence story narrative.

*All generic stock photography (Pexels, Indonesian Wayang Kulit, Turkish street puppetry, etc.) has been excluded.*

---

## 6. Frontend Architectural Directives

1. **Language Display**: Use standard `"Gujarati"` throughout UI.
2. **Pricing Display**: Only display numeric prices for editions with valid amount (`amount !== null`). For Taathamma Kathalu and Puppet Show, show "Enquire Now" or "Coming Soon".
3. **Contact Display**: Display `info@storyhourglobal.com` and social links. Do **not** render the legacy Los Angeles address.
4. **Team Display**: Render team section only when real owner biographies are supplied (or show qualitative "About the Creators" mission statement).
