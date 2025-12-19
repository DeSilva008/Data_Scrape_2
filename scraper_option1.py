import asyncio
import json
import random
from playwright.async_api import async_playwright
from playwright_stealth import Stealth

# ==========================================
# 1. CONFIGURATION
# ==========================================
# Use your verified credentials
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
# 2. HELPER FUNCTIONS
# ==========================================
async def human_behavior(page):
    """
    Simulates mouse movement and scrolling to trick 'Ghost Pages'
    and 'Enable JS' screens into loading real content.
    """
    print("      🖱️  Humanizing: Wiggling mouse and scrolling...")
    
    # 1. Random Mouse Wiggle (Non-linear movement is best, but simple works)
    for _ in range(3):
        x = random.randint(100, 800)
        y = random.randint(100, 600)
        await page.mouse.move(x, y)
        await page.wait_for_timeout(random.randint(200, 500))

    # 2. Slow Scroll Down (Triggers Lazy Loading)
    # We scroll in small chunks to look like reading
    for i in range(3):
        await page.mouse.wheel(0, 300)
        await page.wait_for_timeout(random.randint(500, 1000))
    
    # 3. Scroll back up slightly (Very human behavior)
    await page.mouse.wheel(0, -200)
    await page.wait_for_timeout(1000)

# ==========================================
# 3. MAIN SCRAPER
# ==========================================
async def scrape_tripadvisor():
    print("🚀 Starting 'Heavy Browser' Scraper (Option 1)...")
    
    async with async_playwright() as p:
        # --- HEAVY BROWSER ARGUMENTS ---
        # These flags strip away the "I am a robot" indicators
        browser = await p.chromium.launch(
            headless=False, # Keep False to verify bypass
            proxy=PROXY_CONFIG,
            args=[
                '--disable-blink-features=AutomationControlled', 
                '--no-sandbox', 
                '--disable-setuid-sandbox',
                '--disable-infobars',
                '--window-position=0,0',
                '--ignore-certificate-errors',
                '--ignore-certificate-errors-spki-list',
                '--disable-accelerated-2d-canvas',
                '--disable-gpu',
            ]
        )
        
        # --- ROBUST CONTEXT ---
        # Explicitly enabling JS and setting locale/headers
        context = await browser.new_context(
            user_agent="Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/121.0.0.0 Safari/537.36",
            viewport={"width": 1920, "height": 1080},
            locale="en-US",
            java_script_enabled=True,
            bypass_csp=True, 
            extra_http_headers={
                "Referer": "https://www.google.com/",
                "Accept-Language": "en-US,en;q=0.9",
            }
        )
        
        # Apply Stealth (v2.0 logic)
        stealth = Stealth()
        await stealth.apply_stealth_async(context)
        
        page = await context.new_page()
        
        results = []

        for url in URLS:
            print(f"\n🔗 Navigating to: {url}")
            
            # Guaranteed Username parsing
            username_from_url = url.split("/Profile/")[-1].split("?")[0]

            try:
                # --- CRITICAL CHANGE: WAIT FOR NETWORK IDLE ---
                # This forces the script to wait until all the "checking browser" 
                # scripts are finished running.
                try:
                    await page.goto(url, timeout=120000, wait_until="networkidle")
                except Exception as e:
                    print(f"      ⚠️ Network didn't idle (common with ads), continuing anyway...")

                # Wake up the page
                await human_behavior(page)

                # Check if we are still on the "Enable JS" error screen
                page_text = await page.inner_text("body")
                if "Enable JS" in page_text or "browser does not support" in page_text:
                    print("      ❌ FAILED: Still seeing 'Enable JS' block.")
                    
                    # Take a screenshot to confirm exactly what we see
                    await page.screenshot(path=f"blocked_{username_from_url}.png")
                    print(f"      📸 Screenshot saved: blocked_{username_from_url}.png")
                    
                    results.append({"url": url, "username": username_from_url, "bio": "BLOCKED"})
                    continue

                # --- EXTRACT DATA ---
                print("      🔍 Looking for content...")
                
                # Try to wait for specific profile elements
                try:
                    await page.wait_for_selector(".bio-text, .ui_header, .stat-text", state="visible", timeout=5000)
                except:
                    pass # It might just be missing bio, not blocked

                bio = "N/A"
                if await page.locator(".bio-text").count() > 0:
                    bio = await page.locator(".bio-text").inner_text()
                elif await page.locator("q").count() > 0:
                    bio = await page.locator("q").first.inner_text()
                # Fallback: Check for "Contributions" text to confirm page is valid
                elif "Contributions" in page_text:
                    bio = "No Bio Found (But Page Valid)"
                
                print(f"      ✅ Username: {username_from_url}")
                print(f"      📝 Bio/Status: {bio[:50]}...")
                
                results.append({
                    "url": url,
                    "username": username_from_url,
                    "bio": bio
                })

            except Exception as e:
                print(f"      ❌ Error: {e}")
                results.append({"url": url, "username": username_from_url, "bio": "Error"})
            
            # Cool down
            print("      💤 Resting...")
            await asyncio.sleep(5)

        await browser.close()
        
        # Save
        with open("tripadvisor_heavy_browser.json", "w", encoding="utf-8") as f:
            json.dump(results, f, indent=2)
            print("\n💾 Saved to tripadvisor_heavy_browser.json")

if __name__ == "__main__":
    asyncio.run(scrape_tripadvisor())