import json
import logging
from fastapi import FastAPI, Request
from fastapi.encoders import jsonable_encoder
from fastapi.exceptions import RequestValidationError
from fastapi.middleware.cors import CORSMiddleware
from fastapi.openapi.utils import get_openapi as build_openapi
from starlette.responses import JSONResponse

logger = logging.getLogger(__name__)


def apply_shared_middlewares(app: FastAPI):
    """CORS and other middlewares common to all apps."""
    app.add_middleware(
        CORSMiddleware,
        allow_origins=["*"],   # TODO: restrict in prod
        allow_credentials=True,
        allow_methods=["*"],
        allow_headers=["*"],
    )


def apply_shared_handlers(app: FastAPI, title: str):
    """OpenAPI override + validation error handler."""
    @app.get("/openapi.json", include_in_schema=False)
    async def get_openapi():
        return build_openapi(
            title=title,
            version="1.0.0",
            description=f"{title} API",
            routes=app.routes,
        )

    @app.exception_handler(RequestValidationError)
    async def validation_exception_handler(request: Request, exc: RequestValidationError):
        logger.warning(
            f"[Validation Error] {request.method} {request.url}\n"
            f"{json.dumps(exc.errors(), indent=2)}"
        )
        return JSONResponse(
            status_code=422,
            content=jsonable_encoder({"detail": exc.errors()}),
        )
