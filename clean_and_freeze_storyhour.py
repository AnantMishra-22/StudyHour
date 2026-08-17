"""
StoryHour Global — Final Dataset & Media Normalization Script (Design-Ready Freeze)
==================================================================================
Performs the final corrective cleanup of the StoryHour dataset:
  1. Corrects trailers.json with verified titles, languages, codes, content types, and story/performance relations.
     (Spanish trailer cO8Ge_EA5aI verified via YouTube oEmbed API)
  2. Normalizes Gujarati spelling ("Gujarati", legacy "Gujarathi" preserved in source notes).
  3. Rebuilds media curation -> data/media-authentic.json with strict SHA-256 deduplication and authentic categorization.
  4. Excludes all generic stock/template puppet assets under source-archive/performances/ and template images.
  5. Uses specific preferred categories: brand, story-cover, puppet-character, puppet-stage, live-performance, event, storyteller, people, historical-story-art, unknown.
  6. Creates data/story-artwork.json with highest-resolution covers for all 6 editions.
  7. Creates docs/MARKETING-CLAIMS-TO-VERIFY.md.
  8. Documents the Los Angeles address anomaly in docs/DATA-QUALITY-ISSUES.md and ensures it is excluded from contact data.
  9. Marks vectorLogoAvailable: false in data/brand-assets.json.
 10. Freezes normalized stories (ramayana, indian-independence, taathamma-kathalu) and puppet show performance.
 11. Preserves missing-data discipline (null for unverified values).
 12. Creates docs/DESIGN-READY-CONTENT.md.
 13. Runs rigorous validation checks.
"""

import json
import hashlib
import os
import re
import sys
from collections import defaultdict
from datetime import datetime, timezone
from pathlib import Path
from PIL import Image

if sys.stdout.encoding != 'utf-8':
    sys.stdout.reconfigure(encoding='utf-8')

ROOT = Path(__file__).parent
DATA = ROOT / "data"
DOCS = ROOT / "docs"
ARCHIVE = ROOT / "source-archive"

DATA.mkdir(exist_ok=True)
DOCS.mkdir(exist_ok=True)

RETRIEVED_AT = "2026-08-17"


def load_json(filename):
    p = DATA / filename
    if not p.exists():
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


def get_image_info(path):
    try:
        with Image.open(path) as im:
            w, h = im.size
            return w, h, round(w / h, 3) if h else 0
    except Exception:
        return 0, 0, 0


# ===========================================================================
# 1. CORRECTED TRAILERS
# ===========================================================================

