import os
import re
import json
import urllib.request
import urllib.parse
import ssl
from bs4 import BeautifulSoup
from PIL import Image
import io

BASE_URL = "https://storyhour.co.uk"
HEADERS = {
    "User-Agent": "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/120.0.0.0 Safari/537.36"
}

ctx = ssl.create_default_context()
ctx.check_hostname = False
ctx.verify_mode = ssl.CERT_NONE

# Directories
os.makedirs("data", exist_ok=True)
os.makedirs("docs", exist_ok=True)
os.makedirs("source-archive/images", exist_ok=True)
os.makedirs("source-archive/brand", exist_ok=True)
os.makedirs("source-archive/products", exist_ok=True)
os.makedirs("source-archive/performances", exist_ok=True)

def fetch_url(url, timeout=6):
    try:
        req = urllib.request.Request(url, headers=HEADERS)
        with urllib.request.urlopen(req, timeout=timeout, context=ctx) as resp:
            content = resp.read()
            content_type = resp.headers.get('Content-Type', '')
            return content, content_type
    except Exception as e:
        print(f"Error fetching {url}: {e}", flush=True)
        return None, None

def fetch_json(url):
    content, ctype = fetch_url(url)
    if content:
        try:
            return json.loads(content.decode('utf-8'))
        except Exception as e:
            print(f"Error decoding JSON from {url}: {e}", flush=True)
    return None

print("=== STARTING STORYHOUR PUBLIC CONTENT EXTRACTION ===", flush=True)

# 1. Fetch REST API datasets
pages_api = fetch_json(f"{BASE_URL}/wp-json/wp/v2/pages?per_page=100") or []
products_api = fetch_json(f"{BASE_URL}/wp-json/wp/v2/product?per_page=100") or []
posts_api = fetch_json(f"{BASE_URL}/wp-json/wp/v2/posts?per_page=100") or []
media_api = fetch_json(f"{BASE_URL}/wp-json/wp/v2/media?per_page=100") or []
categories_api = fetch_json(f"{BASE_URL}/wp-json/wp/v2/product_cat?per_page=100") or []
events_api = fetch_json(f"{BASE_URL}/wp-json/wp/v2/tribe_events?per_page=100") or []

print(f"API Discovered: {len(pages_api)} pages, {len(products_api)} custom products, {len(posts_api)} posts, {len(media_api)} media items, {len(events_api)} events.", flush=True)

urls_to_crawl = set()
for p in pages_api:
    if p.get('link'): urls_to_crawl.add(p['link'])
for pr in products_api:
    if pr.get('link'): urls_to_crawl.add(pr['link'])
for ev in events_api:
    if ev.get('link'): urls_to_crawl.add(ev['link'])

urls_to_crawl.update([
    f"{BASE_URL}/",
    f"{BASE_URL}/shop/",
    f"{BASE_URL}/about/",
    f"{BASE_URL}/contact/",
    f"{BASE_URL}/trailers/",
    f"{BASE_URL}/cart/",
    f"{BASE_URL}/checkout/",
    f"{BASE_URL}/my-account/"
])

parsed_pages = []
parsed_products = []
parsed_videos = []
parsed_assets = {}
parsed_links = []
data_quality_issues = []

def extract_contact_and_social(soup):
    text = soup.get_text()
    emails = list(set(re.findall(r'[a-zA-Z0-9._%+-]+@[a-zA-Z0-9.-]+\.[a-zA-Z]{2,}', text)))
    phones = list(set(re.findall(r'(?:\+44|0)\s*\d{3,4}\s*\d{3,4}\s*\d{3,4}', text)))
    
    socials = []
    social_domains = ['facebook.com', 'instagram.com', 'twitter.com', 'x.com', 'youtube.com', 'vimeo.com', 'linkedin.com', 'spotify.com', 'whatsapp.com']
    for a in soup.find_all('a', href=True):
        href = a['href']
        if any(sd in href.lower() for sd in social_domains):
            socials.append(href)
    return emails, phones, list(set(socials))

print("\n=== CRAWLING HTML PAGES ===", flush=True)

