import logging
import os
from playwright.async_api import async_playwright
from app.scraper.base import BaseScraper
from app.models import PromotionItem
from app.services.ai_service import AIService
from app.services.session_manager import SessionManager

logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

STORY_CIRCLE = "header canvas"

class InstagramScraper(BaseScraper):
    def __init__(self, markets: list, ai_service: AIService):
        self.markets = markets
        self.ai = ai_service
        self.session_manager = SessionManager()

    async def run(self):
        results = []
        async with async_playwright() as p:
            if not self.session_manager.session_exists():
                raise Exception("SESSION_EXPIRED: No session file found. Run auth_helper first.")

            browser = await p.chromium.launch(headless=True)
            context = await browser.new_context(
                storage_state=self.session_manager.session_path,
                user_agent="Mozilla/5.0 (iPhone; CPU iPhone OS 14_0 like Mac OS X)"
            )        
            
            if not await self.session_manager.is_session_valid(context):
                await browser.close()
                raise Exception("SESSION_EXPIRED: Instagram session is no longer valid.")    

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
    
    async def _scrape_market_content(self, page, market, results):
        """Decides to read Stories or Posts based on the presence of Story indicators and extracts content accordingly."""
        await page.goto(f"https://www.instagram.com/{market}/", wait_until="networkidle")
        
        # Example: If there is an active Story circle
        story_active = await page.query_selector()
        if story_active:
            pass
        
    async def _process_stories(self, page, market, results):
        # Click profile pic to open stories
        await page.click(STORY_CIRCLE)
        await page.wait_for_timeout(2000)

        while True:
            if "instagram.com/stories/" not in page.url:
                break

            # Capture current story element and analyze it
            story_element = await page.query_selector("section")
            if story_element:
                screenshot = await story_element.screenshot()
                items = await self.ai.extract_data(screenshot)
                results.extend(items)

            # Click right side to next story
            await page.mouse.click(350, 400) 
            await page.wait_for_timeout(1000)