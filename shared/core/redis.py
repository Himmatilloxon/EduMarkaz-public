import redis.asyncio as redis
from decouple import config

REDIS_URL = config("REDIS_URL", default="redis://localhost:6379/0")
redis_client = redis.from_url(REDIS_URL, db=0, decode_responses=True)
