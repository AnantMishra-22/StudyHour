import os
import re
import json
import urllib.request
import urllib.parse
import ssl
from bs4 import BeautifulSoup
from PIL import Image
import io
import time

BASE_URL = "https://storyhour.co.uk"
HEADERS = {
    "User-Agent": "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/120.0.0.0 Safari/537.36"
}

ctx = ssl.create_default_context()
ctx.check_hostname = False
ctx.verify_mode = ssl.CERT_NONE

# Create directories
os.makedirs("data", exist_ok=True)
os.makedirs("docs", exist_ok=True)
os.makedirs("source-archive/images", exist_ok=True)
os.makedirs("source-archive/brand", exist_ok=True)
os.makedirs("source-archive/products", exist_ok=True)
os.makedirs("source-archive/performances", exist_ok=True)

def fetch_url(url, retries=3, timeout=10):
    for attempt in range(retries):
        try:
            req = urllib.request.Request(url, headers=HEADERS)
            with urllib.request.urlopen(req, timeout=timeout, context=ctx) as resp:
                content = resp.read()
                content_type = resp.headers.get('Content-Type', '')
                return content, content_type
        except Exception as e:
            if attempt == retries - 1:
                print(f"[FETCH ERROR] {url}: {e}", flush=True)
            time.sleep(1)
    return None, None

def fetch_json(url):
    content, ctype = fetch_url(url)
    if content:
        try:
            return json.loads(content.decode('utf-8'))
        except Exception as e:
            print(f"[JSON ERROR] {url}: {e}", flush=True)
    return None

print("=== STARTING DEEP STORYHOUR AUDIT & ARCHIVE ===", flush=True)

# 1. Fetch REST API endpoints
pages_api = fetch_json(f"{BASE_URL}/wp-json/wp/v2/pages?per_page=100") or []
products_api = fetch_json(f"{BASE_URL}/wp-json/wp/v2/product?per_page=100") or []
posts_api = fetch_json(f"{BASE_URL}/wp-json/wp/v2/posts?per_page=100") or []
media_api = fetch_json(f"{BASE_URL}/wp-json/wp/v2/media?per_page=100") or []
categories_api = fetch_json(f"{BASE_URL}/wp-json/wp/v2/product_cat?per_page=100") or []
menus_api = fetch_json(f"{BASE_URL}/wp-json/wp/v2/menus?per_page=100") or []

print(f"Discovered via REST API: {len(pages_api)} pages, {len(products_api)} custom products, {len(posts_api)} posts, {len(media_api)} media assets.", flush=True)

urls_to_crawl = set()
for p in pages_api:
    if p.get('link'): urls_to_crawl.add(p['link'])
for pr in products_api:
    if pr.get('link'): urls_to_crawl.add(pr['link'])
for po in posts_api:
    if po.get('link'): urls_to_crawl.add(po['link'])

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

def extract_contact_and_social(text, soup):
    emails = list(set(re.findall(r'[a-zA-Z0-9._%+-]+@[a-zA-Z0-9.-]+\.[a-zA-Z]{2,}', text)))
    phones = list(set(re.findall(r'(?:\+44|0)\s*\d{3,4}\s*\d{3,4}\s*\d{3,4}', text)))
    
    socials = []
    social_domains = ['facebook.com', 'instagram.com', 'twitter.com', 'x.com', 'youtube.com', 'vimeo.com', 'linkedin.com', 'spotify.com', 'whatsapp.com']
    for a in soup.find_all('a', href=True):
        href = a['href']
        if any(sd in href.lower() for sd in social_domains):
            socials.append(href)
    return emails, phones, list(set(socials))

print("\n=== CRAWLING PUBLIC HTML PAGES ===", flush=True)

