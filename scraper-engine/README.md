# Smart Market Scraper Engine 🛒

A Python-based microservice designed to automate the extraction of grocery promotions from social media and official websites/mobile apps. This service is a core component of the **Smart Market & Grocery Manager** project.uvicorn app.main:app --reload

## 🚀 Overview

The Scraper Engine utilizes **FastAPI** for its web interface and **Playwright** for browser automation. It is designed to be triggered by a central Kotlin backend or via CRON jobs (GitHub Actions).

### Key Features
- **Async Processing**: Built on `asyncio` to handle multiple scraping tasks efficiently.
- **Headless Browser**: Uses Chromium (via Playwright) to render JavaScript-heavy content.
- **Strong Typing**: Implements `Pydantic` for strict data validation and auto-generated API docs.
- **Clean Architecture**: Follows the Abstract Base Class pattern for easy expansion of scrapers.

## 🛠️ Tech Stack
- **Language**: Python 3.10+
- **Framework**: FastAPI
- **Automation**: Playwright
- **Validation**: Pydantic
- **Server**: Uvicorn

## 📥 Installation

1. **Clone the repository**:
   ```bash
   git clone https://github.com/nimsaysm/smart-market
   cd scraper-engine