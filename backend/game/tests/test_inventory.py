from datetime import UTC, datetime, timedelta

from fastapi.testclient import TestClient

from database import get_session
from database_case import DatabaseTestCase
from dependencies import get_current_character
from main import app
from db.models import (
    Character,
    CharacterItem,
    CharacterQuestItem,
    Image,
    Item,
    ItemLocation,
    ItemType,
    Location,
    QuestItem,
)


class InventoryTests(DatabaseTestCase):
    def setUp(self) -> None:
        super().setUp()
        location = Location(slug="village", name="Village", sell_multiplier=0.5)
        self.character = Character(nickname="Hero", location=location, coins=100)
        image = Image(label="Potion", image="/media/potion.webp")
        self.item = Item(
            slug="potion",
            name="Potion",
            type=ItemType.POTION,
            price_coins=7,
            quantity=4,
            durability=9,
            description="Restore health.",
            image=image,
            icon=image,
        )
        self.session.add_all(
            [
                self.character,
                ItemLocation(item=self.item, location=location),
            ]
        )
        self.session.commit()
        character_id = self.character.id
        app.dependency_overrides[get_session] = lambda: self.session
        app.dependency_overrides[get_current_character] = lambda: self.session.get(
            Character,
            character_id,
        )
        self.addCleanup(app.dependency_overrides.clear)
        self.client = self.enterContext(TestClient(app))

    def test_purchase_and_sale_show_summaries_and_item_details(self) -> None:
        self.assertEqual(self.client.get("/inventory").json()["item_counts"], {})
        self.assertEqual(self.client.get("/inventory/potion").json()["items"], [])
        response = self.client.post("/shop/potion/potion", json={"quantity": 2})
        self.assertEqual(response.status_code, 200)
        self.assertEqual(
            self.client.get("/inventory").json()["item_counts"], {"potion": 2}
        )
        self.session.expunge_all()
        response = self.client.get("/inventory/potion")
        self.assertEqual(response.status_code, 200)
        entries = response.json()["items"]
        self.assertEqual(len(entries), 2)
        self.assertNotEqual(entries[0]["id"], entries[1]["id"])
        for entry in entries:
            self.assertEqual(set(entry), {"id", "name", "icon", "equipped"})
            self.assertEqual(
                entry["icon"], {"format": "url", "value": "/media/potion.webp"}
            )

        item_id = entries[0]["id"]
        owned = self.session.get(CharacterItem, item_id)
        owned.quantity = 2
        owned.durability = 5
        self.session.commit()
        detail = self.client.get(f"/inventory/potion/{item_id}").json()
        self.assertEqual(detail["id"], item_id)
        self.assertEqual(detail["description"], "Restore health.")
        self.assertEqual(detail["stats"]["health"], 0)
        self.assertEqual(
            detail["image"], {"format": "url", "value": "/media/potion.webp"}
        )
        self.assertEqual(detail["quantity"], 2)
        self.assertEqual(detail["max_quantity"], 4)
        self.assertEqual(detail["durability"], 5)
        self.assertEqual(detail["max_durability"], 9)
        self.assertEqual(detail["level"], 1)
        self.assertNotIn("items", detail)
        self.assertNotIn("price_coins", detail)

        response = self.client.get("/shop/sell")
        self.assertEqual(response.status_code, 200)
        self.assertEqual(response.json()["sell_multiplier"], 0.5)
        for entry in response.json()["items"]:
            self.assertEqual(
                set(entry),
                {
                    "id",
                    "type",
                    "name",
                    "icon",
                    "price_coins",
                    "price_platinum",
                },
            )
            self.assertEqual(entry["price_coins"], 7)
        detail = self.client.get(f"/shop/sell/{item_id}").json()
        self.assertEqual(detail["id"], item_id)
        self.assertEqual(detail["price_coins"], 7)
        self.assertEqual(detail["level"], 1)
        self.assertEqual(detail["stats"]["health"], 0)
        self.assertNotIn("items", detail)

        self.assertEqual(self.client.post(f"/shop/sell/{item_id}").status_code, 200)
        self.assertEqual(
            self.client.get("/inventory").json()["item_counts"], {"potion": 1}
        )
        inventory = self.client.get("/inventory/potion").json()
        self.assertEqual(inventory["character_summary"]["coins"], 90)
        self.assertEqual(
            [entry["id"] for entry in inventory["items"]], [entries[1]["id"]]
        )
        self.assertEqual(self.client.get(f"/shop/sell/{item_id}").status_code, 404)

    def test_lists_filter_types_and_details_require_matching_ownership(self) -> None:
        location = self.character.location
        active = CharacterItem(character=self.character, item=self.item, equipped=True)
        helmet = CharacterItem(
            character=self.character,
            item=Item(slug="cap", name="Cap", type=ItemType.HELMET, price_coins=10),
        )
        unpriced = CharacterItem(
            character=self.character,
            item=Item(slug="unpriced", name="Unpriced", type=ItemType.WEAPON),
        )
        foreign = CharacterItem(
            character=Character(nickname="Other", location=location),
            item=self.item,
        )
        expired = CharacterItem(
            character=self.character,
            item=self.item,
            expires_at=datetime.now(UTC) - timedelta(seconds=1),
        )
        visible = CharacterQuestItem(
            character=self.character,
            quest_item=QuestItem(slug="key", name="Key", visible=True),
        )
        hidden = CharacterQuestItem(
            character=self.character,
            quest_item=QuestItem(slug="hidden", name="Hidden", visible=False),
        )
        self.session.add_all(
            [
                active,
                helmet,
                unpriced,
                foreign,
                expired,
                visible,
                hidden,
                CharacterItem(character=self.character, item=self.item, quantity=0),
            ]
        )
        self.session.commit()
        self.assertEqual(
            self.client.get("/inventory").json()["item_counts"],
            {"potion": 1, "helmet": 1, "weapon": 1},
        )
        response = self.client.get("/inventory/potion")
        self.assertEqual(
            [entry["id"] for entry in response.json()["items"]], [str(active.id)]
        )
        response = self.client.get("/inventory/quest_item")
        self.assertEqual(
            [entry["id"] for entry in response.json()["items"]], [str(visible.id)]
        )
        response = self.client.get("/shop/sell")
        self.assertEqual(
            {entry["id"] for entry in response.json()["items"]},
            {str(active.id), str(helmet.id)},
        )
        for path in (
            f"/inventory/weapon/{active.id}",
            f"/inventory/potion/{foreign.id}",
            f"/inventory/potion/{expired.id}",
            f"/inventory/quest_item/{hidden.id}",
            f"/shop/sell/{foreign.id}",
            f"/shop/sell/{expired.id}",
            f"/shop/sell/{visible.id}",
            f"/shop/sell/{unpriced.id}",
        ):
            with self.subTest(path=path):
                self.assertEqual(self.client.get(path).status_code, 404)
        detail = self.client.get(f"/inventory/quest_item/{visible.id}").json()
        self.assertEqual(detail["type"], "quest_item")
        self.assertIsNone(detail["stats"])
        self.assertIsNone(detail["level"])
        self.assertIsNone(detail["durability"])
        self.assertIsNone(detail["max_durability"])
        self.assertIsNone(detail["quantity"])
        self.assertIsNone(detail["max_quantity"])

    def test_sale_reads_require_a_shop(self) -> None:
        entry = CharacterItem(character=self.character, item=self.item)
        self.session.add(entry)
        self.character.location.sell_multiplier = None
        self.session.commit()
        for path in ("/shop/sell", f"/shop/sell/{entry.id}"):
            with self.subTest(path=path):
                response = self.client.get(path)
                self.assertEqual(response.status_code, 404)
                self.assertEqual(response.json()["detail"], "Shop not found")
        self.assertEqual(self.client.get("/inventory/potion").status_code, 200)
