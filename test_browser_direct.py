import asyncio
from playwright.async_api import async_playwright

# ==========================================
# CREDENTIALS (VERIFIED)
# ==========================================
BRIGHT_DATA_USER = "brd-customer-hl_0449211a-zone-residential_proxy1"
BRIGHT_DATA_PASS = "mzy3sl85aogi"
BRIGHT_DATA_HOST = "brd.superproxy.io"
BRIGHT_DATA_PORT = "33335"

# Playwright prefers the proxy credentials separated, not in one long string
PROXY_CONFIG = {
    "server": f"http://{BRIGHT_DATA_HOST}:{BRIGHT_DATA_PORT}",
    "username": BRIGHT_DATA_USER,
    "password": BRIGHT_DATA_PASS
}

async def main():
    print("🚀 Testing Direct Playwright Connection...")
    
    async with async_playwright() as p:
        # Launch browser with the proxy configured directly
        browser = await p.chromium.launch(
            headless=False, # We want to SEE the browser open
            proxy=PROXY_CONFIG,
            args=['--ignore-certificate-errors'] # Ignore SSL issues
        )
        
        try:
            print("🌍 Opening new page...")
            page = await browser.new_page()
            
            # Authenticate (Sometimes needed even with proxy config)
            # await page.authenticate(username=BRIGHT_DATA_USER, password=BRIGHT_DATA_PASS)

            print("🔗 Navigating to verify IP...")
            # We go to a simple IP checker first, not TripAdvisor (which is heavy)
            await page.goto("https://lumtest.com/myip.json", timeout=60000)
            
            content = await page.content()
            print("\n✅ SUCCESS! Browser loaded content:")
            print(await page.inner_text("pre")) # JSON usually wraps in <pre> tags

        except Exception as e:
            print(f"\n❌ FAILED: {e}")
            
        finally:
            await browser.close()

if __name__ == "__main__":
    asyncio.run(main())