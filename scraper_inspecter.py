import asyncio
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

TEST_URL = "https://www.tripadvisor.com/Profile/clare441"

async def inspect_selectors():
    print("🚀 Starting Selector Inspector...")
    
    async with async_playwright() as p:
        browser = await p.chromium.launch(
            headless=False, # Watch the window!
            proxy=PROXY_CONFIG,
            args=['--disable-blink-features=AutomationControlled', '--ignore-certificate-errors']
        )
        
        context = await browser.new_context(
            user_agent="Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/121.0.0.0 Safari/537.36",
            viewport={"width": 1920, "height": 1080}
        )
        
        # Apply Stealth
        stealth = Stealth()
        await stealth.apply_stealth_async(context)
        
        page = await context.new_page()

        print(f"\n🔗 Navigating to: {TEST_URL}")
        try:
            await page.goto(TEST_URL, timeout=90000, wait_until="domcontentloaded")
            await page.wait_for_timeout(3000) # Give it 3 seconds to fully render

            print("\n🔎 TESTING POTENTIAL SELECTORS (Check which one matches 'clare441'):")
            print("-" * 60)

            # Test 1: The Page Title (Often contains the username)
            print(f"1. [Title Tag]       : {await page.title()}")

            # Test 2: All H1 tags (Usually the main name)
            h1s = await page.locator("h1").all_inner_texts()
            print(f"2. [All H1 tags]     : {h1s}")

            # Test 3: Common TripAdvisor Profile Classes
            print(f"3. [.ui_header]      : {await page.locator('.ui_header').all_inner_texts()}")
            print(f"4. [.name]           : {await page.locator('.name').all_inner_texts()}")
            print(f"5. [div.profile-name]: {await page.locator('div.profile-name').all_inner_texts()}")
            
            # Test 4: The URL itself (The most reliable fallback)
            url_user = page.url.split("/Profile/")[-1].split("?")[0]
            print(f"6. https://www.merriam-webster.com/dictionary/parse       : {url_user}")

            print("-" * 60)
            print("📸 Taking screenshot to 'inspector_result.png'...")
            await page.screenshot(path="inspector_result.png")

        except Exception as e:
            print(f"❌ Error: {e}")

        await browser.close()

if __name__ == "__main__":
    asyncio.run(inspect_selectors())