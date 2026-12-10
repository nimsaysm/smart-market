# Smart Market Scraper Engine 🛒

A Python-based microservice designed to automate the extraction of grocery promotions from social media and official websites/mobile apps. This service is a core component of the **Smart Market & Grocery Manager**.

## 🚀 Overview

The Scraper Engine utilizes **FastAPI** for its web interface and **Playwright** for browser automation. It is designed to be triggered by a central Kotlin backend or via CRON jobs (GitHub Actions).

### Key Features

- **Async Processing**: Built on `asyncio` to handle multiple scraping tasks efficiently.
- **Headless Browser**: Uses Chromium (via Playwright) to render JavaScript-heavy content.
- **Strong Typing**: Implements `Pydantic` for strict data validation and auto-generated API docs.
- **Clean Architecture**: Follows the Abstract Base Class pattern for easy expansion of scrapers.

## 🛠️ Tech Stack

- **Language**: Python 3.10–3.12 (recommended; 3.13/3.14 may not build the pinned dependencies)
- **Framework**: FastAPI
- **Automation**: Playwright
- **AI**: Google Gemini 1.5 Flash
- **Validation**: Pydantic
- **Server**: Uvicorn

## 📥 Setup

Run these commands from the `scraper-engine/` directory:

```bash
# 1. Create the virtual environment
python -m venv .venv
source .venv/bin/activate        # macOS/Linux
# .\.venv\Scripts\activate        # Windows

# 2. Install dependencies + browser binaries
pip install -r requirements.txt
playwright install chromium

# 3. Configure secrets in .env
#    GEMINI_API_KEY=your-key-here
```

### 🔐 Instagram session (required)

Scraping needs an authenticated Instagram session. Run the helper once, log in manually (including MFA), then press ENTER:

```bash
python -m app.helpers.auth_helper
```

This writes `instagram_session.json`. Without it, `POST /scrape` returns **401 SESSION_EXPIRED**.

## ❓ How to Run

```bash
python -m uvicorn app.main:app --reload
```

- Swagger UI: http://localhost:8000/docs
- ReDoc: http://localhost:8000/redoc

## 🔌 API

### `GET /health`

```json
{ "status": "healthy" }
```

### `POST /scrape`

The body wraps the list of markets under `markets`; each market has `market_id` and `instagram_users`:

```bash
curl -X POST "http://localhost:8000/scrape" \
     -H "Content-Type: application/json" \
     -d '{"markets":[{"market_id":"atacadao","instagram_users":["atacadao","atacadaobrasil"]},{"market_id":"assai","instagram_users":["assai_atacadista"]}]}'
```

Response: a JSON array of promotions.

```json
[
  {
    "market_name": "atacadao",
    "product_name": "Arroz 5kg",
    "price": 25.9,
    "unit": "un",
    "promotion_type": "Clube de Desconto",
    "notes": "Preço válido com o app",
    "image_url": null,
    "source_username": "atacadao",
    "source_url": "https://www.instagram.com/stories/atacadao/",
    "extracted_at": "2026-05-19T10:30:00"
  }
]
```

Errors are standardized as `ErrorResponse`:

```json
{ "error": "Instagram Session Expired. Please re-authenticate.", "detail": null }
```

## 🧩 Fragile selectors

Instagram changes its DOM often. The selectors used by the scraper can be overridden with environment variables, without editing code:

| Env var | Default | Meaning |
|---|---|---|
| `IG_STORY_SELECTOR` | `header canvas` | Story ring on the profile |
| `IG_POST_SELECTOR` | `article img` | Image of the first post |
| `IG_STORY_SECTION_SELECTOR` | `section` | Story viewer container |
