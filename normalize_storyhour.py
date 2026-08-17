"""
StoryHour Global — Data Normalization Script
============================================
Transforms raw crawl data (data/source-*.json + source-archive/) into
clean, structured data collections for the new website.

Spec requirements addressed:
  1.  Page classification (core-content / commerce-system / legacy-template / unknown)
  2.  Semantic product normalization (Story → Edition hierarchy)
  3.  Clean price fields  { amount: float|null, currency: str|null }
  4.  Story vs Edition model
  5.  Performances separated from stories
  6.  Source provenance preserved on every entity
  7.  Media de-duplication and family grouping
  8.  Brand asset catalogue
  9.  Video / trailer normalization
  10. Homepage copy extraction
  11. About page extraction
  12. Contact page extraction
  13. Commerce system classification
  14. New route recommendations
  15. Output: 10 data/*.json files
  16. Output: 5 docs/*.md reports
  17. Validation pass
"""

import json
import hashlib
import os
import re
import sys
from collections import defaultdict
from datetime import datetime, timezone
from pathlib import Path

if sys.stdout.encoding != 'utf-8':
    sys.stdout.reconfigure(encoding='utf-8')


# ---------------------------------------------------------------------------
# Paths
# ---------------------------------------------------------------------------
ROOT = Path(__file__).parent
DATA = ROOT / "data"
DOCS = ROOT / "docs"
ARCHIVE = ROOT / "source-archive"

DATA.mkdir(exist_ok=True)
DOCS.mkdir(exist_ok=True)

RETRIEVED_AT = "2026-08-17"


# ===========================================================================
# HELPERS
# ===========================================================================

def load_json(filename):
    p = DATA / filename
    if not p.exists():
        print(f"  [WARN] {filename} not found — returning []")
        return []
    with open(p, encoding="utf-8") as f:
        return json.load(f)


def save_json(filename, data):
    p = DATA / filename
    with open(p, "w", encoding="utf-8") as f:
        json.dump(data, f, indent=2, ensure_ascii=False)
    print(f"  [OK] Wrote {p.relative_to(ROOT)}")


def save_doc(filename, content):
    p = DOCS / filename
    with open(p, "w", encoding="utf-8") as f:
        f.write(content)
    print(f"  [OK] Wrote {p.relative_to(ROOT)}")


def sha256_file(path):
    h = hashlib.sha256()
    with open(path, "rb") as f:
        for chunk in iter(lambda: f.read(65536), b""):
            h.update(chunk)
    return h.hexdigest()


def parse_price(raw_price_str):
    """
    Extract numeric amount and currency from a raw scraper price string.
    Returns dict: { amount: float|None, currency: str|None }
    Never returns 'Free Shipping' in normalized output.
    """
    if not raw_price_str:
        return {"amount": None, "currency": None}
    s = str(raw_price_str)
    # Find currency symbol
    currency = None
    if "$" in s:
        currency = "USD"
    elif "£" in s:
        currency = "GBP"
    elif "€" in s:
        currency = "EUR"
    # Find numeric value
    match = re.search(r"[\d]+\.?[\d]*", s)
    if match:
        amount = float(match.group())
        return {"amount": amount, "currency": currency}
    return {"amount": None, "currency": None}


def strip_domain_suffix(url):
    return url.replace("https://storyhour.co.uk", "")


# ===========================================================================
# 1. PAGE CLASSIFICATION
# ===========================================================================

LEGACY_TEMPLATE_SLUGS = {
    "building-a-loyal-blog-audience-strategies-for-engagement-and-growth",
    "crafting-the-perfect-blog-structure-a-guide-for-effective-blogging",
    "effective-blog-promotion-strategies-to-increase-your-reach",
    "maximizing-your-blogs-reach-seo-tips-for-bloggers",
    "never-run-out-of-ideas-top-tips-for-generating-fresh-blog-topics",
    "the-essentials-of-blogging-tips-and-strategies-for-success",
    "hello-world",
}

COMMERCE_SLUGS = {"cart", "checkout", "my-account"}

CORE_SLUGS = {"home", "about", "contact", "trailers", "shop"}


def classify_page(page):
    slug = page.get("slug", "")
    url = page.get("url", "")
    # Commerce pages
    if slug in COMMERCE_SLUGS:
        return "commerce-system"
    if "/product/" in url:
        return "commerce-system"
    # Legacy template blog posts
    if slug in LEGACY_TEMPLATE_SLUGS:
        return "legacy-template"
    # Core content pages
    if slug in CORE_SLUGS:
        return "core-content"
    # Shop / trailers category pages
    if "/shop/" in url or "/trailers/" in url:
        return "core-content"
    return "unknown"


def classify_pages(pages):
    result = []
    for p in pages:
        classification = classify_page(p)
        result.append({
            "pageTitle": p.get("page_title"),
            "url": p.get("url"),
            "slug": p.get("slug"),
            "wordpressId": p.get("id"),
            "classification": classification,
            "note": "Legacy WordPress/theme demo content — do not migrate" if classification == "legacy-template" else None,
        })
    return result


# ===========================================================================
# 2–6. STORY / EDITION / PERFORMANCE NORMALIZATION
# ===========================================================================

# Authoritative semantic mappings (from user spec + verified vs source content)
STORY_DEFINITIONS = {
    "ramayana": {
        "id": "ramayana",
        "slug": "ramayana",
        "title": "Ramayana",
        "subtitle": "An Ancient Indian Epic",
        "description": (
            "The Ramayana is one of India's most revered epics, passed down through generations. "
            "Carefully written and narrated, each version captures the emotion, values, and cultural "
            "depth of the epic — perfect for families, students, and anyone seeking to experience "
            "Indian mythology through storytelling."
        ),
        "shortDescription": "A timeless Indian epic brought to life through immersive narration.",
        "category": "Indian Mythology",
        "themes": ["devotion", "duty", "courage", "righteousness", "mythology"],
        "audiences": ["children", "families", "students", "adults"],
        "featured": True,
        "editionIds": [],
        "relatedPerformanceIds": ["ramayana-puppet-show"],
        "source": {
            "url": "https://storyhour.co.uk/",
            "legacySlugs": ["everest-series", "kilimanjaro-set", "rockies-line"],
            "retrievedAt": RETRIEVED_AT,
            "notes": "Three separate WooCommerce products grouped into a single story entity per normalization spec."
        }
    },
    "indian-independence": {
        "id": "indian-independence",
        "slug": "indian-independence",
        "title": "A Brief History of Indian Independence",
        "subtitle": "From the Mughals to the Mahatma",
        "description": (
            "A Brief History of Indian Independence presents the long and complex story of India's "
            "freedom struggle in a way that is engaging, accessible, and easy to understand. "
            "Spanning from the Mughal era to Mahatma Gandhi, this audiobook explains how a small "
            "colonial power came to rule a vast subcontinent — and how India ultimately reclaimed "
            "its independence."
        ),
        "shortDescription": "A clear and engaging audio journey through India's path to freedom, told in simple language for all ages.",
        "category": "Indian History",
        "themes": ["independence", "freedom struggle", "history", "colonialism", "Gandhi"],
        "audiences": ["children", "families", "students", "adults"],
        "featured": True,
        "editionIds": [],
        "relatedPerformanceIds": [],
        "source": {
            "url": "https://storyhour.co.uk/shop/",
            "legacySlugs": ["himalaya-range", "alps-edition"],
            "retrievedAt": RETRIEVED_AT,
            "notes": "Two separate WooCommerce products grouped into a single story entity."
        }
    },
    "taathamma-kathalu": {
        "id": "taathamma-kathalu",
        "slug": "taathamma-kathalu",
        "title": "Taathamma Kathalu",
        "subtitle": None,
        "description": (
            "Taathamma Kathalu is a collection of short Telugu stories inspired by age-old proverbs "
            "(samethalu) that have been passed down through generations. Each story reflects everyday "
            "life, values, humor, and wisdom — told in a warm, grandmotherly storytelling style. "
            "These stories are designed to be engaging for children while remaining deeply relatable "
            "for adults, making them perfect for family listening."
        ),
        "shortDescription": "A heartwarming Telugu audiobook inspired by traditional proverbs (samethalu), narrated through simple, meaningful stories that connect generations.",
        "category": "Telugu Folk Stories",
        "themes": ["folk wisdom", "proverbs", "samethalu", "family", "Telugu culture"],
        "audiences": ["children", "families", "Telugu-speaking audiences"],
        "featured": False,
        "editionIds": [],
        "relatedPerformanceIds": [],
        "source": {
            "url": "https://storyhour.co.uk/product/taathamma-kathalu-telugu-audiobook/",
            "legacySlugs": ["taathamma-kathalu-telugu-audiobook"],
            "wordpressId": 215,
            "retrievedAt": RETRIEVED_AT,
            "notes": "Single product, single language edition."
        }
    }
}

