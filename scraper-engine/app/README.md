# 📁 Folder Structure

```
scraper-engine/
├── app/
│   ├── __init__.py          # Marks the directory as a Python package.
│   ├── main.py              # Entry point: Defines the FastAPI app and API routes.
│   ├── models.py            # Data Contracts: Pydantic models for request/response validation.
│   └── scraper/
│       ├── __init__.py      # Package marker for the scraper module.
│       ├── base.py          # Abstract Base Class (ABC) ensuring a consistent scraper interface.
│       └── instagram.py      # Implementation for Instagram-specific scraping logic.
├── .venv/                   # (Ignored by Git) Local virtual environment.
├── requirements.txt         # List of Python dependencies.
└── README.md                # Project documentation (this file).
```

# 💻 Dependencies

We use a modern, high-performance stack to ensure the service is scalable and easy to maintain.

- **FastAPI:** A modern, fast (high-performance) web framework. We use it because it natively supports asynchronous code, which is critical for non-blocking scraping tasks.
- **Uvicorn:** An ASGI (Asynchronous Server Gateway Interface) server. It acts as the ""engine"" that runs our FastAPI application.
- **Playwright:** A powerful browser automation library. Unlike older tools, it is faster, more reliable, and can easily handle modern JavaScript-heavy sites like Instagram.
- **Pydantic:** Used for data validation. It ensures that the data coming in (requests) and going out (responses) strictly follows our defined types, preventing runtime errors.
- **Pydantic-Settings:** Manages configuration via environment variables.
- **python-logging-loki:** (Optional/Advanced) Used to send logs to a centralized monitoring system (like Grafana/Loki).
- **Google Generative AI (`google-generativeai`):** Gemini client used to read promotion images.
- **Pillow (`Pillow`):** Converts screenshots into images the AI model can consume.
- **python-dotenv (`python-dotenv`):** Loads `GEMINI_API_KEY` from `.env`.

# ⚙️ Setup

## 1. Environment Preparation

Ensure you have Python 3.10+ installed. Create and activate a virtual environment:

```bash
# Create venv
python -m venv .venv

# Activate (macOS/Linux)
source .venv/bin/activate

# Activate (Windows)
.\.venv\Scripts\activate
```

## 2. Install Libraries

```bash
pip install -r requirements.txt
playwright install chromium
```

## 3. Authenticate with Instagram (required)

The scraper needs an authenticated session. Run once, log in manually, then press ENTER:

```bash
python -m app.helpers.auth_helper
```

This creates `instagram_session.json`. Without it, `POST /scrape` returns **401 SESSION_EXPIRED**.

# ❓ How to Run

## Development Mode

Run the server with "reload" enabled so it restarts automatically when you change the code: `python -m uvicorn app.main:app --reload`

### Accessing Documentation

Once the server is running, FastAPI provides interactive documentation out of the box:

- Swagger UI: http://localhost:8000/docs (Test the API directly here!)
- ReDoc: http://localhost:8000/redoc

### API Usage Example

To trigger a scrape via curl:

```bash
curl -X POST "http://localhost:8000/scrape" \
     -H "Content-Type: application/json" \
     -d '{"markets":[{"market_id":"atacadao","instagram_users":["atacadao","atacadaobrasil"]},{"market_id":"assai","instagram_users":["assai_atacadista"]}]}'
```

# ✏️ Important Notes

- Instagram is sensitive to scraping. In the future, we should implement proxy rotation and randomized "human-like" delays in instagram.py.
- A valid `instagram_session.json` is required; regenerate it with `python -m app.helpers.auth_helper` when it expires.
- Selectors are fragile and can be overridden via `IG_STORY_SELECTOR`, `IG_POST_SELECTOR`, and `IG_STORY_SECTION_SELECTOR`.