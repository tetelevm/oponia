from concurrent.futures import ThreadPoolExecutor
from datetime import UTC, datetime, timedelta
from threading import Barrier
from uuid import uuid4

from fastapi.testclient import TestClient
from sqlalchemy import select, text
from sqlalchemy.orm import Session

from database import get_session
from database_case import DatabaseTestCase
from dependencies import get_current_character
from exceptions import ActionUnavailableError
from main import app
from db.models import Character, CharacterItem, Image, Item, ItemType, Location
from gameplay.world.inventory import equip_inventory_item


class ItemEquipmentTests(DatabaseTestCase):
    def setUp(self) -> None:
        super().setUp()
        self.location = Location(slug="village", name="Village")
        self.character = Character(
            nickname="Hero",
            location=self.location,
            coins=100,
            platinum=10,
        )
        self.session.add(self.character)
        self.session.commit()
        self.character_id = self.character.id
        app.dependency_overrides[get_session] = lambda: self.session
        app.dependency_overrides[get_current_character] = lambda: self.session.get(
            Character,
            self.character_id,
        )
        self.addCleanup(app.dependency_overrides.clear)
        self.client = self.enterContext(TestClient(app))

    def add_item(self, item_type=ItemType.WEAPON, **values) -> CharacterItem:
        item = Item(
            slug="item-" + uuid4().hex,
            name="Item",
            type=item_type,
            description="An inventory item.",
            damage=7,
            image=Image(label="Item", image="/media/item.webp"),
        )
        entry = CharacterItem(
            item=item,
            character=values.pop("character", self.character),
            **values,
        )
        self.session.add(entry)
        self.session.commit()
        return entry

    def toggle(self, entry: CharacterItem):
        return self.client.post(f"/inventory/{entry.item.type}/{entry.id}")

    def equipped_ids(self, item_type: ItemType) -> set:
        self.session.expire_all()
        return set(
            self.session.scalars(
                select(CharacterItem.id)
                .join(CharacterItem.item)
                .where(
                    CharacterItem.character_id == self.character_id,
                    CharacterItem.equipped.is_(True),
                    Item.type == item_type,
                )
            )
        )

    def test_toggle_returns_card_and_persists_in_inventory(self) -> None:
        entry = self.add_item(quantity=3, durability=8)
        entry.item.durability = 0
        self.session.commit()
        item_id = entry.id
        for expected in (True, False):
            with self.subTest(equipped=expected):
                response = self.client.post(f"/inventory/weapon/{item_id}")
                self.assertEqual(response.status_code, 200, response.text)
                data = response.json()
                self.assertEqual(data["id"], str(item_id))
                self.assertEqual(data["type"], "weapon")
                self.assertEqual(data["level"], 1)
                self.assertEqual(data["equipped"], expected)
                self.assertEqual(data["durability"], 8)
                self.assertEqual(data["max_durability"], 0)
                self.assertEqual(data["quantity"], 3)
                self.assertEqual(data["max_quantity"], 1)
                self.assertEqual(data["description"], "An inventory item.")
                self.assertEqual(data["stats"]["damage"], 7)
                self.assertEqual(
                    data["image"], {"format": "url", "value": "/media/item.webp"}
                )
                self.assertEqual(data["character_summary"]["coins"], 100)
                self.assertEqual(data["character_summary"]["platinum"], 10)
                inventory = self.client.get("/inventory/weapon").json()
                self.assertEqual(inventory["items"][0]["equipped"], expected)
                detail = self.client.get(f"/inventory/weapon/{item_id}").json()
                self.assertEqual(detail["equipped"], expected)
                self.assertEqual(detail["durability"], 8)
                self.session.expire_all()
                self.assertEqual(entry.equipped, expected)
                self.assertEqual(entry.quantity, 3)
                self.assertEqual(entry.durability, 8)

    def test_level_blocks_replacement_and_allows_removal_after_level_drop(self) -> None:
        worn = self.add_item(equipped=True)
        restricted = self.add_item()
        restricted.item.level = 2
        self.session.commit()

        response = self.client.get(f"/inventory/weapon/{restricted.id}")
        self.assertEqual(response.status_code, 200, response.text)
        self.assertEqual(response.json()["level"], 2)
        response = self.toggle(restricted)
        self.assertEqual(response.status_code, 404)
        self.assertEqual(
            response.json()["detail"], "This item requires level 2 to equip."
        )
        self.assertEqual(self.equipped_ids(ItemType.WEAPON), {worn.id})

        self.character.level = 2
        self.session.commit()
        response = self.toggle(restricted)
        self.assertEqual(response.status_code, 200, response.text)
        self.assertEqual(response.json()["level"], 2)
        self.assertEqual(self.equipped_ids(ItemType.WEAPON), {restricted.id})

        self.character.level = 1
        self.session.commit()
        response = self.toggle(restricted)
        self.assertEqual(response.status_code, 200, response.text)
        self.assertFalse(response.json()["equipped"])
        self.assertEqual(self.toggle(restricted).status_code, 404)
        self.assertEqual(self.equipped_ids(ItemType.WEAPON), set())

    def test_broken_item_cannot_replace_equipped_item(self) -> None:
        worn = self.add_item(equipped=True, durability=7)
        broken = self.add_item(durability=0)
        broken.item.durability = 9
        self.session.commit()

        response = self.client.get(f"/inventory/weapon/{broken.id}")
        self.assertEqual(response.status_code, 200, response.text)
        self.assertEqual(response.json()["durability"], 0)
        response = self.toggle(broken)
        self.assertEqual(response.status_code, 404)
        self.assertEqual(response.json()["detail"], "Broken items cannot be equipped")
        self.assertEqual(self.equipped_ids(ItemType.WEAPON), {worn.id})
        self.assertFalse(broken.equipped)

    def test_broken_equipped_item_can_be_removed_but_not_equipped_again(self) -> None:
        entry = self.add_item(equipped=True, durability=0)
        response = self.toggle(entry)
        self.assertEqual(response.status_code, 200, response.text)
        self.assertFalse(response.json()["equipped"])
        self.assertEqual(response.json()["durability"], 0)
        self.assertEqual(self.equipped_ids(ItemType.WEAPON), set())
        response = self.toggle(entry)
        self.assertEqual(response.status_code, 404)
        self.assertEqual(response.json()["detail"], "Broken items cannot be equipped")
        self.assertEqual(self.equipped_ids(ItemType.WEAPON), set())

    def test_limits_replace_same_type_and_preserve_other_entries(self) -> None:
        other = Character(nickname="Other", location=self.location)
        foreign = self.add_item(character=other, equipped=True)
        shield = self.add_item(ItemType.SHIELD, equipped=True)
        for item_type, limit in (
            (ItemType.WEAPON, 1),
            (ItemType.RING, 2),
            (ItemType.POTION, 4),
            (ItemType.SCROLL, 4),
        ):
            with self.subTest(item_type=item_type):
                entries = [self.add_item(item_type) for _ in range(limit + 1)]
                for index, entry in enumerate(entries):
                    response = self.toggle(entry)
                    self.assertEqual(response.status_code, 200, response.text)
                    equipped = self.equipped_ids(item_type)
                    self.assertEqual(len(equipped), min(index + 1, limit))
                    self.assertIn(entry.id, equipped)
                self.assertEqual(self.toggle(entries[-1]).status_code, 200)
                self.assertEqual(len(self.equipped_ids(item_type)), limit - 1)
        self.assertTrue(shield.equipped)
        self.assertTrue(foreign.equipped)

    def test_unavailable_entries_do_not_change_equipment(self) -> None:
        worn = self.add_item(equipped=True)
        other = Character(nickname="Other", location=self.location)
        entries = [
            self.add_item(character=other),
            self.add_item(quantity=0),
            self.add_item(expires_at=datetime.now(UTC) - timedelta(seconds=1)),
        ]
        for item_id in (uuid4(), worn.item_id, *(entry.id for entry in entries)):
            with self.subTest(item_id=item_id):
                response = self.client.post(f"/inventory/weapon/{item_id}")
                self.assertEqual(response.status_code, 404)
                self.assertEqual(response.json()["detail"], "Item not found")
                self.assertEqual(self.equipped_ids(ItemType.WEAPON), {worn.id})
        with self.assertRaisesRegex(ActionUnavailableError, "Character not found"):
            equip_inventory_item(self.session, uuid4(), worn.id)

    def test_unsupported_type_does_not_equip_item(self) -> None:
        enhancement = self.add_item(ItemType.ENHANCEMENT)
        response = self.toggle(enhancement)
        self.assertEqual(response.status_code, 200)
        self.assertFalse(response.json()["equipped"])
        self.session.expire_all()
        self.assertFalse(enhancement.equipped)

    def test_concurrent_toggles_preserve_limits_and_refresh_loaded_items(self) -> None:
        schema = self.session.scalar(text("SELECT current_schema()"))
        engine = self.session.get_bind().engine
        for item_type, same_item, limit in (
            (ItemType.WEAPON, False, 1),
            (ItemType.RING, False, 2),
            (ItemType.POTION, False, 4),
            (ItemType.SCROLL, False, 4),
            (ItemType.SHIELD, True, 1),
        ):
            with self.subTest(item_type=item_type, same_item=same_item):
                for _ in range(limit - 1):
                    self.add_item(item_type, equipped=True)
                first = self.add_item(item_type)
                second = first if same_item else self.add_item(item_type)
                item_ids = (first.id, second.id)
                self.session.commit()
                barrier = Barrier(2)

                def toggle_in_session(item_id):
                    with engine.connect() as connection:
                        connection.execute(text(f'SET search_path TO "{schema}"'))
                        connection.commit()
                        with Session(bind=connection) as session:
                            loaded = list(session.scalars(select(CharacterItem)))
                            barrier.wait(timeout=10)
                            result = equip_inventory_item(
                                session,
                                self.character_id,
                                item_id,
                            )
                            self.assertIsNotNone(result)
                            self.assertTrue(loaded)

                with ThreadPoolExecutor(max_workers=2) as executor:
                    list(executor.map(toggle_in_session, item_ids))
                equipped = self.equipped_ids(item_type)
                self.assertEqual(len(equipped), 0 if same_item else limit)
                if not same_item:
                    self.assertTrue(equipped.intersection(item_ids))