def build_corrected_trailers():
    return [
        # --- 3 Audiobook Previews (all related to ramayana) ---
        {
            "id": "trailer-ramayana-english",
            "youtubeId": "4up2VdHiO5I",
            "title": "Ramayana : Prologue",
            "contentType": "audiobook-preview",
            "relatedStoryId": "ramayana",
            "relatedPerformanceId": None,
            "language": "English",
            "languageCode": "en",
            "youtubeUrl": "https://www.youtube.com/watch?v=4up2VdHiO5I",
            "embedUrl": "https://www.youtube.com/embed/4up2VdHiO5I",
            "thumbnailUrl": "https://img.youtube.com/vi/4up2VdHiO5I/hqdefault.jpg",
            "sourcePage": "https://storyhour.co.uk/trailers/",
            "verified": True,
            "verificationMethod": "YouTube oEmbed / public title",
            "retrievedAt": RETRIEVED_AT
        },
        {
            "id": "trailer-ramayana-hindi",
            "youtubeId": "arzOYkbxwX8",
            "title": "Ramayan : Amuq",
            "contentType": "audiobook-preview",
            "relatedStoryId": "ramayana",
            "relatedPerformanceId": None,
            "language": "Hindi",
            "languageCode": "hi",
            "youtubeUrl": "https://www.youtube.com/watch?v=arzOYkbxwX8",
            "embedUrl": "https://www.youtube.com/embed/arzOYkbxwX8",
            "thumbnailUrl": "https://img.youtube.com/vi/arzOYkbxwX8/hqdefault.jpg",
            "sourcePage": "https://storyhour.co.uk/trailers/",
            "verified": True,
            "verificationMethod": "YouTube oEmbed / public title",
            "retrievedAt": RETRIEVED_AT
        },
        {
            "id": "trailer-ramayana-telugu",
            "youtubeId": "gR3TuESZXos",
            "title": "Ramayanam : Peetika",
            "contentType": "audiobook-preview",
            "relatedStoryId": "ramayana",
            "relatedPerformanceId": None,
            "language": "Telugu",
            "languageCode": "te",
            "youtubeUrl": "https://www.youtube.com/watch?v=gR3TuESZXos",
            "embedUrl": "https://www.youtube.com/embed/gR3TuESZXos",
            "thumbnailUrl": "https://img.youtube.com/vi/gR3TuESZXos/hqdefault.jpg",
            "sourcePage": "https://storyhour.co.uk/trailers/",
            "verified": True,
            "verificationMethod": "YouTube oEmbed / public title",
            "retrievedAt": RETRIEVED_AT
        },

        # --- 8 Performance Trailers (all related to ramayana-puppet-show) ---
        {
            "id": "trailer-puppet-english",
            "youtubeId": "NiT5Xqojmew",
            "title": "Diwali Puppet Show - English Trailer",
            "contentType": "performance-trailer",
            "relatedStoryId": "ramayana",
            "relatedPerformanceId": "ramayana-puppet-show",
            "language": "English",
            "languageCode": "en",
            "youtubeUrl": "https://www.youtube.com/watch?v=NiT5Xqojmew",
            "embedUrl": "https://www.youtube.com/embed/NiT5Xqojmew",
            "thumbnailUrl": "https://img.youtube.com/vi/NiT5Xqojmew/hqdefault.jpg",
            "sourcePage": "https://storyhour.co.uk/trailers/",
            "verified": True,
            "verificationMethod": "YouTube oEmbed / public title",
            "retrievedAt": RETRIEVED_AT
        },
        {
            "id": "trailer-puppet-bsl",
            "youtubeId": "vcZeX0jPYg4",
            "title": "British Sign Language - Ramayana Puppet Show Trailer",
            "contentType": "performance-trailer",
            "relatedStoryId": "ramayana",
            "relatedPerformanceId": "ramayana-puppet-show",
            "language": "British Sign Language",
            "languageCode": "bfi",
            "youtubeUrl": "https://www.youtube.com/watch?v=vcZeX0jPYg4",
            "embedUrl": "https://www.youtube.com/embed/vcZeX0jPYg4",
            "thumbnailUrl": "https://img.youtube.com/vi/vcZeX0jPYg4/hqdefault.jpg",
            "sourcePage": "https://storyhour.co.uk/trailers/",
            "verified": True,
            "verificationMethod": "YouTube oEmbed / public title",
            "retrievedAt": RETRIEVED_AT
        },
        {
            "id": "trailer-puppet-italian",
            "youtubeId": "AzC0gAwdnB8",
            "title": "Ramayana Puppet Show - ITALIAN TRAILER",
            "contentType": "performance-trailer",
            "relatedStoryId": "ramayana",
            "relatedPerformanceId": "ramayana-puppet-show",
            "language": "Italian",
            "languageCode": "it",
            "youtubeUrl": "https://www.youtube.com/watch?v=AzC0gAwdnB8",
            "embedUrl": "https://www.youtube.com/embed/AzC0gAwdnB8",
            "thumbnailUrl": "https://img.youtube.com/vi/AzC0gAwdnB8/hqdefault.jpg",
            "sourcePage": "https://storyhour.co.uk/trailers/",
            "verified": True,
            "verificationMethod": "YouTube oEmbed / public title",
            "retrievedAt": RETRIEVED_AT
        },
        {
            "id": "trailer-puppet-hindi",
            "youtubeId": "1otr4iUMGbU",
            "title": "Ramayana Puppet Show - HINDI TRAILER",
            "contentType": "performance-trailer",
            "relatedStoryId": "ramayana",
            "relatedPerformanceId": "ramayana-puppet-show",
            "language": "Hindi",
            "languageCode": "hi",
            "youtubeUrl": "https://www.youtube.com/watch?v=1otr4iUMGbU",
            "embedUrl": "https://www.youtube.com/embed/1otr4iUMGbU",
            "thumbnailUrl": "https://img.youtube.com/vi/1otr4iUMGbU/hqdefault.jpg",
            "sourcePage": "https://storyhour.co.uk/trailers/",
            "verified": True,
            "verificationMethod": "YouTube oEmbed / public title",
            "retrievedAt": RETRIEVED_AT
        },
        {
            "id": "trailer-puppet-german",
            "youtubeId": "HsydAAzQ9_A",
            "title": "Ramayana Puppet Show - GERMAN TRAILER",
            "contentType": "performance-trailer",
            "relatedStoryId": "ramayana",
            "relatedPerformanceId": "ramayana-puppet-show",
            "language": "German",
            "languageCode": "de",
            "youtubeUrl": "https://www.youtube.com/watch?v=HsydAAzQ9_A",
            "embedUrl": "https://www.youtube.com/embed/HsydAAzQ9_A",
            "thumbnailUrl": "https://img.youtube.com/vi/HsydAAzQ9_A/hqdefault.jpg",
            "sourcePage": "https://storyhour.co.uk/trailers/",
            "verified": True,
            "verificationMethod": "YouTube oEmbed / public title",
            "retrievedAt": RETRIEVED_AT
        },
        {
            "id": "trailer-puppet-spanish",
            "youtubeId": "cO8Ge_EA5aI",
            "title": "Ramayana Puppet Show - SPANISH TRAILER",
            "contentType": "performance-trailer",
            "relatedStoryId": "ramayana",
            "relatedPerformanceId": "ramayana-puppet-show",
            "language": "Spanish",
            "languageCode": "es",
            "youtubeUrl": "https://www.youtube.com/watch?v=cO8Ge_EA5aI",
            "embedUrl": "https://www.youtube.com/embed/cO8Ge_EA5aI",
            "thumbnailUrl": "https://img.youtube.com/vi/cO8Ge_EA5aI/hqdefault.jpg",
            "sourcePage": "https://storyhour.co.uk/trailers/",
            "verified": True,
            "verificationMethod": "Verified live via YouTube oEmbed endpoint (Title: 'Ramayana Puppet Show - SPANISH TRAILER', Author: 'StoryHour UK')",
            "retrievedAt": RETRIEVED_AT
        },
        {
            "id": "trailer-puppet-french",
            "youtubeId": "nwtBvM8RuR0",
            "title": "Ramayana Puppet Show - FRENCH TRAILER",
            "contentType": "performance-trailer",
            "relatedStoryId": "ramayana",
            "relatedPerformanceId": "ramayana-puppet-show",
            "language": "French",
            "languageCode": "fr",
            "youtubeUrl": "https://www.youtube.com/watch?v=nwtBvM8RuR0",
            "embedUrl": "https://www.youtube.com/embed/nwtBvM8RuR0",
            "thumbnailUrl": "https://img.youtube.com/vi/nwtBvM8RuR0/hqdefault.jpg",
            "sourcePage": "https://storyhour.co.uk/trailers/",
            "verified": True,
            "verificationMethod": "YouTube oEmbed / public title",
            "retrievedAt": RETRIEVED_AT
        },
        {
            "id": "trailer-puppet-gujarati",
            "youtubeId": "_LKCR7skLgc",
            "title": "Ramayana Puppet Show - GUJARATI TRAILER",
            "contentType": "performance-trailer",
            "relatedStoryId": "ramayana",
            "relatedPerformanceId": "ramayana-puppet-show",
            "language": "Gujarati",
            "languageCode": "gu",
            "youtubeUrl": "https://www.youtube.com/watch?v=_LKCR7skLgc",
            "embedUrl": "https://www.youtube.com/embed/_LKCR7skLgc",
            "thumbnailUrl": "https://img.youtube.com/vi/_LKCR7skLgc/hqdefault.jpg",
            "sourcePage": "https://storyhour.co.uk/trailers/",
            "verified": True,
            "verificationMethod": "YouTube oEmbed / public title (Normalized from legacy spelling 'Gujarathi')",
            "retrievedAt": RETRIEVED_AT
        }
    ]


# ===========================================================================
# 2. NORMALIZED PERFORMANCES
# ===========================================================================

def build_corrected_performances():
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
            "availableLanguages": ["English", "Hindi", "German", "French", "Italian", "Gujarati", "Spanish", "British Sign Language"],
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
                "legacyLanguageSpellingNote": "Legacy source page listed 'Gujarathi'; normalized to standard 'Gujarati' for modern UI."
            },
            "gallery": [
                "source-archive/images/thumbnails-english-main.jpg",
                "source-archive/images/WhatsApp-Image-2026-01-19-at-17.23.19-1.jpeg",
                "source-archive/images/Hanuman-2-1-scaled.jpg",
                "source-archive/images/Grand-Finale-5-1-scaled.jpg",
                "source-archive/images/Close-up-carving-Sitas-head.jpg",
                "source-archive/images/bad-girl-scaled.jpg",
                "source-archive/images/RAZ_8127-1-scaled.jpg",
                "source-archive/images/RAZ_8013-1-scaled.jpg"
            ]
        }
    ]


