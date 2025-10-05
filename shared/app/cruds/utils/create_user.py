import logging
from sqlalchemy.exc import IntegrityError, SQLAlchemyError
from fastapi import HTTPException
from sqlalchemy.ext.asyncio import AsyncSession

logger = logging.getLogger(__name__)


async def create_user(db: AsyncSession, model, user_data):
    """
    Generic async function to create a user in the database.

    :param db: Async SQLAlchemy session
    :param model: SQLAlchemy model (e.g., Teacher, Student, Parent)
    :param user_data: Pydantic schema containing user data
    :return: Created user instance
    """
    user = model(**user_data.model_dump())
    logger.info(f"[CREATE_USER] Creating new {model.__name__} with data: {user_data.model_dump()}")

    try:
        db.add(user)
        await db.commit()
        await db.refresh(user)
        logger.info(f"[CREATE_USER] Successfully created {model.__name__} with ID: {user.id}")
        return user

    except IntegrityError:
        await db.rollback()
        logger.warning(f"[CREATE_USER] IntegrityError: {model.__name__} with data already exists")
        raise HTTPException(
            status_code=400,
            detail=f"{model.__name__} with this data already exists"
        )

    except SQLAlchemyError as e:
        await db.rollback()
        logger.error(f"[CREATE_USER] SQLAlchemyError while creating {model.__name__}: {e}")
        raise HTTPException(
            status_code=500,
            detail="Database error: " + str(e)
        )
