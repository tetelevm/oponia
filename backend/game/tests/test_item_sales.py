from concurrent.futures import ThreadPoolExecutor
from datetime import UTC, datetime, timedelta
from threading import Barrier
from uuid import UUID, uuid4

from fastapi.testclient import TestClient
from sqlalchemy import text
from sqlalchemy.orm import Session

from database import get_session
from database_case import DatabaseTestCase
from dependencies import get_current_character
from exceptions import ActionUnavailableError
from main import app
from models import Character, CharacterItem, Item, ItemType, Location
from services.shop import sell_item


class ItemSaleTests(DatabaseTestCase):
    def setUp(self) -> None:
        super().setUp()
        self.location = Location(
            slug="village",
            name="Village",
            sell_multiplier=0.5,
        )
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

    def add_item(self, **values) -> CharacterItem:
        item = Item(
            slug="item-" + uuid4().hex,
            name="Item",
            type=ItemType.WEAPON,
            price_coins=values.pop("price_coins", None),
            price_platinum=values.pop("price_platinum", None),
        )
        owned_item = CharacterItem(
            item=item,
            character=values.pop("character", self.character),
            **values,
        )
        self.session.add(owned_item)
        self.session.commit()
        return owned_item

    def sell(self, item_id: UUID):
        return self.client.post(f"/shop/sell/{item_id}")

    def test_sales_persist_rounded_balances_and_remove_only_owned_entry(self) -> None:
        for coins, platinum, multiplier, earned_coins, earned_platinum in (
            (5, None, 0.5, 3, 0),
            (4, None, 0.5, 2, 0),
            (1, None, 0.1, 1, 0),
            (0, None, 0, 1, 0),
            (None, 13, 0.9, 0, 3),
            (None, 12, 0.1, 0, 2),
            (None, 1, 0, 0, 1),
            (5, 13, 0.5, 3, 3),
        ):
            with self.subTest(coins=coins, platinum=platinum, multiplier=multiplier):
                self.location.sell_multiplier = multiplier
                owned_item = self.add_item(
                    price_coins=coins,
                    price_platinum=platinum,
                )
                item_id, catalog_id = owned_item.id, owned_item.item_id
                expected_coins = self.character.coins + earned_coins
                expected_platinum = self.character.platinum + earned_platinum

                response = self.sell(item_id)
                self.assertEqual(response.status_code, 200, response.text)
                self.assertEqual(
                    response.json()["character_summary"]["coins"], expected_coins
                )
                self.assertEqual(
                    response.json()["character_summary"]["platinum"], expected_platinum
                )
                self.assertEqual(
                    response.json()["location"],
                    {
                        "name": "Village",
                        "icon": None,
                    },
                )

                self.session.expire_all()
                self.assertEqual(self.character.coins, expected_coins)
                self.assertEqual(self.character.platinum, expected_platinum)
                self.assertIsNone(self.session.get(CharacterItem, item_id))
                self.assertIsNotNone(self.session.get(Item, catalog_id))

    def test_repeated_sale_does_not_pay_twice(self) -> None:
        owned_item = self.add_item(price_coins=5)
        item_id = owned_item.id
        self.assertEqual(self.sell(item_id).status_code, 200)
        self.assertEqual(self.sell(item_id).status_code, 404)
        self.session.expire_all()
        self.assertEqual(self.character.coins, 103)

    def test_unavailable_items_are_rejected_without_payment(self) -> None:
        foreign_character = Character(nickname="Other", location=self.location)
        entries = [
            self.add_item(price_coins=5, character=foreign_character),
            self.add_item(price_coins=5, quantity=0),
            self.add_item(
                price_coins=5,
                expires_at=datetime.now(UTC) - timedelta(seconds=1),
            ),
            self.add_item(),
        ]
        item_ids = [uuid4(), entries[0].item_id, *(entry.id for entry in entries)]
        for item_id in item_ids:
            with self.subTest(item_id=item_id):
                self.assertEqual(self.sell(item_id).status_code, 404)
                self.session.expire_all()
                self.assertEqual(self.character.coins, 100)
                self.assertEqual(self.character.platinum, 10)
                for entry in entries:
                    self.assertIsNotNone(self.session.get(CharacterItem, entry.id))

    def test_missing_shop_prevents_coin_and_platinum_sales(self) -> None:
        self.location.sell_multiplier = None
        for prices in ({"price_coins": 5}, {"price_platinum": 13}):
            with self.subTest(prices=prices):
                owned_item = self.add_item(**prices)
                response = self.sell(owned_item.id)
                self.assertEqual(response.status_code, 404)
                self.assertEqual(response.json()["detail"], "Shop not found")
                self.session.expire_all()
                self.assertIsNotNone(self.session.get(CharacterItem, owned_item.id))
                self.assertEqual(self.character.coins, 100)
                self.assertEqual(self.character.platinum, 10)

    def test_concurrent_sales_do_not_duplicate_or_lose_payment(self) -> None:
        schema = self.session.scalar(text("SELECT current_schema()"))
        engine = self.session.get_bind().engine
        for same_item in (True, False):
            with self.subTest(same_item=same_item):
                first = self.add_item(price_coins=5)
                second = first if same_item else self.add_item(price_coins=5)
                item_ids = (first.id, second.id)
                initial_coins = self.character.coins
                self.session.commit()
                barrier = Barrier(2)

                def sell_in_session(item_id: UUID) -> bool:
                    with engine.connect() as connection:
                        connection.execute(text(f'SET search_path TO "{schema}"'))
                        connection.commit()
                        with Session(bind=connection) as session:
                            barrier.wait(timeout=10)
                            try:
                                sell_item(session, self.character_id, item_id)
                            except ActionUnavailableError:
                                return False
                            return True

                with ThreadPoolExecutor(max_workers=2) as executor:
                    results = list(executor.map(sell_in_session, item_ids))

                self.assertEqual(sum(results), 1 if same_item else 2)
                self.session.expire_all()
                self.assertEqual(self.character.coins, initial_coins + 3 * sum(results))
                for item_id in item_ids:
                    self.assertIsNone(self.session.get(CharacterItem, item_id))