for url in sorted(list(urls_to_crawl)):
    print(f"Crawling: {url}", flush=True)
    content, ctype = fetch_url(url, timeout=6)
    if not content or 'html' not in ctype:
        data_quality_issues.append({
            "issue_type": "broken_or_unreachable_page",
            "url": url,
            "description": "Page failed to respond with valid HTML content."
        })
        continue

    soup = BeautifulSoup(content.decode('utf-8', errors='ignore'), 'html.parser')
    
    title = soup.title.string.strip() if soup.title and soup.title.string else ""
    h1_list = [h.get_text(strip=True) for h in soup.find_all('h1')]
    h2_h3_list = [h.get_text(strip=True) for h in soup.find_all(['h2', 'h3'])]
    
    meta_desc = ""
    meta_tag = soup.find('meta', attrs={'name': 'description'}) or soup.find('meta', attrs={'property': 'og:description'})
    if meta_tag and meta_tag.get('content'):
        meta_desc = meta_tag['content'].strip()

    # Extract videos before destroying soup tag structure
    for iframe in soup.find_all(['iframe', 'embed', 'video']):
        vsrc = iframe.get('src') or iframe.get('data-src') or ''
        if any(kw in vsrc.lower() for kw in ['youtube', 'vimeo', 'youtu.be', 'mp4']):
            vtitle = iframe.get('title') or title
            parsed_videos.append({
                "title": vtitle,
                "video_url": vsrc,
                "embed_url": vsrc,
                "language": "English / Telugu" if "telugu" in title.lower() else "English",
                "associated_story": title,
                "content_type": "Trailer / Performance Video",
                "page_discovered_on": url
            })

    # Body copy text
    for s in soup(['script', 'style', 'nav', 'header', 'footer']):
        s.extract()
    body_copy = soup.get_text(separator=' ', strip=True)

    ctas = []
    for btn in soup.find_all(['a', 'button']):
        btn_text = btn.get_text(strip=True)
        if btn_text and any(w in btn_text.lower() for w in ['cart', 'buy', 'shop', 'contact', 'listen', 'watch', 'book', 'submit', 'send', 'read', 'more', 'checkout', 'add']):
            ctas.append({'text': btn_text, 'href': btn.get('href', '')})

    emails, phones, socials = extract_contact_and_social(soup)

    page_internal_links = []
    page_external_links = []
    for a in soup.find_all('a', href=True):
        href = a['href']
        link_text = a.get_text(strip=True)
        is_int = href.startswith('/') or BASE_URL in href
        parsed_links.append({
            "source_url": url,
            "target_url": href,
            "link_text": link_text,
            "is_internal": is_int,
            "is_external": not is_int
        })
        if is_int:
            page_internal_links.append(href)
        else:
            page_external_links.append(href)

    page_images = []
    for img in soup.find_all('img'):
        src = img.get('src') or img.get('data-src')
        if not src: continue
        full_src = urllib.parse.urljoin(url, src)
        alt = img.get('alt', '').strip()
        page_images.append({'src': full_src, 'alt': alt})
        
        if '/wp-content/uploads/' in full_src:
            if full_src not in parsed_assets:
                filename = os.path.basename(urllib.parse.urlparse(full_src).path)
                ext = os.path.splitext(filename)[1].lower()
                
                role = "images"
                if any(k in full_src.lower() or k in filename.lower() for k in ['logo', 'brand', 'header', 'favicon', 'icon']):
                    role = "brand"
                elif any(k in full_src.lower() or k in filename.lower() for k in ['product', 'cover', 'book', 'audiobook', 'ramayana', 'taathamma', 'shop']):
                    role = "products"
                elif any(k in full_src.lower() or k in filename.lower() for k in ['event', 'puppet', 'show', 'performance', 'stage', 'gallery', 'photo']):
                    role = "performances"

                parsed_assets[full_src] = {
                    "source_url": full_src,
                    "filename": filename,
                    "file_extension": ext,
                    "dimensions": None,
                    "pages_using": [url],
                    "content_role": role,
                    "alt_text": alt,
                    "local_path": f"source-archive/{role}/{filename}"
                }
            else:
                if url not in parsed_assets[full_src]["pages_using"]:
                    parsed_assets[full_src]["pages_using"].append(url)

    if '/product/' in url or any(pr.get('link') == url for pr in products_api):
        price_elem = soup.find(class_=re.compile(r'price|amount'))
        price_text = price_elem.get_text(strip=True) if price_elem else ""
        currency = "GBP" if "£" in price_text or "GBP" in price_text else ("USD" if "$" in price_text else "Unknown")
        
        rating_elem = soup.find(class_=re.compile(r'star-rating|rating|review'))
        rating_info = rating_elem.get_text(strip=True) if rating_elem else "No reviews/ratings found"

        stock_elem = soup.find(class_=re.compile(r'stock|availability'))
        availability = stock_elem.get_text(strip=True) if stock_elem else "In stock"

        api_prod = next((p for p in products_api if p.get('link') == url), {})
        prod_title = (h1_list[0] if h1_list else "") or (api_prod.get('title', {}).get('rendered', '')) or title
        slug = urllib.parse.urlparse(url).path.strip('/').split('/')[-1]
        
        parsed_products.append({
            "title": prod_title,
            "url": url,
            "slug": slug,
            "id": api_prod.get('id'),
            "price": price_text,
            "currency": currency,
            "short_description": soup.find(class_=re.compile(r'short-description|summary')).get_text(strip=True) if soup.find(class_=re.compile(r'short-description|summary')) else "",
            "full_description": body_copy[:1000],
            "category": "Audiobook / Puppet Show",
            "language": "Telugu" if "telugu" in prod_title.lower() or "telugu" in body_copy.lower() else "English",
            "product_type": "Digital Audiobook / Event Booking",
            "cta": ctas[0]['text'] if ctas else "Add to cart",
            "availability": availability,
            "product_image_url": page_images[0]['src'] if page_images else "",
            "gallery_image_urls": [img['src'] for img in page_images[1:]],
            "reviews_rating_info": rating_info,
            "related_info": h2_h3_list,
            "existing_url_slug": slug
        })

        if slug in ['everest-series', 'rockies-line', 'kilimanjaro-set']:
            data_quality_issues.append({
                "issue_type": "template_demo_slug_mismatch",
                "url": url,
                "slug": slug,
                "title": prod_title,
                "description": f"Product title '{prod_title}' uses default theme/demo WooCommerce slug '{slug}' (e.g. Kadence/WooCommerce demo data leftover)."
            })
        if not price_text:
            data_quality_issues.append({
                "issue_type": "missing_product_price",
                "url": url,
                "title": prod_title,
                "description": "Product has no publicly listed price on product detail page."
            })
    else:
        page_slug = urllib.parse.urlparse(url).path.strip('/').split('/')[-1] or "home"
        parsed_pages.append({
            "page_title": title,
            "url": url,
            "slug": page_slug,
            "id": next((p.get('id') for p in pages_api if p.get('link') == url), None),
            "h1": h1_list[0] if h1_list else "",
            "h2_h3_headings": h2_h3_list,
            "body_copy": body_copy[:1500],
            "cta_text": [c['text'] for c in ctas],
            "internal_links": list(set(page_internal_links)),
            "external_links": list(set(page_external_links)),
            "images": page_images,
            "embedded_video_urls": [v['video_url'] for v in parsed_videos if v['page_discovered_on'] == url],
            "contact_details": {"emails": emails, "phones": phones},
            "social_links": socials,
            "metadata": {"meta_description": meta_desc}
        })

