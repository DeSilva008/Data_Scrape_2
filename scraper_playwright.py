import asyncio
import json
from playwright.async_api import async_playwright

# ==========================================
# 1. CONFIGURATION
# ==========================================
# Verified Credentials
BRIGHT_DATA_USER = "brd-customer-hl_0449211a-zone-residential_proxy1"
BRIGHT_DATA_PASS = "mzy3sl85aogi"
BRIGHT_DATA_HOST = "brd.superproxy.io"
BRIGHT_DATA_PORT = "33335"

PROXY_CONFIG = {
    "server": f"http://{BRIGHT_DATA_HOST}:{BRIGHT_DATA_PORT}",
    "username": BRIGHT_DATA_USER,
    "password": BRIGHT_DATA_PASS
}

URLS = [
    "https://www.tripadvisor.com/Profile/Paradise697295",
    "https://www.tripadvisor.com/Profile/clare441"
]

# ==========================================
# 2. MAIN SCRAPER
# ==========================================
async def scrape_tripadvisor():
    print("🚀 Starting scraper with Direct Playwright...")
    
    async with async_playwright() as p:
        # Launch browser with the WORKING proxy config
        browser = await p.chromium.launch(
            headless=True,  # Set to False if you want to watch it work
            proxy=PROXY_CONFIG,
            args=['--ignore-certificate-errors']
        )
        
        # Create a context (like a browser session) with real user headers
        context = await browser.new_context(
            user_agent="Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/120.0.0.0 Safari/537.36",
            locale="en-US",
            viewport={"width": 1280, "height": 720}
        )
        
        page = await context.new_page()
        
        results = []

        for url in URLS:
            print(f"\n🔗 Navigating to: {url}")
            try:
                # 1. Go to the page (timeout set to 60s for proxies)
                await page.goto(url, timeout=60000, wait_until="domcontentloaded")
                
                # 2. Extract Data (Using specific TripAdvisor selectors)
                # We use 'try/except' inside extraction to prevent crashing if a field is missing
                
                # Username
                username = "N/A"
                try:
                    # Look for the big header text often found in profiles
                    if await page.locator("h1.ui_header").count() > 0:
                         username = await page.locator("h1.ui_header").inner_text()
                    elif await page.locator(".ui_header").count() > 0:
                        username = await page.locator(".ui_header").first.inner_text()
                except: pass

                # Bio / About
                bio = "N/A"
                try:
                    # Common bio selector (this changes often on TA, so we try a generic text grab if specific fails)
                    if await page.locator(".bio-text").count() > 0:
                        bio = await page.locator(".bio-text").inner_text()
                    else:
                        # Fallback: grab description text
                        bio = await page.locator("div[data-test-target='profile-bio']").inner_text() 
                except: pass
                
                # Contributions (e.g. "150 contributions")
                contributions = "N/A"
                try:
                    if await page.locator(".stat-text").count() > 0:
                        contributions = await page.locator(".stat-text").first.inner_text()
                except: pass

                print(f"   ✅ Found: {username} | {contributions}")
                
                results.append({
                    "url": url,
                    "username": username,
                    "bio": bio,
                    "contributions": contributions
                })

            except Exception as e:
                print(f"   ❌ Error scraping {url}: {e}")

        # Save results
        with open("tripadvisor_data.json", "w", encoding="utf-8") as f:
            json.dump(results, f, indent=2)
            print("\n💾 Data saved to tripadvisor_data.json")

        await browser.close()

if __name__ == "__main__":
    asyncio.run(scrape_tripadvisor())