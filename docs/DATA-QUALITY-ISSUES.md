# Data Quality Issues & Anomaly Log

> Generated: 2026-08-17  
> **Status**: Resolved in normalized dataset. None of these legacy flaws exist in `data/*.json`.

---

## 1. Contact Page Anomaly: Legacy Los Angeles Map & Address

- **Legacy Source Finding**: The legacy WordPress Contact page template included an embedded Google Map and address text:
  ```
  254 S Windsor Blvd, Los Angeles, CA 90004
  ```
- **Analysis**: This is a default placeholder from the imported WordPress theme (`startertemplatecloud.com`). It completely contradicts StoryHour's verified operating geography in the UK (domain `.co.uk`, channel *StoryHour UK*, performances in London) and India.
- **Status in Dataset**: `exclude-from-new-site-unless-owner-confirms`
- **Resolution**: This address is **strictly excluded** from all normalized data collections (`data/site.json`, `data/contact.json`). Only verified email (`info@storyhourglobal.com`) and social media channels are included.

---

## 2. "Free Shipping" Concatenated in Price Strings

- **Legacy Source Finding**: WooCommerce scraped price fields contained strings like `"$84.99& Free Shipping"`, `"$34.99& Free Shipping"`, and `"& Free Shipping"` on digital audiobooks and live performances.
- **Resolution**: Normalized to strict numeric fields:
  ```json
  "price": { "amount": 84.99, "currency": "USD" }
  ```
  `"Free Shipping"` has been completely expunged from all normalized commerce data.

---

## 3. Scraper Language Misclassification

- **Legacy Scraper Flaw**: Scraper assigned `Telugu` to English and Hindi products.
- **Resolution**:
  - `everest-series` -> **English** (`en`)
  - `kilimanjaro-set` -> **Hindi** (`hi`)
  - `rockies-line` -> **Telugu** (`te`)
  - `alps-edition` -> **Hindi** (`hi`)
  - `himalaya-range` -> **English** (`en`)
  - `taathamma-kathalu-telugu-audiobook` -> **Telugu** (`te`)

---

## 4. Generic Stock Puppet Imagery in Media Library

- **Legacy Source Finding**: The WordPress uploads directory contained 38+ generic stock photos from Pexels, Indonesian *Wayang Kulit* leather puppets, Turkish street puppetry (*Ankara*), and shadow puppet silhouettes that have no relation to StoryHour's productions.
- **Resolution**: All generic stock items marked `stock-template` and excluded from `data/media-authentic.json` and `data/gallery.json`.

---

## 5. Legacy Spelling of Gujarati ("Gujarathi")

- **Legacy Source Finding**: Written as `"Gujarathi"` in product descriptions.
- **Resolution**: Normalized to standard modern English spelling **"Gujarati"** (`gu`) across UI entities while retaining legacy spelling in source audit notes.

---

## 6. Temporary Homepage H1

- **Legacy Source Finding**: Homepage H1 was `"A Better StoryHour Experience Is Coming Soon!"`.
- **Resolution**: Flagged as a temporary maintenance notice. Excluded from core brand copy. Replaced with authentic tagline: *"Stories That Live Beyond Time"*.

---

## 7. Placeholder Team Records on About Page

- **Legacy Source Finding**: 4 team member cards displaying `"Name Lastname"`.
- **Resolution**: Stored with `"name": null` and explicit placeholder flags in `data/people.json`. Will not be rendered as live profiles until owner provides verified bios.

---

## 8. Dummy Blog Posts

- **Legacy Source Finding**: 7 generic blog posts from default WordPress template.
- **Resolution**: Classified as `legacy-template` in `data/legacy-routes.json` with recommended action `410 Gone`. Excluded from stories.
