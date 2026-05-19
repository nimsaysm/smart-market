import logging

from playwright.async_api import async_playwright
from app.scraper.base import BaseScraper
from app.models import MarketTarget, PromotionItem
from app.services.ai_service import AIService
from app.services.session_manager import SessionManager

logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

STORY_CIRCLE = "header canvas"

class InstagramScraper(BaseScraper):
    def __init__(self, markets: list[MarketTarget], ai_service: AIService):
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

            page = await context.new_page()

            for target in self.markets:
                for username in target.instagram_users:
                    logger.info(f"Scraping @{username} for market '{target.market_id}'")
                    try:
                        await self._scrape_market_content(page, target.market_id, username, results)
                    except Exception as e:
                        logger.error(f"Failed to scrape @{username} ({target.market_id}): {e!r}")

            await browser.close()
        return results

    async def _scrape_market_content(self, page, market_id: str, username: str, results):
        """Navigates to the Instagram profile and scrapes Stories if active, otherwise the first Post."""
        await page.goto(f"https://www.instagram.com/{username}/", wait_until="networkidle")

        story_active = await page.query_selector(STORY_CIRCLE)
        if story_active:
            await self._process_stories(page, market_id, results)
        else:
            await self._process_posts(page, market_id, results)

    async def _process_posts(self, page, market_id: str, results):
        first_post = await page.wait_for_selector("article img", timeout=15000)
        if not first_post:
            return
        image_bytes = await first_post.screenshot()
        extracted_json = await self.ai.analyze_flyer(image_bytes)
        for item in extracted_json:
            results.append(PromotionItem(
                market_name=market_id,
                product_name=item['product_name'],
                price=item['price']
            ))

    async def _process_stories(self, page, market_id: str, results):
        await page.click(STORY_CIRCLE)
        await page.wait_for_timeout(2000)

        while True:
            if "instagram.com/stories/" not in page.url:
                break

            story_element = await page.query_selector("section")
            if story_element:
                screenshot = await story_element.screenshot()
                extracted_json = await self.ai.analyze_flyer(screenshot)
                for item in extracted_json:
                    results.append(PromotionItem(
                        market_name=market_id,
                        product_name=item['product_name'],
                        price=item['price']
                    ))

            await page.mouse.click(350, 400)
            await page.wait_for_timeout(1000)
