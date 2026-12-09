import unittest
from unittest.mock import Mock, patch

from sqlalchemy.orm import Session

from conditions import FILTERS, check_conditions
from models import Character, Location


class ConditionRegistryTests(unittest.TestCase):
    def setUp(self) -> None:
        self.session = self.enterContext(Session())
        self.character = Character(
            level=7,
            rank="Novice",
            coins=101,
            location=Location(slug="city", name="City"),
        )

    def test_unknown_filters_and_invalid_arguments_fail(self) -> None:
        for value in (
            None,
            [],
            {"unknown": 7},
            {"level": {"unknown": 7}},
        ):
            with self.subTest(value=value):
                self.assertFalse(check_conditions(self.session, self.character, value))

    def test_failed_filter_skips_following_database_filters(self) -> None:
        database_filter = Mock()
        with patch.dict(FILTERS, {"quest_items": database_filter}):
            self.assertFalse(
                check_conditions(
                    self.session,
                    self.character,
                    {
                        "level": 8,
                        "quest_items": {"have": "key"},
                    },
                )
            )
        database_filter.assert_not_called()
