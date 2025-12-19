import asyncio
import json
import random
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

async def human_behavior(page):
    """
    Simulates a human to wake up the 'Ghost Page'
    """
    print("      🖱️  Wiggling mouse and scrolling to trigger content...")
    
    # 1. Random Mouse Wiggle
    for _ in range(3):
        x = random.randint(100, 800)
        y = random.randint(100, 600)
        await page.mouse.move(x, y)
        await page.wait_for_timeout(random.randint(200, 500))

    # 2. Slow Scroll Down (Triggers Lazy Loading)
    await page.mouse.wheel(0, 700)
    await page.wait_for_timeout(2000) # Wait for network request
    
    # 3. Scroll back up a bit
    await page.mouse.wheel(0, -300)
    await page.wait_for_timeout(1000)

async def scrape_tripadvisor():
    print("🚀 Starting Human-Like Scraper...")
    
    async with async_playwright() as p:
        browser = await p.chromium.launch(
            headless=False, # Must be FALSE to see if content loads
            proxy=PROXY_CONFIG,
            args=['--disable-blink-features=AutomationControlled', '--ignore-certificate-errors']
        )
        
        # ADD REFERER HEADER: Tells TA we came from Google (Trustworthy)
        context = await browser.new_context(
            user_agent="Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/121.0.0.0 Safari/537.36",
            viewport={"width": 1920, "height": 1080},
            locale="en-US",
            extra_http_headers={"Referer": "https://www.google.com/"}
        )
        
        stealth = Stealth()
        await stealth.apply_stealth_async(context)
        page = await context.new_page()

        results = []

        for url in URLS:
            print(f"\n🔗 Navigating to: {url}")
            username_from_url = url.split("/Profile/")[-1].split("?")[0]
            
            try:
                # Increased timeout to 90s to handle slow proxies
                await page.goto(url, timeout=90000, wait_until="domcontentloaded")
                
                # 🔥 EXECUTE HUMAN BEHAVIOR 🔥
                await human_behavior(page)

                # --- WAIT FOR SPECIFIC ELEMENTS ---
                # We wait for the 'Bio' or 'Stats' to physically appear in the DOM
                try:
                    # Trying to wait for the bio text or the stats bar
                    await page.wait_for_selector(".bio-text, .stat-text, .ui_header", state="visible", timeout=10000)
                    print("      ✅ Content Detected!")
                except:
                    print("      ⚠️ Content still hidden (Persistent Soft Block).")

                # --- EXTRACT ---
                bio = "N/A"
                if await page.locator(".bio-text").count() > 0:
                    bio = await page.locator(".bio-text").inner_text()
                elif await page.locator("q").count() > 0: 
                    bio = await page.locator("q").first.inner_text()
                
                print(f"      📝 Bio: {bio[:50]}...") 
                
                results.append({
                    "url": url,
                    "username": username_from_url,
                    "bio": bio
                })

            except Exception as e:
                print(f"      ❌ Error: {e}")
                results.append({"url": url, "username": username_from_url, "bio": "Error"})

            # IMPORTANT: Sleep between requests to avoid getting the second one banned
            print("      💤 Resting for 5 seconds...")
            await asyncio.sleep(5)

        await browser.close()
        
        with open("tripadvisor_human_data.json", "w", encoding="utf-8") as f:
            json.dump(results, f, indent=2)
            print("\n💾 Saved to tripadvisor_human_data.json")

if __name__ == "__main__":
    asyncio.run(scrape_tripadvisor())