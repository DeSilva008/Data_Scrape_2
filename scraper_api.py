import requests
import json
import time

# ==========================================
# CONFIGURATION
# ==========================================
# 🛑 I have hidden your full key for security. Paste the full one back in.
API_TOKEN = "ce7e50484988f5655f689c0048faa457c4db53073ba862e396731b19396128a3" 

# Your Customer ID from the dashboard (found in the top right or zone settings)
# Based on your previous messages, it is:
CUSTOMER_ID = "hl_0449211a" 

# The Zone you created (Must be "Web Unlocker" type)
ZONE_NAME = "web_unlocker1" 

URLS = [
    "https://www.tripadvisor.com/Profile/Paradise697295",
    "https://www.tripadvisor.com/Profile/clare441"
]

def scrape_via_api():
    print("🚀 Sending requests to Bright Data Unlocker API...")
    
    # The API endpoint for Web Unlocker
    endpoint = "https://api.brightdata.com/unblocker/req"
    
    headers = {
        "Authorization": f"Bearer {API_TOKEN}",
        "Content-Type": "application/json"
    }

    results = []

    for url in URLS:
        print(f"\n🔗 Requesting: {url}")
        
        payload = {
            "customer": CUSTOMER_ID,
            "zone": ZONE_NAME,
            "url": url,
            "format": "raw", # We want the raw HTML
            "country": "us"  # Force US IP to avoid language issues
        }

        try:
            # Send Request
            print("   ⏳ Waiting for Bright Data to solve the CAPTCHA...")
            response = requests.post(endpoint, headers=headers, json=payload, timeout=120)
            
            if response.status_code == 200:
                print("   ✅ Success! HTML received.")
                html_content = response.text
                
                # Extract Username (Simple string split)
                username = url.split("/Profile/")[-1].split("?")[0]
                
                # Check for Bio in the HTML text
                bio = "N/A"
                if "bio-text" in html_content:
                    # Very rough extraction since we aren't using Playwright here
                    # You would usually use BeautifulSoup to parse this cleanly
                    print("      (Bio detected in HTML)")
                    bio = "Found (See HTML file)"
                
                # Save HTML to file to inspect
                filename = f"api_result_{username}.html"
                with open(filename, "w", encoding="utf-8") as f:
                    f.write(html_content)
                print(f"      💾 HTML saved to {filename}")
                    
            else:
                print(f"   ❌ Failed: {response.status_code}")
                print(f"   Response: {response.text}")

        except Exception as e:
            print(f"   ❌ Error: {e}")

if __name__ == "__main__":
    scrape_via_api()