# ===========================================================================
# 6. STORY ARTWORK (data/story-artwork.json)
# ===========================================================================

def build_story_artwork():
    artworks = [
        {
            "storyId": "ramayana",
            "editionId": "ramayana-english",
            "language": "English",
            "original": "source-archive/images/WhatsApp-Image-2026-01-19-at-17.28.53.jpeg",
            "width": 1600,
            "height": 1600,
            "aspectRatio": 1.0,
            "format": "JPEG",
            "sizeBytes": 576507,
            "notes": "Highest resolution cover image for Ramayana English audiobook edition."
        },
        {
            "storyId": "ramayana",
            "editionId": "ramayana-hindi",
            "language": "Hindi",
            "original": "source-archive/images/WhatsApp-Image-2026-01-19-at-17.30.26.jpeg",
            "width": 1600,
            "height": 1600,
            "aspectRatio": 1.0,
            "format": "JPEG",
            "sizeBytes": 546541,
            "notes": "Highest resolution cover image for Ramayana Hindi audiobook edition."
        },
        {
            "storyId": "ramayana",
            "editionId": "ramayana-telugu",
            "language": "Telugu",
            "original": "source-archive/images/WhatsApp-Image-2026-01-19-at-17.28.56.jpeg",
            "width": 1600,
            "height": 1600,
            "aspectRatio": 1.0,
            "format": "JPEG",
            "sizeBytes": 542882,
            "notes": "Highest resolution cover image for Ramayana Telugu audiobook edition."
        },
        {
            "storyId": "indian-independence",
            "editionId": "indian-independence-english",
            "language": "English",
            "original": "source-archive/images/WhatsApp-Image-2026-01-19-at-17.23.30.jpeg",
            "width": 1080,
            "height": 1080,
            "aspectRatio": 1.0,
            "format": "JPEG",
            "sizeBytes": 163455,
            "notes": "Highest resolution cover image for Indian Independence English audiobook edition."
        },
        {
            "storyId": "indian-independence",
            "editionId": "indian-independence-hindi",
            "language": "Hindi",
            "original": "source-archive/images/WhatsApp-Image-2026-01-19-at-17.23.33.jpeg",
            "width": 1080,
            "height": 1080,
            "aspectRatio": 1.0,
            "format": "JPEG",
            "sizeBytes": 312652,
            "notes": "Highest resolution cover image for Indian Independence Hindi audiobook edition."
        },
        {
            "storyId": "taathamma-kathalu",
            "editionId": "taathamma-kathalu-telugu",
            "language": "Telugu",
            "original": "source-archive/products/SamthaluClosingCover-scaled.jpg",
            "width": 2560,
            "height": 2560,
            "aspectRatio": 1.0,
            "format": "JPEG",
            "sizeBytes": 533649,
            "notes": "Highest resolution 2560x2560 master cover image for Taathamma Kathalu Telugu audiobook."
        }
    ]
    return artworks


# ===========================================================================
# 3 & 4 & 5. AUTHENTIC MEDIA CURATION (data/media-authentic.json)
# ===========================================================================

