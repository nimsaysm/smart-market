import asyncio
from playwright.async_api import async_playwright

async def generate_session():
    async with async_playwright() as p:
        # Open a browser to allow manual login and session capture
        browser = await p.chromium.launch(headless=False)
        context = await browser.new_context(
            user_agent="Mozilla/5.0 (iPhone; CPU iPhone OS 14_0 like Mac OS X)"
        )
        page = await context.new_page()

        print("--- AUTH HELPER ---")
        print("1. Go to Instagram and log in with your 'burner' account.")
        print("2. If you have MFA (SMS/Email code), resolve it now.")
        print("3. When you are logged in and viewing the feed, come back here and press ENTER.")
        
        await page.goto("https://www.instagram.com/accounts/login/")
        
        input("Press ENTER after logging in and resolving MFA...")

        # This is necessary to save the authenticated session state to a file for later use by the scraper
        await context.storage_state(path="instagram_session.json")
        print("✅ Session saved successfully to 'instagram_session.json'!")
        
        await browser.close()

if __name__ == "__main__":
    asyncio.run(generate_session())