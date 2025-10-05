from datetime import datetime, timedelta, timezone
from typing import Optional
from sqlalchemy import DateTime, String, func, select, delete
from sqlalchemy.orm import Mapped, mapped_column
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy.exc import IntegrityError
from fastapi import HTTPException, status

from shared.utils.phone_utils import format_phone_number
from shared.database import Base


class SMSVerification(Base):
    __tablename__ = "sms_verification"
    __table_args__ = {"schema": "auth_app"}

    phone_number: Mapped[str] = mapped_column(String, primary_key=True, index=True)
    verification_code: Mapped[str] = mapped_column(String, nullable=False)
    expires_at: Mapped[datetime] = mapped_column(DateTime(timezone=True), nullable=False, server_default=func.now())

    @staticmethod
    async def delete_expired(db: AsyncSession):
        await db.execute(
            delete(SMSVerification).where(SMSVerification.expires_at < datetime.now(timezone.utc))
        )
        await db.commit()

    @staticmethod
    async def create(phone_number: str, verification_code: str, db: AsyncSession) -> "SMSVerification":
        formatted_phone = format_phone_number(phone_number, None)

        await SMSVerification.delete_expired(db)

        expires_at = datetime.now(timezone.utc) + timedelta(minutes=5)
        sms_record = SMSVerification(
            phone_number=formatted_phone,
            verification_code=verification_code,
            expires_at=expires_at
        )

        try:
            result = await db.execute(
                select(SMSVerification).where(SMSVerification.phone_number == formatted_phone)
            )
            existing: Optional[SMSVerification] = result.scalars().first()

            if existing:
                await db.delete(existing)
                await db.commit()

            db.add(sms_record)
            await db.commit()
            await db.refresh(sms_record)
            return sms_record

        except IntegrityError:
            await db.rollback()
            raise HTTPException(
                status_code=status.HTTP_409_CONFLICT,
                detail=f"Phone number {phone_number} already has an active verification code."
            )
