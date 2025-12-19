import requests

# 1. Update these variables with what you see in your dashboard
ZONE_NAME = "residential_proxy1"  # Check if this is just "residential"
PASSWORD = "mzy3sl85aogi"         # Check if this matches that zone

# Construct the proxy URL
proxy_url = f"http://brd-customer-hl_0449211a-zone-{ZONE_NAME}:{PASSWORD}@brd.superproxy.io:33335"

proxies = {
    "http": proxy_url,
    "https": proxy_url,
}

print(f"Testing Proxy: {proxy_url}")

try:
    # 2. We try to fetch a simple text file to see if we get through
    response = requests.get("https://lumtest.com/myip.json", proxies=proxies, verify=False, timeout=10)
    
    if response.status_code == 200:
        print("\n✅ SUCCESS! The proxy is working.")
        print(f"Your IP appears as: {response.json().get('ip')}")
    else:
        print(f"\n❌ FAILED. Status Code: {response.status_code}")
        print("Response:", response.text)

except Exception as e:
    print(f"\n❌ ERROR: {e}")
    print("Double check your Zone Name and Password.")