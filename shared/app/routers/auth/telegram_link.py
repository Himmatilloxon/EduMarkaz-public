from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.ext.asyncio import AsyncSession

from shared.database import get_db
from shared.app.cruds.telegram_link import store_temp_link, get_chat_id_by_phone

router = APIRouter(prefix="/telegram", tags=["Telegram"])

# If using async DB (like asyncpg), use `AsyncSession` and `await`
@router.post("/store-temp")
async def store_telegram_chat_id(phone_number: str, tg_chat_id: str, db: AsyncSession = Depends(get_db)):
    await store_temp_link(db, phone_number, tg_chat_id)  # use `await` if async
    return {"message": "Stored temporarily"}

@router.get("/get-chat-id")
async def get_telegram_chat_id(phone_number: str, db: AsyncSession = Depends(get_db)):
    chat_id = await get_chat_id_by_phone(db, phone_number)  # use `await` if async
    if not chat_id:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Telegram not linked yet.")
    return {"tg_chat_id": chat_id}
