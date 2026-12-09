from datetime import UTC, datetime, timedelta
from unittest.mock import patch

from conditions import check_conditions
from conditions.common import Inventory, QuestItems
from database_case import DatabaseTestCase
from models import (
    Character,
    CharacterItem,
    CharacterQuestItem,
    Item,
    Location,
    QuestItem,
)
from models.game.item import ItemType


class ItemFilterTests(DatabaseTestCase):
    def setUp(self) -> None:
        super().setUp()
        now = datetime(2026, 12, 3, tzinfo=UTC)
        past = now - timedelta(seconds=1)
        future = now + timedelta(seconds=1)
        location = Location(slug="city", name="City")
        hero = Character(nickname="Hero", location=location)
        other = Character(nickname="Other", location=location)
        self.session.add_all([hero, other])
        for item_model, link_model, relation, exclusive in (
            (QuestItem, CharacterQuestItem, "quest_item", "quest_only"),
            (Item, CharacterItem, "item", "inventory_only"),
        ):
            names = (
                "stack",
                "permanent",
                "expired",
                "zero",
                "due_now",
                "other_only",
                "mixed",
                exclusive,
                "worn",
                "unworn",
                "ghost_worn",
                "empty_worn",
                "mixed_worn",
            )
            markers = {
                name: item_model(
                    slug=name,
                    name=name,
                    **({"type": ItemType.POTION} if item_model is Item else {}),
                )
                for name in names
            }
            instances = [
                ("stack", 5 if item_model is QuestItem else 2, future, False),
                ("permanent", 1, None, False),
                ("expired", 4, past, False),
                ("zero", 0, future, False),
                ("due_now", 5, now, False),
                ("mixed", 1, future, False),
                (exclusive, 1, None, False),
                ("worn", 1, future, True),
                ("unworn", 1, future, False),
                ("ghost_worn", 1, past, True),
                ("empty_worn", 0, future, True),
                ("mixed_worn", 1, future, False),
            ]
            if item_model is Item:
                instances.extend(
                    [
                        ("stack", 3, None, False),
                        ("stack", 20, past, False),
                        ("mixed", 4, past, False),
                        ("mixed_worn", 1, past, True),
                    ]
                )
            for name, quantity, deadline, equipped in instances:
                self.session.add(
                    link_model(
                        character=hero,
                        quantity=quantity,
                        expires_at=deadline,
                        **{relation: markers[name]},
                        **(
                            {"equipped": equipped}
                            if link_model is CharacterItem
                            else {}
                        ),
                    )
                )
            self.session.add(
                link_model(
                    character=other,
                    quantity=9,
                    expires_at=future,
                    **{relation: markers["other_only"]},
                )
            )
        self.session.flush()
        self.quest = QuestItems(session=self.session, character=hero)
        self.inventory = Inventory(session=self.session, character=hero)
        self.enterContext(patch("queries.datetime")).now.return_value = now

    def test_presence_uses_active_positive_copies_for_each_model(self) -> None:
        for check in (self.quest, self.inventory):
            for operation, slugs, expected in (
                ("have", ["stack", "permanent"], True),
                ("have", ["stack", "stack"], True),
                ("have", ["stack", "missing"], False),
                ("have", ["expired", "zero", "due_now"], False),
                ("have", "other_only", False),
                ("have_any", ["missing", "mixed"], True),
                ("have_any", ["expired", "zero", "due_now"], False),
                ("not_have", ["missing", "expired", "zero", "due_now"], True),
                ("not_have", ["missing", "stack"], False),
                ("expired", "zero", True),
            ):
                with self.subTest(domain=type(check), operation=operation, slugs=slugs):
                    self.assertEqual(check.check({operation: slugs}), expected)
        self.assertTrue(self.quest.check({"have": "quest_only"}))
        self.assertFalse(self.inventory.check({"have": "quest_only"}))
        self.assertTrue(self.inventory.check({"have": "inventory_only"}))
        self.assertFalse(self.quest.check({"have": "inventory_only"}))
        self.assertFalse(self.quest.check({"have": "stack", "not_have": "stack"}))

    def test_equipment_requires_the_same_copy_to_be_active_and_equipped(self) -> None:
        for operation, slugs, expected in (
            ("equipped", "worn", True),
            ("equipped", ["worn", "unworn"], False),
            ("equipped", "mixed_worn", False),
            ("equipped", ["ghost_worn", "empty_worn"], False),
            ("not_equipped", ["missing", "unworn", "ghost_worn", "empty_worn"], True),
            ("not_equipped", ["missing", "worn"], False),
        ):
            with self.subTest(operation=operation, slugs=slugs):
                self.assertEqual(self.inventory.check({operation: slugs}), expected)

    def test_quest_quantities_use_active_links_and_compare_with_and(self) -> None:
        for requirements, expected in (
            ({"stack": 5}, True),
            ({"stack": 4}, False),
            ({"stack": {"more_equal": "5", "less": 6}, "permanent": 1}, True),
            ({"stack": {"between": [4, 5], "not": 4}}, True),
            ({"stack": {"one_of": [4, 5]}}, True),
            ({"stack": 5, "permanent": 2}, False),
            ({"missing": 0, "expired": 0, "due_now": 0, "zero": 0}, True),
            ({"other_only": 0}, True),
            ({"stack": {"unknown": 5}}, False),
            ({"stack": {"between": [5]}}, False),
            ({"stack": None}, False),
        ):
            with self.subTest(requirements=requirements):
                self.assertEqual(self.quest.check({"quantity": requirements}), expected)

    def test_registry_combines_character_quest_and_inventory_conditions(self) -> None:
        conditions = {
            "level": 1,
            "rank": "Newcomer",
            "coins": {"more_equal": 0},
            "location": "city",
            "quest_items": {"have": "quest_only", "quantity": {"stack": 5}},
            "inventory": {"have": "inventory_only", "equipped": "worn"},
        }
        self.assertTrue(
            check_conditions(
                self.session,
                self.quest.character,
                conditions,
            )
        )
        conditions["inventory"]["not_have"] = "worn"
        self.assertFalse(
            check_conditions(
                self.session,
                self.quest.character,
                conditions,
            )
        )
