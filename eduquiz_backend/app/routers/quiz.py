import uuid
import logging
from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.ext.asyncio import AsyncSession

from shared.database import get_db
from shared.app.models.auth.users import User
from eduquiz_backend.app.schemas.quiz import QuizRead, QuizCreate
from eduquiz_backend.app.schemas.quiz_attempt import QuizAttemptRead, QuizAttemptCreate
from shared.utils.security import get_current_user
from eduquiz_backend.app.cruds import quiz as quiz_crud
from eduquiz_backend.app.cruds import quiz_attempt as quiz_attempt_crud

router = APIRouter(prefix="/eduquiz", tags=["eduquiz"])
logger = logging.getLogger(__name__)


@router.post("/", response_model=QuizRead, status_code=status.HTTP_201_CREATED)
async def create_quiz(
    quiz_in: QuizCreate,
    db: AsyncSession = Depends(get_db),
    current_user: User = Depends(get_current_user),
):
    quiz = await quiz_crud.create_quiz(db, quiz_in, owner_id=current_user.id)
    return quiz


# ---------- Get Quiz ----------
@router.get("/{quiz_id}", response_model=QuizRead)
async def get_quiz(
    quiz_id: uuid.UUID,
    db: AsyncSession = Depends(get_db),
    current_user: User = Depends(get_current_user),
):
    quiz = await quiz_crud.get_quiz(db, quiz_id)
    if not quiz:
        logger.warning(f"Quiz {quiz_id} not found (user {current_user.id})")
        raise HTTPException(status_code=404, detail="Quiz not found")
    return quiz


# ---------- List Quizzes ----------
@router.get("/", response_model=list[QuizRead])
async def list_quizzes(
    db: AsyncSession = Depends(get_db),
    current_user: User = Depends(get_current_user),
):
    quizzes = await quiz_crud.list_quizzes(db, current_user.id)
    return quizzes

# ---------- Update Quiz ----------
@router.put("/{quiz_id}", response_model=QuizRead)
async def update_quiz_endpoint(
    quiz_id: uuid.UUID,
    quiz_in: QuizCreate,
    db: AsyncSession = Depends(get_db),
    current_user: User = Depends(get_current_user),
):
    quiz = await quiz_crud.get_quiz(db, quiz_id)
    if not quiz:
        logger.warning(f"Quiz {quiz_id} not found (user {current_user.id})")

    if current_user.id != quiz.owner_id:
        raise HTTPException(status_code=403, detail="You are not the owner")

    quiz = await quiz_crud.update_quiz(db, quiz_id, quiz_in, current_user.id)

    if not quiz:
        logger.warning(f"Quiz {quiz_id} not found or unauthorized update by {current_user.id}")
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Quiz not found or you don't have permission to update it",
        )

    return quiz


# ---------- Delete Quiz ----------
@router.delete("/{quiz_id}", response_model=dict)
async def delete_quiz_endpoint(
    quiz_id: uuid.UUID,
    db: AsyncSession = Depends(get_db),
    current_user: User = Depends(get_current_user),
):
    quiz = await quiz_crud.get_quiz(db, quiz_id)
    if not quiz:
        raise HTTPException(status_code=404, detail="Quiz not found")

    if current_user.id != quiz.owner_id:
        raise HTTPException(status_code=403, detail="You are not the owner")

    success = await quiz_crud.delete_quiz(db, quiz_id, current_user.id)

    if not success:
        logger.warning(f"Quiz {quiz_id} not found or unauthorized delete by {current_user.id}")
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Quiz not found or you don't have permission to delete it",
        )

    return {"message": f"Quiz {quiz_id} deleted successfully"}


# ---------- Submit Attempt ----------
@router.post("/{quiz_id}/attempts", response_model=QuizAttemptRead, status_code=status.HTTP_201_CREATED)
async def submit_attempt(
    quiz_id: uuid.UUID,
    attempt_in: QuizAttemptCreate,
    db: AsyncSession = Depends(get_db),
    current_user: User = Depends(get_current_user),
):
    try:
        attempt = await quiz_attempt_crud.create_attempt(db, quiz_id, current_user.id, attempt_in)
        return attempt
    except ValueError as e:
        logger.warning(f"User {current_user.id} tried attempt on missing eduquiz {quiz_id}")
        raise HTTPException(status_code=404, detail=str(e))
    except Exception as e:
        logger.error(f"Error submitting attempt for eduquiz {quiz_id}: {str(e)}")
        raise HTTPException(status_code=500, detail="Error submitting attempt")


# ---------- Get Attempt ----------
@router.get("/attempts/{attempt_id}", response_model=QuizAttemptRead)
async def get_attempt(
    attempt_id: uuid.UUID,
    db: AsyncSession = Depends(get_db),
    current_user: User = Depends(get_current_user),
):
    attempt = await quiz_attempt_crud.get_attempt(db, attempt_id)
    if not attempt:
        logger.warning(f"Attempt {attempt_id} not found (user {current_user.id})")
        raise HTTPException(status_code=404, detail="Attempt not found")

    # security check: only owner or eduquiz owner can view
    if attempt.user_id != current_user.id and attempt.quiz.owner_id != current_user.id:
        logger.warning(f"Unauthorized access attempt {attempt_id} by {current_user.id}")
        raise HTTPException(status_code=403, detail="Not authorized")

    return attempt


# ---------- List Attempts (by user) ----------
@router.get("/me/attempts", response_model=list[QuizAttemptRead])
async def list_my_attempts(
    db: AsyncSession = Depends(get_db),
    current_user: User = Depends(get_current_user),
):
    return await quiz_attempt_crud.get_attempts_by_user(db, current_user.id)


# ---------- List Attempts for a Quiz ----------
@router.get("/{quiz_id}/attempts", response_model=list[QuizAttemptRead])
async def list_attempts_for_quiz(
    quiz_id: uuid.UUID,
    db: AsyncSession = Depends(get_db),
    current_user: User = Depends(get_current_user),
):
    quiz = await quiz_crud.get_quiz(db, quiz_id)
    if not quiz:
        raise HTTPException(status_code=404, detail="Quiz not found")

    # Only quiz owner (teacher/center) can see all attempts
    if quiz.owner_id != current_user.id:
        raise HTTPException(status_code=403, detail="You are not the owner of this quiz")

    attempts = await quiz_attempt_crud.get_attempts_for_quiz(db, quiz_id)
    return attempts


# ---------- Delete Attempt ----------
@router.delete("/attempts/{attempt_id}", status_code=status.HTTP_204_NO_CONTENT)
async def delete_attempt(
    attempt_id: uuid.UUID,
    db: AsyncSession = Depends(get_db),
    current_user: User = Depends(get_current_user),
):
    attempt = await quiz_attempt_crud.get_attempt(db, attempt_id)
    if not attempt:
        logger.warning(f"Attempt {attempt_id} not found for delete (user {current_user.id})")
        raise HTTPException(status_code=404, detail="Attempt not found")

    if attempt.user_id != current_user.id:
        logger.warning(f"Unauthorized attempt delete {attempt_id} by {current_user.id}")
        raise HTTPException(status_code=403, detail="Not authorized")

    success = await quiz_attempt_crud.delete_attempt(db, attempt_id)
    if not success:
        raise HTTPException(status_code=404, detail="Attempt not found")

    return None