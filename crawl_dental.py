"""
Crawl script for https://saluddentalgroupnm.com/ using Firecrawl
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

print(f"Starting crawl of {TARGET_URL}")
print(f"Timestamp: {datetime.now().isoformat()}")
print("-" * 60)

try:
    # First, let's map the website to discover all pages
    print("\n[1/3] Mapping website to discover URLs...")
    map_result = app.map(url=TARGET_URL, limit=100)
    
    print(f"Discovered {len(map_result.links)} URLs")
    print("\nDiscovered URLs:")
    for link in map_result.links[:20]:  # Show first 20
        print(f"  - {link.url}")
    if len(map_result.links) > 20:
        print(f"  ... and {len(map_result.links) - 20} more")
    
    # Save discovered URLs
    urls_data = {
        "source_url": TARGET_URL,
        "discovered_at": datetime.now().isoformat(),
        "total_urls": len(map_result.links),
        "urls": [{"url": link.url, "title": link.title, "description": link.description} for link in map_result.links]
    }
    
    with open(f"{OUTPUT_DIR}/discovered_urls.json", "w", encoding="utf-8") as f:
        json.dump(urls_data, f, indent=2, ensure_ascii=False)
    print(f"\nSaved discovered URLs to {OUTPUT_DIR}/discovered_urls.json")
    
    # Now crawl all discovered pages
    print("\n[2/3] Crawling all pages (this may take a while)...")
    crawl_result = app.crawl(
        url=TARGET_URL,
        limit=100,  # Max pages to crawl
        formats=["markdown", "html"],
        only_main_content=True,
        timeout=120
    )
    
    print(f"\nCrawl completed!")
    print(f"Total pages crawled: {len(crawl_result.data)}")
    
    # Save crawl results
    crawl_data = {
        "source_url": TARGET_URL,
        "crawled_at": datetime.now().isoformat(),
        "total_pages": len(crawl_result.data),
        "pages": []
    }
    
    # Process and save each page
    for i, doc in enumerate(crawl_result.data):
        page_info = {
            "index": i + 1,
            "url": doc.metadata.source_url if doc.metadata else "unknown",
            "title": doc.metadata.title if doc.metadata else "unknown",
            "markdown_length": len(doc.markdown) if doc.markdown else 0,
            "markdown_preview": doc.markdown[:500] if doc.markdown else "",
            "markdown": doc.markdown
        }
        crawl_data["pages"].append(page_info)
        
        # Save individual page content
        page_filename = f"page_{i+1:03d}_{sanitize_filename(doc.metadata.title if doc.metadata and doc.metadata.title else f'page_{i+1}')}.md"
        with open(f"{OUTPUT_DIR}/{page_filename}", "w", encoding="utf-8") as f:
            f.write(f"# {doc.metadata.title if doc.metadata and doc.metadata.title else f'Page {i+1}'}\n\n")
            f.write(f"**URL:** {doc.metadata.source_url if doc.metadata else 'unknown'}\n\n")
            if doc.markdown:
                f.write(doc.markdown)
        
        print(f"  [{i+1}/{len(crawl_result.data)}] Saved: {page_filename}")
    
    # Save crawl summary
    with open(f"{OUTPUT_DIR}/crawl_summary.json", "w", encoding="utf-8") as f:
        json.dump(crawl_data, f, indent=2, ensure_ascii=False)
    
    print(f"\nSaved crawl summary to {OUTPUT_DIR}/crawl_summary.json")
    
    # Scrape the homepage specifically
    print("\n[3/3] Scraping homepage in detail...")
    homepage = app.scrape(TARGET_URL, formats=["markdown", "html", "json"], only_main_content=False)
    
    with open(f"{OUTPUT_DIR}/homepage.md", "w", encoding="utf-8") as f:
        f.write(f"# Homepage: {homepage.metadata.title}\n\n")
        f.write(f"**Source URL:** {TARGET_URL}\n\n")
        f.write(f"**Description:** {homepage.metadata.description}\n\n")
        if homepage.markdown:
            f.write(homepage.markdown)
    
    with open(f"{OUTPUT_DIR}/homepage.json", "w", encoding="utf-8") as f:
        json.dump({
            "url": TARGET_URL,
            "metadata": homepage.metadata.__dict__ if hasattr(homepage.metadata, '__dict__') else str(homepage.metadata),
            "markdown_length": len(homepage.markdown) if homepage.markdown else 0,
            "markdown": homepage.markdown
        }, f, indent=2, ensure_ascii=False)
    
    print(f"Saved homepage content to {OUTPUT_DIR}/homepage.md")
    
    print("\n" + "=" * 60)
    print("CRAWL COMPLETED SUCCESSFULLY!")
    print("=" * 60)
    print(f"\nResults saved to: {OUTPUT_DIR}")
    print(f"  - discovered_urls.json: All discovered page URLs")
    print(f"  - crawl_summary.json: Summary of all crawled pages")
    print(f"  - homepage.md: Detailed homepage content")
    print(f"  - page_*.md: Individual page contents")
    
except Exception as e:
    print(f"\nERROR: {type(e).__name__}: {e}")
    import traceback
    traceback.print_exc()
    
    # Try a simple scrape instead
    print("\n[fallback] Attempting simple scrape...")
    try:
        result = app.scrape(TARGET_URL, formats=["markdown"], only_main_content=True)
        with open(f"{OUTPUT_DIR}/simple_scrape.md", "w", encoding="utf-8") as f:
            f.write(f"# {TARGET_URL}\n\n")
            if result.markdown:
                f.write(result.markdown)
        print(f"Saved simple scrape to {OUTPUT_DIR}/simple_scrape.md")
    except Exception as e2:
        print(f"Simple scrape also failed: {e2}")


def sanitize_filename(filename):
    """Remove invalid characters from filename"""
    invalid_chars = '<>:"/\\|?*'
    for char in invalid_chars:
        filename = filename.replace(char, '_')
    return filename[:50]  # Limit length