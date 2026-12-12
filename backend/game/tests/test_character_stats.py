from dataclasses import asdict
from datetime import UTC, datetime, timedelta
from unittest.mock import patch
from uuid import uuid4

from fastapi.testclient import TestClient

from database import get_session
from database_case import DatabaseTestCase
from main import app
from db.models import Character, CharacterItem, Item, ItemType, Location
from gameplay.world.characters import calculate_character_stats


class CharacterStatsTests(DatabaseTestCase):
    def setUp(self) -> None:
        super().setUp()
        self.character = Character(
            nickname="Hero",
            location=Location(slug="village", name="Village"),
            health=10,
            damage=2,
            armor=1,
            special_effects={"bleeding": 1, "piercing": 4},
        )
        self.session.add(self.character)
        self.session.flush()
        app.dependency_overrides[get_session] = lambda: self.session
        self.addCleanup(app.dependency_overrides.clear)
        self.client = self.enterContext(TestClient(app))

    def add_item(
        self,
        *,
        item_type=ItemType.WEAPON,
        character=None,
        equipped=False,
        quantity=1,
        expires_at=None,
        **stats,
    ) -> CharacterItem:
        entry = CharacterItem(
            character=character or self.character,
            item=Item(slug="item-" + uuid4().hex, name="Item", type=item_type, **stats),
            equipped=equipped,
            quantity=quantity,
            expires_at=expires_at,
        )
        self.session.add(entry)
        return entry

    def test_totals_include_each_equipped_item_and_active_blessing_once(self) -> None:
        weapon = self.add_item(
            equipped=True,
            quantity=7,
            health=3,
            damage=4,
            armor=2,
            special_effects={"bleeding": 2},
        )
        shield = self.add_item(
            item_type=ItemType.SHIELD,
            equipped=True,
            health=-1,
            damage=1,
            armor=-5,
            special_effects={"bleeding": 1},
        )
        blessing = self.add_item(
            item_type=ItemType.ENHANCEMENT,
            health=5,
            damage=2,
            armor=1,
            special_effects={"bleeding": 3, "lifesteal": 4},
        )
        equipped_blessing = CharacterItem(
            character=self.character, item=blessing.item, equipped=True
        )
        self.session.add(equipped_blessing)
        self.session.flush()
        expected = {
            "health": 22,
            "damage": 11,
            "armor": 0,
            "special_effects": {"bleeding": 10, "piercing": 4, "lifesteal": 8},
        }
        for _ in range(2):
            stats = calculate_character_stats(self.session, self.character)
            self.assertEqual(asdict(stats), expected)
        self.assertEqual(self.character.health, 10)
        self.assertEqual(self.character.damage, 2)
        self.assertEqual(self.character.armor, 1)
        self.assertEqual(self.character.special_effects, {"bleeding": 1, "piercing": 4})
        self.assertEqual(weapon.item.special_effects, {"bleeding": 2})
        self.assertEqual(shield.item.special_effects, {"bleeding": 1})
        self.assertEqual(blessing.item.special_effects, {"bleeding": 3, "lifesteal": 4})
        self.assertFalse(self.session.dirty)

        response = self.client.get("/character")
        self.assertEqual(response.status_code, 200, response.text)
        self.assertEqual(response.json()["stats"], expected)
        self.assertEqual(
            {entry["id"]: entry["type"] for entry in response.json()["equipped_items"]},
            {
                str(weapon.id): "weapon",
                str(shield.id): "shield",
                str(equipped_blessing.id): "enhancement",
            },
        )
        response = self.client.post(f"/inventory/weapon/{weapon.id}")
        self.assertEqual(response.status_code, 200, response.text)
        self.assertEqual(
            self.client.get("/character").json()["stats"],
            {
                "health": 19,
                "damage": 7,
                "armor": -2,
                "special_effects": {"bleeding": 8, "piercing": 4, "lifesteal": 8},
            },
        )

    def test_inactive_unequipped_and_foreign_items_do_not_contribute(self) -> None:
        now = datetime.now(UTC)
        past, future = now - timedelta(seconds=1), now + timedelta(minutes=1)
        other = Character(nickname="Other", location=self.character.location)
        for item_type, character, equipped, quantity, expires_at in (
            (ItemType.WEAPON, self.character, False, 1, None),
            (ItemType.WEAPON, self.character, True, 0, future),
            (ItemType.WEAPON, self.character, True, 1, past),
            (ItemType.WEAPON, self.character, True, 1, now),
            (ItemType.ENHANCEMENT, self.character, False, 0, future),
            (ItemType.ENHANCEMENT, self.character, False, 1, past),
            (ItemType.ENHANCEMENT, self.character, True, 1, now),
            (ItemType.WEAPON, other, True, 1, future),
            (ItemType.ENHANCEMENT, other, False, 1, future),
        ):
            self.add_item(
                item_type=item_type,
                character=character,
                equipped=equipped,
                quantity=quantity,
                expires_at=expires_at,
                health=100,
                damage=100,
                armor=100,
                special_effects={"ignored": 100},
            )
        weapon = self.add_item(
            equipped=True, expires_at=future, health=4, damage=3, armor=-2
        )
        self.add_item(item_type=ItemType.ENHANCEMENT, expires_at=future, health=2)
        with patch("gameplay.queries.datetime") as clock:
            clock.now.return_value = now
            stats = calculate_character_stats(self.session, self.character)
        self.assertEqual(
            asdict(stats),
            {
                "health": 16,
                "damage": 5,
                "armor": -1,
                "special_effects": {"bleeding": 1, "piercing": 4},
            },
        )
        response = self.client.get("/character")
        self.assertEqual(response.status_code, 200, response.text)
        self.assertEqual(
            response.json()["equipped_items"],
            [{"id": str(weapon.id), "type": "weapon", "name": "Item"}],
        )

    def test_equipped_consumables_do_not_contribute_stats_or_effects(self) -> None:
        for item_type in (ItemType.POTION, ItemType.SCROLL):
            self.add_item(
                item_type=item_type,
                equipped=True,
                health=100,
                damage=100,
                armor=100,
                special_effects={"consumable": 100},
            )
        response = self.client.get("/character")
        self.assertEqual(response.status_code, 200, response.text)
        self.assertEqual(
            response.json()["stats"],
            {
                "health": 10,
                "damage": 2,
                "armor": 1,
                "special_effects": {"bleeding": 1, "piercing": 4},
            },
        )

    def test_minimums_apply_after_summing_all_bonuses_and_penalties(self) -> None:
        self.character.health = 0
        self.character.damage = 0
        self.character.armor = -2
        self.character.special_effects = {}
        self.add_item(
            equipped=True,
            health=-20,
            damage=-10,
            armor=-5,
            special_effects={"bleeding": -3},
        )
        stats = calculate_character_stats(self.session, self.character)
        self.assertEqual((stats.health, stats.damage, stats.armor), (5, 1, -7))
        self.add_item(item_type=ItemType.ENHANCEMENT, health=27, damage=12, armor=1)
        stats = calculate_character_stats(self.session, self.character)
        self.assertEqual((stats.health, stats.damage, stats.armor), (7, 2, -6))
        self.assertEqual(stats.special_effects, {"bleeding": -3})
