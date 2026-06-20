"""
Quick scrape script for https://saluddentalgroupnm.com/ using Firecrawl
This script scrapes key pages quickly instead of doing a full crawl
"""
from firecrawl import Firecrawl
import json
import os
from datetime import datetime

# Configuration
API_KEY = "fc-a11e7d6c7d754e6b80b51dedfcdea0cd"
TARGET_URL = "https://saluddentalgroupnm.com/"
OUTPUT_DIR = "d:/Projects/DP/crawl_results"

# Create output directory
os.makedirs(OUTPUT_DIR, exist_ok=True)

# Initialize Firecrawl client
app = Firecrawl(api_key=API_KEY)

print(f"Quick scrape of {TARGET_URL}")
print(f"Timestamp: {datetime.now().isoformat()}")
print("-" * 60)

def sanitize_filename(filename):
    """Remove invalid characters from filename"""
    invalid_chars = '<>:"/\\|?*'
    for char in invalid_chars:
        filename = filename.replace(char, '_')
    return filename[:50]  # Limit length

# Key pages to scrape
pages_to_scrape = [
    "/",
    "/about/",
    "/services/",
    "/patient-information/",
    "/contact-us/",
    "/blog/specials",
    "/blog/specials/99-new-patient-dental-package",
]

results = []
homepage_saved = False

for page_path in pages_to_scrape:
    url = f"https://saluddentalgroupnm.com{page_path}" if page_path != "/" else TARGET_URL
    print(f"\nScraping: {url}")
    
    try:
        result = app.scrape(url, formats=["markdown"], only_main_content=True, timeout=120000)
        
        if result and result.markdown:
            title = result.metadata.title if result.metadata and result.metadata.title else page_path.replace("/", "_")
            filename = f"{sanitize_filename(title)}.md"
            filepath = f"{OUTPUT_DIR}/{filename}"
            
            with open(filepath, "w", encoding="utf-8") as f:
                f.write(f"# {title}\n\n")
                f.write(f"**URL:** {url}\n\n")
                if result.metadata and result.metadata.description:
                    f.write(f"**Description:** {result.metadata.description}\n\n")
                f.write(result.markdown)
            
            print(f"  Saved: {filename} ({len(result.markdown)} chars)")
            results.append({
                "url": url,
                "title": title,
                "filename": filename,
                "chars": len(result.markdown)
            })
            
            # Also save homepage details
            if page_path == "/" and not homepage_saved:
                with open(f"{OUTPUT_DIR}/homepage.json", "w", encoding="utf-8") as f:
                    json.dump({
                        "url": url,
                        "title": title,
                        "description": result.metadata.description if result.metadata else None,
                        "markdown_length": len(result.markdown)
                    }, f, indent=2)
                homepage_saved = True
        else:
            print(f"  No content returned")
            
    except Exception as e:
        print(f"  Error: {e}")

# Save summary
with open(f"{OUTPUT_DIR}/scrape_summary.json", "w", encoding="utf-8") as f:
    json.dump({
        "source_url": TARGET_URL,
        "scraped_at": datetime.now().isoformat(),
        "pages_scraped": len(results),
        "results": results
    }, f, indent=2)

print("\n" + "=" * 60)
print("SCRAPE COMPLETED!")
print("=" * 60)
print(f"\nScraped {len(results)} pages successfully")
print(f"Results saved to: {OUTPUT_DIR}")