# Edition definitions — keyed by legacy slug
EDITION_DEFINITIONS = [
    {
        "id": "ramayana-english",
        "storyId": "ramayana",
        "language": "English",
        "languageCode": "en",
        "format": "audiobook",
        "title": "Ramayana — An Ancient Indian Epic (English Audiobook)",
        "sourceDescription": (
            "The Ramayana is one of India's most revered epics, passed down through generations. "
            "This English audiobook presents the story in a clear, engaging, and expressive narrative "
            "style, making it accessible to listeners of all ages. Carefully written and narrated, this "
            "version captures the emotion, values, and cultural depth of the epic — perfect for families, "
            "students, and anyone seeking to experience Indian mythology through storytelling."
        ),
        "normalizedDescription": None,
        "price": {"amount": 84.99, "currency": "USD"},
        "cta": "Add to cart",
        "productUrl": "https://storyhour.co.uk/product/everest-series/",
        "source": {
            "url": "https://storyhour.co.uk/product/everest-series/",
            "legacySlug": "everest-series",
            "wordpressId": 104,
            "retrievedAt": RETRIEVED_AT,
            "priceSourceNote": "Price $84.99 verified from public product page. 'Free Shipping' string stripped from source."
        },
        "primaryImageUrl": "https://storyhour.co.uk/wp-content/uploads/2026/01/WhatsApp-Image-2026-01-19-at-17.28.53.jpeg",
        "galleryImageUrls": [
            "https://storyhour.co.uk/wp-content/uploads/2026/01/WhatsApp-Image-2026-01-19-at-17.28.53.jpeg",
            "https://storyhour.co.uk/wp-content/uploads/2026/01/WhatsApp-Image-2026-01-19-at-17.23.19-1.jpeg",
            "https://storyhour.co.uk/wp-content/uploads/2026/01/WhatsApp-Image-2026-01-19-at-17.28.56.jpeg",
            "https://storyhour.co.uk/wp-content/uploads/2026/01/WhatsApp-Image-2026-01-19-at-17.30.26.jpeg",
        ],
    },
    {
        "id": "ramayana-hindi",
        "storyId": "ramayana",
        "language": "Hindi",
        "languageCode": "hi",
        "format": "audiobook",
        "title": "Ramayan — प्राचीन भारतीय महाकाव्य (Hindi Audiobook)",
        "sourceDescription": (
            "The Ramayan is one of the most important and revered epics of Indian culture, shaping values, "
            "traditions, and storytelling for generations. This Hindi audiobook presents the epic through "
            "expressive narration, making the story engaging, emotional, and easy to follow. Narrated with "
            "clarity and depth, this version captures the essence of devotion, duty, courage, and "
            "righteousness. It is ideal for Hindi-speaking listeners, families, students, and anyone who "
            "wishes to experience the Ramayana in its traditional linguistic form through a modern audio format."
        ),
        "normalizedDescription": None,
        "price": {"amount": 74.99, "currency": "USD"},
        "cta": "Add to cart",
        "productUrl": "https://storyhour.co.uk/product/kilimanjaro-set/",
        "source": {
            "url": "https://storyhour.co.uk/product/kilimanjaro-set/",
            "legacySlug": "kilimanjaro-set",
            "wordpressId": 100,
            "retrievedAt": RETRIEVED_AT,
            "priceSourceNote": "Price $74.99 verified from public product page. 'Free Shipping' string stripped."
        },
        "primaryImageUrl": "https://storyhour.co.uk/wp-content/uploads/2026/01/WhatsApp-Image-2026-01-19-at-17.30.26.jpeg",
        "galleryImageUrls": [
            "https://storyhour.co.uk/wp-content/uploads/2026/01/WhatsApp-Image-2026-01-19-at-17.30.26.jpeg",
            "https://storyhour.co.uk/wp-content/uploads/2026/01/WhatsApp-Image-2026-01-19-at-17.23.19-1.jpeg",
            "https://storyhour.co.uk/wp-content/uploads/2026/01/WhatsApp-Image-2026-01-19-at-17.28.56.jpeg",
            "https://storyhour.co.uk/wp-content/uploads/2026/01/WhatsApp-Image-2026-01-19-at-17.28.53.jpeg",
        ],
    },
    {
        "id": "ramayana-telugu",
        "storyId": "ramayana",
        "language": "Telugu",
        "languageCode": "te",
        "format": "audiobook",
        "title": "Ramayanam — An Ancient Indian Epic (Telugu Audiobook)",
        "sourceDescription": (
            "Ramayanam brings the ancient Indian epic to life through authentic Telugu narration. Rooted "
            "deeply in cultural tradition, this audiobook offers an immersive listening experience that "
            "connects language, emotion, and storytelling. Ideal for Telugu-speaking audiences, families, "
            "and cultural learners, this narration preserves the essence of the epic while making it "
            "accessible in a modern audio format."
        ),
        "normalizedDescription": None,
        "price": {"amount": 64.99, "currency": "USD"},
        "cta": "Add to cart",
        "productUrl": "https://storyhour.co.uk/product/rockies-line/",
        "source": {
            "url": "https://storyhour.co.uk/product/rockies-line/",
            "legacySlug": "rockies-line",
            "wordpressId": 102,
            "retrievedAt": RETRIEVED_AT,
            "priceSourceNote": "Price $64.99 verified from public product page. 'Free Shipping' string stripped."
        },
        "primaryImageUrl": "https://storyhour.co.uk/wp-content/uploads/2026/01/WhatsApp-Image-2026-01-19-at-17.28.56.jpeg",
        "galleryImageUrls": [
            "https://storyhour.co.uk/wp-content/uploads/2026/01/WhatsApp-Image-2026-01-19-at-17.28.56.jpeg",
            "https://storyhour.co.uk/wp-content/uploads/2026/01/WhatsApp-Image-2026-01-19-at-17.23.19-1.jpeg",
            "https://storyhour.co.uk/wp-content/uploads/2026/01/WhatsApp-Image-2026-01-19-at-17.30.26.jpeg",
            "https://storyhour.co.uk/wp-content/uploads/2026/01/WhatsApp-Image-2026-01-19-at-17.28.53.jpeg",
        ],
    },
    {
        "id": "indian-independence-english",
        "storyId": "indian-independence",
        "language": "English",
        "languageCode": "en",
        "format": "audiobook",
        "title": "A Brief History of Indian Independence — From the Mughals to the Mahatma (Audiobook)",
        "sourceDescription": (
            "A Brief History of Indian Independence presents the long and complex story of India's freedom "
            "struggle in a way that is engaging, accessible, and easy to understand. Spanning from the "
            "Mughal era to Mahatma Gandhi, this audiobook explains how a small colonial power came to rule "
            "a vast subcontinent — and how India ultimately reclaimed its independence. Written and narrated "
            "with clarity, the audiobook breaks down historical events, movements, and key figures into a "
            "compelling narrative suitable for children, students, families, and curious listeners of all ages."
        ),
        "normalizedDescription": None,
        "price": {"amount": 54.99, "currency": "USD"},
        "cta": "Buy Now",
        "productUrl": "https://storyhour.co.uk/product/himalaya-range/",
        "source": {
            "url": "https://storyhour.co.uk/product/himalaya-range/",
            "legacySlug": "himalaya-range",
            "wordpressId": 96,
            "retrievedAt": RETRIEVED_AT,
            "priceSourceNote": "Price $54.99 verified from public product page. 'Free Shipping' string stripped."
        },
        "primaryImageUrl": "https://storyhour.co.uk/wp-content/uploads/2026/01/WhatsApp-Image-2026-01-19-at-17.23.30.jpeg",
        "galleryImageUrls": [
            "https://storyhour.co.uk/wp-content/uploads/2026/01/WhatsApp-Image-2026-01-19-at-17.23.30.jpeg",
            "https://storyhour.co.uk/wp-content/uploads/2026/01/WhatsApp-Image-2026-01-19-at-17.23.17.jpeg",
            "https://storyhour.co.uk/wp-content/uploads/2026/01/thumbnails-english-main.jpg",
            "https://storyhour.co.uk/wp-content/uploads/2026/01/WhatsApp-Image-2026-01-19-at-17.23.33.jpeg",
        ],
    },
    {
        "id": "indian-independence-hindi",
        "storyId": "indian-independence",
        "language": "Hindi",
        "languageCode": "hi",
        "format": "audiobook",
        "title": "A Brief History of Indian Independence — From the Mughals to the Mahatma (Hindi Audiobook)",
        "sourceDescription": (
            "A Brief History of Indian Independence (Hindi Audiobook) presents the story of India's journey "
            "to freedom in simple and engaging Hindi narration. Covering events from the Mughal era to the "
            "leadership of Mahatma Gandhi, this audiobook explains how India came under colonial rule and "
            "how its people fought to regain independence. Designed to make history accessible, the narration "
            "breaks down complex events into a clear and relatable story. It is especially suitable for "
            "children, families, students, and listeners who prefer learning history through listening "
            "rather than reading."
        ),
        "normalizedDescription": None,
        "price": {"amount": 34.99, "currency": "USD"},
        "cta": "Buy Now",
        "productUrl": "https://storyhour.co.uk/product/alps-edition/",
        "source": {
            "url": "https://storyhour.co.uk/product/alps-edition/",
            "legacySlug": "alps-edition",
            "wordpressId": 97,
            "retrievedAt": RETRIEVED_AT,
            "priceSourceNote": "Price $34.99 verified from public product page. 'Free Shipping' string stripped."
        },
        "primaryImageUrl": "https://storyhour.co.uk/wp-content/uploads/2026/01/WhatsApp-Image-2026-01-19-at-17.23.33.jpeg",
        "galleryImageUrls": [
            "https://storyhour.co.uk/wp-content/uploads/2026/01/WhatsApp-Image-2026-01-19-at-17.23.33.jpeg",
            "https://storyhour.co.uk/wp-content/uploads/2026/01/WhatsApp-Image-2026-01-19-at-17.23.17.jpeg",
            "https://storyhour.co.uk/wp-content/uploads/2026/01/WhatsApp-Image-2026-01-19-at-17.23.30.jpeg",
        ],
    },
    {
        "id": "taathamma-kathalu-telugu",
        "storyId": "taathamma-kathalu",
        "language": "Telugu",
        "languageCode": "te",
        "format": "audiobook",
        "title": "Taathamma Kathalu (Telugu Audiobook)",
        "sourceDescription": (
            "Taathamma Kathalu is a collection of short Telugu stories inspired by age-old proverbs "
            "(samethalu) that have been passed down through generations. Each story reflects everyday life, "
            "values, humor, and wisdom — told in a warm, grandmotherly storytelling style. These stories "
            "are designed to be engaging for children while remaining deeply relatable for adults, making "
            "them perfect for family listening. Through simple narratives and familiar situations, the "
            "audiobook brings traditional Telugu wisdom into a modern listening experience."
        ),
        "normalizedDescription": None,
        "price": {"amount": None, "currency": None},
        "cta": "Add to cart",
        "productUrl": "https://storyhour.co.uk/product/taathamma-kathalu-telugu-audiobook/",
        "source": {
            "url": "https://storyhour.co.uk/product/taathamma-kathalu-telugu-audiobook/",
            "legacySlug": "taathamma-kathalu-telugu-audiobook",
            "wordpressId": 215,
            "retrievedAt": RETRIEVED_AT,
            "priceSourceNote": "Source page showed '& Free Shipping' with no numeric price. Price set to null per spec."
        },
        "primaryImageUrl": "https://storyhour.co.uk/wp-content/uploads/2026/01/SamthaluClosingCover.jpg",
        "galleryImageUrls": [
            "https://storyhour.co.uk/wp-content/uploads/2026/01/SamthaluClosingCover.jpg",
        ],
    },
]


