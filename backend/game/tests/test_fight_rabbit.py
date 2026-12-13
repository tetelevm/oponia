import unittest
from unittest.mock import AsyncMock, MagicMock, patch

from gameplay.fight.rabbit import handle_message


class FightRabbitTests(unittest.IsolatedAsyncioTestCase):
    def make_message(self, body: bytes) -> MagicMock:
        message = MagicMock()
        message.body = body
        return message

    async def test_dispatches_payload_to_matching_handler(self) -> None:
        handler = AsyncMock()
        message = self.make_message(b'{"type":"fight_finished","fight_id":"123"}')
        with patch.dict(
            "gameplay.fight.rabbit.HANDLERS", {"fight_finished": handler}, clear=True
        ):
            await handle_message(message)

        handler.assert_awaited_once_with({"type": "fight_finished", "fight_id": "123"})
        message.process.assert_called_once_with(requeue=True)
        message.process.return_value.__aexit__.assert_awaited_once_with(
            None, None, None
        )

    async def test_invalid_or_unknown_messages_are_not_acknowledged(self) -> None:
        for body in (
            b"invalid json",
            b"[]",
            b"{}",
            b'{"type":1}',
            b'{"type":""}',
            b'{"type":"unknown"}',
        ):
            with self.subTest(body=body):
                message = self.make_message(body)
                with patch.dict("gameplay.fight.rabbit.HANDLERS", {}, clear=True):
                    with self.assertRaises(ValueError):
                        await handle_message(message)

                message.process.assert_not_called()
                message.ack.assert_not_called()
                message.reject.assert_not_called()

    async def test_handler_failure_reaches_message_processing_context(self) -> None:
        error = RuntimeError("Processing failed")
        handler = AsyncMock(side_effect=error)
        message = self.make_message(b'{"type":"fight_finished"}')
        with patch.dict(
            "gameplay.fight.rabbit.HANDLERS", {"fight_finished": handler}, clear=True
        ):
            with self.assertRaisesRegex(RuntimeError, "Processing failed"):
                await handle_message(message)

        message.process.assert_called_once_with(requeue=True)
        exit_arguments = message.process.return_value.__aexit__.call_args.args
        self.assertIs(exit_arguments[1], error)
