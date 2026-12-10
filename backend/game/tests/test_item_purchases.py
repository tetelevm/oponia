from concurrent.futures import ThreadPoolExecutor
from datetime import UTC, datetime, timedelta
from threading import Barrier

from fastapi.testclient import TestClient
from sqlalchemy import select, text
from sqlalchemy.orm import Session

from constants.inventory import ITEM_IN_INVENTORY_LIMIT
from database import get_session
from database_case import DatabaseTestCase
from dependencies import get_current_character
from exceptions import ActionUnavailableError
from main import app
from models import Character, CharacterItem, Item, ItemLocation, ItemType, Location
from services.shop import buy_item


class ItemPurchaseTests(DatabaseTestCase):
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
        self.item = Item(
            slug="potion",
            name="Potion",
            type=ItemType.POTION,
            price_coins=7,
            price_platinum=2,
            quantity=4,
            durability=9,
            lifetime=timedelta(days=1),
        )
        self.placement = ItemLocation(
            item=self.item,
            location=self.location,
        )
        self.session.add_all([self.character, self.placement])
        self.session.commit()
        self.character_id = self.character.id
        app.dependency_overrides[get_session] = lambda: self.session
        app.dependency_overrides[get_current_character] = lambda: self.session.get(
            Character,
            self.character_id,
        )
        self.addCleanup(app.dependency_overrides.clear)
        self.client = self.enterContext(TestClient(app))

    def buy(self, quantity=1, path="/shop/potion/potion"):
        return self.client.post(path, json={"quantity": quantity})

    def inventory(self) -> list[CharacterItem]:
        return list(
            self.session.scalars(
                select(CharacterItem).where(
                    CharacterItem.character_id == self.character_id
                ),
            )
        )

    def assert_no_purchase(self) -> None:
        self.session.expire_all()
        self.assertEqual(self.character.coins, 100)
        self.assertEqual(self.character.platinum, 10)
        self.assertEqual(self.inventory(), [])

    def test_purchase_charges_total_and_creates_inventory_entries(self) -> None:
        existing = CharacterItem(
            character=self.character,
            item=self.item,
            quantity=2,
            durability=3,
        )
        self.session.add(existing)
        self.session.commit()
        existing_id = existing.id
        before = datetime.now(UTC)
        response = self.buy(3)
        after = datetime.now(UTC)
        self.assertEqual(response.status_code, 200, response.text)
        self.assertEqual(response.json()["character_summary"]["coins"], 79)
        self.assertEqual(response.json()["character_summary"]["platinum"], 4)
        self.assertEqual(
            response.json()["location"],
            {
                "name": "Village",
                "icon": None,
            },
        )

        self.session.expunge_all()
        character = self.session.get(Character, self.character_id)
        self.assertEqual((character.coins, character.platinum), (79, 4))
        entries = self.inventory()
        self.assertEqual(len(entries), 4)
        for entry in entries:
            if entry.id == existing_id:
                self.assertEqual((entry.quantity, entry.durability), (2, 3))
                self.assertIsNone(entry.expires_at)
                continue
            self.assertEqual(entry.item.slug, "potion")
            self.assertEqual((entry.quantity, entry.durability), (4, 9))
            self.assertFalse(entry.equipped)
            self.assertGreaterEqual(entry.expires_at, before + timedelta(days=1))
            self.assertLessEqual(entry.expires_at, after + timedelta(days=1))

    def test_coin_platinum_and_free_purchases_allow_exact_balances(self) -> None:
        self.location.sell_multiplier = 0
        self.item.lifetime = None
        self.item.durability = None
        for coins, platinum, quantity in ((50, None, 2), (None, 5, 2), (0, None, 1)):
            with self.subTest(coins=coins, platinum=platinum):
                self.item.price_coins = coins
                self.item.price_platinum = platinum
                self.session.commit()
                response = self.buy(quantity)
                self.assertEqual(response.status_code, 200, response.text)
        self.session.expire_all()
        self.assertEqual((self.character.coins, self.character.platinum), (0, 0))
        entries = self.inventory()
        self.assertEqual(len(entries), 5)
        self.assertTrue(all(entry.expires_at is None for entry in entries))
        self.assertTrue(all(entry.durability is None for entry in entries))

    def test_insufficient_funds_preserve_balances_and_inventory(self) -> None:
        for coins, platinum in ((101, None), (None, 11), (1, 11), (101, 1)):
            with self.subTest(coins=coins, platinum=platinum):
                self.item.price_coins = coins
                self.item.price_platinum = platinum
                self.session.commit()
                response = self.buy()
                self.assertEqual(response.status_code, 400)
                self.assertEqual(response.json()["detail"], "Insufficient funds")
                self.assert_no_purchase()

    def test_inventory_limit_counts_active_entries_of_the_same_type(self) -> None:
        limit = ITEM_IN_INVENTORY_LIMIT[ItemType.POTION]
        self.session.add_all(
            CharacterItem(
                character=self.character,
                item=self.item,
                quantity=4,
                equipped=True,
            )
            for _ in range(limit - 1)
        )
        self.session.add_all(
            [
                CharacterItem(character=self.character, item=self.item, quantity=0),
                CharacterItem(
                    character=self.character,
                    item=self.item,
                    expires_at=datetime.now(UTC) - timedelta(seconds=1),
                ),
                CharacterItem(
                    character=Character(nickname="Other", location=self.location),
                    item=self.item,
                ),
                CharacterItem(
                    character=self.character,
                    item=Item(slug="sword", name="Sword", type=ItemType.WEAPON),
                ),
            ]
        )
        self.session.commit()
        initial_count = len(self.inventory())
        detail = "Inventory limit exceeded for potion items."

        for quantity, status, coins, platinum, count in (
            (2, 400, 100, 10, initial_count),
            (1, 200, 93, 8, initial_count + 1),
            (1, 400, 93, 8, initial_count + 1),
        ):
            with self.subTest(quantity=quantity, count=count):
                response = self.buy(quantity)
                self.assertEqual(response.status_code, status, response.text)
                if status == 400:
                    self.assertEqual(response.json()["detail"], detail)
                self.session.expire_all()
                self.assertEqual(self.character.coins, coins)
                self.assertEqual(self.character.platinum, platinum)
                self.assertEqual(len(self.inventory()), count)

    def test_unavailable_purchases_do_not_change_inventory_or_balances(self) -> None:
        for path in ("/shop/potion/missing", "/shop/weapon/potion"):
            with self.subTest(path=path):
                response = self.buy(path=path)
                self.assertEqual(response.status_code, 400)
                self.assertEqual(response.json()["detail"], "Item not found")
                self.assert_no_purchase()

        self.item.price_coins = self.item.price_platinum = None
        self.session.commit()
        self.assertEqual(self.buy().json()["detail"], "Item cannot be bought")
        self.assert_no_purchase()

        self.item.price_coins = 7
        self.location.sell_multiplier = None
        self.session.commit()
        self.assertEqual(self.buy().json()["detail"], "Shop not found")
        self.assert_no_purchase()

        self.location.sell_multiplier = 0.5
        self.placement.location = Location(slug="cave", name="Cave")
        self.session.commit()
        self.assertEqual(self.buy().json()["detail"], "Item not found")
        self.assert_no_purchase()

    def test_invalid_quantities_are_rejected(self) -> None:
        for quantity in (0, -1, 1.5, True, "2", None):
            with self.subTest(quantity=quantity):
                self.assertEqual(self.buy(quantity).status_code, 422)
        self.assertEqual(
            self.client.post("/shop/potion/potion", json={}).status_code, 422
        )
        self.assert_no_purchase()
        with self.assertRaises(ActionUnavailableError):
            buy_item(self.session, self.character_id, ItemType.POTION, "potion", 0)
        self.assert_no_purchase()

    def test_concurrent_purchases_cannot_spend_the_same_balance(self) -> None:
        self.item.price_coins = 100
        self.item.price_platinum = None
        self.session.commit()
        schema = self.session.scalar(text("SELECT current_schema()"))
        engine = self.session.get_bind().engine
        self.session.commit()
        barrier = Barrier(2)

        def buy_in_session(_: int) -> bool:
            with engine.connect() as connection:
                connection.execute(text(f'SET search_path TO "{schema}"'))
                connection.commit()
                with Session(bind=connection) as session:
                    character = session.get(Character, self.character_id)
                    self.assertEqual(character.coins, 100)
                    barrier.wait(timeout=10)
                    try:
                        buy_item(
                            session, self.character_id, ItemType.POTION, "potion", 1
                        )
                    except ActionUnavailableError as exc:
                        self.assertEqual(str(exc), "Insufficient funds")
                        return False
                    return True

        with ThreadPoolExecutor(max_workers=2) as executor:
            results = list(executor.map(buy_in_session, range(2)))
        self.assertEqual(sum(results), 1)
        self.session.expire_all()
        self.assertEqual(self.character.coins, 0)
        self.assertEqual(len(self.inventory()), 1)
