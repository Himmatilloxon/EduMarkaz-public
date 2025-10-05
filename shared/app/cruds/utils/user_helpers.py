from sqlalchemy.ext.asyncio import AsyncSession

from shared.enums import UserType
from shared.app.models.auth.users import User
from shared.app.schemas.auth.users import UserOutwithImage
from shared.defaults import default_profile_image


async def user_short_response(user: User, db: AsyncSession) -> UserOutwithImage:
    profile_image = None

    if user.user_type == UserType.education_center:
        await db.refresh(user, attribute_names=["education_centers"])
        profile_image = user.education_centers.profile_image
    elif user.user_type == UserType.teacher:
        await db.refresh(user, attribute_names=["teachers"])
        profile_image = user.teachers.profile_image
    elif user.user_type == UserType.student:
        await db.refresh(user, attribute_names=["students"])
        profile_image = user.students.profile_image
    elif user.user_type == UserType.parent:
        await db.refresh(user, attribute_names=["parents"])
        profile_image = user.parents.profile_image

    image_url = profile_image if profile_image else default_profile_image

    return UserOutwithImage(
        id=user.id,
        username=str(user.username),
        phone_number=str(user.phone_number),
        profile_image_url=image_url
    )