# Parse API Media directly
for item in media_api:
    src_url = item.get('source_url')
    if src_url and src_url not in parsed_assets:
        filename = os.path.basename(urllib.parse.urlparse(src_url).path)
        ext = os.path.splitext(filename)[1].lower()
        role = "images"
        if any(k in src_url.lower() for k in ['logo', 'brand', 'header', 'favicon', 'icon']): role = "brand"
        elif any(k in src_url.lower() for k in ['product', 'cover', 'book', 'audiobook', 'ramayana', 'taathamma']): role = "products"
        elif any(k in src_url.lower() for k in ['event', 'puppet', 'show', 'performance', 'stage']): role = "performances"

        parsed_assets[src_url] = {
            "source_url": src_url,
            "filename": filename,
            "file_extension": ext,
            "dimensions": f"{item.get('media_details', {}).get('width')}x{item.get('media_details', {}).get('height')}" if item.get('media_details') else None,
            "pages_using": [item.get('link') or BASE_URL],
            "content_role": role,
            "alt_text": item.get('alt_text', ''),
            "local_path": f"source-archive/{role}/{filename}"
        }

print(f"\n=== DOWNLOADING {len(parsed_assets)} MEDIA ASSETS ===", flush=True)

asset_list = []
for src_url, asset_info in parsed_assets.items():
    local_path = asset_info["local_path"]
    filename = asset_info["filename"]
    print(f"Downloading asset: {filename} -> {local_path}", flush=True)
    img_data, _ = fetch_url(src_url, timeout=5)
    if img_data:
        try:
            with open(local_path, "wb") as f:
                f.write(img_data)
            try:
                with Image.open(io.BytesIO(img_data)) as im:
                    asset_info["dimensions"] = f"{im.width}x{im.height}"
            except Exception:
                pass
        except Exception as e:
            print(f"Failed to save asset {local_path}: {e}", flush=True)
            data_quality_issues.append({
                "issue_type": "failed_asset_download",
                "url": src_url,
                "description": f"Failed to save media asset to disk: {e}"
            })
    else:
        data_quality_issues.append({
            "issue_type": "missing_or_404_media_asset",
            "url": src_url,
            "description": "Media asset returned 404 or empty response from server."
        })
    asset_list.append(asset_info)

