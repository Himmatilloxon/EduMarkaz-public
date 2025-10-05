import logging
from fastapi import FastAPI
from shared.core.app_utils import apply_shared_middlewares, apply_shared_handlers
from edumanage_backend.app.core.lifespan import edumanage_lifespan
from shared.database import get_db

from shared.app.routers.auth import auth, users, telegram_link
from shared.app.routers import geocode, api_key_usage
from edumanage_backend.app.routers import graphql

logger = logging.getLogger(__name__)


def create_edumanage_app(override_db=None) -> FastAPI:
    app = FastAPI(lifespan=edumanage_lifespan)

    if override_db:
        app.dependency_overrides[get_db] = override_db

    apply_shared_middlewares(app)

    # Routers
    app.include_router(auth.router)
    app.include_router(users.router)
    app.include_router(telegram_link.router)
    app.include_router(api_key_usage.router)
    app.include_router(geocode.router)
    app.include_router(graphql.router)

    apply_shared_handlers(app, "EduManage API")
    logger.info("EduManage routers included")
    return app
