import os
import json
from playwright.async_api import BrowserContext

class SessionManager:
    def __init__(self, session_path="instagram_session.json"):
        self.session_path = session_path

    def session_exists(self) -> bool:
        return os.path.exists(self.session_path)

    async def is_session_valid(self, context: BrowserContext) -> bool:
        """
       Verifies if the current session is still valid by attempting to access a page that requires authentication. If it redirects to login, the session is invalid.
        """
        page = await context.new_page()
        try:
            await page.goto("https://www.instagram.com/accounts/edit/", wait_until="networkidle")
            is_logged = "/accounts/login/" not in page.url
            return is_logged
        except Exception:
            return False
        finally:
            await page.close()