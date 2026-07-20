"""Shared async Redis client — caching, rate limiting, and JWT refresh-token
denylist storage."""

from redis.asyncio import ConnectionPool, Redis

from app.core.config import get_settings

settings = get_settings()

_pool = ConnectionPool.from_url(settings.redis_url, decode_responses=True, max_connections=50)


def get_redis() -> Redis:
    return Redis(connection_pool=_pool)


async def check_redis_connection() -> bool:
    try:
        client = get_redis()
        return bool(await client.ping())
    except Exception:
        return False
