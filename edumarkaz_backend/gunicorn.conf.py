import os
import multiprocessing

# Default to 1 worker (safe for free dev servers like Render)
workers = int(os.getenv("WORKERS", 1 if os.getenv("ENV") == "dev" else multiprocessing.cpu_count() * 2 + 1))

worker_class = "uvicorn.workers.UvicornWorker"
bind = f"0.0.0.0:{os.getenv('PORT', '8000')}"  # Render sometimes injects $PORT
loglevel = os.getenv("LOG_LEVEL", "info")
