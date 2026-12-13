import json
from collections.abc import Awaitable, Callable
from typing import Any

from aio_pika.abc import AbstractIncomingMessage

HANDLERS: dict[str, Callable[[dict[str, Any]], Awaitable[None]]] = {}


async def handle_message(message: AbstractIncomingMessage) -> None:
    payload = json.loads(message.body)
    if not isinstance(payload, dict):
        raise ValueError("Fight message must be a JSON object")

    message_type = payload.get("type")
    if not isinstance(message_type, str) or not message_type:
        raise ValueError("Fight message must have a nonempty string type")

    handler = HANDLERS.get(message_type)
    if handler is None:
        raise ValueError(f"Unknown fight message type: {message_type}")

    async with message.process(requeue=True):
        await handler(payload)
