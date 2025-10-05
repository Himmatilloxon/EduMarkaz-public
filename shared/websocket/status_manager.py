import logging
from uuid import UUID

from shared.core.redis import redis_client

logger = logging.getLogger(__name__)

class RedisOnlineStatusManager:
    ONLINE_KEY_TEMPLATE = "user:{user_id}:online"
    ONLINE_TTL_SECONDS = 60  # seconds

    @classmethod
    async def mark_online(cls, user_id: UUID):
        key = cls.ONLINE_KEY_TEMPLATE.format(user_id=user_id)
        try:
            await redis_client.set(key, "1", ex=cls.ONLINE_TTL_SECONDS)
            logger.info(f"[REDIS] Marked user {user_id} as online")
        except Exception as e:
            logger.error(f"[REDIS] Failed to mark user {user_id} as online: {e}")

    @classmethod
    async def refresh_online(cls, user_id: UUID):
        key = cls.ONLINE_KEY_TEMPLATE.format(user_id=user_id)
        await redis_client.expire(key, cls.ONLINE_TTL_SECONDS)

    @classmethod
    async def mark_offline(cls, user_id: UUID):
        key = cls.ONLINE_KEY_TEMPLATE.format(user_id=user_id)
        await redis_client.delete(key)

    @classmethod
    async def is_online(cls, user_id: UUID) -> bool:
        key = cls.ONLINE_KEY_TEMPLATE.format(user_id=user_id)
        return await redis_client.exists(key) > 0