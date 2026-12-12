import unittest
from unittest.mock import Mock
from uuid import uuid4

from sqlalchemy.orm import Session

from gameplay.conditions.common import (
    Coins,
    Inventory,
    Level,
    Location as LocationCondition,
    QuestItems,
    Rank,
)
from db.models import Character, Location


class CharacterConditionTests(unittest.TestCase):
    def test_numeric_comparisons_prepare_arguments_and_include_bounds(self) -> None:
        check = Level(character=Character(level=7))
        for value, expected in (
            ("7", True),
            ([7], True),
            (8, False),
            ({"between": ["7", "10"]}, True),
            ({"between": [4, 7]}, True),
            ({"between": [8, 10]}, False),
            ({"more_equal": 7, "less": 8, "not": 8}, True),
            ({"less_equal": 7, "more": 6}, True),
            ({"less_equal": 6}, False),
            ({"more": 7}, False),
            ({"less": 7}, False),
            ({"not": 7}, False),
            ({"one_of": ["6", "7"]}, True),
            ({"one_of": [6, 8]}, False),
            ({"more_equal": 7, "less": 7}, False),
        ):
            with self.subTest(value=value):
                self.assertEqual(check.check(value), expected)

    def test_invalid_numeric_conditions_fail(self) -> None:
        check = Level(character=Character(level=7))
        for value in (
            None,
            [],
            "invalid",
            {"unknown": 7},
            {"equal": [7, 8]},
            {"between": [6]},
            {"one_of": [7, "invalid"]},
        ):
            with self.subTest(value=value):
                self.assertFalse(check.check(value))

    def test_rank_uses_stored_name_independently_of_fame(self) -> None:
        check = Rank(character=Character(rank="Novice", fame=0))
        for value, expected in (
            ("Novice", True),
            ({"between": ["Newcomer", "Novice"], "more": "Newcomer"}, True),
            ("Newcomer", False),
            ("Unknown", False),
        ):
            with self.subTest(value=value):
                self.assertEqual(check.check(value), expected)
        self.assertFalse(
            Rank(character=Character(rank="Unknown")).check({"more": "Newcomer"})
        )

    def test_coins_default_to_strictly_more(self) -> None:
        check = Coins(character=Character(coins=100))
        for value, expected in ((99, True), (100, False), ({"equal": 100}, True)):
            with self.subTest(value=value):
                self.assertEqual(check.check(value), expected)

    def test_location_compares_slugs_and_rejects_missing_context(self) -> None:
        check = LocationCondition(
            character=Character(location=Location(slug="forest", name="Forest"))
        )
        for value, expected in (
            ("forest", True),
            ({"not": "city"}, True),
            ({"one_of": ["city", "forest"]}, True),
            ({"not": "forest"}, False),
            ({"not": 7}, False),
            ({"more": "city"}, False),
        ):
            with self.subTest(value=value):
                self.assertEqual(check.check(value), expected)
        self.assertFalse(
            LocationCondition(character=Character()).check({"not": "city"})
        )


class ItemArgumentTests(unittest.TestCase):
    def test_invalid_and_unsupported_conditions_fail_before_querying(self) -> None:
        session = Mock(spec=Session)
        character = Character(id=uuid4())
        for domain in (QuestItems, Inventory):
            check = domain(session=session, character=character)
            for value in (
                None,
                "key",
                {"unknown": []},
                {"have": []},
                {"have": ["key", 7]},
            ):
                with self.subTest(domain=domain, value=value):
                    self.assertFalse(check.check(value))
        for domain, value in (
            (QuestItems, {"equipped": "key"}),
            (QuestItems, {"quantity": {}}),
            (QuestItems, {"quantity": {7: 1}}),
            (Inventory, {"quantity": {"key": 1}}),
        ):
            with self.subTest(domain=domain, value=value):
                self.assertFalse(
                    domain(session=session, character=character).check(value)
                )
        session.scalar.assert_not_called()
        session.execute.assert_not_called()