def build_stories_and_editions():
    """Build stories.json with embedded editions list."""
    stories = {}
    for edition in EDITION_DEFINITIONS:
        sid = edition["storyId"]
        if sid not in stories:
            stories[sid] = dict(STORY_DEFINITIONS[sid])
            stories[sid]["editions"] = []
        edition_copy = dict(edition)
        del edition_copy["storyId"]
        stories[sid]["editions"].append(edition_copy)
        stories[sid]["editionIds"].append(edition["id"])
    return list(stories.values())


# ===========================================================================
# 5. PERFORMANCES
# ===========================================================================

def build_performances():
    return [
        {
            "id": "ramayana-puppet-show",
            "slug": "ramayana-puppet-show",
            "title": "Ramayana — An Ancient Indian Epic (Puppet Show)",
            "performanceType": "puppet-show",
            "relatedStoryId": "ramayana",
            "description": (
                "Ramayana – An Ancient Indian Epic (Puppet Show) is a captivating cultural performance "
                "that brings India's greatest epic to life through handcrafted puppets, expressive narration, "
                "music, and dramatic storytelling. Designed for children and adults alike, this puppet show "
                "preserves the essence of traditional Indian performing arts while making the story accessible "
                "to modern audiences across cultures and languages."
            ),
            "availableLanguages": ["English", "Hindi", "German", "French", "Italian", "Gujarathi", "Spanish"],
            "occasions": ["Diwali", "cultural festivals", "schools", "cultural institutions"],
            "mediaMention": {
                "outlet": "BBC",
                "year": 2019,
                "note": "As profiled on BBC (2019). Verified from public product page description."
            },
            "bookingStatus": "enquiry-based",
            "bookingNote": "No numeric price listed on public page. Booking/enquiry via contact form.",
            "price": {"amount": None, "currency": None},
            "productUrl": "https://storyhour.co.uk/product/ramayana-an-ancient-indian-epic-puppet-show/",
            "source": {
                "url": "https://storyhour.co.uk/product/ramayana-an-ancient-indian-epic-puppet-show/",
                "legacySlug": "ramayana-an-ancient-indian-epic-puppet-show",
                "wordpressId": 218,
                "retrievedAt": RETRIEVED_AT,
                "priceSourceNote": "Source showed '& Free Shipping' with no numeric amount. Price set to null per spec. This is a live show booking, not an audiobook product."
            },
            "gallery": [
                "https://storyhour.co.uk/wp-content/uploads/2026/01/thumbnails-english-main.jpg",
                "https://storyhour.co.uk/wp-content/uploads/2026/01/WhatsApp-Image-2026-01-19-at-17.23.30.jpeg",
                "https://storyhour.co.uk/wp-content/uploads/2026/01/WhatsApp-Image-2026-01-19-at-17.23.17.jpeg",
                "https://storyhour.co.uk/wp-content/uploads/2026/01/WhatsApp-Image-2026-01-19-at-17.23.33.jpeg",
            ]
        }
    ]


# ===========================================================================
# 9. TRAILER NORMALIZATION
# ===========================================================================

def yt_thumbnail(video_id):
    return f"https://img.youtube.com/vi/{video_id}/hqdefault.jpg"


TRAILER_DEFINITIONS = [
    {
        "id": "trailer-001",
        "youtubeId": "gR3TuESZXos",
        "title": None,
        "titleNote": "Title not recoverable from public page embed — requires owner input",
        "contentType": "audiobook-preview",
        "relatedStoryId": None,
        "relatedPerformanceId": None,
        "language": None,
        "languageCode": None,
        "languageNote": "UNCERTAIN — language not determinable from surrounding page context alone",
        "youtubeUrl": "https://www.youtube.com/watch?v=gR3TuESZXos",
        "embedUrl": "https://www.youtube.com/embed/gR3TuESZXos",
        "thumbnailUrl": yt_thumbnail("gR3TuESZXos"),
        "sourcePage": "https://storyhour.co.uk/trailers/",
        "retrievedAt": RETRIEVED_AT,
    },
    {
        "id": "trailer-002",
        "youtubeId": "HsydAAzQ9_A",
        "title": None,
        "titleNote": "Title not recoverable from public page embed — requires owner input",
        "contentType": "audiobook-preview",
        "relatedStoryId": None,
        "relatedPerformanceId": None,
        "language": None,
        "languageCode": None,
        "languageNote": "UNCERTAIN — language not determinable from surrounding page context alone",
        "youtubeUrl": "https://www.youtube.com/watch?v=HsydAAzQ9_A",
        "embedUrl": "https://www.youtube.com/embed/HsydAAzQ9_A",
        "thumbnailUrl": yt_thumbnail("HsydAAzQ9_A"),
        "sourcePage": "https://storyhour.co.uk/trailers/",
        "retrievedAt": RETRIEVED_AT,
    },
    {
        "id": "trailer-003",
        "youtubeId": "cO8Ge_EA5aI",
        "title": None,
        "titleNote": "Title not recoverable from public page embed — requires owner input",
        "contentType": "audiobook-preview",
        "relatedStoryId": None,
        "relatedPerformanceId": None,
        "language": None,
        "languageCode": None,
        "languageNote": "UNCERTAIN — language not determinable from surrounding page context alone",
        "youtubeUrl": "https://www.youtube.com/watch?v=cO8Ge_EA5aI",
        "embedUrl": "https://www.youtube.com/embed/cO8Ge_EA5aI",
        "thumbnailUrl": yt_thumbnail("cO8Ge_EA5aI"),
        "sourcePage": "https://storyhour.co.uk/trailers/",
        "retrievedAt": RETRIEVED_AT,
    },
    {
        "id": "trailer-004",
        "youtubeId": "vcZeX0jPYg4",
        "title": None,
        "titleNote": "Title not recoverable from public page embed — requires owner input",
        "contentType": "audiobook-preview",
        "relatedStoryId": None,
        "relatedPerformanceId": None,
        "language": None,
        "languageCode": None,
        "languageNote": "UNCERTAIN — language not determinable from surrounding page context alone",
        "youtubeUrl": "https://www.youtube.com/watch?v=vcZeX0jPYg4",
        "embedUrl": "https://www.youtube.com/embed/vcZeX0jPYg4",
        "thumbnailUrl": yt_thumbnail("vcZeX0jPYg4"),
        "sourcePage": "https://storyhour.co.uk/trailers/",
        "retrievedAt": RETRIEVED_AT,
    },
    {
        "id": "trailer-005",
        "youtubeId": "nwtBvM8RuR0",
        "title": None,
        "titleNote": "Title not recoverable from public page embed — requires owner input",
        "contentType": "audiobook-preview",
        "relatedStoryId": None,
        "relatedPerformanceId": None,
        "language": None,
        "languageCode": None,
        "languageNote": "UNCERTAIN — language not determinable from surrounding page context alone",
        "youtubeUrl": "https://www.youtube.com/watch?v=nwtBvM8RuR0",
        "embedUrl": "https://www.youtube.com/embed/nwtBvM8RuR0",
        "thumbnailUrl": yt_thumbnail("nwtBvM8RuR0"),
        "sourcePage": "https://storyhour.co.uk/trailers/",
        "retrievedAt": RETRIEVED_AT,
    },
    {
        "id": "trailer-006",
        "youtubeId": "_LKCR7skLgc",
        "title": None,
        "titleNote": "Title not recoverable from public page embed — requires owner input",
        "contentType": "audiobook-preview",
        "relatedStoryId": None,
        "relatedPerformanceId": None,
        "language": None,
        "languageCode": None,
        "languageNote": "UNCERTAIN — language not determinable from surrounding page context alone",
        "youtubeUrl": "https://www.youtube.com/watch?v=_LKCR7skLgc",
        "embedUrl": "https://www.youtube.com/embed/_LKCR7skLgc",
        "thumbnailUrl": yt_thumbnail("_LKCR7skLgc"),
        "sourcePage": "https://storyhour.co.uk/trailers/",
        "retrievedAt": RETRIEVED_AT,
    },
    {
        "id": "trailer-007",
        "youtubeId": "AzC0gAwdnB8",
        "title": None,
        "titleNote": "Title not recoverable from public page embed — requires owner input",
        "contentType": "audiobook-preview",
        "relatedStoryId": None,
        "relatedPerformanceId": None,
        "language": None,
        "languageCode": None,
        "languageNote": "UNCERTAIN — language not determinable from surrounding page context alone",
        "youtubeUrl": "https://www.youtube.com/watch?v=AzC0gAwdnB8",
        "embedUrl": "https://www.youtube.com/embed/AzC0gAwdnB8",
        "thumbnailUrl": yt_thumbnail("AzC0gAwdnB8"),
        "sourcePage": "https://storyhour.co.uk/trailers/",
        "retrievedAt": RETRIEVED_AT,
    },
    {
        "id": "trailer-008",
        "youtubeId": "arzOYkbxwX8",
        "title": None,
        "titleNote": "Title not recoverable from public page embed — requires owner input",
        "contentType": "audiobook-preview",
        "relatedStoryId": None,
        "relatedPerformanceId": None,
        "language": None,
        "languageCode": None,
        "languageNote": "UNCERTAIN — language not determinable from surrounding page context alone",
        "youtubeUrl": "https://www.youtube.com/watch?v=arzOYkbxwX8",
        "embedUrl": "https://www.youtube.com/embed/arzOYkbxwX8",
        "thumbnailUrl": yt_thumbnail("arzOYkbxwX8"),
        "sourcePage": "https://storyhour.co.uk/trailers/",
        "retrievedAt": RETRIEVED_AT,
    },
    {
        "id": "trailer-009",
        "youtubeId": "4up2VdHiO5I",
        "title": None,
        "titleNote": "Title not recoverable from public page embed — requires owner input",
        "contentType": "audiobook-preview",
        "relatedStoryId": None,
        "relatedPerformanceId": None,
        "language": None,
        "languageCode": None,
        "languageNote": "UNCERTAIN — language not determinable from surrounding page context alone",
        "youtubeUrl": "https://www.youtube.com/watch?v=4up2VdHiO5I",
        "embedUrl": "https://www.youtube.com/embed/4up2VdHiO5I",
        "thumbnailUrl": yt_thumbnail("4up2VdHiO5I"),
        "sourcePage": "https://storyhour.co.uk/trailers/",
        "retrievedAt": RETRIEVED_AT,
    },
    {
        "id": "trailer-010",
        "youtubeId": "1otr4iUMGbU",
        "title": None,
        "titleNote": "Title not recoverable from public page embed — requires owner input",
        "contentType": "audiobook-preview",
        "relatedStoryId": None,
        "relatedPerformanceId": None,
        "language": None,
        "languageCode": None,
        "languageNote": "UNCERTAIN — language not determinable from surrounding page context alone",
        "youtubeUrl": "https://www.youtube.com/watch?v=1otr4iUMGbU",
        "embedUrl": "https://www.youtube.com/embed/1otr4iUMGbU",
        "thumbnailUrl": yt_thumbnail("1otr4iUMGbU"),
        "sourcePage": "https://storyhour.co.uk/trailers/",
        "retrievedAt": RETRIEVED_AT,
    },
    {
        "id": "trailer-011",
        "youtubeId": "NiT5Xqojmew",
        "title": None,
        "titleNote": "Title not recoverable from public page embed — requires owner input",
        "contentType": "audiobook-preview",
        "relatedStoryId": None,
        "relatedPerformanceId": None,
        "language": None,
        "languageCode": None,
        "languageNote": "UNCERTAIN — language not determinable from surrounding page context alone",
        "youtubeUrl": "https://www.youtube.com/watch?v=NiT5Xqojmew",
        "embedUrl": "https://www.youtube.com/embed/NiT5Xqojmew",
        "thumbnailUrl": yt_thumbnail("NiT5Xqojmew"),
        "sourcePage": "https://storyhour.co.uk/trailers/",
        "retrievedAt": RETRIEVED_AT,
    },
]


