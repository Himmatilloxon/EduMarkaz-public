# Example: Student schema (full logic omitted for brevity)
from pydantic import BaseModel

class Student(BaseModel):
    id: int
    name: str
    # Other fields omitted for brevity.
