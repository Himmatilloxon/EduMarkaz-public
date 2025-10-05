import httpx

from bot.config import log, BACKEND_URL

async def save_phone_and_chat_id_to_backend(phone_number: str, chat_id: str) -> bool:
    try:
        async with httpx.AsyncClient(timeout=10.0, follow_redirects=True) as client:
            resp = await client.post(
                f"{BACKEND_URL}/telegram/store-temp",
                params={"phone_number": phone_number, "tg_chat_id": chat_id}
            )
            log(f"🌐 POST /telegram/store-temp returned {resp.status_code}")
            return resp.status_code == 200
    except Exception as e:
        log(f"⚠️ Error saving phone+chat_id: {e}")
        return False