from bot.telegram_bot import run_bot
from shared.utils.env_loader import load_env
load_env()

if __name__ == "__main__":
    run_bot()