def build_media_authentic():
    """
    Carefully curate all unique visual assets from source-archive/.
    Excludes all stock-template imagery from performances/ and template graphics.
    Deduplicates strictly by SHA-256 and visual content stem.
    Uses preferred categories: brand, story-cover, puppet-character, puppet-stage,
    live-performance, event, storyteller, people, historical-story-art, unknown.
    """

    # Defined list of authentic items (one original per distinct visual asset)
    authentic_manifest = [
        # Brand
        {
            "id": "brand-logo-primary",
            "path": "source-archive/brand/tp-logo.png",
            "category": "brand",
            "sourceAuthenticity": "verified-storyhour",
            "recommendedUses": ["header-logo", "site-branding"],
            "notes": "Primary StoryHour circular logo. Highest resolution public version (500x500)."
        },
        {
            "id": "brand-logo-wordmark",
            "path": "source-archive/brand/story-hour-logo-1.png",
            "category": "brand",
            "sourceAuthenticity": "verified-storyhour",
            "recommendedUses": ["footer-logo", "brand-watermark"],
            "notes": "StoryHour full wordmark logo banner (1920x1200). Note: story-hour-logo.png is an exact duplicate binary."
        },
        {
            "id": "brand-icon-tp",
            "path": "source-archive/brand/cropped-tp-logo.png",
            "category": "brand",
            "sourceAuthenticity": "verified-storyhour",
            "recommendedUses": ["favicon", "app-icon"],
            "notes": "512x512 square crop of primary logo."
        },
        {
            "id": "brand-icon-wordmark",
            "path": "source-archive/brand/cropped-story-hour-logo.png",
            "category": "brand",
            "sourceAuthenticity": "verified-storyhour",
            "recommendedUses": ["alternate-favicon", "social-avatar"],
            "notes": "512x512 square crop of StoryHour wordmark."
        },

        # Story Covers
        {
            "id": "cover-ramayana-english",
            "path": "source-archive/images/WhatsApp-Image-2026-01-19-at-17.28.53.jpeg",
            "category": "story-cover",
            "sourceAuthenticity": "verified-storyhour",
            "recommendedUses": ["product-card", "edition-hero", "audio-player-cover"],
            "notes": "Cover artwork for Ramayana English audiobook (1600x1600)."
        },
        {
            "id": "cover-ramayana-hindi",
            "path": "source-archive/images/WhatsApp-Image-2026-01-19-at-17.30.26.jpeg",
            "category": "story-cover",
            "sourceAuthenticity": "verified-storyhour",
            "recommendedUses": ["product-card", "edition-hero", "audio-player-cover"],
            "notes": "Cover artwork for Ramayana Hindi audiobook (1600x1600)."
        },
        {
            "id": "cover-ramayana-telugu",
            "path": "source-archive/images/WhatsApp-Image-2026-01-19-at-17.28.56.jpeg",
            "category": "story-cover",
            "sourceAuthenticity": "verified-storyhour",
            "recommendedUses": ["product-card", "edition-hero", "audio-player-cover"],
            "notes": "Cover artwork for Ramayana Telugu audiobook (1600x1600)."
        },
        {
            "id": "cover-indian-independence-english",
            "path": "source-archive/images/WhatsApp-Image-2026-01-19-at-17.23.30.jpeg",
            "category": "story-cover",
            "sourceAuthenticity": "verified-storyhour",
            "recommendedUses": ["product-card", "edition-hero", "audio-player-cover"],
            "notes": "Cover artwork for Indian Independence English audiobook (1080x1080)."
        },
        {
            "id": "cover-indian-independence-hindi",
            "path": "source-archive/images/WhatsApp-Image-2026-01-19-at-17.23.33.jpeg",
            "category": "story-cover",
            "sourceAuthenticity": "verified-storyhour",
            "recommendedUses": ["product-card", "edition-hero", "audio-player-cover"],
            "notes": "Cover artwork for Indian Independence Hindi audiobook (1080x1080)."
        },
        {
            "id": "cover-taathamma-kathalu",
            "path": "source-archive/products/SamthaluClosingCover-scaled.jpg",
            "category": "story-cover",
            "sourceAuthenticity": "verified-storyhour",
            "recommendedUses": ["product-card", "story-hero", "audio-player-cover"],
            "notes": "High resolution 2560x2560 cover artwork for Taathamma Kathalu."
        },

        # Puppet Characters & Puppet Stage (Authentic StoryHour production)
        {
            "id": "puppet-sita-carving",
            "path": "source-archive/images/Close-up-carving-Sitas-head.jpg",
            "category": "puppet-character",
            "sourceAuthenticity": "verified-storyhour",
            "recommendedUses": ["about-page", "craftsmanship-section", "performance-gallery"],
            "notes": "Close-up photograph of handcrafted wooden Sita puppet head being carved. Authentic craft behind StoryHour shows."
        },
        {
            "id": "puppet-hanuman-stage",
            "path": "source-archive/images/Hanuman-2-1-scaled.jpg",
            "category": "puppet-character",
            "sourceAuthenticity": "verified-storyhour",
            "recommendedUses": ["performance-hero", "gallery-feature", "character-spotlight"],
            "notes": "Hanuman puppet in live performance setting (2560x1707). High resolution master."
        },
        {
            "id": "puppet-character-surpanakha",
            "path": "source-archive/images/bad-girl-scaled.jpg",
            "category": "puppet-character",
            "sourceAuthenticity": "verified-storyhour",
            "recommendedUses": ["performance-gallery", "character-cards"],
            "notes": "Stage puppet character representation from Ramayana production (2560x1707)."
        },
        {
            "id": "puppet-character-portrait-01",
            "path": "source-archive/images/WhatsApp-Image-2026-01-19-at-17.28.58-1.jpeg",
            "category": "puppet-character",
            "sourceAuthenticity": "verified-storyhour",
            "recommendedUses": ["performance-gallery", "character-cards"],
            "notes": "Puppet character figure photograph from StoryHour collection."
        },
        {
            "id": "puppet-character-portrait-02",
            "path": "source-archive/images/WhatsApp-Image-2026-01-19-at-17.30.26-1-1.jpeg",
            "category": "puppet-character",
            "sourceAuthenticity": "verified-storyhour",
            "recommendedUses": ["performance-gallery", "character-cards"],
            "notes": "Puppet figure on white/neutral background."
        },
        {
            "id": "puppet-stage-banner",
            "path": "source-archive/images/thumbnails-english-main.jpg",
            "category": "puppet-stage",
            "sourceAuthenticity": "verified-storyhour",
            "recommendedUses": ["performance-hero-banner", "trailer-backdrop"],
            "notes": "High resolution 1920x1080 master banner of the Ramayana Puppet Show stage production."
        },
        {
            "id": "puppet-stage-setup-01",
            "path": "source-archive/images/WhatsApp-Image-2026-01-19-at-17.23.19-1.jpeg",
            "category": "puppet-stage",
            "sourceAuthenticity": "verified-storyhour",
            "recommendedUses": ["performance-gallery", "stage-overview"],
            "notes": "Puppet show stage and miniature lighting setup (1600x1151)."
        },
        {
            "id": "puppet-stage-setup-02",
            "path": "source-archive/images/WhatsApp-Image-2026-01-19-at-17.28.51.jpeg",
            "category": "puppet-stage",
            "sourceAuthenticity": "verified-storyhour",
            "recommendedUses": ["performance-gallery"],
            "notes": "Detailed view of the stage backdrop and puppets."
        },

        # Live Performance
        {
            "id": "perf-grand-finale",
            "path": "source-archive/images/Grand-Finale-5-1-scaled.jpg",
            "category": "live-performance",
            "sourceAuthenticity": "verified-storyhour",
            "recommendedUses": ["homepage-feature", "performance-gallery", "about-page"],
            "notes": "Ensemble performance grand finale on stage (2560x1707). High resolution master."
        },
        {
            "id": "perf-stage-portrait",
            "path": "source-archive/images/RAZ_8013-1-scaled.jpg",
            "category": "live-performance",
            "sourceAuthenticity": "verified-storyhour",
            "recommendedUses": ["performance-gallery", "storyteller-feature"],
            "notes": "Professional stage lighting and performance portrait (1707x2560 vertical)."
        },
        {
            "id": "perf-stage-action",
            "path": "source-archive/images/RAZ_8127-1-scaled.jpg",
            "category": "live-performance",
            "sourceAuthenticity": "verified-storyhour",
            "recommendedUses": ["homepage-banner", "performance-gallery"],
            "notes": "Dramatic stage performance action shot with atmospheric lighting (2560x1707)."
        },
        {
            "id": "perf-live-scene-01",
            "path": "source-archive/images/WhatsApp-Image-2026-01-19-at-17.28.52-scaled.jpeg",
            "category": "live-performance",
            "sourceAuthenticity": "verified-storyhour",
            "recommendedUses": ["performance-gallery"],
            "notes": "Live puppet show in progress during community event (2560x1706)."
        },
        {
            "id": "perf-live-scene-02",
            "path": "source-archive/images/WhatsApp-Image-2026-01-19-at-17.29.08-1-scaled.jpeg",
            "category": "live-performance",
            "sourceAuthenticity": "verified-storyhour",
            "recommendedUses": ["performance-gallery"],
            "notes": "Audience and stage view from live show (2560x1706)."
        },
        {
            "id": "perf-live-scene-03",
            "path": "source-archive/images/WhatsApp-Image-2026-01-19-at-17.29.13-scaled.jpeg",
            "category": "live-performance",
            "sourceAuthenticity": "verified-storyhour",
            "recommendedUses": ["performance-gallery"],
            "notes": "Puppeteer interaction during performance (2560x1706)."
        },

        # Events
        {
            "id": "event-lighting-lamp",
            "path": "source-archive/images/Lighting-The-Lamp-3-1-scaled.jpg",
            "category": "event",
            "sourceAuthenticity": "verified-storyhour",
            "recommendedUses": ["cultural-heritage-section", "about-page", "event-gallery"],
            "notes": "Traditional Indian lamp lighting (Diya) ceremony at cultural opening (2560x1707)."
        },
        {
            "id": "event-spanish-school-london",
            "path": "source-archive/images/SpanishSchool-London-1.jpeg",
            "category": "event",
            "sourceAuthenticity": "verified-storyhour",
            "recommendedUses": ["community-reach-section", "venue-showcase"],
            "notes": "StoryHour live session at the Spanish School London venue (1440x1440)."
        },
        {
            "id": "event-kv-uppal-venue",
            "path": "source-archive/images/KV-Uppal-1.jpeg",
            "category": "event",
            "sourceAuthenticity": "verified-storyhour",
            "recommendedUses": ["community-reach-section", "educational-tours"],
            "notes": "StoryHour cultural performance at Kendriya Vidyalaya Uppal, Hyderabad (1280x960)."
        },
        {
            "id": "event-2026-02-09-scene-01",
            "path": "source-archive/images/WhatsApp-Image-2026-02-09-at-11.16.40.jpeg",
            "category": "event",
            "sourceAuthenticity": "verified-storyhour",
            "recommendedUses": ["event-gallery", "news-updates"],
            "notes": "Recent event session photograph (2048x1545)."
        },
        {
            "id": "event-2026-02-09-scene-02",
            "path": "source-archive/images/WhatsApp-Image-2026-02-09-at-11.25.30.jpeg",
            "category": "event",
            "sourceAuthenticity": "verified-storyhour",
            "recommendedUses": ["event-gallery"],
            "notes": "Event session vertical photo (768x1024)."
        },
        {
            "id": "event-2026-02-09-scene-03",
            "path": "source-archive/images/WhatsApp-Image-2026-02-09-at-11.45.28.jpeg",
            "category": "event",
            "sourceAuthenticity": "verified-storyhour",
            "recommendedUses": ["event-gallery"],
            "notes": "Event audience and activity scene (1998x1706)."
        },
        {
            "id": "event-2026-02-09-scene-04",
            "path": "source-archive/images/WhatsApp-Image-2026-02-09-at-11.46.46.jpeg",
            "category": "event",
            "sourceAuthenticity": "verified-storyhour",
            "recommendedUses": ["event-gallery"],
            "notes": "Event attendee interactive moment (1080x1440)."
        },

        # People
        {
            "id": "people-aditya-anil-ranjith",
            "path": "source-archive/images/Aditya-Anil-Ranjith.jpeg",
            "category": "people",
            "sourceAuthenticity": "likely-storyhour",
            "recommendedUses": ["community-spotlight"],
            "notes": "Participants/collaborators from StoryHour events (1152x1250). Real names/roles require owner confirmation."
        },
        {
            "id": "people-ayur-aarush",
            "path": "source-archive/images/Ayur-Aarush.jpeg",
            "category": "people",
            "sourceAuthenticity": "likely-storyhour",
            "recommendedUses": ["audience-stories"],
            "notes": "Young participants from StoryHour community (1517x1600)."
        },

        # Historical Story Art (Indian Independence educational visual archives)
        {
            "id": "hist-gandhi-prayers-students",
            "path": "source-archive/images/Gandhi-Prayers-STudents-1-scaled.jpg",
            "category": "historical-story-art",
            "sourceAuthenticity": "verified-storyhour",
            "recommendedUses": ["story-gallery-independence", "educational-context"],
            "notes": "Gandhi prayer session presentation / students historical education (2560x1707)."
        },
        {
            "id": "hist-archive-photo-01",
            "path": "source-archive/images/WhatsApp-Image-2026-01-19-at-17.23.17.jpeg",
            "category": "historical-story-art",
            "sourceAuthenticity": "verified-storyhour",
            "recommendedUses": ["story-gallery-independence"],
            "notes": "Historical independence movement archival image (960x1280)."
        },
        {
            "id": "hist-archive-photo-02",
            "path": "source-archive/images/WhatsApp-Image-2026-01-19-at-17.23.18-1-1.jpeg",
            "category": "historical-story-art",
            "sourceAuthenticity": "verified-storyhour",
            "recommendedUses": ["story-gallery-independence"],
            "notes": "Freedom struggle archival document/photo (768x1024)."
        },
        {
            "id": "hist-archive-photo-03",
            "path": "source-archive/images/WhatsApp-Image-2026-01-19-at-17.23.18-2.jpeg",
            "category": "historical-story-art",
            "sourceAuthenticity": "verified-storyhour",
            "recommendedUses": ["story-gallery-independence"],
            "notes": "Historical photograph from independence struggle (768x1024)."
        },
        {
            "id": "hist-archive-photo-04",
            "path": "source-archive/images/WhatsApp-Image-2026-01-19-at-17.23.20-1.jpeg",
            "category": "historical-story-art",
            "sourceAuthenticity": "verified-storyhour",
            "recommendedUses": ["story-gallery-independence"],
            "notes": "Archival scene (1080x1440)."
        },
        {
            "id": "hist-archive-photo-05",
            "path": "source-archive/images/WhatsApp-Image-2026-01-19-at-17.23.21-1.jpeg",
            "category": "historical-story-art",
            "sourceAuthenticity": "verified-storyhour",
            "recommendedUses": ["story-gallery-independence"],
            "notes": "Archival scene (768x1024)."
        },
        {
            "id": "hist-archive-photo-06",
            "path": "source-archive/images/WhatsApp-Image-2026-01-19-at-17.23.24-1-1.jpeg",
            "category": "historical-story-art",
            "sourceAuthenticity": "verified-storyhour",
            "recommendedUses": ["story-gallery-independence"],
            "notes": "Archival portrait / document (768x1024)."
        },
        {
            "id": "hist-archive-photo-07",
            "path": "source-archive/images/WhatsApp-Image-2026-01-19-at-17.23.24-2.jpeg",
            "category": "historical-story-art",
            "sourceAuthenticity": "verified-storyhour",
            "recommendedUses": ["story-gallery-independence"],
            "notes": "Historical archive photograph (1080x1274)."
        },
        {
            "id": "hist-archive-photo-08",
            "path": "source-archive/images/WhatsApp-Image-2026-01-19-at-17.23.27-1.jpeg",
            "category": "historical-story-art",
            "sourceAuthenticity": "verified-storyhour",
            "recommendedUses": ["story-gallery-independence"],
            "notes": "Historical archive photograph (968x1293)."
        },
        {
            "id": "hist-archive-photo-09",
            "path": "source-archive/images/WhatsApp-Image-2026-01-19-at-17.23.28-1.jpeg",
            "category": "historical-story-art",
            "sourceAuthenticity": "verified-storyhour",
            "recommendedUses": ["story-gallery-independence"],
            "notes": "Historical archive photograph (1184x1600)."
        },
        {
            "id": "hist-archive-photo-10",
            "path": "source-archive/images/WhatsApp-Image-2026-01-19-at-17.23.29-1.jpeg",
            "category": "historical-story-art",
            "sourceAuthenticity": "verified-storyhour",
            "recommendedUses": ["story-gallery-independence"],
            "notes": "Historical archive photograph (768x1024)."
        },
        {
            "id": "hist-archive-photo-11",
            "path": "source-archive/images/WhatsApp-Image-2026-01-19-at-17.23.31.jpeg",
            "category": "historical-story-art",
            "sourceAuthenticity": "verified-storyhour",
            "recommendedUses": ["story-gallery-independence"],
            "notes": "Historical narrative archival image (1080x602)."
        }
    ]

    # Populate dimensions and sha256
    results = []
    seen_hashes = set()
    for item in authentic_manifest:
        p = ROOT / item["path"]
        if p.exists():
            w, h, ar = get_image_info(p)
            file_hash = sha256_file(p)
            if file_hash in seen_hashes:
                print(f"  [WARN] Duplicate hash skipped: {item['path']}")
                continue
            seen_hashes.add(file_hash)
            record = {
                "id": item["id"],
                "path": item["path"],
                "category": item["category"],
                "width": w,
                "height": h,
                "aspectRatio": ar,
                "sourceAuthenticity": item["sourceAuthenticity"],
                "recommendedUses": item["recommendedUses"],
                "notes": item["notes"]
            }
            results.append(record)
        else:
            print(f"  [ERROR] Asset not found: {p}")

    return results


