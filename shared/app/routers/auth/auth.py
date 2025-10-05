import logging

from fastapi import APIRouter, Depends, HTTPException, BackgroundTasks
from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession

from shared.database import get_db
from shared.enums import UserStatus
from shared.app.models.auth.users import User
from shared.app.schemas.auth.sms_verification import SendSMSRequest, VerifyCodeRequest, ValidateCodeRequest
from shared.app.schemas.auth.login import LoginRequest
from shared.app.cruds import auth as crud_auth
from shared.app.schemas.auth.users import UserResponse

router = APIRouter(prefix="/auth", tags=["Authentication"])
logger = logging.getLogger(__name__)

@router.post("/send-sms")
async def send_sms_endpoint(request: SendSMSRequest, background_tasks: BackgroundTasks, db: AsyncSession = Depends(get_db)):
    logger.info(f"📥 /send-sms received for phone number: {request.phone_number}")

    # Check if phone is already taken
    existing_user = await db.execute(select(User).where(User.phone_number == request.phone_number))
    existing_user = existing_user.scalars().first()
    if existing_user and existing_user.user_status != UserStatus.inactive:
        logger.warning(f"Phone number {request.phone_number} is already registered.")
        raise HTTPException(status_code=400, detail="This phone number is already registered.")

    code, error = await crud_auth.create_sms_verification(db, request.phone_number)
    if error:
        logger.warning(f"Failed to generate SMS code for {request.phone_number}: {error}")
        raise HTTPException(status_code=400, detail=error)

    logger.debug(f"Generated verification code {code} for {request.phone_number}")
    # background_tasks.add_task(send_sms, request.phone_number, str(code))
    return {"message": "SMS verification code sent successfully"}

# Other endpoints omitted for brevity.
