from fastapi import APIRouter
from shared.core.redis import redis_client

router = APIRouter(prefix="/health", tags=["Health"])

@router.get("/redis")
async def check_redis_health():
    try:
        pong = await redis_client.ping()
        return {"status": "ok", "pong": pong}
    except Exception as e:
        return {"status": "error", "message": str(e)}