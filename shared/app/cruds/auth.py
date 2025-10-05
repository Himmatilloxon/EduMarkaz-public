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

# Example function only. Other CRUD/auth logic omitted for brevity.
async def is_username_taken(db: AsyncSession, username: str) -> bool:
    logger.debug(f"Checking if username is taken: {username}")
    result = await db.execute(select(User).where(User.username == username))
    taken = result.scalars().first() is not None
    if taken:
        logger.info(f"Username already taken: {username}")
    return taken
