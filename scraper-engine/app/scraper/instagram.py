import logging
import os

from playwright.async_api import async_playwright
from app.scraper.base import BaseScraper
from app.models import MarketTarget, PromotionItem
from app.services.ai_service import AIService
from app.services.session_manager import SessionManager

logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

STORY_CIRCLE = os.getenv("IG_STORY_SELECTOR", "header canvas")
POST_IMAGE = os.getenv("IG_POST_SELECTOR", "article img")
STORY_SECTION = os.getenv("IG_STORY_SECTION_SELECTOR", "section")
STORY_URL_FRAGMENT = "instagram.com/stories/"
STORY_NEXT_CLICK = (350, 400)
POST_TIMEOUT_MS = 15000
STORY_WAIT_MS = 2000
STORY_NEXT_WAIT_MS = 1000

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
            await self._process_stories(page, market_id, username, results)
        else:
            await self._process_posts(page, market_id, username, results)

    async def _process_posts(self, page, market_id: str, username: str, results):
        first_post = await page.wait_for_selector(POST_IMAGE, timeout=POST_TIMEOUT_MS)
        if not first_post:
            return
        image_bytes = await first_post.screenshot()
        extracted_json = await self.ai.analyze_flyer(image_bytes)
        for item in extracted_json:
            results.append(PromotionItem(
                market_name=market_id,
                product_name=item.product_name,
                price=item.price,
                unit=item.unit,
                promotion_type=item.promotion_type,
                notes=item.notes,
                source_username=username,
                source_url=page.url
            ))

    async def _process_stories(self, page, market_id: str, username: str, results):
        await page.click(STORY_CIRCLE)
        await page.wait_for_timeout(STORY_WAIT_MS)

        while True:
            if STORY_URL_FRAGMENT not in page.url:
                break

            story_element = await page.query_selector(STORY_SECTION)
            if story_element:
                screenshot = await story_element.screenshot()
                extracted_json = await self.ai.analyze_flyer(screenshot)
                for item in extracted_json:
                    results.append(PromotionItem(
                        market_name=market_id,
                        product_name=item.product_name,
                        price=item.price,
                        unit=item.unit,
                        promotion_type=item.promotion_type,
                        notes=item.notes,
                        source_username=username,
                        source_url=page.url
                    ))

            await page.mouse.click(*STORY_NEXT_CLICK)
            await page.wait_for_timeout(STORY_NEXT_WAIT_MS)
