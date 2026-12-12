from datetime import UTC, datetime, timedelta

from fastapi.testclient import TestClient
from sqlalchemy import func, select

from database import get_session
from database_case import DatabaseTestCase
from dependencies import get_current_character
from main import app
from db.models import (
    Character,
    CharacterItem,
    CharacterQuestItem,
    Enemy,
    EnemyLocation,
    Item,
    ItemLocation,
    ItemType,
    Location,
    LocationConnection,
    QuestItem,
)


class AvailabilityConditionTests(DatabaseTestCase):
    def setUp(self) -> None:
        super().setUp()
        town = Location(slug="town", name="Town", sell_multiplier=0.5)
        forest = Location(slug="forest", name="Forest")
        self.character = Character(nickname="Hero", location=town, coins=50)
        self.weapon = CharacterItem(
            character=self.character,
            item=Item(slug="sword", name="Sword", type=ItemType.WEAPON),
        )
        self.session.add_all(
            [
                self.weapon,
                LocationConnection(
                    source=town,
                    target=forest,
                    conditions={"level": {"more_equal": 2}},
                ),
                LocationConnection(
                    source=forest, target=town, conditions={"location": "forest"}
                ),
                EnemyLocation(
                    enemy=Enemy(slug="wolf", name="Wolf"),
                    location=town,
                    conditions={"quest_items": {"have": "permit"}},
                ),
                ItemLocation(
                    item=Item(
                        slug="potion",
                        name="Potion",
                        type=ItemType.POTION,
                        price_coins=7,
                    ),
                    location=town,
                    conditions={"inventory": {"equipped": "sword"}},
                ),
            ]
        )
        self.session.commit()
        character_id = self.character.id
        app.dependency_overrides[get_session] = lambda: self.session
        app.dependency_overrides[get_current_character] = lambda: self.session.get(
            Character, character_id
        )
        self.addCleanup(app.dependency_overrides.clear)
        self.client = self.enterContext(TestClient(app))

    def test_movement_checks_conditions_and_lists_from_the_new_location(self) -> None:
        self.assertEqual(self.client.get("/location").json()["available_locations"], [])
        response = self.client.post("/location/forest")
        self.assertEqual(response.status_code, 404)
        self.session.refresh(self.character)
        self.assertEqual(self.character.location.slug, "town")

        self.character.level = 2
        self.session.commit()
        page = self.client.get("/location").json()
        self.assertEqual(
            [row["slug"] for row in page["available_locations"]], ["forest"]
        )
        response = self.client.post("/location/forest")
        self.assertEqual(response.status_code, 200, response.text)
        page = response.json()
        self.assertEqual(page["location"]["name"], "Forest")
        self.assertEqual([row["slug"] for row in page["available_locations"]], ["town"])

    def test_enemy_lists_and_cards_follow_active_quest_items(self) -> None:
        self.assertEqual(self.client.get("/enemies").json()["enemies"], [])
        self.assertEqual(self.client.get("/enemies/wolf").status_code, 404)
        permit = CharacterQuestItem(
            character=self.character,
            quest_item=QuestItem(slug="permit", name="Permit"),
        )
        self.session.add(permit)
        self.session.commit()
        self.assertEqual(
            [row["slug"] for row in self.client.get("/enemies").json()["enemies"]],
            ["wolf"],
        )
        self.assertEqual(self.client.get("/enemies/wolf").status_code, 200)

        permit.expires_at = datetime.now(UTC) - timedelta(seconds=1)
        self.session.commit()
        self.assertEqual(self.client.get("/enemies").json()["enemies"], [])
        self.assertEqual(self.client.get("/enemies/wolf").status_code, 404)

    def test_shop_keeps_items_visible_and_checks_each_purchase(self) -> None:
        self.assertEqual(self.client.get("/shop").json()["item_types"], ["potion"])
        potion = self.session.scalar(select(Item).where(Item.slug == "potion"))
        potion.level = 2
        self.session.commit()
        self.assertEqual(
            [row["slug"] for row in self.client.get("/shop/potion").json()["items"]],
            ["potion"],
        )
        card = self.client.get("/shop/potion/potion")
        self.assertEqual(card.status_code, 200, card.text)
        self.assertFalse(card.json()["can_buy"])

        equip_path = f"/inventory/weapon/{self.weapon.id}"
        self.assertEqual(self.client.post(equip_path).status_code, 200)
        self.assertFalse(self.client.get("/shop/potion/potion").json()["can_buy"])
        response = self.client.post("/shop/potion/potion", json={"quantity": 1})
        self.assertEqual(response.status_code, 400, response.text)
        self.assertEqual(response.json()["detail"], "Item cannot be bought")
        self.session.refresh(self.character)
        self.assertEqual(self.character.coins, 50)
        self.assertEqual(self.session.scalar(select(func.count(CharacterItem.id))), 1)

        self.character.level = 2
        self.session.commit()
        self.assertTrue(self.client.get("/shop/potion/potion").json()["can_buy"])

        self.assertEqual(self.client.post(equip_path).status_code, 200)
        card = self.client.get("/shop/potion/potion")
        self.assertEqual(card.status_code, 200, card.text)
        self.assertFalse(card.json()["can_buy"])
        response = self.client.post("/shop/potion/potion", json={"quantity": 1})
        self.assertEqual(response.status_code, 400, response.text)
        self.assertEqual(response.json()["detail"], "Item cannot be bought")
        self.session.refresh(self.character)
        self.assertEqual(self.character.coins, 50)
        self.assertEqual(self.session.scalar(select(func.count(CharacterItem.id))), 1)

        self.assertEqual(self.client.post(equip_path).status_code, 200)
        response = self.client.post("/shop/potion/potion", json={"quantity": 1})
        self.assertEqual(response.status_code, 200, response.text)
        self.assertEqual(response.json()["character_summary"]["coins"], 43)
        self.assertEqual(self.session.scalar(select(func.count(CharacterItem.id))), 2)
