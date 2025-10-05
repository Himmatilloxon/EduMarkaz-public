import logging
import uuid
from typing import Sequence

from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy import select
from sqlalchemy.exc import SQLAlchemyError

from eduquiz_backend.app.models.question import Question
from eduquiz_backend.app.models.quiz import Quiz
from eduquiz_backend.app.schemas.quiz import QuizCreate

logger = logging.getLogger(__name__)


# ---------- Quiz ----------
async def create_quiz(db: AsyncSession, quiz_in: QuizCreate, owner_id: uuid.UUID) -> Quiz:
    try:
        quiz = Quiz(
            title=quiz_in.title,
            course_id=quiz_in.course_id,
            timer_minutes=quiz_in.timer_minutes,
            terminate_after_timer=quiz_in.terminate_after_timer,
            show_correct_answers_after_submission=quiz_in.show_correct_answers_after_submission,
            front_image=quiz_in.front_image,
            multi_attempt=quiz_in.multi_attempt,
            owner_id=owner_id,
        )

        for q in quiz_in.questions:
            question = Question(
                text=q.text,
                options=q.options,
                correct_answers_indexes=q.correct_answers_indexes,
            )
            quiz.questions.append(question)

        db.add(quiz)
        await db.commit()
        await db.refresh(quiz)

        logger.info(f"Quiz created: {quiz.id} by user {owner_id}")
        return quiz

    except SQLAlchemyError as e:
        await db.rollback()
        logger.error(f"Error creating quiz: {str(e)}")
        raise


async def get_quiz(db: AsyncSession, quiz_id: uuid.UUID) -> Quiz | None:
    result = await db.execute(select(Quiz).where(Quiz.id == quiz_id))
    return result.scalar_one_or_none()


async def list_quizzes(db: AsyncSession, owner_id: uuid.UUID) -> Sequence[Quiz]:
    result = await db.execute(select(Quiz).where(Quiz.owner_id == owner_id))
    return result.scalars().all()

# ---------- Update ----------
async def update_quiz(db: AsyncSession, quiz_id: uuid.UUID, quiz_in: QuizCreate, owner_id: uuid.UUID) -> Quiz | None:
    try:
        quiz = await get_quiz(db, quiz_id)
        if not quiz:
            logger.warning(f"Quiz {quiz_id} not found for update")
            return None

        if quiz.owner_id != owner_id:
            logger.warning(f"Unauthorized update attempt: quiz {quiz_id} by user {owner_id}")
            return None

        quiz.title = quiz_in.title
        quiz.course_id = quiz_in.course_id
        quiz.timer_minutes = quiz_in.timer_minutes
        quiz.terminate_after_timer = quiz_in.terminate_after_timer
        quiz.show_correct_answers_after_submission = quiz_in.show_correct_answers_after_submission
        quiz.front_image = quiz_in.front_image
        quiz.multi_attempt = quiz_in.multi_attempt

        # replace questions
        quiz.questions.clear()
        for q in quiz_in.questions:
            question = Question(
                text=q.text,
                options=q.options,
                correct_answers_indexes=q.correct_answers_indexes,
            )
            quiz.questions.append(question)

        await db.commit()
        await db.refresh(quiz)

        logger.info(f"Quiz updated: {quiz.id} by user {owner_id}")
        return quiz

    except SQLAlchemyError as e:
        await db.rollback()
        logger.error(f"Error updating quiz {quiz_id}: {str(e)}")
        raise


# ---------- Delete ----------
async def delete_quiz(db: AsyncSession, quiz_id: uuid.UUID, owner_id: uuid.UUID) -> bool:
    try:
        quiz = await get_quiz(db, quiz_id)
        if not quiz:
            logger.warning(f"Quiz {quiz_id} not found for delete")
            return False

        if quiz.owner_id != owner_id:
            logger.warning(f"Unauthorized delete attempt: quiz {quiz_id} by user {owner_id}")
            return False

        await db.delete(quiz)
        await db.commit()

        logger.info(f"Quiz deleted: {quiz_id} by user {owner_id}")
        return True

    except SQLAlchemyError as e:
        await db.rollback()
        logger.error(f"Error deleting quiz {quiz_id}: {str(e)}")
        raise