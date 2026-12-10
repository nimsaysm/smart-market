import logging
from fastapi import FastAPI, HTTPException, Request
from fastapi.exceptions import RequestValidationError
from fastapi.responses import JSONResponse
from app.models import ScrapeRequest, PromotionItem, HealthResponse, ErrorResponse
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

@app.exception_handler(HTTPException)
async def http_exception_handler(request: Request, exc: HTTPException):
    """Return every HTTPException using the standard ErrorResponse shape."""
    return JSONResponse(
        status_code=exc.status_code,
        content=ErrorResponse(error=str(exc.detail)).model_dump()
    )

@app.exception_handler(RequestValidationError)
async def validation_exception_handler(request: Request, exc: RequestValidationError):
    """Return request validation failures using the standard ErrorResponse shape."""
    return JSONResponse(
        status_code=422,
        content=ErrorResponse(error="Validation error", detail=str(exc)).model_dump()
    )

@app.get("/health", response_model=HealthResponse)
async def health_check():
    """Service health check for monitoring."""
    return HealthResponse(status="healthy")

@app.post(
    "/scrape",
    response_model=List[PromotionItem],
    responses={
        400: {"model": ErrorResponse},
        401: {"model": ErrorResponse},
        500: {"model": ErrorResponse},
    },
)
async def trigger_scrape(payload: ScrapeRequest):
    """
    Trigger the scraping process for a list of predefined markets.
    """
    if not payload.markets:
        raise HTTPException(status_code=400, detail="Market list cannot be empty")

    try:
        scraper = InstagramScraper(markets=payload.markets, ai_service=ai_engine)
        results = await scraper.run()
        return results
    except Exception as e:
        logger.error("Scraper failed", exc_info=True)
        if "SESSION_EXPIRED" in str(e):
            raise HTTPException(status_code=401, detail="Instagram Session Expired. Please re-authenticate.")
        raise HTTPException(status_code=500, detail=f"Scraper Engine Error: {e!r}")
