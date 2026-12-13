import unittest
from contextlib import nullcontext
from unittest.mock import AsyncMock, Mock, patch

from redis.exceptions import ConnectionError

from integrations.redis import open_redis
from settings import Settings


class RedisTests(unittest.IsolatedAsyncioTestCase):
    def setUp(self) -> None:
        self.settings = Settings(
            _env_file=None,
            postgres_db="test",
            postgres_user="test",
            postgres_password="test",
        )

    async def test_client_closes_on_normal_exit_and_processing_failure(self) -> None:
        for fail in (False, True):
            with self.subTest(fail=fail):
                client = Mock(ping=AsyncMock(), aclose=AsyncMock())
                expected_error = (
                    self.assertRaises(RuntimeError) if fail else nullcontext()
                )
                with patch("integrations.redis.Redis.from_url", return_value=client):
                    with expected_error:
                        async with open_redis(self.settings) as redis:
                            self.assertIs(redis, client)
                            if fail:
                                raise RuntimeError("Processing failed")

                client.ping.assert_awaited_once()
                client.aclose.assert_awaited_once()

    async def test_unavailable_redis_closes_without_yielding_client(self) -> None:
        client = Mock(
            ping=AsyncMock(side_effect=ConnectionError("Redis unavailable")),
            aclose=AsyncMock(),
        )
        with patch("integrations.redis.Redis.from_url", return_value=client):
            with self.assertRaises(ConnectionError):
                async with open_redis(self.settings):
                    self.fail("An unavailable Redis client was yielded")

        client.aclose.assert_awaited_once()
