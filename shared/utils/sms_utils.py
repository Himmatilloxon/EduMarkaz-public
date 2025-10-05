
from bot.telegram_bot import send_code_to_user

import random

def generate_sms_code() -> str:
    """Generate a 6-digit SMS verification code."""
    return str(random.randint(100000, 999999))

USE_TELEGRAM = True  # flip this later for global rollout

# Mock function for sending SMS (replace with actual SMS gateway integration)
async def send_sms(phone_number: str, message: str):
    if USE_TELEGRAM:
        await send_code_to_user(phone_number, message)
    else:
        print(f"Sending SMS to {phone_number}: {message}")