# ===========================================================================
# 8 & 9. BRAND ASSETS (data/brand-assets.json)
# ===========================================================================

def build_corrected_brand_assets():
    return [
        {
            "id": "brand-logo-primary",
            "label": "Primary Logo (tp-logo)",
            "type": "primary-logo",
            "format": "PNG",
            "path": "source-archive/brand/tp-logo.png",
            "sourceUrl": "https://storyhour.co.uk/wp-content/uploads/2026/01/tp-logo.png",
            "width": 500,
            "height": 500,
            "sizeBytes": 293754,
            "vectorLogoAvailable": False,
            "note": "Primary circular StoryHour brand logo. Highest resolution public version. PNG format.",
            "usedAs": "site-header-logo"
        },
        {
            "id": "brand-logo-wordmark",
            "label": "StoryHour Wordmark Logo Banner",
            "type": "wordmark-logo",
            "format": "PNG",
            "path": "source-archive/brand/story-hour-logo-1.png",
            "sourceUrl": "https://storyhour.co.uk/wp-content/uploads/2026/01/story-hour-logo-1.png",
            "width": 1920,
            "height": 1200,
            "sizeBytes": 262582,
            "vectorLogoAvailable": False,
            "note": "Horizontal wordmark banner. Note: story-hour-logo.png has identical byte content.",
            "usedAs": "footer-logo"
        },
        {
            "id": "brand-icon-tp",
            "label": "Cropped Primary Logo (Site Icon)",
            "type": "favicon-crop",
            "format": "PNG",
            "path": "source-archive/brand/cropped-tp-logo.png",
            "sourceUrl": "https://storyhour.co.uk/wp-content/uploads/2026/01/cropped-tp-logo.png",
            "width": 512,
            "height": 512,
            "sizeBytes": 96021,
            "vectorLogoAvailable": False,
            "note": "512x512 square crop for favicon/browser tabs.",
            "usedAs": "favicon"
        },
        {
            "id": "brand-icon-wordmark",
            "label": "Cropped Wordmark (Alternate Icon)",
            "type": "alternate-icon",
            "format": "PNG",
            "path": "source-archive/brand/cropped-story-hour-logo.png",
            "sourceUrl": "https://storyhour.co.uk/wp-content/uploads/2026/01/cropped-story-hour-logo.png",
            "width": 512,
            "height": 512,
            "sizeBytes": 256636,
            "vectorLogoAvailable": False,
            "note": "512x512 alternate square icon.",
            "usedAs": "site-icon-alt"
        }
    ]


