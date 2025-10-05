import logging
import uuid
from typing import Sequence

from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy.exc import SQLAlchemyError
from sqlalchemy import select, delete
from sqlalchemy.orm import selectinload

from eduquiz_backend.app.cruds.quiz import get_quiz
from eduquiz_backend.app.models.quiz_attempt import QuizAttempt
from eduquiz_backend.app.schemas.quiz_attempt import QuizAttemptCreate

logger = logging.getLogger(__name__)


# ---------- Create Attempt ----------
async def create_attempt(
    db: AsyncSession,
    quiz_id: uuid.UUID,
    attempt_in: QuizAttemptCreate,
    user_id: uuid.UUID | None = None,
) -> QuizAttempt:
    try:
        quiz = await get_quiz(db, quiz_id)
        if not quiz:
            logger.warning(f"Quiz not found: {quiz_id}")
            raise ValueError("Quiz not found")

        total_questions = len(quiz.questions)
        correct_answers_count = 0

        for question in quiz.questions:
            submitted = attempt_in.submitted_answers.get(str(question.id), [])
            if set(submitted) == set(question.correct_answers_indexes or []):
                correct_answers_count += 1

        percentage = (correct_answers_count / total_questions * 100) if total_questions else 0

        # Attempt number only for registered users
        attempt_number = 1
        if user_id:
            result = await db.execute(
                select(QuizAttempt).where(
                    QuizAttempt.quiz_id == quiz_id,
                    QuizAttempt.user_id == user_id
                )
            )
            existing_attempts = result.scalars().all()
            attempt_number = len(existing_attempts) + 1

        attempt = QuizAttempt(
            quiz_id=quiz_id,
            user_id=user_id,
            nickname=attempt_in.nickname,
            submitted_answers=attempt_in.submitted_answers,
            total_questions=total_questions,
            correct_answers_count=correct_answers_count,
            percentage=percentage,
            attempt_number=attempt_number,
        )

        db.add(attempt)
        await db.commit()
        await db.refresh(attempt)

        logger.info(
            f"Quiz attempt created: {attempt.id} (quiz={quiz_id}, user={user_id}, "
            f"score={correct_answers_count}/{total_questions}, attempt={attempt_number})"
        )
        return attempt

    except SQLAlchemyError as e:
        await db.rollback()
        logger.error(f"DB error creating attempt: {str(e)}")
        raise
    except Exception as e:
        logger.error(f"Unexpected error in create_attempt: {str(e)}")
        raise



# ---------- Get Attempt by ID ----------
async def get_attempt(db: AsyncSession, attempt_id: uuid.UUID) -> QuizAttempt | None:
    try:
        result = await db.execute(
            select(QuizAttempt)
            .options(selectinload(QuizAttempt.quiz))
            .where(QuizAttempt.id == attempt_id)
        )
        return result.scalars().first()
    except Exception as e:
        logger.error(f"Error fetching attempt {attempt_id}: {str(e)}")
        raise


# ---------- Get Attempts by User ----------
async def get_attempts_by_user(db: AsyncSession, user_id: uuid.UUID) -> Sequence[QuizAttempt]:
    try:
        result = await db.execute(
            select(QuizAttempt)
            .options(selectinload(QuizAttempt.quiz))
            .where(QuizAttempt.user_id == user_id)
            .order_by(QuizAttempt.created_at.desc())
        )
        return result.scalars().all()
    except Exception as e:
        logger.error(f"Error fetching attempts for user {user_id}: {str(e)}")
        raise


# ---------- Get Attempts for a Quiz ----------
async def get_attempts_for_quiz(db: AsyncSession, quiz_id: uuid.UUID) -> Sequence[QuizAttempt]:
    try:
        result = await db.execute(
            select(QuizAttempt)
            .options(selectinload(QuizAttempt.user))
            .where(QuizAttempt.quiz_id == quiz_id)
            .order_by(QuizAttempt.created_at.desc())
        )
        return result.scalars().all()
    except Exception as e:
        logger.error(f"Error fetching attempts for eduquiz {quiz_id}: {str(e)}")
        raise


# ---------- Delete Attempt ----------
async def delete_attempt(db: AsyncSession, attempt_id: uuid.UUID) -> bool:
    try:
        result = await db.execute(
            delete(QuizAttempt).where(QuizAttempt.id == attempt_id).returning(QuizAttempt.id)
        )
        deleted = result.scalar()
        if not deleted:
            logger.warning(f"Attempt not found for deletion: {attempt_id}")
            return False

        await db.commit()
        logger.info(f"Attempt deleted: {attempt_id}")
        return True
    except SQLAlchemyError as e:
        await db.rollback()
        logger.error(f"DB error deleting attempt {attempt_id}: {str(e)}")
        raise
    except Exception as e:
        logger.error(f"Unexpected error deleting attempt {attempt_id}: {str(e)}")
        raise
