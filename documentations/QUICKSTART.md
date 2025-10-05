# Quickstart Guide

## 1. Clone the Repository
```
git clone <your-public-repo-url>
cd Edu-markaz
```

## 2. Prepare Environment Variables
- Copy each `.env.example` to `.env` in the corresponding service directory
- Fill in your own values as needed

## 3. Build and Run with Docker Compose
```
docker-compose -f docker-compose.example.yml up --build
```

## 4. Access the Services
- Backends: See ports in `docker-compose.example.yml`
- Telegram bot: Configure your bot token in `bot/.env`

## 5. Stopping Services
```
docker-compose down
```

---

For more details, see `README.md` and `ARCHITECTURE.md`.