# Write JSON Files
with open("data/source-pages.json", "w", encoding="utf-8") as f:
    json.dump(parsed_pages, f, indent=2, ensure_ascii=False)

with open("data/source-products.json", "w", encoding="utf-8") as f:
    json.dump(parsed_products, f, indent=2, ensure_ascii=False)

with open("data/source-videos.json", "w", encoding="utf-8") as f:
    json.dump(parsed_videos, f, indent=2, ensure_ascii=False)

with open("data/source-assets.json", "w", encoding="utf-8") as f:
    json.dump(asset_list, f, indent=2, ensure_ascii=False)

with open("data/source-links.json", "w", encoding="utf-8") as f:
    json.dump(parsed_links, f, indent=2, ensure_ascii=False)

print("\n=== GENERATING MARKDOWN REPORTS ===", flush=True)

# 1. docs/SOURCE-INVENTORY.md
with open("docs/SOURCE-INVENTORY.md", "w", encoding="utf-8") as f:
    f.write(f"""# StoryHour Source Inventory Report

*Site URL*: {BASE_URL}  
*Audit Timestamp*: 2026-08-17  
*Discovery Method*: Public HTML Crawl & WordPress REST API Inspection

---

## 1. Discovered Pages Overview ({len(parsed_pages)} Pages)

| Page Title | Route / Path | WordPress ID | H1 Heading | Internal Links | Status |
|------------|--------------|--------------|------------|----------------|--------|
""")
    for p in parsed_pages:
        f.write(f"| {p['page_title']} | `{p['slug']}` | `{p['id'] or 'N/A'}` | {p['h1'] or 'None'} | {len(p['internal_links'])} | Active |\n")

    f.write(f"""
---

## 2. Discovered E-Commerce Products ({len(parsed_products)} Products)

| Product Title | Slug | Price | Language | Category | Product Type |
|---------------|------|-------|----------|----------|--------------|
""")
    for pr in parsed_products:
        f.write(f"| {pr['title']} | `{pr['slug']}` | {pr['price'] or 'Missing'} | {pr['language']} | {pr['category']} | {pr['product_type']} |\n")

    f.write("""
---

## 3. Discovered Site Structure & Navigation

- **Primary Navigation**: Home, Shop, About, Contact, Trailers, Cart, My Account.
- **E-Commerce Stack**: WooCommerce integrated with WordPress Kadence Theme.
- **Event Management**: The Events Calendar (`tribe_events`).
""")

