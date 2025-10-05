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


@router.post("/check-username")
async def check_username_availability(username: str, db: AsyncSession = Depends(get_db)):
    logger.info(f"Checking availability for username: {username}")
    result = await crud_auth.is_username_taken(db, username)
    if result:
        logger.warning(f"Username already taken: {username}")
        raise HTTPException(status_code=409, detail="Username already taken")
    logger.info(f"Username available: {username}")
    return {"available": True}


@router.post("/validate-code")
async def validate_sms_code(request: ValidateCodeRequest, db: AsyncSession = Depends(get_db)):
    logger.info(f"Validating code for phone number: {request.phone_number}")
    valid = await crud_auth.validate_code(db, request.phone_number, request.verification_code)
    if not valid:
        raise HTTPException(status_code=400, detail="Invalid or expired code")
    return {"message": "Code is valid"}


@router.post("/register", response_model=UserResponse)
async def register_user_endpoint(request: VerifyCodeRequest, db: AsyncSession = Depends(get_db)):
    logger.info(f"📥 Registration request received for phone: {request.phone_number}, username: {request.username}, type: {request.user_type}")

    # 🔐 Check OTP first
    valid = await crud_auth.validate_code(db, request.phone_number, request.verification_code)
    if not valid:
        logger.warning(f"Invalid or expired code for phone {request.phone_number}")
        raise HTTPException(status_code=400, detail="Invalid or expired verification code")

    user, error = await crud_auth.create_user_with_role(
        db, request.phone_number, request.username, request.password, request.user_type, "edumarkaz"
    )

    if error:
        logger.error(f"Registration failed for {request.phone_number}: {error}")
        raise HTTPException(status_code=400, detail=error)

    token = crud_auth.generate_token(user)
    logger.info(f"User registered successfully: {user.username} ({user.id})")

    return UserResponse(
        id=user.id,
        phone_number=user.phone_number,
        username=user.username,
        user_type=user.user_type,
        user_status=user.user_status,
        created_at=user.created_at,
        access_token=token,
        token_type="bearer"
    )


@router.post("/login")
async def login_user_endpoint(request: LoginRequest, db: AsyncSession = Depends(get_db)):
    logger.info(f"Login attempt with identifier: {request.identifier}")
    user = await crud_auth.authenticate_user(db, request.identifier, request.password)
    if not user:
        logger.warning(f"Login failed for identifier: {request.identifier}")
        raise HTTPException(status_code=400, detail="Invalid username/phone number or password")

    token = crud_auth.generate_token(user)

    info = {
        "access_token": token,
        "token_type": "bearer",
        "user_id": str(user.id),
        "phone_number" : user.phone_number,
        "username" : user.username,
        "user_type": user.user_type.value if hasattr(user.user_type, "value") else user.user_type,
        "created_at": user.created_at
    }

    logger.info(f'User logged in: {info}')

    return info
