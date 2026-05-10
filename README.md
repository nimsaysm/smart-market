# 🛒 Smart Market & Grocery Manager

A full-stack ecosystem to save money on groceries and eliminate food waste.

## 🏗️ Architecture

This is a **monorepo** containing three main components:

- **`/scraper-engine` (Python/FastAPI):** AI-driven engine that scrapes Instagram/Web for deals using Gemini 1.5 Flash.
- **`/server-ktor` (Kotlin):** The brain of the project, managing users, lists, and the FIFO engine.
- **`/compose-app` (KMP):** Unified UI for Android, iOS, and Web.

## 🛠️ Tech Stack

- **AI:** Google Gemini (Vision Language Model).
- **Frontend:** Compose Multiplatform.
- **Backend:** Ktor & Python.
- **Infrastructure:** Oracle Cloud (Always Free) & Docker.

## 🚦 Quick Start

1. **Scraper:** Navigate to `/scraper-engine`, setup `.env` and run with Uvicorn.
2. **App:** Open the root in IntelliJ IDEA and run the `androidApp` or `desktopApp` task.
3. **Infrastructure:** Run `docker-compose up` to spin up local DBs and services.