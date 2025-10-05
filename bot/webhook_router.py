from fastapi import APIRouter, Request
from telegram import Update
from bot.telegram_bot import get_application

router = APIRouter()

@router.post("/webhook")
async def telegram_webhook(request: Request):
    application = get_application()  # returns initialized singleton instance
    update = Update.de_json(await request.json(), application.bot)
    await application.process_update(update)
    return {"ok": True}
