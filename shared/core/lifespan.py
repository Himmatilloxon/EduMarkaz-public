import asyncio
import logging
import os
import uuid
from contextlib import asynccontextmanager
from typing import Optional, Callable, List

from fastapi import FastAPI
import redis.asyncio as redis

from shared.core.redis import REDIS_URL
from bot.telegram_bot import get_application, set_application

logger = logging.getLogger(__name__)

# --- Redis lock globals ---
LOCK_TTL_SECONDS = 30           # lock lifetime
LOCK_REFRESH_INTERVAL = 10      # how often to refresh
LOCK_OWNER_ID = str(uuid.uuid4())

# Runtime state (per process)
is_lock_owner = False
_refresh_task: Optional[asyncio.Task] = None

# Redis client
redis_client = redis.from_url(REDIS_URL, decode_responses=True)


async def try_set_lock(lock_key: str) -> bool:
    """Try to acquire a Redis lock. Returns True if acquired."""
    try:
        return await redis_client.set(lock_key, LOCK_OWNER_ID, nx=True, ex=LOCK_TTL_SECONDS)
    except Exception as e:
        logger.error(f"Failed to set lock {lock_key}: {e}")
        return False


async def refresh_lock_loop(lock_key: str):
    """Keep Redis lock alive while we are the owner."""
    global is_lock_owner
    backoff_base = 1.0
    max_backoff = 30.0

    try:
        while is_lock_owner:
            try:
                current = await redis_client.get(lock_key)
                if current == LOCK_OWNER_ID:
                    await redis_client.expire(lock_key, LOCK_TTL_SECONDS)
                    logger.debug(f"🔄 Refreshed lock TTL for {lock_key}")
                    backoff_base = 1.0
                elif current is None:
                    logger.warning(f"⚠️ Lock {lock_key} missing, trying to re-acquire")
                    acquired = await try_set_lock(lock_key)
                    if acquired:
                        logger.info(f"✅ Re-acquired lock {lock_key}")
                        is_lock_owner = True
                    else:
                        is_lock_owner = False
                        break
                else:
                    logger.warning(f"⚠️ Lost ownership of lock {lock_key}")
                    is_lock_owner = False
                    break

                await asyncio.sleep(LOCK_REFRESH_INTERVAL)

            except asyncio.CancelledError:
                raise
            except Exception as e:
                logger.error(f"❌ Error refreshing lock {lock_key}: {e}")
                backoff = min(max_backoff, backoff_base)
                await asyncio.sleep(backoff)
                backoff_base = min(backoff_base * 2, max_backoff)

                try:
                    await redis_client.ping()
                    logger.info("🔁 Reconnected to Redis")
                except Exception:
                    pass
    finally:
        logger.debug(f"Exiting refresh loop for {lock_key}")


@asynccontextmanager
async def shared_lifespan(
    app: FastAPI,
    startup_hooks: Optional[List[Callable]] = None,
    lock_key: str = "app_startup_lock"
):
    """
    Shared lifespan:
      - Initializes Telegram bot
      - Sets webhook
      - Acquires Redis lock (per-app with lock_key)
      - Runs startup hooks (e.g. schedulers)
      - Handles graceful shutdown
    """
    global is_lock_owner, _refresh_task

    # --- Telegram bot init ---
    telegram_app = get_application()
    await telegram_app.initialize()
    set_application(telegram_app)

    webhook_url = os.getenv("BACKEND_URL")
    if webhook_url:
        try:
            await telegram_app.bot.set_webhook(url=f"{webhook_url}/webhook")
            logger.info(f"✅ Telegram webhook set to {webhook_url}/webhook")
        except Exception as e:
            logger.error(f"❌ Failed to set Telegram webhook: {e}")

    # --- Try to acquire lock ---
    try:
        acquired = await try_set_lock(lock_key)
        if acquired:
            is_lock_owner = True
            logger.info(f"✅ Lock acquired: {lock_key}")

            # Run extra startup hooks (e.g., schedulers)
            if startup_hooks:
                for hook in startup_hooks:
                    try:
                        hook(app)
                        logger.info(f"▶️ Startup hook {hook.__name__} executed for {lock_key}")
                    except Exception as e:
                        logger.exception(f"❌ Startup hook {hook.__name__} failed: {e}")

            _refresh_task = asyncio.create_task(refresh_lock_loop(lock_key))
        else:
            logger.info(f"⏩ Another worker already ran startup tasks for {lock_key}. Skipping.")
            is_lock_owner = False

    except Exception as e:
        logger.exception(f"❌ Failed acquiring lock {lock_key}: {e}")
        is_lock_owner = False

    # --- Yield control to FastAPI ---
    try:
        yield
    finally:
        # --- Shutdown sequence ---
        if is_lock_owner:
            logger.info(f"🛑 Releasing resources for {lock_key}")

            if _refresh_task:
                _refresh_task.cancel()
                try:
                    await _refresh_task
                except Exception:
                    pass

            release_script = """
            if redis.call("get", KEYS[1]) == ARGV[1] then
                return redis.call("del", KEYS[1])
            else
                return 0
            end
            """
            try:
                await redis_client.eval(release_script, keys=[lock_key], args=[LOCK_OWNER_ID])
                logger.info(f"🔓 Lock released: {lock_key}")
            except Exception as e:
                logger.error(f"❌ Failed to release lock {lock_key}: {e}")

        # Shutdown Telegram bot
        try:
            await telegram_app.shutdown()
        except Exception as e:
            logger.error(f"❌ Error shutting down telegram app: {e}")
