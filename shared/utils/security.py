import os
from typing import Type
from uuid import UUID

from passlib.context import CryptContext
from fastapi import HTTPException, Depends
from fastapi.security import OAuth2PasswordBearer
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy import select
from jose import JWTError, jwt
from datetime import datetime, timedelta, timezone
import logging

from shared.enums import UserStatus
from shared.app.models.auth.sms_verification import SMSVerification
from shared.app.models.auth.users import User
from shared.database import get_db

# Logging
logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

pwd_context = CryptContext(schemes=["bcrypt"], deprecated="auto")

# SECRET_KEY must be set in environment. No fallback in public version.
SECRET_KEY = os.getenv("JWT_SECRET")
ALGORITHM = "HS256"
ACCESS_TOKEN_EXPIRE_HOURS = int(os.getenv("JWT_EXPIRE_HOURS", 168))

oauth2_scheme = OAuth2PasswordBearer(tokenUrl="auth/login")

def hash_password(password: str) -> str:
    return pwd_context.hash(password)

def verify_password(plain_password: str, hashed_password: str) -> bool:
    return pwd_context.verify(plain_password, hashed_password)

def create_access_token(data: dict, expires_delta: timedelta = timedelta(hours=ACCESS_TOKEN_EXPIRE_HOURS)):
    to_encode = data.copy()
    expire = datetime.now(timezone.utc) + expires_delta
    to_encode.update({"exp": int(expire.timestamp())})

    if "sub" in to_encode and not isinstance(to_encode["sub"], str):
        raise ValueError("sub must be a string UUID")

    return jwt.encode(to_encode, SECRET_KEY, algorithm=ALGORITHM)

async def get_current_user(
    token: str = Depends(oauth2_scheme),
    db: AsyncSession = Depends(get_db)
):
    if not token:
        raise HTTPException(status_code=401, detail="Token missing")

    try:
        payload = jwt.decode(token, SECRET_KEY, algorithms=[ALGORITHM])
        identifier = UUID(payload.get("sub"))
        if not identifier:
            raise HTTPException(status_code=401, detail="Invalid token")
    except (JWTError, ValueError, TypeError) as e:
        logger.warning(f"JWT error: {str(e)}")
        raise HTTPException(status_code=401, detail="Invalid authentication credentials")

    result = await db.execute(select(User).where(User.id == identifier))
    user = result.scalar_one_or_none()

    if not user:
        raise HTTPException(status_code=403, detail="User not found")

    if user.user_status != UserStatus.active:
        raise HTTPException(status_code=403, detail="Inactive or blocked user")

    return user

async def verify_sms_code(phone_number: str, sms_code: str, db: AsyncSession) -> bool:
    result = await db.execute(select(SMSVerification).where(SMSVerification.phone_number == phone_number))
    sms_record = result.scalar_one_or_none()

    if not sms_record:
        raise HTTPException(status_code=400, detail="No SMS code found for this phone number")

    if sms_record.expires_at < datetime.now(timezone.utc):
        await db.delete(sms_record)
        await db.commit()
        raise HTTPException(status_code=400, detail="SMS code has expired")

    if sms_record.verification_code != sms_code:
        raise HTTPException(status_code=400, detail="Invalid SMS code")

    await db.commit()
    return True

async def get_user_or_404(db: AsyncSession, user_id: UUID) -> Type[User]:
    result = await db.execute(select(User).where(User.id == user_id))
    user = result.scalar_one_or_none()

    if not user:
        raise HTTPException(status_code=404, detail="User not found")
    return user
