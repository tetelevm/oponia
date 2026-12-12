import logging
import os
from collections.abc import AsyncIterator
from contextlib import asynccontextmanager
from dataclasses import dataclass

import aio_pika
from aio_pika.abc import AbstractChannel, AbstractConnection
from redis.asyncio import Redis

logger = logging.getLogger(__name__)


@dataclass
class Connections:
    redis: Redis
    rabbitmq: AbstractConnection
    channel: AbstractChannel

    async def check_health(self) -> None:
        if self.rabbitmq.is_closed or self.channel.is_closed:
            raise RuntimeError("RabbitMQ connection or channel closed")
        await self.redis.ping()


@asynccontextmanager
async def open_connections() -> AsyncIterator[Connections]:
    redis = Redis.from_url(
        os.getenv("REDIS_URL", "redis://localhost:6379/0"),
        decode_responses=True,
        socket_connect_timeout=5,
        socket_timeout=5,
    )
    try:
        await redis.ping()
        logger.info("Connected to Redis")
        rabbitmq = await aio_pika.connect(
            host=os.getenv("RABBITMQ_HOST", "localhost"),
            port=int(os.getenv("RABBITMQ_PORT", "5672")),
            login=os.environ["RABBITMQ_USER"],
            password=os.environ["RABBITMQ_PASSWORD"],
            heartbeat=10,
            timeout=10,
        )
        async with rabbitmq:
            channel = await rabbitmq.channel()
            await channel.set_qos(prefetch_count=1)
            yield Connections(redis=redis, rabbitmq=rabbitmq, channel=channel)
    finally:
        await redis.aclose()
