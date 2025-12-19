import asyncio
import json
from playwright.async_api import async_playwright
# ✅ UPDATED IMPORT: Use 'Stealth' class instead of 'stealth_async' function
from playwright_stealth import Stealth 

# ==========================================
# CREDENTIALS
# ==========================================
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

async def scrape_tripadvisor():
    print("🚀 Starting Scraper with Playwright Stealth v2.0...")
    
    async with async_playwright() as p:
        # 1. Launch Browser
        browser = await p.chromium.launch(
            headless=False,
            proxy=PROXY_CONFIG,
            args=[
                '--disable-blink-features=AutomationControlled', 
                '--ignore-certificate-errors'
            ]
        )
        
        # 2. Create Context (The "profile")
        context = await browser.new_context(
            user_agent="Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/121.0.0.0 Safari/537.36",
            viewport={"width": 1920, "height": 1080},
            locale="en-US"
        )

        # 🔥 3. ACTIVATE STEALTH (New v2.0 Syntax) 🔥
        # We apply it to the 'context' so all pages created in it are hidden
        stealth = Stealth()
        await stealth.apply_stealth_async(context)

        # 4. Open Page (It is now stealthy by default)
        page = await context.new_page()

        results = []

        for url in URLS:
            print(f"\n🔗 Navigating to: {url}")
            try:
                await page.goto(url, timeout=90000, wait_until="domcontentloaded")
                
                # Check for blocks
                if "Access blocked" in await page.content():
                    print("⚠️  STILL BLOCKED. TripAdvisor is very tough.")
                    # Optional: Take a screenshot to confirm
                    # await page.screenshot(path="block_debug.png")
                    continue

                # --- Extract Data ---
                username = "N/A"
                if await page.locator("h1.ui_header").count() > 0:
                     username = await page.locator("h1.ui_header").inner_text()
                elif await page.locator(".ui_header").count() > 0:
                    username = await page.locator(".ui_header").first.inner_text()
                
                print(f"   ✅ Success! Username: {username}")
                results.append({"url": url, "username": username})

            except Exception as e:
                print(f"   ❌ Error: {e}")

        await browser.close()
        
        # Save Results
        if results:
            with open("tripadvisor_final.json", "w", encoding="utf-8") as f:
                json.dump(results, f, indent=2)
            print("\n💾 Saved to tripadvisor_final.json")

if __name__ == "__main__":
    asyncio.run(scrape_tripadvisor())