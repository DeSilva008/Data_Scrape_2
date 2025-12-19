import requests
import time
import json
from bs4 import BeautifulSoup

# ==========================================
# 1. CONFIGURATION
# ==========================================
# Your API Token (I included the one you shared)
API_TOKEN = "ce7e50484988f5655f689c0048faa457c4db53073ba862e396731b19396128a3"
CUSTOMER_ID = "hl_0449211a"
ZONE_NAME = "web_unlocker1"

URLS = [
    "https://www.tripadvisor.com/Profile/Paradise697295",
    "https://www.tripadvisor.com/Profile/clare441"
]

def get_work_done():
    print("🚀 Starting Automated Scraper...")
    
    headers = {
        "Authorization": f"Bearer {API_TOKEN}",
        "Content-Type": "application/json"
    }

    final_data = []

    # --- STEP 1: SEND REQUESTS ---
    for url in URLS:
        print(f"\n1️⃣  Sending {url} to Bright Data...")
        payload = {
            "customer": CUSTOMER_ID,
            "zone": ZONE_NAME,
            "url": url,
            "country": "us"
        }
        
        try:
            response = requests.post("https://api.brightdata.com/unblocker/req", headers=headers, json=payload)
            
            if response.status_code == 200:
                # If we get a Response ID, it means it's processing in background
                if "response_id" in response.json():
                    response_id = response.json()["response_id"]
                    print(f"    ✅ Accepted! Receipt ID: {response_id}")
                    
                    # --- STEP 2: POLL FOR RESULTS ---
                    print("    ⏳ Waiting for solution (this takes 10-20 seconds)...")
                    html_content = None
                    
                    for i in range(10): # Try 10 times (approx 50 seconds)
                        time.sleep(5)
                        check_req = requests.get(f"https://api.brightdata.com/unblocker/res?response_id={response_id}", headers=headers)
                        
                        if check_req.status_code == 200 and "Enable JS" not in check_req.text:
                            print("    🎉 CAPTCHA Solved! Downloading HTML...")
                            html_content = check_req.text
                            break
                        elif check_req.status_code == 202:
                            print("       ... still calculating ...")
                    
                    if not html_content:
                        print("    ❌ Timed out waiting for Bright Data.")
                        continue

                    # --- STEP 3: EXTRACT DATA ---
                    soup = BeautifulSoup(html_content, "html.parser")
                    
                    # Username (from URL)
                    username = url.split("/Profile/")[-1].split("?")[0]
                    
                    # Bio (Try multiple selectors)
                    bio = "N/A"
                    bio_tag = soup.select_one(".bio-text") or soup.select_one("q")
                    if bio_tag:
                        bio = bio_tag.get_text(strip=True)
                    
                    print(f"    📝 Extracted: {username} | {bio[:30]}...")
                    final_data.append({"url": url, "username": username, "bio": bio})

                else:
                    # Sometimes it returns HTML immediately
                    print("    ✅ Instant Result!")
                    # (Add parsing logic here if needed, usually it returns ID for TripAdvisor)
            else:
                print(f"    ❌ Error sending request: {response.text}")

        except Exception as e:
            print(f"    ❌ Critical Error: {e}")

    # --- STEP 4: SAVE ---
    with open("final_output.json", "w", encoding="utf-8") as f:
        json.dump(final_data, f, indent=2)
    print("\n💾 DONE. Data saved to final_output.json")

if __name__ == "__main__":
    # You need 'beautifulsoup4' installed
    # pip install beautifulsoup4
    get_work_done()