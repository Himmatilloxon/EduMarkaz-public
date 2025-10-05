import uuid
from typing import Optional, Type

from sqlalchemy import func, or_, select
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy.exc import IntegrityError

from edumarkaz_backend.app.cruds.admin import delete_admin
from edumarkaz_backend.app.cruds.course_enrollment import delete_course_enrollment, get_enrollments_by_user
from edumarkaz_backend.app.cruds.education_center import delete_education_center
from edumarkaz_backend.app.cruds.parent import delete_parent
from edumarkaz_backend.app.cruds.sponsored import get_ads_created_by_user, delete_sponsored_ad
from edumarkaz_backend.app.cruds.student import delete_student
from edumarkaz_backend.app.cruds.teacher import delete_teacher
from shared.enums import UserType
from shared.app.models.auth.users import User, UserStatus
from shared.app.schemas.auth.users import UserCreate, UserUpdate
from shared.utils.security import hash_password


async def create_user(db: AsyncSession, user_data: UserCreate) -> User:
    new_user = User(
        phone_number=user_data.phone_number,
        username=user_data.username,
        password=hash_password(user_data.password),
        user_type=user_data.user_type,
        user_status=UserStatus.active,
        created_at=func.now(),
        updated_at=func.now()
    )
    db.add(new_user)
    try:
        await db.commit()
        await db.refresh(new_user)
        return new_user
    except IntegrityError as e:
        await db.rollback()
        raise e


async def update_user(db: AsyncSession, user: User, user_update: UserUpdate) -> User:
    update_data = user_update.model_dump(exclude_unset=True)
    for key, value in update_data.items():
        setattr(user, key, value)
    user.updated_at = func.now()
    await db.commit()
    await db.refresh(user)
    return user


async def soft_delete_user(db: AsyncSession, user: User) -> User:
    user.user_status = UserStatus.inactive
    user.updated_at = func.now()
    await db.commit()
    return user


async def delete_user(db: AsyncSession, user_id: uuid.UUID):
    user = await db.get(User, user_id)
    if not user:
        return False

    # Role-specific deletion
    if user.user_type == UserType.admin:
        await db.delete(delete_admin)
    elif user.user_type == UserType.education_center:
        await delete_education_center(db, user_id)
    elif user.user_type == UserType.teacher:
        await delete_teacher(db, user_id)
    elif user.user_type == UserType.student:
        await delete_student(db, user_id)
    elif user.user_type == UserType.parent:
        await delete_parent(db, user_id)

    course_enrollments = await get_enrollments_by_user(db, user_id)
    for enr in course_enrollments:
        await delete_course_enrollment(db, enr.id)

    ads = await get_ads_created_by_user(db, user_id)
    for ad in ads:
        await delete_sponsored_ad(db, ad.id)


    # Finally delete user
    await db.delete(user)
    await db.commit()
    return True



async def get_all_users(db: AsyncSession, skip: int = 0, limit: int = 10):
    result = await db.execute(select(User).offset(skip).limit(limit))
    return result.scalars().all()


async def get_user_by_id(db: AsyncSession, user_id: uuid.UUID) -> Optional[User]:
    result = await db.execute(select(User).filter(User.id == user_id))
    return result.scalar_one_or_none()


async def get_user_by_exact_match(db: AsyncSession, phone: str = None, username: str = None) -> Optional[User]:
    query = select(User)
    if phone:
        query = query.filter(User.phone_number == phone)
    if username:
        query = query.filter(User.username == username)
    result = await db.execute(query)
    return result.scalar_one_or_none()


async def get_user_by_partial_match(db: AsyncSession, phone: str = None, username: str = None):
    query = select(User)
    if phone:
        query = query.filter(User.phone_number.ilike(f"%{phone}%"))
    if username:
        query = query.filter(User.username.ilike(f"%{username}%"))
    result = await db.execute(query)
    return result.scalars().all()


async def get_filtered_users(
    db: AsyncSession,
    skip: int = 0,
    limit: int = 10,
    search: Optional[str] = None,
    match_exact: bool = False,
    role: Optional[UserType] = None,
    user_status: Optional[UserStatus] = None
) -> list[Type[User]]:
    query = select(User).order_by(User.created_at.desc())

    if search:
        if match_exact:
            query = query.filter(or_(
                User.username == search,
                User.phone_number == search
            ))
        else:
            query = query.filter(or_(
                User.username.ilike(f"%{search}%"),
                User.phone_number.ilike(f"%{search}%")
            ))

    if role:
        query = query.filter(User.user_type == role)

    if user_status:
        query = query.filter(User.user_status == user_status)

    result = await db.execute(query.offset(skip).limit(limit))
    return result.scalars().all()


async def search_user_suggestions(
    db: AsyncSession,
    search: str,
    user_type: Optional[UserType] = None,
    limit: int = 5
) -> list[User]:
    query = select(User).filter(
        or_(
            User.username.ilike(f"%{search}%"),
            User.phone_number.ilike(f"%{search}%")
        )
    )

    if user_type:
        query = query.filter(User.user_type == user_type)

    query = query.order_by(User.created_at.desc()).limit(limit)
    result = await db.execute(query)
    return result.scalars().all()


async def change_user_status(db: AsyncSession, user: User, status: UserStatus) -> User:
    user.user_status = status
    user.updated_at = func.now()
    await db.commit()
    await db.refresh(user)
    return user


async def get_users_statistics(db: AsyncSession):
    # Total users
    total_users_query = await db.execute(select(func.count()).select_from(User))
    total_users = total_users_query.scalar_one()

    # Per user_type total
    type_totals_query = await db.execute(
        select(User.user_type, func.count(User.id)).group_by(User.user_type)
    )
    type_totals = {user_type.value: count for user_type, count in type_totals_query.all()}

    # Per (user_type, user_status)
    grouped_query = await db.execute(
        select(User.user_type, User.user_status, func.count(User.id))
        .group_by(User.user_type, User.user_status)
    )

    # Build nested stats
    by_user_type = {}
    for user_type in UserType:
        user_type_str = user_type.value
        by_user_type[user_type_str] = {
            "total": type_totals.get(user_type_str, 0),
            "status_counts": {
                status.value: 0 for status in UserStatus
            }
        }

    for user_type, user_status, count in grouped_query.all():
        user_type_str = user_type.value
        status_str = user_status.value
        by_user_type[user_type_str]["status_counts"][status_str] = count

    return {
        "total_users": total_users,
        "by_user_type": by_user_type
    }