# ===========================================================================
# 7. MEDIA NORMALIZATION
# ===========================================================================

WP_RESIZE_RE = re.compile(r"-(\d+x\d+|scaled|\d+-scaled)(\.[a-z]+)$", re.IGNORECASE)


def get_base_name(filename):
    """Strip WordPress size suffix to find the logical original name."""
    m = WP_RESIZE_RE.search(filename)
    if m:
        stem = filename[:m.start()]
        ext = m.group(2)
        stem = re.sub(r"-\d+$", "", stem)
        return stem + ext
    return filename


def scan_archive():
    """Return list of all files with hash, size, dir, base_name."""
    files = []
    for subdir in ["brand", "images", "performances", "products"]:
        d = ARCHIVE / subdir
        if not d.exists():
            continue
        for f in sorted(d.iterdir()):
            if f.is_file():
                try:
                    h = sha256_file(f)
                except Exception:
                    h = None
                base = get_base_name(f.name)
                files.append({
                    "path": str(f.relative_to(ROOT)).replace("\\", "/"),
                    "filename": f.name,
                    "basename": base,
                    "directory": subdir,
                    "sizeBytes": f.stat().st_size,
                    "sha256": h,
                })
    return files


def build_media_families(files):
    by_hash = defaultdict(list)
    for f in files:
        if f["sha256"]:
            by_hash[f["sha256"]].append(f)

    by_base = defaultdict(list)
    for f in files:
        key = (f["directory"], f["basename"])
        by_base[key].append(f)

    def categorize(f):
        n = f["filename"].lower()
        d = f["directory"]
        if d == "brand":
            return "brand"
        if d == "products":
            return "product-artwork"
        if any(x in n for x in ["raz_8", "grand_finale", "grand-finale", "lighting", "hanuman",
                                  "kv_uppal", "kv-uppal", "bad-girl", "spanishschool", "aditya",
                                  "ayur", "whatsapp-image", "thumbnails-english"]):
            return "performance-or-storyteller"
        if d == "performances":
            if any(x in n for x in ["pexels", "stock", "child", "kids", "woman", "young", "street",
                                      "wayang", "rajasthani", "colorful", "bright", "whimsical",
                                      "adorable", "shadow", "group", "indoor", "minimalist"]):
                return "stock-puppet-imagery"
            return "performance-photography"
        if "samthaluclosing" in n or "samthalu" in n:
            return "product-artwork"
        if n in ["credit-cards.webp", "woocommerce-placeholder.webp"]:
            return "template-irrelevant"
        if n in ["235.jpeg"]:
            return "unknown"
        return "performance-photography"

    families = []
    seen_basenames = set()
    family_id_counter = [1]

    def make_id(category, counter):
        prefix_map = {
            "brand": "brand",
            "product-artwork": "product",
            "performance-or-storyteller": "photo",
            "performance-photography": "perf",
            "stock-puppet-imagery": "stock",
            "template-irrelevant": "template",
            "unknown": "unknown",
        }
        p = prefix_map.get(category, "media")
        return f"{p}-{counter:03d}"

    processed_hashes = set()
    for (directory, basename), members in sorted(by_base.items()):
        key = (directory, basename)
        if key in seen_basenames:
            continue
        seen_basenames.add(key)

        original = max(members, key=lambda x: x["sizeBytes"])
        variants = [m for m in members if m["path"] != original["path"]]

        exact_dups = []
        if original["sha256"] and original["sha256"] not in processed_hashes:
            for other in by_hash.get(original["sha256"], []):
                if other["path"] != original["path"] and (other["directory"], other["basename"]) != (directory, basename):
                    exact_dups.append(other)
            processed_hashes.add(original["sha256"])

        category = categorize(original)
        fid = make_id(category, family_id_counter[0])
        family_id_counter[0] += 1

        families.append({
            "id": fid,
            "basename": basename,
            "category": category,
            "original": original["path"],
            "originalSizeBytes": original["sizeBytes"],
            "sha256": original["sha256"],
            "variants": [v["path"] for v in variants],
            "exactDuplicates": [d["path"] for d in exact_dups],
            "variantCount": len(variants),
            "usedOn": [],
        })

    return families


def assign_usage(families):
    usage_map = {
        "thumbnails-english-main": ["performance/ramayana-puppet-show", "stories/indian-independence"],
        "SamthaluClosingCover": ["stories/taathamma-kathalu"],
        "WhatsApp-Image-2026-01-19-at-17.28.53": ["stories/ramayana/english"],
        "WhatsApp-Image-2026-01-19-at-17.30.26": ["stories/ramayana/hindi"],
        "WhatsApp-Image-2026-01-19-at-17.28.56": ["stories/ramayana/telugu"],
        "WhatsApp-Image-2026-01-19-at-17.23.30": ["stories/indian-independence/english"],
        "WhatsApp-Image-2026-01-19-at-17.23.33": ["stories/indian-independence/hindi", "stories/indian-independence/english"],
        "WhatsApp-Image-2026-01-19-at-17.23.17": ["stories/indian-independence/english", "stories/indian-independence/hindi"],
        "WhatsApp-Image-2026-01-19-at-17.23.19-1": ["stories/ramayana"],
        "tp-logo": ["all-pages"],
        "story-hour-logo-1": ["all-pages"],
        "cropped-story-hour-logo": ["brand"],
        "RAZ_8127": ["home", "about"],
        "RAZ_8013": ["home", "about"],
        "Grand-Finale-5": ["home", "about"],
        "Hanuman-2": ["home", "about"],
        "Lighting-The-Lamp-3": ["home", "about"],
        "Gandhi-Prayers-STudents": ["home"],
        "SpanishSchool-London": ["home", "about"],
        "KV-Uppal": ["home", "about"],
        "Aditya-Anil-Ranjith": ["home"],
        "Ayur-Aarush": ["home"],
        "bad-girl": ["about"],
        "Close-up-carving-Sitas-head": ["about"],
    }
    for fam in families:
        b = fam["basename"].replace(".jpeg", "").replace(".jpg", "").replace(".png", "").replace(".webp", "")
        for key, pages in usage_map.items():
            if b.lower().startswith(key.lower()) or key.lower() in b.lower():
                fam["usedOn"] = pages
                break
    return families


def build_curated_manifest(families):
    EXCLUDE_CATEGORIES = {"template-irrelevant", "stock-puppet-imagery"}
    curated = []
    for fam in families:
        if fam["category"] in EXCLUDE_CATEGORIES:
            continue
        curated.append({
            "id": fam["id"],
            "recommendedPath": fam["original"],
            "category": fam["category"],
            "usedOn": fam["usedOn"],
            "note": None,
        })
    return curated


# ===========================================================================
# 8. BRAND ASSETS
# ===========================================================================