for url in sorted(list(urls_to_crawl)):
    print(f"Processing: {url}", flush=True)
    content, ctype = fetch_url(url)
    if not content or 'html' not in ctype:
        data_quality_issues.append({
            "issue_type": "broken_or_unreachable_page",
            "url": url,
            "description": "Public page returned no response or non-HTML content."
        })
        continue

    html_str = content.decode('utf-8', errors='ignore')
    soup = BeautifulSoup(html_str, 'html.parser')

    # Page Title & Meta
    title = soup.title.string.strip() if soup.title and soup.title.string else ""
    h1_list = [h.get_text(strip=True) for h in soup.find_all('h1') if h.get_text(strip=True)]
    h2_h3_list = [h.get_text(strip=True) for h in soup.find_all(['h2', 'h3']) if h.get_text(strip=True)]

    meta_desc = ""
    meta_tag = soup.find('meta', attrs={'name': 'description'}) or soup.find('meta', attrs={'property': 'og:description'})
    if meta_tag and meta_tag.get('content'):
        meta_desc = meta_tag['content'].strip()

    # Search for embedded videos in HTML & iframes
    # Check iframes, video tags, embed tags, and YouTube links in HTML
    yt_links = re.findall(r'(?:https?:)?//(?:www\.)?(?:youtube\.com/(?:watch\?v=|embed/)|youtu\.be/)([a-zA-Z0-9_-]{11})', html_str)
    vimeo_links = re.findall(r'(?:https?:)?//(?:www\.)?vimeo\.com/(?:video/)?(\d+)', html_str)

    for yt_id in set(yt_links):
        parsed_videos.append({
            "title": f"YouTube Video ({yt_id}) — Discovered on {title or url}",
            "video_url": f"https://www.youtube.com/watch?v={yt_id}",
            "embed_url": f"https://www.youtube.com/embed/{yt_id}",
            "language": "English / Telugu" if "telugu" in html_str.lower() else "English",
            "associated_story": title,
            "content_type": "Trailer / Story Video",
            "page_discovered_on": url
        })

    for vim_id in set(vimeo_links):
        parsed_videos.append({
            "title": f"Vimeo Video ({vim_id}) — Discovered on {title or url}",
            "video_url": f"https://vimeo.com/{vim_id}",
            "embed_url": f"https://player.vimeo.com/video/{vim_id}",
            "language": "English",
            "associated_story": title,
            "content_type": "Trailer / Story Video",
            "page_discovered_on": url
        })

    # Images before tag extraction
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
                fn_lower = filename.lower()
                url_lower = full_src.lower()

                if any(k in url_lower or k in fn_lower for k in ['logo', 'brand', 'header', 'favicon', 'icon']):
                    role = "brand"
                elif any(k in url_lower or k in fn_lower for k in ['product', 'cover', 'book', 'audiobook', 'ramayana', 'taathamma', 'shop']):
                    role = "products"
                elif any(k in url_lower or k in fn_lower for k in ['puppet', 'show', 'performance', 'stage', 'event', 'gallery', 'photo', 'playhouse']):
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

    # Links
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

    # Clean text body copy
    raw_text = soup.get_text(separator=' ', strip=True)
    emails, phones, socials = extract_contact_and_social(raw_text, soup)

    for s in soup(['script', 'style', 'nav', 'header', 'footer']):
        s.extract()
    body_copy = soup.get_text(separator=' ', strip=True)

    ctas = []
    for btn in soup.find_all(['a', 'button']):
        btn_text = btn.get_text(strip=True)
        if btn_text and any(w in btn_text.lower() for w in ['cart', 'buy', 'shop', 'contact', 'listen', 'watch', 'book', 'submit', 'send', 'read', 'more', 'checkout', 'add']):
            ctas.append({'text': btn_text, 'href': btn.get('href', '')})

    # Check if page is a product
    api_prod = next((p for p in products_api if p.get('link') == url), None)
    if '/product/' in url or api_prod:
        slug = urllib.parse.urlparse(url).path.strip('/').split('/')[-1]
        prod_title = (h1_list[0] if h1_list else "") or (api_prod.get('title', {}).get('rendered', '') if api_prod else "") or title
        
        # Strip HTML entities if any
        prod_title = BeautifulSoup(prod_title, 'html.parser').get_text()

        price_elem = soup.find(class_=re.compile(r'price|amount'))
        price_text = price_elem.get_text(strip=True) if price_elem else ""
        currency = "GBP" if "£" in price_text or "GBP" in price_text else ("USD" if "$" in price_text else "GBP")

        rating_elem = soup.find(class_=re.compile(r'star-rating|rating|review'))
        rating_info = rating_elem.get_text(strip=True) if rating_elem else "No reviews recorded"

        stock_elem = soup.find(class_=re.compile(r'stock|availability'))
        availability = stock_elem.get_text(strip=True) if stock_elem else "Available"

        short_desc_elem = soup.find(class_=re.compile(r'short-description|summary'))
        short_desc = short_desc_elem.get_text(strip=True) if short_desc_elem else ""

        parsed_products.append({
            "title": prod_title,
            "url": url,
            "slug": slug,
            "id": api_prod.get('id') if api_prod else None,
            "price": price_text,
            "currency": currency,
            "short_description": short_desc,
            "full_description": body_copy[:1200],
            "category": "Audiobook / Live Puppet Show",
            "language": "Telugu" if "telugu" in prod_title.lower() or "telugu" in body_copy.lower() else "English",
            "product_type": "Audiobook / Live Show Booking",
            "cta": ctas[0]['text'] if ctas else "Add to cart",
            "availability": availability,
            "product_image_url": page_images[0]['src'] if page_images else "",
            "gallery_image_urls": [img['src'] for img in page_images[1:]],
            "reviews_rating_info": rating_info,
            "related_info": h2_h3_list,
            "existing_url_slug": slug
        })

        # Flag anomalies
        if slug in ['everest-series', 'rockies-line', 'kilimanjaro-set', 'alps-edition', 'himalaya-range']:
            data_quality_issues.append({
                "issue_type": "demo_template_slug_leftover",
                "url": url,
                "slug": slug,
                "title": prod_title,
                "description": f"Product '{prod_title}' uses Kadence/WooCommerce demo data slug '{slug}'."
            })
        if not prod_title:
            data_quality_issues.append({
                "issue_type": "blank_product_title",
                "url": url,
                "slug": slug,
                "description": f"Product with slug '{slug}' has a completely blank title in WordPress REST API."
            })
        if not price_text:
            data_quality_issues.append({
                "issue_type": "missing_product_price",
                "url": url,
                "title": prod_title,
                "description": "Product detail page does not display a public price."
            })

    else:
        # Regular Page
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

