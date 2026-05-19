# Smart Market — Server Ktor 🏪

The central backend of the Smart Market system. Built with **Kotlin + Ktor**, it orchestrates scraping jobs, persists promotion data to PostgreSQL (Supabase), and exposes a REST API consumed by the mobile/web frontend.

## 🚀 Overview

This service sits between the Python scraper engine and the frontend app. It stores market configurations, triggers scraping on demand, and serves promotion data to clients.

```
[Frontend App]
      │  REST API (:8080)
      ▼
[server-ktor]  ──── POST /scrape ────▶  [scraper-engine :8000]
      │                                         │
      ▼                                         ▼
[PostgreSQL / Supabase] ◀──── saves promotions ─┘
```

### Key Features

- **REST API**: Clean JSON endpoints for markets, scrape jobs, and promotions.
- **Scraper Orchestration**: Calls the Python scraper engine and persists results automatically.
- **Database Migrations**: Creates missing tables on startup — no manual SQL needed.
- **Global Error Handling**: All exceptions are caught and returned as structured JSON.
- **CORS Ready**: Configured to accept requests from any origin (browser-friendly).

## 🛠️ Tech Stack

| Layer | Technology |
|---|---|
| Language | Kotlin 2.0 (JVM) |
| Framework | Ktor 2.3 |
| Database ORM | Jetbrains Exposed |
| Database | PostgreSQL (Supabase) |
| Serialization | kotlinx.serialization |
| Build Tool | Gradle (Kotlin DSL) |

## 📁 Folder Structure

```
server-ktor/
├── build.gradle.kts                  # Dependencies and build config
├── gradle.properties                 # Library version numbers
├── .env.example                      # Required environment variables
└── src/main/
    ├── resources/
    │   ├── application.yaml          # Server config (port, DB URL, scraper URL)
    │   └── logback.xml               # Log format config
    └── kotlin/com/smartmarket/
        ├── Application.kt            # Entry point — boots the server
        ├── models/
        │   └── Models.kt             # All request/response data shapes
        ├── db/
        │   ├── Tables.kt             # Database table definitions (schema)
        │   └── DatabaseFactory.kt    # DB connection + auto-migration on startup
        ├── services/
        │   ├── ScraperClient.kt      # HTTP client that calls the Python scraper
        │   └── PromotionService.kt   # Business logic: scrape, store, query
        └── plugins/
            ├── Routing.kt            # URL routes → service calls
            ├── Serialization.kt      # JSON content negotiation
            └── HTTP.kt               # CORS + global error handling
```

## ⚙️ Setup

### Prerequisites

- JDK 17+
- The `scraper-engine` service running (see `../scraper-engine/README.md`)
- A PostgreSQL database (free Supabase project works perfectly)

### 1. Create a Supabase project

1. Go to [supabase.com](https://supabase.com) and create a free project.
2. Navigate to **Settings → Database → Connection string → JDBC (connection method)**.
3. Copy the JDBC URL — it looks like:
   ```
   jdbc:postgresql://db.<ref>.supabase.co:5432/postgres?user=postgres&password=<password>
   ```

### 2. Configure environment variables

1. Go to `./.env`.
2. Paste connection URL in `DATABASE_URL` env.
3. Create `SCRAPER_ENGINE_URL` with running path of Python service.

### 3. Run the server

```bash
# From the server-ktor/ directory
./gradlew run
```

The server starts on **http://localhost:8080**.

> On first run, Exposed automatically creates the `markets`, `promotions`, and `scrape_jobs` tables in your database.

## 🌐 API Reference

### Health

```
GET /health
```
```json
{ "status": "healthy" }
```

---

### Markets

Configure which supermarkets to scrape and which Instagram accounts they use.

**List all markets**
```
GET /api/markets
```
```json
[
  { "id": 1, "name": "atacadao", "instagramUsers": ["atacadao", "atacadaobrasil"] }
]
```

**Add or update a market**
```
POST /api/markets
Content-Type: application/json

{
  "id": 0,
  "name": "atacadao",
  "instagramUsers": ["atacadao", "atacadaobrasil"]
}
```
```json
{ "message": "Market saved" }
```

---

### Scrape

Triggers a full scrape of all configured markets. Loads market configs from the database, calls the scraper engine, and persists the results.

```
POST /api/scrape
```
```json
{
  "jobId": 42,
  "status": "DONE",
  "promotionsFound": 17
}
```

---

### Promotions

**Get all promotions**
```
GET /api/promotions
```

**Filter by market**
```
GET /api/promotions?market=atacadao
```
```json
[
  {
    "id": 1,
    "marketName": "atacadao",
    "productName": "Arroz Tio João 5kg",
    "price": 22.90,
    "imageUrl": null,
    "scrapedAt": "2026-05-19T10:30:00"
  }
]
```

## 🗄️ Database Schema

```sql
-- Configured markets and their Instagram accounts
CREATE TABLE markets (
    id              SERIAL PRIMARY KEY,
    name            VARCHAR(100) UNIQUE NOT NULL,
    instagram_users TEXT NOT NULL,         -- stored as JSON string
    created_at      TIMESTAMP DEFAULT NOW()
);

-- Scraped promotions/deals
CREATE TABLE promotions (
    id           SERIAL PRIMARY KEY,
    market_name  VARCHAR(100) NOT NULL,
    product_name VARCHAR(255) NOT NULL,
    price        DOUBLE PRECISION NOT NULL,
    image_url    VARCHAR(500),
    scraped_at   TIMESTAMP DEFAULT NOW()
);

-- Audit log of each scrape trigger
CREATE TABLE scrape_jobs (
    id               SERIAL PRIMARY KEY,
    status           VARCHAR(50) NOT NULL,  -- RUNNING | DONE | FAILED
    requested_at     TIMESTAMP DEFAULT NOW(),
    completed_at     TIMESTAMP,
    promotions_found INT DEFAULT 0
);
```

> **Important Note:** Tables are created automatically on startup via `SchemaUtils.createMissingTablesAndColumns()`. You do not need to run any SQL manually.

## 🔗 Integration with Other Services

This service depends on the **scraper-engine** being reachable at `SCRAPER_ENGINE_URL`. The typical local workflow is:

```bash
# Terminal 1 — Python scraper
cd scraper-engine
python -m uvicorn app.main:app --reload

# Terminal 2 — Kotlin backend
cd server-ktor
./gradlew run
```

The frontend (compose-app) then calls this Ktor server at `:8080`.