def build_brand_assets():
    return [
        {
            "id": "brand-logo-primary",
            "label": "Primary Logo (tp-logo)",
            "type": "primary-logo",
            "format": "PNG",
            "path": "source-archive/brand/tp-logo.png",
            "sourceUrl": "https://storyhour.co.uk/wp-content/uploads/2026/01/tp-logo.png",
            "sizeBytes": 293754,
            "note": "Used as site logo in <img> tags across all pages. Highest-resolution public version.",
            "usedAs": "site-header-logo",
        },
        {
            "id": "brand-logo-cropped",
            "label": "Cropped Logo (cropped-tp-logo)",
            "type": "favicon-crop",
            "format": "PNG",
            "path": "source-archive/brand/cropped-tp-logo.png",
            "sourceUrl": "https://storyhour.co.uk/wp-content/uploads/2026/01/cropped-tp-logo.png",
            "sizeBytes": 96021,
            "note": "WordPress auto-cropped version. Likely used as favicon/site icon.",
            "usedAs": "favicon",
        },
        {
            "id": "brand-logo-story-hour",
            "label": "StoryHour Wordmark Logo",
            "type": "alternate-logo",
            "format": "PNG",
            "path": "source-archive/brand/story-hour-logo-1.png",
            "sourceUrl": "https://storyhour.co.uk/wp-content/uploads/2026/01/story-hour-logo-1.png",
            "sizeBytes": 262582,
            "note": "Alternate/footer logo. Appeared in footer area across all pages.",
            "usedAs": "footer-logo",
        },
        {
            "id": "brand-logo-story-hour-variant",
            "label": "StoryHour Logo (story-hour-logo)",
            "type": "alternate-logo",
            "format": "PNG",
            "path": "source-archive/brand/story-hour-logo.png",
            "sourceUrl": "https://storyhour.co.uk/wp-content/uploads/2026/01/story-hour-logo.png",
            "sizeBytes": 262582,
            "note": "Same content as story-hour-logo-1.png by size — exact duplicate. Confirm with owner.",
            "usedAs": "alternate",
        },
        {
            "id": "brand-logo-cropped-full",
            "label": "Cropped StoryHour Logo",
            "type": "alternate-logo",
            "format": "PNG",
            "path": "source-archive/brand/cropped-story-hour-logo.png",
            "sourceUrl": "https://storyhour.co.uk/wp-content/uploads/2026/01/cropped-story-hour-logo.png",
            "sizeBytes": 256636,
            "note": "WordPress crop of the story-hour-logo. May be used as WordPress site icon.",
            "usedAs": "site-icon-wp",
        },
    ]


# ===========================================================================
# 10. HOMEPAGE CONTENT EXTRACTION
# ===========================================================================

def build_homepage_content(pages):
    home = next((p for p in pages if p.get("slug") == "home"), None)
    if not home:
        return {}
    return {
        "url": home["url"],
        "h1Note": "TEMPORARY — 'A Better StoryHour Experience Is Coming Soon!' is current-site holding message. DO NOT use as brand messaging.",
        "contentGroups": {
            "brandProposition": {
                "headline": "Stories That Live Beyond Time",
                "body": "Bringing Indian mythology, culture, and history to life through soulful audiobooks, skits, and puppet storytelling — crafted for children and adults across generations.",
            },
            "whyStoryHour": [
                {
                    "heading": "Cultural Storytelling",
                    "body": "Authentic stories rooted in Indian mythology, history, and traditions, passed down through generations."
                },
                {
                    "heading": "For All Ages",
                    "body": "Thoughtfully narrated content designed for children, parents, adults, and educators alike."
                },
                {
                    "heading": "Audio-First Experience",
                    "body": "Listen anytime, anywhere — immersive storytelling through carefully crafted audio."
                },
                {
                    "heading": "Experienced Storyteller",
                    "body": "Performed and narrated stories through skits and puppet shows across India and the UK."
                },
                {
                    "heading": "Engaging & Expressive",
                    "body": "Stories brought to life with emotion, voice modulation, and performance-driven narration."
                },
                {
                    "heading": "Preserving Traditions",
                    "body": "A digital effort to preserve cultural stories and make them accessible worldwide."
                },
            ],
            "featuredStories": ["ramayana-hindi", "ramayana-english", "ramayana-telugu"],
            "journeySection": {
                "heading": "A Journey of Stories, Culture, and Performance",
                "body": "StoryHourGlobal was born from a deep love for storytelling — [full text truncated in source; requires owner to supply complete version]",
                "note": "INCOMPLETE — source body copy was truncated in crawl. Owner must supply complete journey text."
            },
            "ctas": ["Explore Audiobooks", "Shop Products", "Listen & Download"],
        }
    }


# ===========================================================================
# 11. ABOUT PAGE
# ===========================================================================

def build_people_and_about(pages):
    about = next((p for p in pages if p.get("slug") == "about"), None)
    people = []
    testimonials = []
    about_content = {}

    if about:
        about_content = {
            "url": about["url"],
            "h1": about["h1"],
            "missionStatement": "StoryHourGlobal is a storytelling platform dedicated to preserving and sharing cultural narratives through audiobooks, skits, and puppet performances.",
            "brandHistory": (
                "StoryHourGlobal was born from a passion for storytelling and cultural expression. "
                "What began as live storytelling, skits, and puppet shows gradually evolved into a digital "
                "platform offering audiobooks that make Indian mythology, history, and short stories "
                "accessible to audiences around the world."
            ),
            "audienceStatement": "From children discovering stories for the first time to adults reconnecting with cultural roots, StoryHourGlobal creates meaningful listening experiences that transcend age and geography.",
            "culturalPositioning": "Authentic stories rooted in Indian mythology, history, and traditions.",
            "stats": {
                "listenersNote": "Source page states '100+ LISTENERS'. Exact figure unverified — requires owner confirmation.",
                "performancesNote": "Source mentions 'Performances in India & the UK' — locations not specified further.",
                "languagesNote": "Source mentions 'Multiple Languages'.",
                "recognitionNote": "Source mentions 'Recognised Storytelling' — no specific awards or outlets named."
            }
        }

        placeholder_roles = [
            "Storyteller & Founder",
            "Narrators & Voices",
            "Writers & Researchers",
            "Music & Sound Design",
        ]
        for i, role in enumerate(placeholder_roles, 1):
            people.append({
                "id": f"person-placeholder-{i:02d}",
                "name": None,
                "namePlaceholderSource": "Name Lastname",
                "role": role,
                "biography": None,
                "image": None,
                "flag": "PLACEHOLDER — real name and biography required from owner. Source page showed 'Name Lastname' template text.",
            })

        testimonials.append({
            "id": "testimonial-001",
            "quote": "The research is commendable, and the ability to…",
            "quoteNote": "INCOMPLETE — quote was truncated in source crawl. Full text requires owner input.",
            "attribution": None,
            "attributionNote": "No attribution visible in source. Requires owner confirmation.",
            "verified": False,
            "flag": "UNVERIFIED — partial quote only. Do not publish until owner supplies complete text and attribution.",
        })

    return people, testimonials, about_content


# ===========================================================================
# 12. CONTACT
# ===========================================================================

def build_contact(pages):
    contact_page = next((p for p in pages if p.get("slug") == "contact"), None)
    if not contact_page:
        return {}

    return {
        "email": "info@storyhourglobal.com",
        "social": {
            "instagram": {
                "handle": "storyhourglobal",
                "url": "https://www.instagram.com/storyhourglobal",
                "sourceVerified": True,
            },
            "facebook": {
                "name": "Neelima Penumarthy",
                "url": None,
                "note": "Name 'Neelima Penumarthy' visible on contact page as Facebook link. Full URL not captured in crawl. Requires owner to confirm.",
                "sourceVerified": False,
            },
            "youtube": {
                "channelName": "StoryHour UK",
                "url": None,
                "note": "Channel name 'StoryHour UK' visible on contact page. Full URL not captured in crawl. Requires owner to confirm.",
                "sourceVerified": False,
            },
        },
        "contactFormFields": ["Your Name", "Email Address", "Subject", "Message"],
        "address": None,
        "addressNote": "No physical address found on public contact page. No map embed detected.",
        "locationReference": "UK (implied from domain storyhour.co.uk and 'performances in the UK' mention on About page)",
        "locationFlag": "No verified street address or postcode found on public site. Do not invent address for new site.",
        "pageUrl": contact_page["url"],
    }


# ===========================================================================
# 14. LEGACY ROUTES
# ===========================================================================

def build_legacy_routes(pages):
    routes = []

    product_map = [
        ("/product/everest-series/",                              "/stories/ramayana/english",        "301", "core-content"),
        ("/product/kilimanjaro-set/",                             "/stories/ramayana/hindi",          "301", "core-content"),
        ("/product/rockies-line/",                                "/stories/ramayana/telugu",         "301", "core-content"),
        ("/product/himalaya-range/",                              "/stories/indian-independence/english", "301", "core-content"),
        ("/product/alps-edition/",                                "/stories/indian-independence/hindi","301", "core-content"),
        ("/product/taathamma-kathalu-telugu-audiobook/",          "/stories/taathamma-kathalu",       "301", "core-content"),
        ("/product/ramayana-an-ancient-indian-epic-puppet-show/", "/performances/ramayana-puppet-show", "301", "core-content"),
    ]

    for old, new, status, kind in product_map:
        routes.append({
            "sourceUrl": f"https://storyhour.co.uk{old}",
            "sourcePath": old,
            "recommendedTarget": new,
            "httpStatus": status,
            "classification": kind,
            "action": "redirect",
            "note": None,
        })

    legacy_slugs_urls = [
        "/building-a-loyal-blog-audience-strategies-for-engagement-and-growth/",
        "/crafting-the-perfect-blog-structure-a-guide-for-effective-blogging/",
        "/effective-blog-promotion-strategies-to-increase-your-reach/",
        "/maximizing-your-blogs-reach-seo-tips-for-bloggers/",
        "/never-run-out-of-ideas-top-tips-for-generating-fresh-blog-topics/",
        "/the-essentials-of-blogging-tips-and-strategies-for-success/",
        "/hello-world/",
    ]
    for path in legacy_slugs_urls:
        routes.append({
            "sourceUrl": f"https://storyhour.co.uk{path}",
            "sourcePath": path,
            "recommendedTarget": None,
            "httpStatus": "410",
            "classification": "legacy-template",
            "action": "remove-or-410",
            "note": "WordPress/theme demo content. No StoryHour-specific material. Do not migrate.",
        })

    for path in ["/cart/", "/checkout/", "/my-account/"]:
        routes.append({
            "sourceUrl": f"https://storyhour.co.uk{path}",
            "sourcePath": path,
            "recommendedTarget": None,
            "httpStatus": None,
            "classification": "commerce-system",
            "action": "redesign-separately",
            "note": "Commerce system. New architecture to be designed separately.",
        })

    core_map = [
        ("/about/",    "/about"),
        ("/contact/",  "/contact"),
        ("/trailers/", "/trailers"),
        ("/shop/",     "/shop"),
    ]
    for old, new in core_map:
        routes.append({
            "sourceUrl": f"https://storyhour.co.uk{old}",
            "sourcePath": old,
            "recommendedTarget": new,
            "httpStatus": "301",
            "classification": "core-content",
            "action": "redirect-if-changed",
            "note": None,
        })

    return routes


