import asyncio
import unittest
from unittest.mock import AsyncMock, Mock, patch

from redis.exceptions import ConnectionError

from worker import run_worker


class WorkerTests(unittest.IsolatedAsyncioTestCase):
    def setUp(self) -> None:
        self.stop = asyncio.Event()
        self.redis = Mock(ping=AsyncMock(), aclose=AsyncMock())
        self.enterContext(patch("connections.Redis.from_url", return_value=self.redis))
        self.clear_ready = self.enterContext(patch("worker.clear_ready"))
        self.mark_ready = self.enterContext(
            patch("worker.mark_ready", side_effect=self.stop.set)
        )
        self.enterContext(
            patch.dict(
                "os.environ",
                {"RABBITMQ_USER": "test", "RABBITMQ_PASSWORD": "test"},
            )
        )
        self.connection = AsyncMock(is_closed=False)
        self.connection.__aenter__.return_value = self.connection
        self.channel = self.connection.channel.return_value
        self.channel.is_closed = False
        self.connect = self.enterContext(
            patch("connections.aio_pika.connect", return_value=self.connection)
        )

    async def test_shutdown_closes_connections_and_clears_readiness(self) -> None:
        await run_worker(self.stop)

        self.mark_ready.assert_called_once()
        self.channel.declare_queue.return_value.cancel.assert_awaited_once()
        self.connection.__aexit__.assert_awaited_once()
        self.redis.aclose.assert_awaited_once()
        self.assertEqual(self.clear_ready.call_count, 2)

    async def test_redis_failure_prevents_readiness_and_closes_connections(
        self,
    ) -> None:
        for during_startup in (True, False):
            with self.subTest(during_startup=during_startup):
                self.redis.ping.side_effect = (
                    [ConnectionError("Redis unavailable")]
                    if during_startup
                    else [True, True, ConnectionError("Redis unavailable")]
                )
                self.mark_ready.side_effect = None
                with self.assertRaises(ConnectionError):
                    await run_worker(self.stop)

                self.redis.aclose.assert_awaited_once()
                self.assertEqual(self.clear_ready.call_count, 2)
                if during_startup:
                    self.mark_ready.assert_not_called()
                    self.connect.assert_not_awaited()
                else:
                    self.mark_ready.assert_called_once()
                    self.connection.__aexit__.assert_awaited_once()
                self.redis.aclose.reset_mock()
                self.clear_ready.reset_mock()

    async def test_rabbitmq_failure_closes_redis(self) -> None:
        self.connect.side_effect = OSError("RabbitMQ unavailable")

        with self.assertRaises(OSError):
            await run_worker(self.stop)

        self.mark_ready.assert_not_called()
        self.redis.aclose.assert_awaited_once()
        self.assertEqual(self.clear_ready.call_count, 2)
