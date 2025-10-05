from datetime import datetime, timedelta, timezone
from typing import Optional

from sqlalchemy import String, DateTime, delete
from sqlalchemy.orm import Mapped, mapped_column
from sqlalchemy.ext.asyncio import AsyncSession

from shared.database import Base
from shared.utils.phone_utils import format_phone_number


class TelegramLinkTemp(Base):
    __tablename__ = "telegram_link_temp"
    __table_args__ = {"schema": "auth_app"}

    phone_number: Mapped[str] = mapped_column(String, primary_key=True, index=True)
    tg_chat_id: Mapped[str] = mapped_column(String, nullable=False)
    expires_at: Mapped[datetime] = mapped_column(DateTime(timezone=True), nullable=False)

    @staticmethod
    async def delete_expired(db: AsyncSession) -> None:
        """Delete expired Telegram link records"""
        stmt = delete(TelegramLinkTemp).where(TelegramLinkTemp.expires_at < datetime.now(timezone.utc))
        await db.execute(stmt)
        await db.commit()

    @staticmethod
    async def create(db: AsyncSession, phone_number: str, tg_chat_id: str) -> None:
        """Create or update a temporary chat ID linked to a phone number"""
        formatted_phone = format_phone_number(phone_number, None)
        await TelegramLinkTemp.delete_expired(db)

        expires_at = datetime.now() + timedelta(minutes=5)

        print(f"📥 Storing phone: {formatted_phone}, chat_id: {tg_chat_id}")

        temp = TelegramLinkTemp(
            phone_number=formatted_phone,
            tg_chat_id=tg_chat_id,
            expires_at=expires_at
        )
        await db.merge(temp)
        await db.commit()

    @staticmethod
    async def get_chat_id(db: AsyncSession, phone_number: str) -> Optional[str]:
        formatted_phone = format_phone_number(phone_number, None)
        await TelegramLinkTemp.delete_expired(db)

        print(f"🔎 Getting chat_id for phone: {formatted_phone}")

        result = await db.get(TelegramLinkTemp, formatted_phone)
        return result.tg_chat_id if result else None