# 2. docs/CONTENT-AUDIT.md
with open("docs/CONTENT-AUDIT.md", "w", encoding="utf-8") as f:
    f.write(f"""# StoryHour Content Audit Report

---

## 1. Page Content Breakdown

""")
    for p in parsed_pages:
        f.write(f"### Page: {p['page_title']} (`{p['url']}`)\n")
        f.write(f"- **H1**: {p['h1'] or '*None*'}\n")
        f.write(f"- **H2/H3 Headings**: {', '.join(p['h2_h3_headings']) if p['h2_h3_headings'] else '*None*'}\n")
        f.write(f"- **Meta Description**: {p['metadata'].get('meta_description') or '*Missing*'}\n")
        f.write(f"- **Call to Actions**: {', '.join(p['cta_text']) if p['cta_text'] else '*None*'}\n")
        f.write(f"- **Contact Details Discovered**: Emails: `{p['contact_details']['emails']}`, Phones: `{p['contact_details']['phones']}`\n")
        f.write(f"- **Social Links**: `{p['social_links']}`\n")
        f.write(f"- **Excerpt**: {p['body_copy'][:300]}...\n\n")

    f.write(f"""
---

## 2. Product Content Breakdown

""")
    for pr in parsed_products:
        f.write(f"### Product: {pr['title']} (`{pr['url']}`)\n")
        f.write(f"- **Price**: {pr['price'] or 'Unlisted'}\n")
        f.write(f"- **Currency**: {pr['currency']}\n")
        f.write(f"- **Short Description**: {pr['short_description'] or '*None*'}\n")
        f.write(f"- **Full Description Excerpt**: {pr['full_description'][:400]}...\n")
        f.write(f"- **Language**: {pr['language']}\n")
        f.write(f"- **CTA**: {pr['cta']}\n\n")

# 3. docs/ASSET-INVENTORY.md
with open("docs/ASSET-INVENTORY.md", "w", encoding="utf-8") as f:
    f.write(f"""# StoryHour Asset Inventory Report

Total Media Assets Discovered and Archived: **{len(asset_list)}**

| Filename | Content Role | Extension | Dimensions | Local Archive Path | Source URL |
|----------|--------------|-----------|------------|--------------------|------------|
""")
    for a in asset_list:
        f.write(f"| `{a['filename']}` | `{a['content_role']}` | `{a['file_extension']}` | {a['dimensions'] or 'Unknown'} | `{a['local_path']}` | [Link]({a['source_url']}) |\n")

# 4. docs/EXISTING-URLS.md
with open("docs/EXISTING-URLS.md", "w", encoding="utf-8") as f:
    f.write(f"""# StoryHour Existing URLs & Route Mapping Directory

---

## 1. Page Routes

""")
    for p in parsed_pages:
        f.write(f"- `{p['url']}` (Slug: `{p['slug']}`) — Title: {p['page_title']}\n")

    f.write("""
---

## 2. Product Detail Routes

""")
    for pr in parsed_products:
        f.write(f"- `{pr['url']}` (Slug: `{pr['slug']}`) — Product: {pr['title']}\n")

    f.write("""
---

## 3. Recommended 301 Redirect Mappings for Rebuild

All existing `/product/*` and core pages (`/shop/`, `/about/`, `/contact/`, `/trailers/`) should maintain 1:1 path mapping or receive explicit 301 redirects to preserve SEO authority.
""")

# 5. docs/DATA-QUALITY-ISSUES.md
with open("docs/DATA-QUALITY-ISSUES.md", "w", encoding="utf-8") as f:
    f.write(f"""# StoryHour Data Quality & Anomaly Audit Report

This document flags placeholder data, theme demo leftovers, missing metadata, broken links, and inconsistencies discovered on the live site.

---

## Flagged Anomalies & Issues ({len(data_quality_issues)} Flagged Items)

""")
    for idx, issue in enumerate(data_quality_issues, 1):
        f.write(f"### {idx}. [{issue['issue_type'].upper()}] {issue.get('title') or issue.get('url')}\n")
        f.write(f"- **URL**: `{issue.get('url')}`\n")
        if issue.get('slug'):
            f.write(f"- **Slug**: `{issue.get('slug')}`\n")
        f.write(f"- **Description**: {issue['description']}\n\n")

print("\n=== EXTRACTION & AUDIT COMPLETE ===", flush=True)