# Include all media items from API
for item in media_api:
    src_url = item.get('source_url')
    if src_url and src_url not in parsed_assets:
        filename = os.path.basename(urllib.parse.urlparse(src_url).path)
        ext = os.path.splitext(filename)[1].lower()
        
        role = "images"
        fn_lower = filename.lower()
        url_lower = src_url.lower()

        if any(k in url_lower or k in fn_lower for k in ['logo', 'brand', 'header', 'favicon', 'icon']):
            role = "brand"
        elif any(k in url_lower or k in fn_lower for k in ['product', 'cover', 'book', 'audiobook', 'ramayana', 'taathamma', 'shop']):
            role = "products"
        elif any(k in url_lower or k in fn_lower for k in ['puppet', 'show', 'performance', 'stage', 'event', 'gallery', 'photo', 'playhouse']):
            role = "performances"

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

print(f"\n=== DOWNLOADING & ARCHIVING {len(parsed_assets)} MEDIA ASSETS ===", flush=True)

asset_list = []
downloaded_count = 0
failed_count = 0

for src_url, asset_info in parsed_assets.items():
    local_path = asset_info["local_path"]
    filename = asset_info["filename"]
    
    # Download file with retry
    img_data, _ = fetch_url(src_url, retries=2, timeout=8)
    if img_data:
        try:
            with open(local_path, "wb") as f:
                f.write(img_data)
            downloaded_count += 1
            
            # Detect dimensions using Pillow
            if not asset_info["dimensions"]:
                try:
                    with Image.open(io.BytesIO(img_data)) as im:
                        asset_info["dimensions"] = f"{im.width}x{im.height}"
                except Exception:
                    pass
        except Exception as e:
            failed_count += 1
            print(f"[SAVE ERROR] {local_path}: {e}", flush=True)
            data_quality_issues.append({
                "issue_type": "asset_save_error",
                "url": src_url,
                "description": f"Failed saving image file to disk: {e}"
            })
    else:
        failed_count += 1
        data_quality_issues.append({
            "issue_type": "missing_media_asset_404",
            "url": src_url,
            "description": "Media asset returned 404 or connection timed out."
        })
    asset_list.append(asset_info)

print(f"Asset Archiving Completed: {downloaded_count} downloaded successfully, {failed_count} failed/skipped.", flush=True)

# Write JSON Outputs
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

# Write Documentation Artifacts
with open("docs/SOURCE-INVENTORY.md", "w", encoding="utf-8") as f:
    f.write(f"""# StoryHour Source Inventory Report

*Domain*: `{BASE_URL}`  
*Audit Date*: 2026-08-17  
*Discovery Method*: Public Web Crawl & WordPress REST API Extraction

---

## 1. Discovered Pages ({len(parsed_pages)} Pages)

| Page Title | Route / Path | WordPress ID | H1 Heading | Internal Links | Status |
|------------|--------------|--------------|------------|----------------|--------|
""")
    for p in parsed_pages:
        f.write(f"| {p['page_title']} | `{p['slug']}` | `{p['id'] or 'N/A'}` | {p['h1'] or 'None'} | {len(p['internal_links'])} | Active |\n")

    f.write(f"""
---

## 2. Discovered Products ({len(parsed_products)} Products)

| Product Title | Slug | Price | Language | Category | Product Type |
|---------------|------|-------|----------|----------|--------------|
""")
    for pr in parsed_products:
        f.write(f"| {pr['title']} | `{pr['slug']}` | {pr['price'] or 'Missing'} | {pr['language']} | {pr['category']} | {pr['product_type']} |\n")

    f.write(f"""
---

## 3. Discovered Media Assets ({len(asset_list)} Assets)

- Total Media Uploads Discovered: `{len(asset_list)}`
- Downloaded & Archived: `{downloaded_count}`
- Failed / Orphaned Links: `{failed_count}`

---

## 4. Discovered Video Embeds ({len(parsed_videos)} Videos)

- YouTube / Third-Party Video Embeds: `{len(parsed_videos)}`
""")