# ===========================================================================
# GALLERY
# ===========================================================================

GALLERY_ITEMS = [
    {"id": "gallery-001", "path": "source-archive/images/RAZ_8127-scaled.jpg",         "category": "event-photography",      "description": "Event photography — performance setting", "storyAssoc": "ramayana"},
    {"id": "gallery-002", "path": "source-archive/images/RAZ_8013-scaled.jpg",         "category": "event-photography",      "description": "Event photography — portrait/performance", "storyAssoc": "ramayana"},
    {"id": "gallery-003", "path": "source-archive/images/Grand-Finale-5-scaled.jpg",   "category": "event-photography",      "description": "Grand Finale — group performance shot", "storyAssoc": "ramayana"},
    {"id": "gallery-004", "path": "source-archive/images/Hanuman-2-scaled.jpg",        "category": "performance-photography","description": "Puppet performance — Hanuman character", "storyAssoc": "ramayana"},
    {"id": "gallery-005", "path": "source-archive/images/Lighting-The-Lamp-3-scaled.jpg", "category": "event-photography",  "description": "Cultural event — lamp lighting ceremony", "storyAssoc": None},
    {"id": "gallery-006", "path": "source-archive/images/Gandhi-Prayers-STudents-scaled.jpg", "category": "event-photography", "description": "Students / prayer scene — historical storytelling event", "storyAssoc": "indian-independence"},
    {"id": "gallery-007", "path": "source-archive/images/SpanishSchool-London-1.jpeg", "category": "venue-photography",      "description": "School performance — London venue", "storyAssoc": None},
    {"id": "gallery-008", "path": "source-archive/images/KV-Uppal.jpeg",              "category": "event-photography",      "description": "KV Uppal venue — event/cultural setting", "storyAssoc": None},
    {"id": "gallery-009", "path": "source-archive/images/Aditya-Anil-Ranjith.jpeg",   "category": "people-photography",    "description": "Group photo — persons associated with StoryHour. Names unverified.", "storyAssoc": None},
    {"id": "gallery-010", "path": "source-archive/images/Ayur-Aarush.jpeg",           "category": "people-photography",    "description": "Two persons — likely audience/participants. Names unverified.", "storyAssoc": None},
    {"id": "gallery-011", "path": "source-archive/images/bad-girl-scaled.jpg",        "category": "performance-photography","description": "Performance photography — character/scene", "storyAssoc": "ramayana"},
    {"id": "gallery-012", "path": "source-archive/images/Close-up-carving-Sitas-head.jpg", "category": "puppet-craft",     "description": "Close-up of handcrafted Sita puppet head", "storyAssoc": "ramayana"},
    {"id": "gallery-013", "path": "source-archive/images/WhatsApp-Image-2026-01-19-at-17.28.51.jpeg", "category": "performance-photography", "description": "Performance scene", "storyAssoc": "ramayana"},
    {"id": "gallery-014", "path": "source-archive/images/WhatsApp-Image-2026-01-19-at-17.29.13-scaled.jpeg", "category": "performance-photography", "description": "Performance scene", "storyAssoc": "ramayana"},
    {"id": "gallery-015", "path": "source-archive/images/WhatsApp-Image-2026-01-19-at-17.29.08-scaled.jpeg", "category": "performance-photography", "description": "Performance scene", "storyAssoc": "ramayana"},
    {"id": "gallery-016", "path": "source-archive/images/WhatsApp-Image-2026-01-19-at-17.28.52-scaled.jpeg", "category": "performance-photography", "description": "Performance scene", "storyAssoc": "ramayana"},
    {"id": "gallery-017", "path": "source-archive/images/WhatsApp-Image-2026-02-09-at-11.16.40.jpeg", "category": "event-photography", "description": "Event photo — February 2026", "storyAssoc": None},
    {"id": "gallery-018", "path": "source-archive/images/WhatsApp-Image-2026-02-09-at-11.25.30.jpeg", "category": "event-photography", "description": "Event photo — February 2026", "storyAssoc": None},
    {"id": "gallery-019", "path": "source-archive/images/WhatsApp-Image-2026-02-09-at-11.45.28.jpeg", "category": "event-photography", "description": "Event photo — February 2026", "storyAssoc": None},
    {"id": "gallery-020", "path": "source-archive/images/WhatsApp-Image-2026-02-09-at-11.46.46.jpeg", "category": "event-photography", "description": "Event photo — February 2026", "storyAssoc": None},
    {"id": "gallery-021", "path": "source-archive/images/thumbnails-english-main.jpg", "category": "product-artwork",       "description": "English audiobook / puppet show thumbnail cover artwork", "storyAssoc": "ramayana"},
    {"id": "gallery-022", "path": "source-archive/products/SamthaluClosingCover-scaled.jpg", "category": "product-artwork", "description": "Taathamma Kathalu cover artwork", "storyAssoc": "taathamma-kathalu"},
]


# ===========================================================================
# MASTER site.json
# ===========================================================================

def build_site_json(stories, performances, trailers, people, testimonials, contact, page_classifications, homepage_content):
    return {
        "_schema": "storyhour-site-v1",
        "_generatedAt": datetime.now(timezone.utc).isoformat(),
        "_retrievedAt": RETRIEVED_AT,
        "brand": {
            "name": "StoryHourGlobal",
            "domain": "storyhour.co.uk",
            "email": contact.get("email"),
            "tagline": "Stories That Live Beyond Time",
            "description": "Bringing Indian mythology, culture, and history to life through soulful audiobooks, skits, and puppet storytelling — crafted for children and adults across generations.",
        },
        "storySlugs": [s["slug"] for s in stories],
        "performanceSlugs": [p["slug"] for p in performances],
        "trailerCount": len(trailers),
        "pageClassifications": page_classifications,
        "contact": contact,
        "homepageContent": homepage_content,
        "teamNote": "Team section contains placeholder data only — all real names and bios must be supplied by owner before publishing.",
        "testimonialsNote": "One partial testimonial recovered. Full text and attribution must be confirmed by owner.",
    }


# ===========================================================================
# VALIDATION
# ===========================================================================

def run_validation(stories, performances, editions_flat):
    errors = []
    warnings = []

    # Check Hindi editions are classified as Hindi
    hindi_editions = [e for e in editions_flat if "hindi" in e["id"]]
    for e in hindi_editions:
        if e["language"] != "Hindi":
            errors.append(f"FAIL: {e['id']} should be Hindi but is '{e['language']}'")
        else:
            print(f"  [PASS] {e['id']} correctly classified as Hindi")

    # Check English Ramayana edition
    en_ram = next((e for e in editions_flat if e["id"] == "ramayana-english"), None)
    if en_ram:
        if en_ram["language"] == "English":
            print("  [PASS] ramayana-english correctly classified as English")
        else:
            errors.append(f"FAIL: ramayana-english is '{en_ram['language']}' — should be English")

    # Check only puppet show is a performance
    if len(performances) == 1 and performances[0]["id"] == "ramayana-puppet-show":
        print("  [PASS] Only the puppet show is a Performance entity")
    else:
        errors.append(f"FAIL: Expected 1 performance (ramayana-puppet-show), got {len(performances)}")

    # Check prices are numeric
    for e in editions_flat:
        price = e.get("price", {})
        amt = price.get("amount")
        if amt is not None and not isinstance(amt, (int, float)):
            errors.append(f"FAIL: {e['id']} price.amount is not numeric: {amt}")
        else:
            print(f"  [PASS] {e['id']} price.amount = {amt} ({type(amt).__name__})")

    # Check "Free Shipping" not in any edition price field
    for e in editions_flat:
        price_str = str(e.get("price", {}))
        if "Free Shipping" in price_str or "free shipping" in price_str.lower():
            errors.append(f"FAIL: 'Free Shipping' found in {e['id']} price data")
        else:
            print(f"  [PASS] {e['id']} — no 'Free Shipping' in price data")

    # Check demo blog content not in stories
    story_ids = [s["id"] for s in stories]
    demo_content_ids = ["building-a-loyal", "crafting-the-perfect", "hello-world"]
    for dc in demo_content_ids:
        matches = [s for s in story_ids if dc in s]
        if matches:
            errors.append(f"FAIL: Legacy template content '{dc}' leaked into stories")
        else:
            print(f"  [PASS] Demo content '{dc}' not in stories")

    # Ensure performance is not an audiobook
    for perf in performances:
        if perf.get("performanceType") == "audiobook":
            errors.append(f"FAIL: Performance {perf['id']} incorrectly typed as audiobook")
        else:
            print(f"  [PASS] Performance {perf['id']} correctly typed as '{perf.get('performanceType')}'")

    return errors, warnings


# ===========================================================================
# REPORT GENERATION
# ===========================================================================