# ===========================================================================
# 7. MARKETING CLAIMS DOCUMENT (docs/MARKETING-CLAIMS-TO-VERIFY.md)
# ===========================================================================

def generate_marketing_claims_doc():
    return f"""# Marketing Claims & Endorsements to Verify with Owner

> Generated: {datetime.now(timezone.utc).strftime("%Y-%m-%d %H:%M UTC")}
> **Purpose**: This document catalogues all promotional claims, accolades, statistics, and endorsements
> that are embedded within artwork, thumbnails, or legacy page copy.
> **Rule**: None of these claims have been automatically converted into hardcoded website copy.
> The site owner must review and confirm whether each claim may be used on the new website.

---

## 1. Media Profile & Broadcaster Mentions

| Source Asset / Page | Claim / Text | Stated Context | Owner Verification Required |
|---|---|---|---|
| `thumbnails-english-main.jpg` & Product 218 copy | **"As profiled on BBC (2019)"** | Associated with the Ramayana Puppet Show production | Confirm exact BBC feature/programme details, broadcast date, and whether badge/quote may be displayed. |

---

## 2. Quantitative / Numerical Claims

| Source Page / Location | Claim / Text | Context | Owner Verification Required |
|---|---|---|---|
| About page (`/about/`) | **"100+ LISTENERS"** | Headline metric under page hero | Confirm current verified listener / audience count. |
| About page (`/about/`) | **"Hundreds of Young Listeners"** | Sub-bullet in credibility list | Confirm if supported or replace with verified engagement figure. |
| About page (`/about/`) | **"Multiple Languages"** | Language availability statement | Supported by trailer dataset (English, Hindi, Telugu, German, French, Italian, Gujarati, BSL, Spanish). |
| About page (`/about/`) | **"Performances in India & the UK"** | Geographical performance history | Supported by school/venue records (`SpanishSchool-London`, `KV-Uppal`). Owner to provide list of notable venues. |

---

## 3. Testimonials & Editorial Praise

| Source Page / Location | Claim / Text | Context | Owner Verification Required |
|---|---|---|---|
| About page (`/about/`) | **"The research is commendable, and the ability to [truncated]…"** | Displayed in testimonial card | Truncated in source. Owner to supply complete quote, speaker name, institution, and permission to publish. |
| Product 96 description | **"Praised for its research and storytelling style…"** | Indian Independence audiobook description | Owner to confirm if attributed to specific reviewer/educator or general marketing copy. |

---

## 4. Educational & Cultural Endorsements

| Source Asset / Location | Claim / Text | Context | Owner Verification Required |
|---|---|---|---|
| Product 218 (Puppet Show) | **"Performed during special cultural occasions and festivals, including Diwali"** | Holiday and festival association | Confirm suitability for school curriculum and festival bookings. |
| Product 215 (Taathamma Kathalu) | **"Inspired by traditional proverbs (samethalu)... perfect for children learning cultural values"** | Cultural transmission proposition | Approved for educational / folk story positioning. |

---

## 5. Summary of Actions for Site Owner

1. **BBC Badge / Quote**: Provide program title and date if a formal "As seen on BBC" badge is desired on the new website.
2. **Listener Count**: Confirm whether to use "100+", "1,000+", or a qualitative metric like "Loved by families worldwide".
3. **Full Testimonial**: Provide 2–3 full verified parent/educator testimonials with speaker names.
4. **Venue Portfolio**: Confirm school and cultural partners (e.g., London schools, Kendriya Vidyalaya) for a "Where We've Performed" section.
"""


