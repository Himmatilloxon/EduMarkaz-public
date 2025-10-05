# Example: Course schema (full logic omitted for brevity)
from pydantic import BaseModel

class Course(BaseModel):
    id: int
    title: str
    # Other fields omitted for brevity.