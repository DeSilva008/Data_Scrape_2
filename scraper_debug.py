import asyncio
from playwright.async_api import async_playwright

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

# We will just test ONE url to debug
TEST_URL = "https://www.tripadvisor.com/Profile/Paradise697295"

async def main():
    print("🚀 Starting Debug Scraper (Watch the screen!)...")
    
    async with async_playwright() as p:
        # Launch in HEADFUL mode (headless=False) so you can see the browser
        browser = await p.chromium.launch(
            headless=False, 
            proxy=PROXY_CONFIG,
            args=['--ignore-certificate-errors']
        )
        
        context = await browser.new_context(
            user_agent="Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/120.0.0.0 Safari/537.36",
            viewport={"width": 1280, "height": 720}
        )
        
        page = await context.new_page()

        print(f"\n🔗 Navigating to: {TEST_URL}")
        try:
            # Wait longer for the page to settle
            await page.goto(TEST_URL, timeout=60000)
            await page.wait_for_timeout(5000) # Wait 5 seconds just to be sure
            
            # Take a screenshot so we know EXACTLY what the bot sees
            await page.screenshot(path="debug_view.png")
            print("📸 Screenshot saved as 'debug_view.png'")
            
            # Print the Page Title to see if we are blocked
            title = await page.title()
            print(f"📄 Page Title: {title}")

            # Try to grab ALL text to see if we are blocked
            body_text = await page.inner_text("body")
            if "Access Denied" in body_text or "Robot" in body_text:
                print("⚠️  BLOCK DETECTED: TripAdvisor is showing a block screen.")
            else:
                print("✅ Page seems valid. Attempting new selectors...")
                
                # TRY NEW SELECTORS (More generic)
                # 1. Try to find the username by looking for the handle '@'
                try:
                    # This looks for any text starting with @ which TA often uses for handles
                    handle_loc = page.get_by_text("@", exact=False).first
                    print(f"   Found potential handle: {await handle_loc.inner_text()}")
                except:
                    print("   Could not find handle.")

        except Exception as e:
            print(f"❌ Error: {e}")

        print("\n🛑 Closing in 10 seconds...")
        await page.wait_for_timeout(10000)
        await browser.close()

if __name__ == "__main__":
    asyncio.run(main())