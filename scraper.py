import asyncio
import json
from crawl4ai import AsyncWebCrawler, BrowserConfig, CrawlerRunConfig, CacheMode

# ==========================================
# 1. PROXY CONFIGURATION (VERIFIED)
# ==========================================
# These are the credentials we confirmed work in your test script
BRIGHT_DATA_USER = "brd-customer-hl_0449211a-zone-residential_proxy1"
BRIGHT_DATA_PASS = "mzy3sl85aogi"
BRIGHT_DATA_HOST = "brd.superproxy.io"
BRIGHT_DATA_PORT = "33335"

# Construct the Proxy URL
PROXY_URL = f"http://{BRIGHT_DATA_USER}:{BRIGHT_DATA_PASS}@{BRIGHT_DATA_HOST}:{BRIGHT_DATA_PORT}"

# ==========================================
# 2. TARGET URLS
# ==========================================
URLS = [
    "https://www.tripadvisor.com/Profile/Paradise697295",
    "https://www.tripadvisor.com/Profile/clare441"
]

# ==========================================
# 3. EXTRACTION STRATEGY
# ==========================================
# Simple CSS selector strategy to extract basic profile info
# You can expand this schema later
SCHEMA = {
    "name": "TripAdvisor Profile",
    "baseSelector": "body",
    "fields": [
        {
            "name": "username",
            "selector": "span.ui_header",  # Example selector, may need adjusting
            "type": "text",
        },
        {
            "name": "bio",
            "selector": ".bio-text",       # Example selector
            "type": "text",
        }
    ]
}

async def main():
    print(f"🚀 Starting scrape of {len(URLS)} profiles using Bright Data...")
    print(f"🔌 Proxy: {BRIGHT_DATA_HOST}:{BRIGHT_DATA_PORT}")

    # --- FIX 1: Correct Browser Configuration ---
    # We removed 'enable_stealth' and added 'ignore_https_errors'
    browser_conf = BrowserConfig(
        headless=True,       # Set to False if you want to see the browser open
        verbose=True,
        proxy=PROXY_URL,     # Passing the proxy directly to the browser
        ignore_https_errors=True, # Critical for proxies to work without SSL errors
        headers={
            "User-Agent": "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/120.0.0.0 Safari/537.36",
            "Accept-Language": "en-US,en;q=0.9"
        }
    )

    # --- FIX 2: Crawler Run Configuration ---
    # Adjust cache mode to ensure we actually hit the network
    run_conf = CrawlerRunConfig(
        cache_mode=CacheMode.BYPASS, 
        # css_selector=SCHEMA["baseSelector"], # Optional: limit scrape to specific area
        page_timeout=60000, # Give proxies more time (60 seconds)
    )

    async with AsyncWebCrawler(config=browser_conf) as crawler:
        for url in URLS:
            try:
                print(f"\n🔄 Crawling: {url}")
                
                # Execute the crawl
                result = await crawler.arun(
                    url=url,
                    config=run_conf
                )

                if result.success:
                    print("✅ Page loaded successfully!")
                    
                    # Print a snippet of the raw HTML to verify we aren't blocked
                    # (TripAdvisor sometimes returns a 'Access Denied' HTML page)
                    snippet = result.html[:200].replace('\n', ' ')
                    print(f"   HTML Snippet: {snippet}...")
                    
                    # If using LLM extraction or CSS extraction, print results here:
                    # print(result.extracted_content)
                else:
                    print(f"❌ Failed to load page: {result.error_message}")

            except Exception as e:
                print(f"❌ Unexpected Error: {e}")

if __name__ == "__main__":
    asyncio.run(main())