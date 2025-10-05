import logging
from fastapi import FastAPI
from shared.core.app_utils import apply_shared_middlewares, apply_shared_handlers
from edumarkaz_backend.app.core.lifespan import edumarkaz_lifespan
from shared.database import get_db

# Routers
from shared.app.routers.auth import auth, users, telegram_link
from shared.app.routers import geocode, api_key_usage
from edumarkaz_backend.app.routers import (
    course_enrollment, notification, health, chat, file, websocket,
    saved, achievement, app_version, parent, teacher, admin, follow,
    review, education_center, student, like, course, sponsored
)
from edumarkaz_backend.app.routers.billing import billing_plan, subscription, payment_application
from bot.webhook_router import router as webhook_router

logger = logging.getLogger(__name__)


def create_edumarkaz_app(override_db=None) -> FastAPI:
    app = FastAPI(lifespan=edumarkaz_lifespan)

    if override_db:
        app.dependency_overrides[get_db] = override_db

    apply_shared_middlewares(app)

    # Routers
    app.include_router(auth.router)
    app.include_router(users.router)
    app.include_router(teacher.router)
    app.include_router(parent.router)
    app.include_router(student.router)
    app.include_router(education_center.router)
    app.include_router(achievement.router)
    app.include_router(admin.router)
    app.include_router(course.router)
    app.include_router(review.router)
    app.include_router(like.router)
    app.include_router(saved.router)
    app.include_router(telegram_link.router)
    app.include_router(follow.router)
    app.include_router(sponsored.router)
    app.include_router(notification.router)
    app.include_router(chat.router)
    app.include_router(subscription.router)
    app.include_router(billing_plan.router)
    app.include_router(payment_application.router)
    app.include_router(api_key_usage.router)
    app.include_router(course_enrollment.router)
    app.include_router(app_version.router)
    app.include_router(geocode.router)
    app.include_router(file.router)
    app.include_router(webhook_router)
    app.include_router(websocket.ws_router)
    app.include_router(health.router)

    apply_shared_handlers(app, "EduMarkaz API")
    logger.info("EduMarkaz routers included")
    return app
