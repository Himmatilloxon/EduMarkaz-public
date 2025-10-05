from contextlib import asynccontextmanager

from fastapi import FastAPI

from edumanage_backend.app.models.user_relationships import attach_edumanage_relationships
from shared.core.lifespan import shared_lifespan
from shared.tasks.schedular import start_shared_scheduler

from shared.app.cruds.auth import register_platform_models
from edumanage_backend.app.models.education_center import EducationCenter
from edumanage_backend.app.models.teacher import Teacher
from edumanage_backend.app.models.student import Student

register_platform_models("edumanage", {
    "education_center": EducationCenter,
    "teacher": Teacher,
    "student": Student,
})

@asynccontextmanager
async def edumanage_lifespan(app: FastAPI):
    # Attach backend-specific relationships dynamically
    attach_edumanage_relationships()

    async with shared_lifespan(
        app,
        startup_hooks=[start_shared_scheduler],
        lock_key="edumanage_startup_lock"
    ):
        yield
