from collections.abc import AsyncIterator, Awaitable, Callable
from contextlib import asynccontextmanager
from uuid import uuid4

import aio_pika
from aio_pika import DeliveryMode, Message
from aio_pika.abc import AbstractChannel, AbstractIncomingMessage

from settings import Settings, get_settings


@asynccontextmanager
async def open_channel(
    settings: Settings | None = None,
) -> AsyncIterator[AbstractChannel]:
    settings = settings if settings is not None else get_settings()
    connection = await aio_pika.connect_robust(
        host=settings.rabbitmq_host,
        port=settings.rabbitmq_port,
        login=settings.rabbitmq_user,
        password=settings.rabbitmq_password.get_secret_value(),
        heartbeat=10,
        timeout=10,
    )
    async with connection:
        async with connection.channel(
            publisher_confirms=True, on_return_raises=True
        ) as channel:
            await channel.set_qos(prefetch_count=1)
            yield channel


async def send_message(
    channel: AbstractChannel,
    queue_name: str,
    body: bytes,
    *,
    message_id: str | None = None,
) -> None:
    message = Message(
        body=body,
        delivery_mode=DeliveryMode.PERSISTENT,
        message_id=message_id if message_id is not None else str(uuid4()),
    )
    await channel.declare_queue(queue_name, durable=True, timeout=10)
    await channel.default_exchange.publish(
        message, routing_key=queue_name, mandatory=True, timeout=10
    )


async def consume_messages(
    channel: AbstractChannel,
    queue_name: str,
    handler: Callable[[AbstractIncomingMessage], Awaitable[None]],
) -> None:
    queue = await channel.declare_queue(queue_name, durable=True, timeout=10)
    async with queue.iterator(no_ack=False) as messages:
        async for message in messages:
            await handler(message)
