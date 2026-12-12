import asyncio
import logging

from connections import open_connections
from handlers import handle_message
from scripts.healthcheck import clear_ready, mark_ready

QUEUE_NAME = "fight.inbox"
logger = logging.getLogger(__name__)


async def run_worker(stop: asyncio.Event) -> None:
    clear_ready()
    try:
        async with open_connections() as connections:
            queue = await connections.channel.declare_queue(QUEUE_NAME, durable=True)
            consumer_tag = await queue.consume(handle_message)
            logger.info("Waiting for messages in %s", QUEUE_NAME)

            while not stop.is_set():
                await connections.check_health()
                mark_ready()
                try:
                    await asyncio.wait_for(stop.wait(), timeout=2)
                except TimeoutError:
                    pass

            await queue.cancel(consumer_tag)
    finally:
        clear_ready()
