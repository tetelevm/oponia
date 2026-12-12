from concurrent.futures import ThreadPoolExecutor
from datetime import UTC, datetime, timedelta
from threading import Barrier
from uuid import uuid4

from fastapi.testclient import TestClient
from sqlalchemy import text
from sqlalchemy.orm import Session

from database import get_session
from database_case import DatabaseTestCase
from dependencies import get_current_character
from exceptions import ActionUnavailableError
from main import app
from db.models import Character, CharacterItem, Item, ItemType, Location
from gameplay.world.shop import repair_items


class ItemRepairTests(DatabaseTestCase):
    def setUp(self) -> None:
        super().setUp()
        self.location = Location(slug="shop", name="Shop", sell_multiplier=0)
        self.character = Character(
            nickname="Hero", location=self.location, coins=2500, platinum=7
        )
        self.first = self.add_item("Sword", 7)
        self.second = self.add_item("Shield", 8)
        self.free = self.add_item("Platinum", 0, price_coins=None)
        self.session.commit()
        self.character_id = self.character.id
        app.dependency_overrides[get_session] = lambda: self.session
        app.dependency_overrides[get_current_character] = lambda: self.session.get(
            Character, self.character_id
        )
        self.addCleanup(app.dependency_overrides.clear)
        self.client = self.enterContext(TestClient(app))

    def add_item(self, name, durability, *, price_coins=10000, **values):
        entry = CharacterItem(
            character=values.pop("character", self.character),
            item=Item(
                slug="item-" + uuid4().hex,
                name=name,
                type=ItemType.WEAPON,
                durability=10,
                price_coins=price_coins,
                price_platinum=100,
            ),
            durability=durability,
            **values,
        )
        self.session.add(entry)
        return entry

    def repair(self, item_id="all"):
        return self.client.post(f"/shop/repair/{item_id}")

    def assert_state(self, coins, durability=(7, 8, 0)) -> None:
        self.session.expire_all()
        self.assertEqual(self.character.coins, coins)
        self.assertEqual(self.character.platinum, 7)
        self.assertEqual(
            tuple(entry.durability for entry in (self.first, self.second, self.free)),
            durability,
        )

    def test_reads_and_flag_include_only_owned_active_damaged_items(self) -> None:
        other = Character(nickname="Other", location=self.location)
        excluded = [
            self.add_item("Foreign", 0, character=other),
            self.add_item(
                "Expired", 0, expires_at=datetime.now(UTC) - timedelta(seconds=1)
            ),
            self.add_item("Depleted", 0, quantity=0),
            self.add_item("Healthy", 10),
            self.add_item("Above maximum", 11),
            self.add_item("No current durability", None),
            self.add_item("No maximum", 0),
            self.add_item("Zero maximum", 0),
        ]
        excluded[-2].item.durability = None
        excluded[-1].item.durability = 0
        self.session.commit()
        body = self.client.get("/shop/repair").json()
        self.assertEqual(
            [row["name"] for row in body["items"]], ["Platinum", "Shield", "Sword"]
        )
        self.assertTrue(self.client.get("/shop").json()["has_repairable_items"])
        response = self.client.get(f"/shop/repair/{self.first.id}")
        self.assertEqual(response.status_code, 200, response.text)
        self.assertEqual(response.json()["durability"], 7)
        self.assertEqual(response.json()["max_durability"], 10)
        self.assertEqual(response.json()["price_coins"], 10000)
        self.assertEqual(response.json()["stats"]["damage"], 0)
        for item_id in (uuid4(), self.first.item_id, *(e.id for e in excluded)):
            with self.subTest(item_id=item_id):
                self.assertEqual(
                    self.client.get(f"/shop/repair/{item_id}").status_code, 404
                )
                self.assertEqual(self.repair(item_id).status_code, 400)
                self.assert_state(2500)
        for entry in (self.first, self.second, self.free):
            entry.durability = 10
        self.session.commit()
        self.assertFalse(self.client.get("/shop").json()["has_repairable_items"])
        self.assertEqual(self.client.get("/shop/repair").json()["items"], [])

    def test_single_repair_uses_catalog_coins_and_preserves_other_items(self) -> None:
        self.character.coins = 1500
        self.first.equipped = True
        self.session.commit()
        response = self.repair(self.first.id)
        self.assertEqual(response.status_code, 200, response.text)
        self.assertEqual(response.json()["character_summary"]["coins"], 0)
        self.assert_state(0, (10, 8, 0))
        self.assertTrue(self.first.equipped)
        self.assertEqual(self.repair(self.first.id).status_code, 400)
        self.assert_state(0, (10, 8, 0))

    def test_all_repairs_charge_the_total_once(self) -> None:
        for _ in range(2):
            response = self.repair()
            self.assertEqual(response.status_code, 200, response.text)
            self.assert_state(0, (10, 10, 10))
        self.assertFalse(self.client.get("/shop").json()["has_repairable_items"])

    def test_insufficient_funds_do_not_partially_repair_or_charge(self) -> None:
        for coins, item_id in ((2499, "all"), (1499, self.first.id)):
            with self.subTest(coins=coins, item_id=item_id):
                self.character.coins = coins
                self.session.commit()
                response = self.repair(item_id)
                self.assertEqual(response.status_code, 400, response.text)
                self.assertEqual(response.json()["detail"], "Insufficient funds")
                self.assert_state(coins)

    def test_missing_shop_blocks_actions_but_not_reads(self) -> None:
        self.location.sell_multiplier = None
        self.session.commit()
        self.assertEqual(self.client.get("/shop/repair").status_code, 200)
        self.assertEqual(
            self.client.get(f"/shop/repair/{self.first.id}").status_code, 200
        )
        for item_id in (self.first.id, "all"):
            response = self.repair(item_id)
            self.assertEqual(response.status_code, 400, response.text)
            self.assertEqual(response.json()["detail"], "Shop not found")
            self.assert_state(2500)

    def test_platinum_and_rounded_zero_repairs_are_free(self) -> None:
        self.character.coins = 0
        self.session.commit()
        self.assertEqual(self.repair(self.free.id).status_code, 200)
        self.assert_state(0, (7, 8, 10))
        self.first.item.price_coins = 15
        self.second.item.price_coins = 0
        self.session.commit()
        self.assertEqual(self.repair().status_code, 200)
        self.assert_state(0, (10, 10, 10))

    def test_concurrent_repairs_do_not_charge_twice_with_stale_objects(self) -> None:
        schema = self.session.scalar(text("SELECT current_schema()"))
        engine = self.session.get_bind().engine
        item_id = self.first.id
        self.session.commit()
        barrier = Barrier(2)

        def repair_in_session(_: int) -> bool:
            with engine.connect() as connection:
                connection.execute(text(f'SET search_path TO "{schema}"'))
                connection.commit()
                with Session(bind=connection) as session:
                    character = session.get(Character, self.character_id)
                    entry = session.get(CharacterItem, item_id)
                    self.assertEqual((character.coins, entry.durability), (2500, 7))
                    barrier.wait(timeout=10)
                    try:
                        repair_items(session, self.character_id, item_id)
                    except ActionUnavailableError as exc:
                        self.assertEqual(str(exc), "Item not found")
                        return False
                    return True

        with ThreadPoolExecutor(max_workers=2) as executor:
            results = list(executor.map(repair_in_session, range(2)))
        self.assertEqual(sum(results), 1)
        self.assert_state(1000, (10, 8, 0))
