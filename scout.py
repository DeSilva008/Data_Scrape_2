import asyncio
import os
import json
from pydantic import BaseModel, Field
from crawl4ai import AsyncWebCrawler, BrowserConfig, CrawlerRunConfig, CacheMode
from crawl4ai.extraction_strategy import LLMExtractionStrategy

# ==========================================
# 1. CONFIGURATION
# ==========================================
# PASTE YOUR KEY HERE (starts with AIza...)
GOOGLE_API_KEY = "AIzaSyAEsk1kjTreIQEQOvfaF4QDrLebzOg40Co" 

# Replace this with a REAL TripAdvisor profile URL to test
TEST_URL = "https://www.tripadvisor.com/Profile/fr_d_ricf738" 

# ==========================================
# 2. DEFINE WHAT TO LOOK FOR (Schema)
# ==========================================
class TripAdvisorSelectors(BaseModel):
    review_container_class: str = Field(..., description="The CSS class name that wraps a single review box.")
    date_class: str = Field(..., description="The CSS class for the review date.")
    text_class: str = Field(..., description="The CSS class for the review body text.")
    rating_class: str = Field(..., description="The CSS class for the bubble rating.")
    hotel_name_class: str = Field(..., description="The CSS class for the hotel name.")

async def find_selectors():
    print(f"🕵️ Scout is analyzing: {TEST_URL}")
    print("⏳ This might take 10-20 seconds...")

    # ==========================================
    # 3. SET UP GEMINI 1.5 FLASH
    # ==========================================
    llm_strategy = LLMExtractionStrategy(
        # The format is always "provider/model-name"
        provider="gemini/gemini-1.5-flash-001", 
        
        # Pass your key here
        api_token=GOOGLE_API_KEY, 
        
        schema=TripAdvisorSelectors.model_json_schema(),
        extraction_type="schema",
        instruction="Analyze the HTML. Find the CSS class names for the review elements. Return ONLY the class names."
    )

    # ==========================================
    # 4. CONFIGURE THE CRAWL
    # ==========================================
    run_conf = CrawlerRunConfig(
        extraction_strategy=llm_strategy,
        cache_mode=CacheMode.BYPASS, # Force fresh fetch
        word_count_threshold=10,
        # We limit the text sent to Gemini to just the main content area to save tokens/time
        # (TripAdvisor usually puts main content in a div with ID 'content' or class 'page')
        css_selector="body" 
    )

    browser_conf = BrowserConfig(
        headless=True,
        verbose=True
    )

    # ==========================================
    # 5. RUN THE SCOUT
    # ==========================================
    async with AsyncWebCrawler(config=browser_conf) as crawler:
        result = await crawler.arun(
            url=TEST_URL, 
            config=run_conf
        )
        
        if result.success:
            print("\n✅ SUCCESS! The AI found these selectors:")
            print("-" * 50)
            print(result.extracted_content)
            print("-" * 50)
            print("👉 Now copy these values into the 'SCHEMA' dictionary in your scraper.py file.")
        else:
            print(f"\n❌ FAILED: {result.error_message}")

if __name__ == "__main__":
    if GOOGLE_API_KEY == "YOUR_GOOGLE_AI_KEY_HERE":
        print("⚠️ ERROR: You forgot to paste your Google API Key in the script!")
    else:
        asyncio.run(find_selectors())