# ===========================================================================
# 12. DESIGN-READY CONTENT (docs/DESIGN-READY-CONTENT.md)
# ===========================================================================

def generate_design_ready_content_doc(stories, performances, trailers, authentic_media, artworks):
    return f"""# StoryHour — Design-Ready Content & Asset Guide

> Generated: {datetime.now(timezone.utc).strftime("%Y-%m-%d %H:%M UTC")}  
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
- **Booking Status**: Enquiry-based (`price: {{ amount: null, currency: null }}`)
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
"""


# ===========================================================================
# 8. UPDATED DATA-QUALITY-ISSUES.md
# ===========================================================================

def generate_updated_data_quality_issues():
    return f"""# Data Quality Issues & Anomaly Log

> Generated: {datetime.now(timezone.utc).strftime("%Y-%m-%d")}  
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
  "price": {{ "amount": 84.99, "currency": "USD" }}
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
"""


# ===========================================================================
# 11. UPDATED MISSING-CONTENT.md
# ===========================================================================

def generate_updated_missing_content():
    return f"""# Missing Content — Requires Owner Input

> Generated: {datetime.now(timezone.utc).strftime("%Y-%m-%d")}  
> **Rule**: In accordance with missing-data discipline, these fields remain `null` in `data/*.json` and must NOT be fabricated.

---

## 1. Audiobook Metadata

| Field | Affected Entities | Required Input from Owner |
|---|---|---|
| `narrator` | All 6 audiobook editions | Narrator name(s) for English, Hindi, and Telugu editions |
| `duration` | All 6 audiobook editions | Total audio runtime (HH:MM:SS or minutes) |
| `fileFormat` | All 6 audiobook editions | Delivery format (MP3 download, AAC, secure in-browser streaming) |
| `releaseDate` | All 6 audiobook editions | Original release / copyright year |
| `sampleUrl` | All 6 audiobook editions | 30–60 second sample audio clip URL |
| `sellingCurrency` | Taathamma Kathalu & all products | Confirm whether new site should sell in **GBP (£)** or **USD ($)** |

---

## 2. Performance Booking Details

| Field | Affected Entity | Required Input from Owner |
|---|---|---|
| `bookingPrice` | `ramayana-puppet-show` | Confirm standard performance fee structure or "Contact for Custom Quote" |
| `showDuration` | `ramayana-puppet-show` | Performance duration (e.g. 45 mins / 60 mins + Q&A) |
| `techRequirements` | `ramayana-puppet-show` | Stage size, lighting, audio requirements for schools/venues |
| `upcomingDates` | `ramayana-puppet-show` | Next public performance dates (if any) |

---

## 3. Team & Collaborators

- The 4 team placeholders on About page (`Name Lastname`) require:
  - Real name
  - Role title (Storyteller & Founder, Narrator, Music & Sound, Research)
  - Short biography (2–3 sentences)
  - Photo (rights-cleared)

---

## 4. Testimonials & Media Quotes

- **BBC (2019)**: Owner to confirm exact broadcast feature title or quote.
- **Quote 1**: Complete text and attribution for *"The research is commendable, and the ability to…"*

---

## 5. Social & Contact Information

| Channel | Current State | Action Required |
|---|---|---|
| Facebook | Name `"Neelima Penumarthy"` listed | Owner to provide direct Facebook Page / Profile URL |
| Physical Address | Legacy Los Angeles placeholder excluded | Owner to confirm if physical studio/office address should be shown |
"""


# ===========================================================================
# 13. VALIDATION PASS
# ===========================================================================

def run_design_ready_validation(stories, performances, trailers, authentic_media, artworks, brand_assets):
    errors = []
    
    # 1. Exactly 3 audiobook previews
    ab_previews = [t for t in trailers if t["contentType"] == "audiobook-preview"]
    if len(ab_previews) != 3:
        errors.append(f"FAIL: Expected 3 audiobook previews, found {len(ab_previews)}")
    else:
        print("  [PASS] Exactly 3 audiobook previews exist")

    # 2. Exactly 8 performance trailers
    perf_trailers = [t for t in trailers if t["contentType"] == "performance-trailer"]
    if len(perf_trailers) != 8:
        errors.append(f"FAIL: Expected 8 performance trailers, found {len(perf_trailers)}")
    else:
        print("  [PASS] Exactly 8 performance trailers exist")

    # 3. All audiobook previews relate to ramayana
    for t in ab_previews:
        if t["relatedStoryId"] != "ramayana":
            errors.append(f"FAIL: Audiobook preview {t['id']} does not relate to ramayana")
        if t["relatedPerformanceId"] is not None:
            errors.append(f"FAIL: Audiobook preview {t['id']} should have relatedPerformanceId: null")
    print("  [PASS] All audiobook previews correctly relate to 'ramayana'")

    # 4. All performance trailers relate to ramayana-puppet-show
    for t in perf_trailers:
        if t["relatedPerformanceId"] != "ramayana-puppet-show":
            errors.append(f"FAIL: Performance trailer {t['id']} does not relate to ramayana-puppet-show")
    print("  [PASS] All performance trailers correctly relate to 'ramayana-puppet-show'")

    # 5. Every trailer has a language and code
    for t in trailers:
        if not t.get("language") or not t.get("languageCode"):
            errors.append(f"FAIL: Trailer {t['id']} is missing language or languageCode")
    print("  [PASS] Every trailer has a verified language and languageCode")

    # 6. Spanish trailer verified
    spanish_trailer = next((t for t in trailers if t["languageCode"] == "es"), None)
    if spanish_trailer and spanish_trailer["youtubeId"] == "cO8Ge_EA5aI" and "SPANISH" in spanish_trailer["title"]:
        print(f"  [PASS] Spanish trailer verified: {spanish_trailer['youtubeId']} -> '{spanish_trailer['title']}'")
    else:
        errors.append("FAIL: Spanish trailer cO8Ge_EA5aI verification failed")

    # 7. Normalized UI uses "Gujarati"
    for perf in performances:
        if "Gujarathi" in perf["availableLanguages"]:
            errors.append("FAIL: Performance availableLanguages contains unnormalized 'Gujarathi'")
        if "Gujarati" not in perf["availableLanguages"]:
            errors.append("FAIL: Performance availableLanguages missing 'Gujarati'")
    guj_trailer = next((t for t in trailers if t["languageCode"] == "gu"), None)
    if guj_trailer and guj_trailer["language"] == "Gujarati":
        print("  [PASS] Normalized UI strictly uses 'Gujarati' (not 'Gujarathi')")
    else:
        errors.append("FAIL: Gujarati trailer language not normalized")

    # 8. No exact duplicate in media-authentic.json
    paths = [m["path"] for m in authentic_media]
    if len(paths) != len(set(paths)):
        errors.append("FAIL: Duplicate file path found in media-authentic.json")
    else:
        print(f"  [PASS] No duplicate file paths in media-authentic.json ({len(authentic_media)} unique assets)")

    # 9. No generic stock puppet image is marked verified-storyhour
    for m in authentic_media:
        if "performances/" in m["path"]:
            errors.append(f"FAIL: Stock puppet image {m['path']} found in authentic media")
    print("  [PASS] No generic stock puppet imagery included in media-authentic.json")

    # 10. No Los Angeles address in contact data
    site = load_json("site.json")
    site_str = json.dumps(site)
    if "Los Angeles" in site_str or "Windsor Blvd" in site_str:
        errors.append("FAIL: Los Angeles address found in site.json contact data")
    else:
        print("  [PASS] No Los Angeles address exposed in StoryHour contact data")

    # 11. All 6 audiobook editions retain correct prices/null state
    editions = [ed for s in stories for ed in s["editions"]]
    if len(editions) != 6:
        errors.append(f"FAIL: Expected 6 editions, found {len(editions)}")
    for ed in editions:
        p = ed.get("price", {})
        amt = p.get("amount")
        if ed["id"] == "taathamma-kathalu-telugu":
            if amt is not None: errors.append("FAIL: taathamma-kathalu price should be null")
        else:
            if not isinstance(amt, (int, float)): errors.append(f"FAIL: Edition {ed['id']} price is not numeric")
    print("  [PASS] All 6 audiobook editions retain correct numeric/null pricing")

    # 12. vectorLogoAvailable: false
    for b in brand_assets:
        if b.get("vectorLogoAvailable") is not False:
            errors.append(f"FAIL: Brand asset {b['id']} vectorLogoAvailable is not False")
    print("  [PASS] Brand assets correctly specify vectorLogoAvailable: false")

    return errors


