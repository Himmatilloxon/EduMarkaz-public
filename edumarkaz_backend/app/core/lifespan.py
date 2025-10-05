from contextlib import asynccontextmanager

from fastapi import FastAPI

from edumarkaz_backend.app.models.user_relationships import attach_edumarkaz_relationships
from edumarkaz_backend.app.tasks.schedular import start_edumarkaz_scheduler
from shared.core.lifespan import shared_lifespan
from shared.tasks.schedular import start_shared_scheduler

from shared.app.cruds.auth import register_platform_models
from edumarkaz_backend.app.models.education_center import EducationCenter
from edumarkaz_backend.app.models.teacher import Teacher
from edumarkaz_backend.app.models.parent import Parent
from edumarkaz_backend.app.models.student import Student

register_platform_models("edumarkaz", {
    "education_center": EducationCenter,
    "teacher": Teacher,
    "parent": Parent,
    "student": Student,
})


@asynccontextmanager
async def edumarkaz_lifespan(app: FastAPI):
    # Attach backend-specific relationships dynamically
    attach_edumarkaz_relationships()

    async with shared_lifespan(
        app,
        startup_hooks=[start_shared_scheduler, start_edumarkaz_scheduler],
        lock_key="edumarkaz_startup_lock"
    ):
        yield
