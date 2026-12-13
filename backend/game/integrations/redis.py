from collections.abc import AsyncIterator
from contextlib import asynccontextmanager

from redis.asyncio import Redis

from settings import Settings, get_settings


@asynccontextmanager
async def open_redis(settings: Settings | None = None) -> AsyncIterator[Redis]:
    settings = settings if settings is not None else get_settings()
    client = Redis.from_url(
        settings.redis_url,
        decode_responses=True,
        socket_connect_timeout=5,
        socket_timeout=5,
    )
    try:
        await client.ping()
        yield client
    finally:
        await client.aclose()