with open("docs/CONTENT-AUDIT.md", "w", encoding="utf-8") as f:
    f.write(f"""# StoryHour Content Audit Report

---

## 1. Core Page Content & Hierarchy

""")
    for p in parsed_pages:
        f.write(f"### Page: {p['page_title']}\n")
        f.write(f"- **URL**: `{p['url']}`\n")
        f.write(f"- **H1**: {p['h1'] or '*None*'}\n")
        f.write(f"- **Headings (H2/H3)**: {', '.join(p['h2_h3_headings']) if p['h2_h3_headings'] else '*None*'}\n")
        f.write(f"- **Meta Description**: {p['metadata'].get('meta_description') or '*Missing*'}\n")
        f.write(f"- **CTAs**: {', '.join(p['cta_text']) if p['cta_text'] else '*None*'}\n")
        f.write(f"- **Contact Info**: Emails: `{p['contact_details']['emails']}`, Phones: `{p['contact_details']['phones']}`\n")
        f.write(f"- **Social Accounts**: `{p['social_links']}`\n")
        f.write(f"- **Body Copy Preview**: {p['body_copy'][:350]}...\n\n")

    f.write(f"""
---

## 2. Product Catalog Content

""")
    for pr in parsed_products:
        f.write(f"### Product: {pr['title']}\n")
        f.write(f"- **URL**: `{pr['url']}`\n")
        f.write(f"- **Slug**: `{pr['slug']}`\n")
        f.write(f"- **Price**: {pr['price'] or '*Missing*'}\n")
        f.write(f"- **Short Description**: {pr['short_description'] or '*None*'}\n")
        f.write(f"- **Full Description**: {pr['full_description'][:400]}...\n\n")

with open("docs/ASSET-INVENTORY.md", "w", encoding="utf-8") as f:
    f.write(f"""# StoryHour Asset Inventory Report

Total Media Assets Discovered: **{len(asset_list)}**

| Filename | Role | Ext | Dimensions | Archive Location | Source URL |
|----------|------|-----|------------|------------------|------------|
""")
    for a in asset_list:
        f.write(f"| `{a['filename']}` | `{a['content_role']}` | `{a['file_extension']}` | {a['dimensions'] or 'Unknown'} | `{a['local_path']}` | [Source]({a['source_url']}) |\n")

with open("docs/EXISTING-URLS.md", "w", encoding="utf-8") as f:
    f.write(f"""# StoryHour Existing URLs & Route Mapping Directory

---

## 1. Page Routes

""")
    for p in parsed_pages:
        f.write(f"- `{p['url']}` (Slug: `{p['slug']}`) — {p['page_title']}\n")

    f.write("""
---

## 2. Product Routes

""")
    for pr in parsed_products:
        f.write(f"- `{pr['url']}` (Slug: `{pr['slug']}`) — {pr['title']}\n")

    f.write("""
---

## 3. SEO 301 Redirect Strategy

All existing URLs must be preserved or mapped 1:1 during rebuild to maintain search rankings and internal link integrity.
""")

with open("docs/DATA-QUALITY-ISSUES.md", "w", encoding="utf-8") as f:
    f.write(f"""# StoryHour Data Quality & Anomaly Audit Report

This report highlights data quality issues, placeholder/demo content, blank titles, missing metadata, and broken assets discovered on `storyhour.co.uk`.

---

## Discovered Issues & Anomalies ({len(data_quality_issues)} Issues Flagged)

""")
    for idx, issue in enumerate(data_quality_issues, 1):
        f.write(f"### {idx}. [{issue['issue_type'].upper()}] {issue.get('title') or issue.get('url')}\n")
        f.write(f"- **URL**: `{issue.get('url')}`\n")
        if issue.get('slug'):
            f.write(f"- **Slug**: `{issue.get('slug')}`\n")
        f.write(f"- **Description**: {issue['description']}\n\n")

print("\n=== AUDIT & ARCHIVE SUCCESSFULLY COMPLETED ===", flush=True)