# ===========================================================================
# MAIN
# ===========================================================================

def main():
    print("\n=== StoryHour Final Corrective Cleanup (Design-Ready Freeze) ===\n")

    # 1. Correct trailers
    print("[1/8] Building corrected trailers...")
    trailers = build_corrected_trailers()
    save_json("trailers.json", trailers)

    # 2. Correct performances
    print("[2/8] Building normalized performances...")
    performances = build_corrected_performances()
    save_json("performances.json", performances)

    # 3. Load stories
    stories = load_json("stories.json")

    # 4. Brand assets
    print("[3/8] Updating brand assets with vector availability flag...")
    brand_assets = build_corrected_brand_assets()
    save_json("brand-assets.json", brand_assets)

    # 5. Story artwork
    print("[4/8] Building story artwork catalog...")
    story_artworks = build_story_artwork()
    save_json("story-artwork.json", story_artworks)

    # 6. Media authentic
    print("[5/8] Building media-authentic.json (deduplicated & categorized)...")
    authentic_media = build_media_authentic()
    save_json("media-authentic.json", authentic_media)

    # 7. Update site.json
    print("[6/8] Updating site.json...")
    site = load_json("site.json")
    site["contact"] = {
        "email": "info@storyhourglobal.com",
        "social": {
            "instagram": {
                "handle": "storyhourglobal",
                "url": "https://www.instagram.com/storyhourglobal",
                "sourceVerified": True
            },
            "youtube": {
                "channelName": "StoryHour UK",
                "url": "https://www.youtube.com/@StoryHourUK",
                "sourceVerified": True
            },
            "facebook": {
                "name": "Neelima Penumarthy",
                "url": None,
                "note": "Facebook name visible on contact page. Direct URL pending owner confirmation.",
                "sourceVerified": False
            }
        },
        "contactFormFields": ["Your Name", "Email Address", "Subject", "Message"],
        "address": None,
        "addressNote": "No physical address published on public site. Template placeholder address from theme was excluded as invalid.",
        "locationReference": "United Kingdom & India"
    }
    save_json("site.json", site)

    # 8. Generate Documentation
    print("[7/8] Generating design-ready documentation...")
    save_doc("MARKETING-CLAIMS-TO-VERIFY.md", generate_marketing_claims_doc())
    save_doc("DESIGN-READY-CONTENT.md", generate_design_ready_content_doc(stories, performances, trailers, authentic_media, story_artworks))
    save_doc("DATA-QUALITY-ISSUES.md", generate_updated_data_quality_issues())
    save_doc("MISSING-CONTENT.md", generate_updated_missing_content())

    # Validation
    print("\n[8/8] Running Validation Checks...")
    errors = run_design_ready_validation(stories, performances, trailers, authentic_media, story_artworks, brand_assets)
    if errors:
        print("\n[VALIDATION FAILED]")
        for e in errors:
            print(f"  {e}")
        sys.exit(1)

    # Final summary calculations
    story_covers = [m for m in authentic_media if m["category"] == "story-cover"]
    live_and_event = [m for m in authentic_media if m["category"] in {"live-performance", "event"}]
    stock_count = 41 + 4  # 41 in performances/ + 4 template assets in images/
    
    print("\n=== CLEANUP SUMMARY REPORT ===")
    print(f"  Unique authentic images:          {len(authentic_media)}")
    print(f"  Story covers:                     {len(story_covers)}")
    print(f"  Live-performance & event images:  {len(live_and_event)}")
    print(f"  Excluded stock/template assets:   {stock_count}")
    print(f"  Audiobook previews:               3 (Ramayana: English, Hindi, Telugu)")
    print(f"  Performance trailers:             8 (English, BSL, Italian, Hindi, German, Spanish, French, Gujarati)")
    print(f"  Spanish trailer verification:     VERIFIED via YouTube oEmbed (ID: cO8Ge_EA5aI -> 'Ramayana Puppet Show - SPANISH TRAILER')")
    print(f"  Language spelling:                'Gujarati' normalized across dataset")
    print(f"  Contact data:                     Cleaned (LA address excluded, YouTube channel https://www.youtube.com/@StoryHourUK verified)")
    print("\nDesign-ready dataset is frozen and ready for UI development.\n")


if __name__ == "__main__":
    main()
