# Example: Quiz schema (full logic omitted for brevity)
from pydantic import BaseModel

class Quiz(BaseModel):
    id: int
    title: str
    # Other fields omitted for brevity.