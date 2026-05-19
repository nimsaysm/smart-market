import logging
from fastapi import FastAPI, HTTPException
from app.models import ScrapeRequest, PromotionItem
from app.scraper.instagram import InstagramScraper
from typing import List
from app.services.ai_service import AIService

logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

ai_engine = AIService() # Initialize the AI service to be used for analyzing scraped images and extracting promotion details.

## This is necessary to define the FastAPI instance to handle incoming requests and route them to the appropriate scraper logic.
app = FastAPI(
    title="Smart Market Scraper Engine",
    description="Python microservice for extracting grocery promotions using Playwright and OCR.",
    version="1.0.0"
)

@app.get("/health")
async def health_check():
    """Service health check for monitoring."""
    return {"status": "healthy", "timestamp": "now"}

@app.post("/scrape", response_model=List[PromotionItem])
async def trigger_scrape(request: ScrapeRequest):
    """
    Trigger the scraping process for a list of predefined markets.
    """
    if not request.markets:
        raise HTTPException(status_code=400, detail="Market list cannot be empty")

    try:
        scraper = InstagramScraper(markets=request.markets, ai_service=ai_engine)
        results = await scraper.run()
        return results
    except Exception as e:
        logger.error("Scraper failed", exc_info=True)
        if "SESSION_EXPIRED" in str(e):
            raise HTTPException(status_code=401, detail="Instagram Session Expired. Please re-authenticate.")
        raise HTTPException(status_code=500, detail=f"Scraper Engine Error: {e!r}")