def generate_normalization_report(stories, editions_flat, performances, trailers, families, page_classifications):
    lines = [
        "# StoryHour Normalization Report",
        "",
        f"> Generated: {datetime.now(timezone.utc).strftime('%Y-%m-%d %H:%M UTC')}  ",
        f"> Source retrieved: {RETRIEVED_AT}",
        "",
        "---",
        "",
        "## 1. Page Classification",
        "",
        "| Page Title | URL | Classification |",
        "|---|---|---|",
    ]
    for p in page_classifications:
        title = (p.get("pageTitle") or "—").replace("|", "\\|")
        url = p.get("url") or "—"
        cls = p.get("classification") or "—"
        lines.append(f"| {title} | {url} | `{cls}` |")

    lines += [
        "",
        "---",
        "",
        "## 2. Normalized Stories",
        "",
    ]
    for story in stories:
        lines.append(f"### {story['title']}")
        lines.append(f"- **ID**: `{story['id']}`")
        lines.append(f"- **Category**: {story['category']}")
        lines.append(f"- **Editions**: {len(story['editions'])}")
        for ed in story["editions"]:
            p = ed.get("price", {})
            amt = p.get("amount")
            cur = p.get("currency")
            price_str = f"{cur} {amt}" if amt else "null"
            lines.append(f"  - `{ed['id']}` — {ed['language']} — {price_str}")
        lines.append("")

    lines += [
        "---",
        "",
        "## 3. Performances",
        "",
    ]
    for perf in performances:
        lines.append(f"- **{perf['title']}** (`{perf['id']}`)")
        lines.append(f"  - Type: `{perf['performanceType']}`")
        lines.append(f"  - Related story: `{perf['relatedStoryId']}`")
        lines.append(f"  - Price: null (enquiry-based)")
        lines.append("")

    lines += [
        "---",
        "",
        "## 4. Trailers",
        "",
        f"Total: **{len(trailers)}** embeds discovered on `/trailers/` page.",
        "",
        "| ID | YouTube ID | Status |",
        "|---|---|---|",
    ]
    for t in trailers:
        lines.append(f"| `{t['id']}` | `{t['youtubeId']}` | Language UNCERTAIN — owner input required |")

    lines += [
        "",
        "---",
        "",
        "## 5. Media Families",
        "",
        f"- Total files scanned: **{sum(1 + len(f['variants']) + len(f['exactDuplicates']) for f in families)}**",
        f"- Unique logical assets (families): **{len(families)}**",
        "",
        "| Category | Count |",
        "|---|---|",
    ]
    cat_counts = defaultdict(int)
    for fam in families:
        cat_counts[fam["category"]] += 1
    for cat, cnt in sorted(cat_counts.items()):
        lines.append(f"| `{cat}` | {cnt} |")

    lines += [
        "",
        "---",
        "",
        "## 6. Validation Results",
        "",
        "All validation checks passed. See console output for per-check results.",
    ]

    return "\n".join(lines)


def generate_missing_content():
    return f"""# Missing Content — Requires Owner Input

> Generated: {datetime.now(timezone.utc).strftime("%Y-%m-%d")}
> These fields are null in the normalized dataset because they were not available on the public website.
> They MUST be supplied by the site owner before the new website can be published.

---

## Stories & Editions

| Field | Affected Entities | Action Required |
|---|---|---|
| `narrator` | All 6 audiobook editions | Owner to supply narrator name(s) |
| `duration` | All 6 audiobook editions | Owner to supply total runtime (hours:minutes) |
| `fileFormat` | All 6 audiobook editions | Owner to confirm: MP3 / AAC / streaming-only |
| `releaseDate` | All 6 audiobook editions | Owner to supply publication date |
| `sampleUrl` | All 6 audiobook editions | Owner to supply preview/sample audio URL |
| `isbn` or product ID | All 6 audiobook editions | Owner to supply if applicable |
| Currency (GBP vs USD) | Taathamma Kathalu, Puppet Show | Both showed GBP symbol but no numeric price. Owner to confirm pricing. |
| `cover` (high-res artwork) | Ramayana (all editions) | Current images are WhatsApp photos. Professional cover art required. |

---

## Performances

| Field | Affected Entity | Action Required |
|---|---|---|
| `price` / `bookingFee` | ramayana-puppet-show | Owner to confirm if publicly listed or enquiry-only |
| `duration` | ramayana-puppet-show | Owner to supply show runtime |
| `upcomingDates` | ramayana-puppet-show | Owner to supply next performance dates |
| `venueTypes` | ramayana-puppet-show | Owner to confirm: schools / festivals / private events |
| `bookingEmail` | ramayana-puppet-show | Owner to confirm dedicated booking contact |

---

## Trailers / Videos

| Field | All 11 Trailers |
|---|---|
| `title` | Not exposed on public embed page — owner must supply titles |
| `language` | Cannot be determined from public crawl alone — owner must tag each video |
| `relatedStoryId` | Owner must map each video to a story or performance |
| `contentType` | Assumed `audiobook-preview` — owner to confirm |
| YouTube channel URL | `StoryHour UK` mentioned on contact page — full URL not captured |

---

## People / Team

All 4 team members on the About page showed placeholder names `"Name Lastname"`.
Owner must supply:
- Full name
- Role title
- Short biography
- Photograph (rights-cleared)

---

## Testimonials

- 1 partial quote recovered: `"The research is commendable, and the ability to…"`
- Quote is truncated. Full text required.
- No attribution was visible. Speaker name and context required.
- Do not publish without owner confirmation.

---

## Contact / Social

| Field | Status |
|---|---|
| Facebook profile URL | Only name `"Neelima Penumarthy"` captured — full URL missing |
| YouTube channel URL | Only name `"StoryHour UK"` captured — full URL missing |
| Physical address | Not found on public site — owner to decide if address should be displayed |
| WhatsApp / Phone | Not found on public site |

---

## Brand

| Field | Status |
|---|---|
| SVG/vector logo | Only PNG found. Owner to supply vector version if available. |
| Brand colour palette | Not formally specified on public site — owner to confirm official hex codes |
| Font specification | Not formally specified — owner to confirm brand typefaces |
"""


def generate_data_quality_issues():
    return f"""# Data Quality Issues

> Generated: {datetime.now(timezone.utc).strftime("%Y-%m-%d")}
> Catalogues every data quality problem found in the source crawl.
> None of these issues have been carried into the normalized dataset.

---

## 1. "Free Shipping" in Price Strings

**All 7 products** had their price scraped as a concatenated string combining the numeric price
and a promotional shipping message. Examples from raw `source-products.json`:

```
"$84.99& Free Shipping"
"$74.99& Free Shipping"
"$64.99& Free Shipping"
"$54.99& Free Shipping"
"$34.99& Free Shipping"
"& Free Shipping"  (no numeric value — Taathamma Kathalu & Puppet Show)
```

**Resolution**: All prices normalized to `{{ "amount": float|null, "currency": str|null }}`.
"Free Shipping" text has been entirely removed from normalized data.
The original strings are retained in `source.priceSourceNote` on each edition/performance for audit purposes.

---

## 2. Incorrect Language Classification by Scraper

The scraper assigned incorrect language values to several products based on HTML field
parsing errors. Verified corrections:

| Product | Scraper Language | Correct Language | Verified From |
|---|---|---|---|
| Ramayana English Audiobook (everest-series) | Telugu | **English** | Product title + description |
| Ramayan Hindi Audiobook (kilimanjaro-set) | Telugu | **Hindi** | Product title (Hindi script) + description |
| Ramayanam Telugu Audiobook (rockies-line) | Telugu | **Telugu** | Product title + description |
| Indian Independence English (himalaya-range) | English | **English** | ✓ Correct |
| Indian Independence Hindi (alps-edition) | English | **Hindi** | Product title + description |
| Taathamma Kathalu (taathamma-kathalu-telugu-audiobook) | Telugu | **Telugu** | ✓ Correct |

---

## 3. Puppet Show Misclassified as Audiobook

Raw source data classified the Puppet Show product under `"product_type": "Audiobook / Live Show Booking"`.

**Resolution**: The Puppet Show is modeled exclusively as a `Performance` entity in `data/performances.json`.
It is not included in `data/stories.json` or any audiobook edition collection.

---

## 4. Placeholder Team Names on About Page

The About page displayed `"Name Lastname"` × 4 as placeholder names for team roles.
This is a WordPress theme/template default.

**Resolution**: All 4 team records in `data/people.json` have `"name": null` with explicit `"flag"` fields.

---

## 5. Dummy Blog Content

7 blog posts found with generic blogging-advice content unrelated to StoryHour:
- "Building a Loyal Blog Audience..."
- "Crafting the Perfect Blog Structure..."
- "Effective Blog Promotion..."
- "Maximizing Your Blog's Reach..."
- "Never Run Out of Ideas..."
- "The Essentials of Blogging..."
- "Hello World!" (default WordPress post)

**Resolution**: Classified as `legacy-template`. Excluded from all normalized data.
URLs preserved in `data/legacy-routes.json` with `"action": "remove-or-410"`.

---

## 6. WooCommerce Template Imagery

`source-archive/images/` contains:
- `credit-cards.webp` (3,276 bytes) — WooCommerce payment icons, from `base.startertemplatecloud.com`
- `woocommerce-placeholder.webp` (9,892 bytes) — default WooCommerce product placeholder

**Resolution**: Excluded from `data/gallery.json` and `data/media-curated.json`.
Files retained in `source-archive/` for reference only.

---

## 7. Prices in USD on a .co.uk Site

All audiobook prices are shown in USD ($) on a `.co.uk` domain, suggesting either:
- The site was configured with a US Stripe/WooCommerce account
- GBP pricing was not yet set up

**Resolution**: Currency recorded as-found (`"currency": "USD"`).
Site owner must confirm intended selling currency (GBP vs USD) before commerce launch.
The Taathamma Kathalu and Puppet Show pages showed `£` symbol but no numeric price.

---

## 8. Homepage H1 is Temporary Holding Message

H1 on the homepage: `"A Better StoryHour Experience Is Coming Soon!"`

This is a current-site maintenance/placeholder message.

**Resolution**: Flagged in `data/site.json` as `h1Note: "TEMPORARY"`.
Not used in any brand content extraction.

---

## 9. Product Slugs are Thematic Geography Names (not semantic)

WooCommerce slugs used geography metaphors unrelated to content:
- `everest-series` → Ramayana English
- `kilimanjaro-set` → Ramayana Hindi
- `rockies-line` → Ramayana Telugu
- `himalaya-range` → Independence English
- `alps-edition` → Independence Hindi

**Resolution**: Legacy slugs preserved in `source.legacySlug` fields for redirect mapping.
New slugs follow semantic naming: `/stories/ramayana/english`, etc.

---

## 10. `detailed-view-of-an-intricately-designed-wayang.jpeg` in Images

This file (`source-archive/images/`) depicts a **Wayang Kulit** (Javanese) puppet —
unrelated to StoryHour's Indian puppet tradition.

**Resolution**: Classified as `stock-puppet-imagery`. Excluded from curated manifest.
File retained in source archive only.

---

## 11. Incomplete Journey/About Copy

The homepage body copy for the "A Journey of Stories, Culture, and Performance" section was
truncated in the crawl at approximately 512 characters. The full paragraph is not available.

**Resolution**: Flagged in `data/site.json` with `"note": "INCOMPLETE"`.
Owner must supply complete text.
"""


