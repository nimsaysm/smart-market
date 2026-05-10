import logging
from playwright.async_api import async_playwright
from app.scraper.base import BaseScraper
from app.models import PromotionItem
from app.services.ai_service import AIService

logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

class InstagramScraper(BaseScraper):
    def __init__(self, markets: list, ai_service: AIService):
        self.markets = markets
        self.ai = ai_service

    async def run(self):
        results = []
        async with async_playwright() as p:
            # Launch headless browser for server-side performance
            browser = await p.chromium.launch(headless=True)
            
            # Mobile user agent simplifies Instagram's interface
            context = await browser.new_context(user_agent="Mozilla/5.0 (iPhone; CPU iPhone OS 14_0 like Mac OS X)")

            page = await context.new_page() ## This is necessary to create a new page context for scraping.
            
            for market in self.markets:
                logger.info(f"Starting scraping process for: {market}")
                try:
                    # Logic for navigating asynchronously and extracting data goes here
                    # Example: await page.goto(f"https://www.instagram.com/{market}/")
                    first_post = await page.wait_for_selector("article img")

                    if first_post:
                        image_bytes = await first_post.screenshot()
                        extracted_json = await self.ai.analyze_flyer(image_bytes)
                        for item in extracted_json:
                            results.append(PromotionItem(
                                market_name=market,
                                product_name=item['product_name'],
                                price=item['price']
                            ))
                except Exception as e:
                    logger.error(f"Failed to scrape {market}: {str(e)}")
            
            await browser.close()
        return results