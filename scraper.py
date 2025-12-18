import asyncio
import json
import pandas as pd
from crawl4ai import AsyncWebCrawler, BrowserConfig, CrawlerRunConfig, CacheMode
from crawl4ai.extraction_strategy import JsonCssExtractionStrategy

# ==========================================
# 1. BRIGHT DATA CONFIGURATION
# ==========================================
# Replace these with your details from the Bright Data Dashboard
BRIGHT_DATA_HOST = "brd.superproxy.io"
BRIGHT_DATA_PORT = "22225" # Usually 22225 or 33335
BRIGHT_DATA_USER = "brd-customer-YOUR_ID-zone-YOUR_ZONE" 
BRIGHT_DATA_PASS = "YOUR_PASSWORD"

# Construct the Proxy URL
PROXY_URL = f"http://{BRIGHT_DATA_USER}:{BRIGHT_DATA_PASS}@{BRIGHT_DATA_HOST}:{BRIGHT_DATA_PORT}"

# ==========================================
# 2. SCHEMA CONFIGURATION (Update from Scout)
# ==========================================
# Paste the values you got from scout.py here.
# Example values provided below (YOU MUST VERIFY THESE):
SCHEMA = {
    "name": "tripadvisor_reviews",
    "baseSelector": ".review-container", 
    "fields": [
        {"name": "date", "selector": ".ratingDate", "type": "attribute", "attribute": "title"},
        {"name": "text", "selector": ".partial_entry", "type": "text"},
        {"name": "rating", "selector": ".ui_bubble_rating", "type": "attribute", "attribute": "class"},
        {"name": "hotel", "selector": ".title", "type": "text"},
        {"name": "helpful", "selector": ".helpful_text", "type": "text"},
    ]
}

# ==========================================
# 3. INPUT DATA
# ==========================================
# In a real scenario, read this from a file: profiles = pd.read_csv("links.csv")['url'].tolist()
TARGET_URLS = [
    "https://www.tripadvisor.com/Profile/User1",
    "https://www.tripadvisor.com/Profile/User2",
    # Add your thousands of links here...
]

async def main():
    print(f"🚀 Starting scrape of {len(TARGET_URLS)} profiles using Bright Data...")

    # --- Browser Config ---
    # We set the proxy here. Bright Data handles the rotation automatically.
    browser_conf = BrowserConfig(
        headless=True,
        proxy=PROXY_URL,
        enable_stealth=True,  # Crucial for avoiding bot detection
        viewport_width=1920,
        viewport_height=1080
    )

    # --- Run Config ---
    run_conf = CrawlerRunConfig(
        extraction_strategy=JsonCssExtractionStrategy(SCHEMA),
        cache_mode=CacheMode.ENABLED, # Saves progress if script crashes
        wait_for="css:.review-container", # Waits for reviews to load
        page_timeout=60000, # 60 seconds timeout
    )

    all_reviews = []

    async with AsyncWebCrawler(config=browser_conf) as crawler:
        # We process in batches of 20 to keep memory low and speed high
        batch_size = 20
        
        for i in range(0, len(TARGET_URLS), batch_size):
            batch = TARGET_URLS[i:i+batch_size]
            print(f"🔄 Processing batch {i} to {i+len(batch)}...")

            # arun_many scrapes these 20 URLs in parallel
            results = await crawler.arun_many(
                urls=batch,
                config=run_conf,
                semaphore_count=10 # How many concurrent tabs to open
            )

            for res in results:
                if res.success:
                    try:
                        data = json.loads(res.extracted_content)
                        # Add metadata (which profile this came from)
                        for item in data:
                            item['source_url'] = res.url
                        
                        # Keep only top 5 reviews per profile
                        all_reviews.extend(data[:5])
                    except Exception as e:
                        print(f"⚠️ Parse error for {res.url}: {e}")
                else:
                    print(f"❌ Failed: {res.url} - {res.error_message}")

    # ==========================================
    # 4. SAVE RESULTS
    # ==========================================
    if all_reviews:
        df = pd.DataFrame(all_reviews)
        # Clean the Rating column (convert "bubble_50" to 5)
        # df['rating'] = df['rating'].str.extract(r'(\d+)')
        
        df.to_csv("tripadvisor_data.csv", index=False)
        print(f"\n✅ Done! Saved {len(df)} reviews to 'tripadvisor_data.csv'")
    else:
        print("\n⚠️ No data extracted. Check your CSS selectors.")

if __name__ == "__main__":
    asyncio.run(main())