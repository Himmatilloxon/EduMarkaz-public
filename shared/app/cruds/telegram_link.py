from sqlalchemy.ext.asyncio import AsyncSession
from shared.app.models.auth.telegram_link_temp import TelegramLinkTemp


async def store_temp_link(db: AsyncSession, phone_number: str, tg_chat_id: str):
    await TelegramLinkTemp.create(db=db, phone_number=phone_number, tg_chat_id=tg_chat_id)


async def get_chat_id_by_phone(db: AsyncSession, phone_number: str) -> str | None:
    return await TelegramLinkTemp.get_chat_id(db=db, phone_number=phone_number)
