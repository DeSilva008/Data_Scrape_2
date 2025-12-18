import asyncio
import os
import json
from crawl4ai import AsyncWebCrawler, BrowserConfig, CrawlerRunConfig, CacheMode
from crawl4ai.extraction_strategy import LLMExtractionStrategy
from pydantic import BaseModel, Field

# --- CONFIGURATION ---
# Export your key in terminal: export GEMINI_API_KEY="your_key"
# OR hardcode it here (not recommended for sharing):
API_KEY = os.getenv("GEMINI_API_KEY") 
TEST_URL = "https://www.tripadvisor.com/Profile/exampleUser1" # Replace with a REAL profile link

class TripAdvisorSelectors(BaseModel):
    review_container_class: str = Field(..., description="CSS class for the review box (e.g. 'review-container')")
    date_class: str = Field(..., description="CSS class for the date")
    text_class: str = Field(..., description="CSS class for review text")
    rating_class: str = Field(..., description="CSS class for bubble rating")
    hotel_name_class: str = Field(..., description="CSS class for hotel name")

async def find_selectors():
    print("🕵️ Scout is looking for selectors...")
    
    llm_strategy = LLMExtractionStrategy(
        provider="gemini/gemini-1.5-flash", # or "openai/gpt-4o-mini"
        api_token=API_KEY,
        schema=TripAdvisorSelectors.model_json_schema(),
        extraction_type="schema",
        instruction="Find the CSS class names for the review elements in this HTML."
    )

    run_conf = CrawlerRunConfig(
        extraction_strategy=llm_strategy,
        cache_mode=CacheMode.BYPASS,
        word_count_threshold=10
    )

    async with AsyncWebCrawler(config=BrowserConfig(headless=True)) as crawler:
        result = await crawler.arun(url=TEST_URL, config=run_conf)
        
        if result.success:
            print("\n✅ SUCCESS! Copy these selectors into scraper.py:")
            print(result.extracted_content)
        else:
            print(f"❌ Error: {result.error_message}")

if __name__ == "__main__":
    asyncio.run(find_selectors())