# bot/config.py
import os
import datetime
from shared.utils.env_loader import load_env

load_env()

BOT_TOKEN = os.getenv("TELEGRAM_BOT_TOKEN")
BACKEND_URL = os.getenv("BACKEND_URL")

def log(msg: str):
    print(f"[{datetime.datetime.now().isoformat()}] {msg}")
