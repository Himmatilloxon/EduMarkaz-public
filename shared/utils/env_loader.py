import os
from pathlib import Path
from dotenv import load_dotenv

def load_env():
    """
    Loads environment variables from .env file if present.
    If running inside Docker or production, falls back to system environment.
    """
    # locate .env relative to project root
    potential_paths = [
        Path(__file__).resolve().parents[3] / ".env",  # typical local dev
        Path("/app/.env"),  # Docker container path
    ]

    for env_path in potential_paths:
        if env_path.exists():
            load_dotenv(env_path)
            print(f"✅ Loaded environment from: {env_path}")
            break
    else:
        # nothing found — but continue gracefully
        print("⚠️ .env file not found. Using system environment variables only.")

    # simple check for critical vars
    required_vars = ["DATABASE_URL", "SECRET_KEY"]
    missing = [v for v in required_vars if not os.getenv(v)]
    if missing:
        print(f"⚠️ Warning: Missing expected env vars: {', '.join(missing)}")
