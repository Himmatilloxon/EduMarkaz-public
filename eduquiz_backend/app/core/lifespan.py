from contextlib import asynccontextmanager
from fastapi import FastAPI

from shared.core.lifespan import shared_lifespan
from eduquiz_backend.app.models.user_relationships import attach_eduquiz_relationships


@asynccontextmanager
async def eduquiz_lifespan(app: FastAPI):
    """EduQuiz-specific startup and shutdown logic."""

    # Attach backend-specific relationships dynamically
    attach_eduquiz_relationships()

    # Run shared startup tasks safely under a lock
    async with shared_lifespan(app, lock_key="eduquiz_startup_lock"):
        yield
