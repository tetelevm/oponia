import unittest
from unittest.mock import Mock, patch
from uuid import uuid4

from fastapi.testclient import TestClient
from sqlalchemy.orm import Session

from database import get_session
from main import app
from models import Character, Enemy, Image, Item, Location


class GameApiTests(unittest.TestCase):
    def setUp(self) -> None:
        self.location = Location(
            id=uuid4(),
            slug="village",
            name="Village",
            sell_multiplier=0,
            image=Image(label="Village", image="/media/village.webp", ascii_art="^^"),
        )
        self.character = Character(
            id=uuid4(),
            nickname="Hero",
            level=1,
            coins=0,
            platinum=0,
            experience=0,
            fame=0,
            rank="Novice",
            health=10,
            damage=1,
            armor=0,
            special_effects={},
            location=self.location,
        )
        self.session = Mock(spec=Session)
        self.session.scalar.return_value = self.character
        self.session.scalars.return_value.all.return_value = []
        self.session.execute.return_value.all.return_value = []
        self.session.execute.return_value.one_or_none.return_value = None
        app.dependency_overrides[get_session] = lambda: self.session
        self.addCleanup(app.dependency_overrides.clear)
        self.client = self.enterContext(TestClient(app))

    def test_pages_return_stored_rank_independently_of_fame(self) -> None:
        enemy = Enemy(
            slug="wolf",
            name="Wolf",
            health=10,
            damage=1,
            armor=0,
            special_effects={},
        )
        item = Item(
            slug="sword",
            name="Sword",
            level=1,
            quantity=1,
            health=0,
            damage=2,
            armor=0,
            special_effects={},
        )
        with (
            patch("services.enemies.get_enemy", return_value=enemy),
            patch("services.shop.get_shop_item", return_value=(item, True)),
        ):
            for path in (
                "/character",
                "/location",
                "/enemies",
                "/enemies/wolf",
                "/shop",
                "/shop/weapon",
                "/shop/weapon/sword",
            ):
                with self.subTest(path=path):
                    response = self.client.get(path)
                    self.assertEqual(response.status_code, 200)
                    self.assertEqual(
                        response.json()["character_summary"],
                        {
                            "level": 1,
                            "nickname": "Hero",
                            "coins": 0,
                            "platinum": 0,
                            "rank": "Novice",
                        },
                    )
                    self.assertEqual(
                        response.json()["location"],
                        {
                            "name": "Village",
                            "icon": None,
                        },
                    )

    def test_missing_character(self) -> None:
        self.session.scalar.return_value = None
        for method, path in (("GET", "/location"), ("POST", "/location/forest")):
            with self.subTest(method=method):
                response = self.client.request(method, path)
                self.assertEqual(response.status_code, 404)
                self.assertEqual(response.json()["detail"], "Character not found")

    def test_shop_exists_for_zero_multiplier_but_not_null(self) -> None:
        for multiplier, status in ((0, 200), (None, 404)):
            with self.subTest(multiplier=multiplier):
                self.location.sell_multiplier = multiplier
                self.assertEqual(self.client.get("/shop").status_code, status)

    def test_location_images_support_url_ascii_and_missing_ascii(self) -> None:
        self.location.icon = Image(
            label="Village icon",
            image="/media/village-icon.webp",
            ascii_art="V",
        )
        self.session.execute.return_value.all.return_value = [
            (Location(slug="forest", name="Forest", icon=self.location.image), {}),
            (Location(slug="cave", name="Cave"), {}),
        ]
        for image_format, value in (("url", "/media/village.webp"), ("ascii", "^^")):
            with self.subTest(image_format=image_format):
                response = self.client.get(
                    "/location",
                    params={"image_format": image_format},
                )
                self.assertEqual(response.status_code, 200)
                body = response.json()
                self.assertEqual(
                    body["location"],
                    {
                        "name": "Village",
                        "icon": {
                            "format": image_format,
                            "value": (
                                "V"
                                if image_format == "ascii"
                                else "/media/village-icon.webp"
                            ),
                        },
                    },
                )
                self.assertEqual(
                    body["image"],
                    {"format": image_format, "value": value},
                )
                self.assertEqual(
                    body["available_locations"],
                    [
                        {"slug": "forest", "name": "Forest", "icon": body["image"]},
                        {"slug": "cave", "name": "Cave", "icon": None},
                    ],
                )
        self.location.image.ascii_art = None
        self.location.icon.ascii_art = None
        body = self.client.get("/location", params={"image_format": "ascii"}).json()
        self.assertIsNone(body["image"])
        self.assertIsNone(body["location"]["icon"])
        self.assertIsNone(body["available_locations"][0]["icon"])

    def test_missing_enemy_and_items(self) -> None:
        item_id = uuid4()
        for path, detail in (
            ("/enemies/missing", "Enemy not found"),
            ("/shop/weapon/missing", "Item not found"),
            (f"/shop/sell/{item_id}", "Item not found"),
            (f"/inventory/weapon/{item_id}", "Item not found"),
            (f"/inventory/quest_item/{item_id}", "Item not found"),
        ):
            with self.subTest(path=path):
                self.session.scalar.side_effect = [
                    self.character,
                    self.character,
                    None,
                ]
                response = self.client.get(path)
                self.assertEqual(response.status_code, 404)
                self.assertEqual(response.json()["detail"], detail)
