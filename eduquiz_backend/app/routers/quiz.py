# Example: Quiz router (full logic omitted for brevity)
from fastapi import APIRouter

router = APIRouter()

@router.get("/quizzes")
def get_quizzes():
    return ["Quiz 1", "Quiz 2"]
# Other endpoints omitted for brevity.