import logging
from fastapi import FastAPI
from shared.core.app_utils import apply_shared_middlewares, apply_shared_handlers
from eduquiz_backend.app.core.lifespan import eduquiz_lifespan
from shared.database import get_db

from eduquiz_backend.app.routers import quiz

logger = logging.getLogger(__name__)


def create_eduquiz_app(override_db=None) -> FastAPI:
    app = FastAPI(lifespan=eduquiz_lifespan)

    if override_db:
        app.dependency_overrides[get_db] = override_db

    apply_shared_middlewares(app)

    app.include_router(quiz.router)

    apply_shared_handlers(app, "EduQuiz API")
    logger.info("EduQuiz routers included")
    return app
