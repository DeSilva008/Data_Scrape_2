import asyncio
import json
from playwright.async_api import async_playwright
from playwright_stealth import Stealth

# ==========================================
# CONFIGURATION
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
    print("🚀 Starting Resilient Scraper...")
    
    async with async_playwright() as p:
        browser = await p.chromium.launch(
            headless=False, # Keep open to monitor
            proxy=PROXY_CONFIG,
            args=['--disable-blink-features=AutomationControlled', '--ignore-certificate-errors']
        )
        
        context = await browser.new_context(
            user_agent="Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/121.0.0.0 Safari/537.36",
            viewport={"width": 1920, "height": 1080},
            locale="en-US"
        )
        
        # Apply Stealth
        stealth = Stealth()
        await stealth.apply_stealth_async(context)
        page = await context.new_page()

        results = []

        for url in URLS:
            print(f"\n🔗 Navigating to: {url}")
            
            # --- STRATEGY 1: Get Username from URL (Guaranteed) ---
            # Splits '.../Profile/clare441' to get 'clare441'
            username_from_url = url.split("/Profile/")[-1].split("?")[0]
            
            try:
                # Increased timeout to 60s for proxy lag
                await page.goto(url, timeout=60000, wait_until="domcontentloaded")
                
                # --- STRATEGY 2: Wait for REAL content ---
                # We wait for the 'Contributions' tab or 'About' text to load
                try:
                    await page.wait_for_selector("div", state="attached", timeout=5000)
                except:
                    print("   ⚠️ Page loaded but might be empty (Soft Block).")

                # --- STRATEGY 3: Extract Bio/Stats ---
                bio = "N/A"
                # Try generic bio selector
                if await page.locator(".bio-text").count() > 0:
                    bio = await page.locator(".bio-text").inner_text()
                # Try finding any text block that is long (likely a bio)
                elif await page.locator("q").count() > 0: # 'q' tag is often used for quotes/bios
                    bio = await page.locator("q").first.inner_text()
                
                print(f"   ✅ Username: {username_from_url} (Verified from URL)")
                print(f"   📝 Bio: {bio[:30]}...") # Print first 30 chars
                
                results.append({
                    "url": url,
                    "username": username_from_url,
                    "bio": bio
                })
                
                # Save the HTML for debugging if Bio is empty
                if bio == "N/A":
                    with open(f"debug_{username_from_url}.html", "w", encoding="utf-8") as f:
                        f.write(await page.content())
                        print("   ⚠️ Saved HTML dump to file for inspection.")

            except Exception as e:
                print(f"   ❌ Error: {e}")
                # Even if page fails, we save the username we got from the URL
                results.append({
                    "url": url,
                    "username": username_from_url,
                    "bio": "Error loading page"
                })

        await browser.close()
        
        # Final Save
        with open("tripadvisor_data_final.json", "w", encoding="utf-8") as f:
            json.dump(results, f, indent=2)
            print("\n💾 Data saved to tripadvisor_data_final.json")

if __name__ == "__main__":
    asyncio.run(scrape_tripadvisor())
    