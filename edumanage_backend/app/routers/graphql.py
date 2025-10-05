from fastapi import APIRouter, Depends, Request
from sqlalchemy.ext.asyncio import AsyncSession
from strawberry.fastapi import GraphQLRouter

from shared.database import get_db
from edumanage_backend.app.main_schema import schema
from shared.utils.security import get_current_user

# Create FastAPI router (no prefix so path is exactly /graphql/edumanage)
router = APIRouter(tags=["EduManage GraphQL"])


async def get_context(
    db: AsyncSession = Depends(get_db),
    request: Request = None
):
    try:
        # Try to resolve user if the Authorization header exists
        current_user = await get_current_user(request)
    except Exception:
        current_user = None  # allow unauthenticated

    return {"db": db, "current_user": current_user}


# Create the GraphQL router
graphql_app = GraphQLRouter(
    schema=schema,
    context_getter=get_context,
    path="/graphql/edumanage",
)

# Add the GraphQL app to the router
router.include_router(graphql_app)


@router.get("/health")
async def health_check():
    """Health check endpoint for EduManage"""
    return {"status": "healthy", "module": "edumanage"}
