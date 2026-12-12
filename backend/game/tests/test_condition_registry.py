import unittest

from sqlalchemy.orm import Session

from gameplay.conditions import check_conditions
from db.models import Character, Location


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
