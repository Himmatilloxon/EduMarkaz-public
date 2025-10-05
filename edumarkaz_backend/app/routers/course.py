# Example: Course router (full logic omitted for brevity)
from fastapi import APIRouter

router = APIRouter()

@router.get("/courses")
def get_courses():
    return ["Course 1", "Course 2"]
# Other endpoints omitted for brevity.
