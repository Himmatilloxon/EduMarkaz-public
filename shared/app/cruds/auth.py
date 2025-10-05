import logging

from sqlalchemy import select, delete
from sqlalchemy.ext.asyncio import AsyncSession

from shared.app.models.auth.users import User
from shared.app.models.auth.sms_verification import SMSVerification

from shared.utils.sms_utils import generate_sms_code
from shared.utils.phone_utils import format_phone_number
from shared.utils.security import hash_password, verify_sms_code, verify_password, create_access_token
from shared.enums import UserStatus, UserType

logger = logging.getLogger(__name__)


async def create_sms_verification(db: AsyncSession, phone_number: str):
    formatted_phone = format_phone_number(phone_number, None)
    logger.debug(f"Formatted phone number: {formatted_phone}")

    # 🔐 Ensure phone is not already registered
    result = await db.execute(select(User).where(User.phone_number == formatted_phone))
    existing_user = result.scalars().first()
    if existing_user and existing_user.user_status != UserStatus.inactive:
        return None, "This phone number is already registered."

    code = generate_sms_code()
    logger.info(f"Generated SMS code for {formatted_phone}: {code}")

    sms_record = await SMSVerification.create(phone_number=formatted_phone, verification_code=code, db=db)
    db.add(sms_record)
    await db.commit()
    logger.info(f"SMS verification record created for {formatted_phone}")

    return code, None


async def is_username_taken(db: AsyncSession, username: str) -> bool:
    logger.debug(f"Checking if username is taken: {username}")
    result = await db.execute(select(User).where(User.username == username))
    taken = result.scalars().first() is not None
    if taken:
        logger.info(f"Username already taken: {username}")
    return taken


async def validate_code(db: AsyncSession, phone_number: str, verification_code: str) -> bool:
    logger.debug(f"Validating code for {phone_number}")
    formatted_phone = format_phone_number(phone_number, None)
    valid = await verify_sms_code(formatted_phone, verification_code, db)
    if valid:
        logger.info(f"Verification code for {formatted_phone} is valid")
    else:
        logger.warning(f"Invalid verification code for {formatted_phone}")
    return valid


# 🧩 Each backend will call register_platform_models() to inject its own map
PLATFORM_MODEL_MAP = {}


def register_platform_models(platform: str, model_map: dict):
    """Register backend-specific models dynamically."""
    PLATFORM_MODEL_MAP[platform] = model_map
    logger.info(f"Registered model map for platform: {platform}")


async def create_user_with_role(
    db: AsyncSession,
    phone_number: str,
    username: str,
    password: str,
    user_type: str,
    platform: str = "edumarkaz",
    is_local: bool = False,
):
    logger.info(f"Creating user username={username}, type={user_type}, platform={platform}")
    normalized = {
        "education_center": "education_center",
        "educationCenter": "education_center",
        "teacher": "teacher",
        "eduTeacher": "teacher",
        "student": "student",
        "parent": "parent",
    }.get(user_type)

    if not normalized:
        return None, "Invalid role"

    user = User(
        phone_number=phone_number,
        username=username,
        password=hash_password(password),
        user_status=UserStatus.active,
        user_type=UserType(normalized),
        is_local=is_local,
    )
    db.add(user)
    await db.commit()
    await db.refresh(user)

    # dynamically find model class
    platform_map = PLATFORM_MODEL_MAP.get(platform)
    if not platform_map:
        return None, f"Unsupported platform: {platform}"

    model_class = platform_map.get(normalized)
    if not model_class:
        return None, f"No model found for role '{normalized}' on platform '{platform}'"

    model = model_class()
    model.id = user.id
    if platform == "edumanage" and normalized != "education_center":
        model.is_local = is_local

    db.add(model)
    await db.commit()

    await db.execute(delete(SMSVerification).where(SMSVerification.phone_number == phone_number))
    await db.commit()

    return user, None


async def authenticate_user(db: AsyncSession, identifier: str, password: str):
    logger.debug(f"Authenticating user by identifier: {identifier}")

    # Try to detect if identifier is a phone number
    user = None
    if identifier.startswith("+998") or identifier.replace("-", "").isdigit():
        try:
            phone = format_phone_number(identifier, None)
            result = await db.execute(select(User).where(User.phone_number == phone))
            user = result.scalars().first()
        except Exception as e:
            logger.debug(f"Identifier not a valid phone: {identifier} ({e})")

    # If not found by phone → check username
    if not user:
        result = await db.execute(select(User).where(User.username == identifier))
        user = result.scalars().first()

    if not user:
        logger.warning(f"User not found with identifier: {identifier}")
        return None

    if not verify_password(password, str(user.password)):
        logger.warning(f"Incorrect password for user ID={user.id}")
        return None

    if user.user_status != UserStatus.active:
        logger.warning("User is inactive or blocked")
        return None

    logger.info(f"User authenticated successfully: {user.id}")
    return user


def generate_token(user: User):
    logger.info(f"Generating token for user ID={user.id}, role={user.user_type}")
    return create_access_token({"sub": str(user.id), "role": user.user_type})
