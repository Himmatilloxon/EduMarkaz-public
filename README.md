# Edu-markaz (Public Portfolio Version)

This is a sanitized, public version of the Edu-markaz project, designed to showcase the architecture and code quality without exposing sensitive or proprietary information.

## Overview
Edu-markaz is a modular education management platform with multiple backend services, a Telegram bot, and shared infrastructure. This version demonstrates the structure, main components, and coding practices used in the real project.

## Project Structure
- **edumanage_backend/**: Core backend for education management
- **edumarkaz_backend/**: Main backend for user, course, and center management
- **eduquiz_backend/**: Quiz and assessment backend
- **bot/**: Telegram bot integration
- **shared/**: Shared utilities, models, and services
- **infra/**: Infrastructure examples (e.g., nginx config)

## How to Run (Example)
1. Copy the provided `.env.example` files in each service directory to `.env` and fill in your own values.
2. Build and run all services using Docker Compose:
   ```sh
   docker-compose -f docker-compose.example.yml up --build
   ```
3. Access the backends and bot via the exposed ports (see `docker-compose.example.yml`).

## What’s Included
- Example CRUD, router, model, and schema files (full logic omitted for brevity)
- Example configuration files (no secrets)
- Cleaned and safe for public sharing

## What’s Omitted
- All secrets, credentials, and sensitive infrastructure details
- Full business logic and proprietary algorithms
- Internal documentation and audit reports

## License
This public version is for demonstration purposes only.