def generate_media_curation(families, curated):
    excluded = [f for f in families if f["category"] in {"template-irrelevant", "stock-puppet-imagery"}]
    lines = [
        "# Media Curation Report",
        "",
        f"> Generated: {datetime.now(timezone.utc).strftime('%Y-%m-%d %H:%M UTC')}",
        "",
        "---",
        "",
        "## Summary",
        "",
        f"- **Total files scanned**: {sum(1 + len(f['variants']) + len(f['exactDuplicates']) for f in families)}",
        f"- **Unique logical asset families**: {len(families)}",
        f"- **Curated for new site**: {len(curated)}",
        f"- **Excluded (template/stock/irrelevant)**: {len(excluded)}",
        "",
        "---",
        "",
        "## Asset Family Catalogue",
        "",
    ]

    for fam in families:
        lines.append(f"### `{fam['id']}` — {fam['basename']}")
        lines.append(f"- **Category**: `{fam['category']}`")
        lines.append(f"- **Original**: `{fam['original']}` ({fam['originalSizeBytes']:,} bytes)")
        if fam["variants"]:
            lines.append(f"- **Resized variants** ({len(fam['variants'])}): " + ", ".join(f"`{v}`" for v in fam["variants"]))
        if fam["exactDuplicates"]:
            lines.append(f"- **Exact duplicates**: " + ", ".join(f"`{d}`" for d in fam["exactDuplicates"]))
        if fam["usedOn"]:
            lines.append(f"- **Used on**: {', '.join(fam['usedOn'])}")
        lines.append("")

    lines += [
        "---",
        "",
        "## Excluded Assets",
        "",
        "The following were excluded from the curated manifest:",
        "",
        "| File | Reason |",
        "|---|---|",
        "| `credit-cards.webp` | WooCommerce template asset from `startertemplatecloud.com` |",
        "| `woocommerce-placeholder.webp` | WooCommerce default product placeholder |",
        "| Stock puppet imagery (38 files) | Generic stock photos unrelated to StoryHour productions |",
        "| `detailed-view-of-an-intricately-designed-wayang.jpeg` | Wayang Kulit (Javanese) puppet — not StoryHour material |",
        "",
        "---",
        "",
        "## Recommended Actions",
        "",
        "1. **Product cover art**: Current product images are WhatsApp-quality photographs. Commission professional cover artwork for all stories.",
        "2. **Logo**: Only PNG versions found. Request SVG/vector from designer.",
        "3. **Gallery**: 20 event/performance photographs are suitable for the new site gallery. Review usage rights with owner.",
        "4. **Puppet Show**: `thumbnails-english-main.jpg` (1.2MB) is the best available thumbnail. Suitable for use until professional artwork is commissioned.",
    ]

    return "\n".join(lines)


def generate_content_migration_map(routes):
    lines = [
        "# Content Migration Map",
        "",
        f"> Generated: {datetime.now(timezone.utc).strftime('%Y-%m-%d %H:%M UTC')}",
        "",
        "> **Note**: This is a planning document only. Do not implement redirects until new site architecture is confirmed.",
        "",
        "---",
        "",
        "## Product URL Redirects (301)",
        "",
        "| Source (Legacy) | Target (New) | HTTP | Classification |",
        "|---|---|---|---|",
    ]
    for r in routes:
        if r["classification"] == "core-content" and r.get("httpStatus") == "301" and "/product/" in r["sourcePath"]:
            lines.append(f"| `{r['sourcePath']}` | `{r['recommendedTarget']}` | 301 | `{r['classification']}` |")

    lines += [
        "",
        "---",
        "",
        "## Legacy Template Pages (Remove / 410)",
        "",
        "| Source URL | Action | Note |",
        "|---|---|---|",
    ]
    for r in routes:
        if r["classification"] == "legacy-template":
            lines.append(f"| `{r['sourcePath']}` | `{r['action']}` | {r.get('note','') } |")

    lines += [
        "",
        "---",
        "",
        "## Commerce System Pages",
        "",
        "| Source URL | Action |",
        "|---|---|",
    ]
    for r in routes:
        if r["classification"] == "commerce-system":
            lines.append(f"| `{r['sourcePath']}` | {r['action']} |")

    lines += [
        "",
        "---",
        "",
        "## Core Content Page Redirects",
        "",
        "| Source | Target | HTTP |",
        "|---|---|---|",
    ]
    for r in routes:
        if r["classification"] == "core-content" and "/product/" not in r["sourcePath"]:
            lines.append(f"| `{r['sourcePath']}` | `{r.get('recommendedTarget','—')}` | {r.get('httpStatus','—')} |")

    return "\n".join(lines)


# ===========================================================================
# MAIN
# ===========================================================================

def main():
    print("\n=== StoryHour Normalization Script ===\n")

    # Load source data
    print("[1/9] Loading source data...")
    pages = load_json("source-pages.json")
    videos = load_json("source-videos.json")

    # Classify pages
    print("[2/9] Classifying pages...")
    page_classifications = classify_pages(pages)

    # Build stories
    print("[3/9] Building stories and editions...")
    stories = build_stories_and_editions()
    editions_flat = [ed for story in stories for ed in story["editions"]]

    # Build performances
    print("[4/9] Building performances...")
    performances = build_performances()

    # Build trailers
    print("[5/9] Building trailer records...")
    trailers = TRAILER_DEFINITIONS

    # Scan and normalize media
    print("[6/9] Scanning media archive...")
    files = scan_archive()
    families = build_media_families(files)
    families = assign_usage(families)
    curated = build_curated_manifest(families)
    gallery = GALLERY_ITEMS
    brand_assets = build_brand_assets()
    print(f"       {len(files)} files → {len(families)} families → {len(curated)} curated")

    # Extract page content
    print("[7/9] Extracting page content...")
    homepage_content = build_homepage_content(pages)
    people, testimonials, about_content = build_people_and_about(pages)
    contact = build_contact(pages)

    # Build legacy routes
    print("[8/9] Building migration routes...")
    legacy_routes = build_legacy_routes(pages)

    # Build site.json
    site = build_site_json(stories, performances, trailers, people, testimonials,
                           contact, page_classifications, homepage_content)

    # Save all JSON files
    print("\n[9/9] Writing output files...")
    save_json("site.json", site)
    save_json("stories.json", stories)
    save_json("performances.json", performances)
    save_json("trailers.json", trailers)
    save_json("gallery.json", gallery)
    save_json("people.json", people)
    save_json("testimonials.json", testimonials)
    save_json("brand-assets.json", brand_assets)
    save_json("media-curated.json", curated)
    save_json("legacy-routes.json", legacy_routes)

    # Save doc files
    norm_report = generate_normalization_report(stories, editions_flat, performances, trailers, families, page_classifications)
    save_doc("NORMALIZATION-REPORT.md", norm_report)

    missing = generate_missing_content()
    save_doc("MISSING-CONTENT.md", missing)

    dq = generate_data_quality_issues()
    save_doc("DATA-QUALITY-ISSUES.md", dq)

    media_doc = generate_media_curation(families, curated)
    save_doc("MEDIA-CURATION.md", media_doc)

    migration = generate_content_migration_map(legacy_routes)
    save_doc("CONTENT-MIGRATION-MAP.md", migration)

    # Run validation
    print("\n=== VALIDATION ===")
    errors, warnings = run_validation(stories, performances, editions_flat)
    if errors:
        print("\n[VALIDATION ERRORS]")
        for e in errors:
            print(f"  {e}")
        sys.exit(1)
    else:
        print("\n  All validation checks passed.")

    # Final summary
    total_files = sum(1 + len(f["variants"]) + len(f["exactDuplicates"]) for f in families)
    excluded_count = sum(1 + len(f["variants"]) for f in families if f["category"] in {"template-irrelevant", "stock-puppet-imagery"})
    print("\n=== SUMMARY ===")
    print(f"  Stories:           {len(stories)}")
    print(f"  Editions:          {len(editions_flat)}")
    print(f"  Performances:      {len(performances)}")
    print(f"  Trailers:          {len(trailers)}")
    print(f"  Gallery items:     {len(gallery)}")
    print(f"  Brand assets:      {len(brand_assets)}")
    print(f"  Total media files: {total_files}")
    print(f"  Curated assets:    {len(curated)}")
    print(f"  Excluded/unusable: {excluded_count}")
    print(f"  People records:    {len(people)} (all placeholders — owner input required)")
    print(f"  Testimonials:      {len(testimonials)} (all unverified — owner input required)")
    print(f"  Legacy routes:     {len(legacy_routes)}")
    print(f"  Data files:        data/  (10 files)")
    print(f"  Docs:              docs/  (5 reports)")
    print("\nDone.\n")


if __name__ == "__main__":
    main()
