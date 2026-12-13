import unittest
from unittest.mock import AsyncMock, Mock, MagicMock, patch

from aio_pika import DeliveryMode

from integrations.rabbit import consume_messages, open_channel, send_message
from settings import Settings


class RabbitTests(unittest.IsolatedAsyncioTestCase):
    async def test_connection_resources_close_when_using_channel_fails(self) -> None:
        settings = Settings(
            _env_file=None,
            postgres_db="test",
            postgres_user="test",
            postgres_password="test",
            rabbitmq_user="test",
            rabbitmq_password="test",
        )
        channel = AsyncMock()
        channel.__aenter__.return_value = channel
        connection = AsyncMock()
        connection.__aenter__.return_value = connection
        connection.channel = Mock(return_value=channel)
        with patch(
            "integrations.rabbit.aio_pika.connect_robust",
            return_value=connection,
        ):
            with self.assertRaisesRegex(RuntimeError, "Processing failed"):
                async with open_channel(settings):
                    raise RuntimeError("Processing failed")

        channel.__aexit__.assert_awaited_once()
        connection.__aexit__.assert_awaited_once()

    async def test_message_is_persistent_and_preserves_body_and_id(self) -> None:
        channel = AsyncMock()

        await send_message(channel, "test.inbox", b"payload", message_id="command-1")

        message = channel.default_exchange.publish.call_args.args[0]
        self.assertEqual(message.body, b"payload")
        self.assertEqual(message.message_id, "command-1")
        self.assertEqual(message.delivery_mode, DeliveryMode.PERSISTENT)
        channel.declare_queue.assert_awaited_once_with(
            "test.inbox", durable=True, timeout=10
        )
        self.assertTrue(channel.default_exchange.publish.call_args.kwargs["mandatory"])

    async def test_publish_failure_reaches_caller(self) -> None:
        channel = AsyncMock()
        channel.default_exchange.publish.side_effect = TimeoutError

        with self.assertRaises(TimeoutError):
            await send_message(channel, "test.inbox", b"payload")

    async def test_handler_failure_closes_consumer_without_acknowledging(self) -> None:
        message = AsyncMock()
        messages = MagicMock()
        messages.__aenter__.return_value = messages
        messages.__aiter__.return_value = [message]
        queue = Mock()
        queue.iterator.return_value = messages
        channel = AsyncMock()
        channel.declare_queue.return_value = queue
        handler = AsyncMock(side_effect=RuntimeError("Processing failed"))

        with self.assertRaisesRegex(RuntimeError, "Processing failed"):
            await consume_messages(channel, "test.inbox", handler)

        handler.assert_awaited_once_with(message)
        messages.__aexit__.assert_awaited_once()
        message.ack.assert_not_awaited()
        message.reject.assert_not_awaited()
