# 🛒 Smart Market & Grocery Manager

A full-stack ecosystem to save money on groceries and eliminate food waste.

## 🏗️ Architecture

- **`/scraper-engine` (Python):** FastAPI microservice that scrapes Instagram Posts/Stories and uses Gemini 1.5 Flash to extract price data.
- **`/server-ktor` (Kotlin):** Central backend managing the business logic, FIFO inventory, and user data.
- **`/compose-app` (KMP):** Multiplatform frontend (Android, iOS, Web) built with Compose.

## 🛠️ Tech Stack

- **AI:** Google Gemini 1.5 Flash (Vision).
- **Automation:** Playwright (Headless Browser).
- **Backend:** Python 3.11+, FastAPI, Kotlin, Ktor.
- **Database:** PostgreSQL (Supabase).
- **Infra:** Docker & Oracle Cloud.

## 🚦 Getting Started

1. Clone the repo: `git clone <your-repo-url>`
2. Follow individual setup guides in each subdirectory.