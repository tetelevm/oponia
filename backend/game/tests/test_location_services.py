from fastapi.testclient import TestClient

from database_case import DatabaseTestCase
from database import get_session
from main import app
from models import Character, Image, Location, LocationConnection


class LocationMovementTests(DatabaseTestCase):
    def setUp(self) -> None:
        super().setUp()
        village = Location(slug="village", name="Village", sell_multiplier=0.5)
        forest = Location(
            slug="forest",
            name="Forest",
            description="A dark forest.",
            image=Image(label="Forest", image="/media/forest.webp", ascii_art="^^"),
            icon=Image(label="Forest icon", image="/media/tree.webp", ascii_art="T"),
        )
        tower = Location(slug="tower", name="Tower")
        self.character = Character(nickname="Hero", location=village, coins=123)
        self.session.add_all(
            [
                self.character,
                LocationConnection(source=village, target=forest),
                LocationConnection(source=forest, target=village),
                LocationConnection(source=tower, target=village),
            ]
        )
        self.session.commit()
        app.dependency_overrides[get_session] = lambda: self.session
        self.addCleanup(app.dependency_overrides.clear)
        self.client = TestClient(app)
        self.addCleanup(self.client.close)

    def test_move_returns_destination_page_and_persists_location(self) -> None:
        response = self.client.post(
            "/location/forest",
            params={"image_format": "ascii"},
        )
        self.assertEqual(response.status_code, 200)
        body = response.json()
        self.assertEqual(
            body["location"],
            {
                "name": "Forest",
                "icon": {"format": "ascii", "value": "T"},
            },
        )
        self.assertEqual(body["description"], "A dark forest.")
        self.assertEqual(body["image"], {"format": "ascii", "value": "^^"})
        self.assertIsNone(body["sell_multiplier"])
        self.assertEqual(
            body["available_locations"],
            [
                {"slug": "village", "name": "Village", "icon": None},
            ],
        )
        self.assertEqual(body["character_summary"]["coins"], 123)

        self.session.expunge_all()
        page = self.client.get("/location").json()
        self.assertEqual(
            page["location"],
            {
                "name": "Forest",
                "icon": {"format": "url", "value": "/media/tree.webp"},
            },
        )
        self.assertEqual(page["image"]["value"], "/media/forest.webp")
        self.assertEqual(self.client.get("/shop").status_code, 404)
        response = self.client.post("/location/village")
        self.assertEqual(response.status_code, 200)
        self.assertEqual(
            response.json()["location"],
            {
                "name": "Village",
                "icon": None,
            },
        )
        self.assertEqual(self.client.get("/shop").status_code, 200)

    def test_unavailable_destinations_do_not_move_character(self) -> None:
        for slug in ("missing", "tower", "village"):
            with self.subTest(slug=slug):
                response = self.client.post(f"/location/{slug}")
                self.assertEqual(response.status_code, 404)
                self.assertEqual(response.json()["detail"], "Location not available")
                self.session.expire_all()
                page = self.client.get("/location").json()
                self.assertEqual(page["location"], {"name": "Village", "icon": None})
