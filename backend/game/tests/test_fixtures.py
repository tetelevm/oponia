from pathlib import Path
import shutil
from tempfile import TemporaryDirectory

from sqlalchemy import select, text, update
from sqlalchemy.exc import IntegrityError
import yaml

from database_case import DatabaseTestCase
from db.models import (
    Character,
    EnemyLocation,
    Image,
    ItemLocation,
    Location,
    LocationConnection,
)
from scripts.fixtures import FixtureLoader
from settings import REPO_ROOT


class FixtureTests(DatabaseTestCase):
    def setUp(self) -> None:
        super().setUp()
        self.root = Path(self.enterContext(TemporaryDirectory()))
        self.media = self.root / "media"
        self.source = self.root / "fixtures"
        shutil.copytree(REPO_ROOT / "fixtures/v-test", self.source)
        self.loader = FixtureLoader(self.session, self.source, self.media)

    def test_conditions_store_objects_and_track_top_level_changes(self) -> None:
        self.loader.load()
        connection = self.session.scalar(
            select(LocationConnection)
            .join(LocationConnection.target)
            .where(Location.slug == "forest_0004")
        )
        enemy = self.session.scalar(
            select(EnemyLocation)
            .join(EnemyLocation.location)
            .where(Location.slug == "river_0005")
        )
        item = self.session.scalar(select(ItemLocation))
        self.assertEqual(connection.conditions, {"level": {"more_equal": 2}})
        self.assertEqual(
            enemy.conditions, {"quest_items": {"expired": ["mermaid_defeated"]}}
        )
        self.assertEqual(item.conditions, {})
        for link in (connection, enemy, item):
            link.conditions["coins"] = {"more_equal": 10}
        self.session.commit()
        self.session.expire_all()

        for link in (connection, enemy, item):
            with self.subTest(model=type(link).__name__):
                self.assertEqual(link.conditions["coins"], {"more_equal": 10})
                with self.assertRaises(IntegrityError):
                    with self.session.begin_nested():
                        self.session.execute(
                            update(type(link))
                            .where(type(link).id == link.id)
                            .values(conditions=text("'[]'::jsonb"))
                        )

    def test_reload_updates_records_and_links_without_recreating_them(self) -> None:
        counts = self.loader.load()
        city = self.session.scalar(select(Location).where(Location.slug == "city_0001"))
        character = self.session.scalar(select(Character))
        city_id, character_id = city.id, character.id
        image_url = city.image.image
        files = set((self.media / "uploads").iterdir())
        self.session.rollback()

        self.assertEqual(self.loader.load(), counts)
        self.assertEqual(set((self.media / "uploads").iterdir()), files)
        character.coins = 555
        self.session.commit()
        path = self.source / "locations.yaml"
        rows = yaml.safe_load(path.read_text())
        row = next(row for row in rows if row["slug"] == "city_0001")
        row.update(name="Updated City", outgoing_connections=[])
        path.write_text(yaml.safe_dump(rows))
        path = self.source / "characters.yaml"
        rows = yaml.safe_load(path.read_text())
        rows[0].update(nickname="Renamed Traveler", location="village_0003")
        del rows[0]["coins"]
        path.write_text(yaml.safe_dump(rows))
        shutil.copyfile(
            self.source / "images/locations/loc_road.webp",
            self.source / "images/locations/loc_city.webp",
        )

        self.loader.load()
        city = self.session.get(Location, city_id)
        character = self.session.get(Character, character_id)
        self.assertEqual(city.name, "Updated City")
        self.assertEqual(city.outgoing_connections, [])
        self.assertEqual(character.nickname, "Renamed Traveler")
        self.assertEqual(character.location.slug, "village_0003")
        self.assertEqual(character.coins, 555)
        self.assertNotEqual(city.image.image, image_url)
        self.assertFalse((self.media / image_url.removeprefix("/media/")).exists())

    def test_failed_load_rolls_back_records_and_image_files(self) -> None:
        for existing in (False, True):
            with self.subTest(existing=existing):
                if existing:
                    self.loader.load()
                images = dict(self.session.execute(select(Image.id, Image.image)).all())
                files = {
                    path: path.read_bytes() for path in self.media.glob("uploads/*")
                }
                self.session.rollback()
                if existing:
                    shutil.copyfile(
                        self.source / "images/locations/loc_road.webp",
                        self.source / "images/locations/loc_city.webp",
                    )
                path = self.source / "enemies.yaml"
                original = path.read_text()
                path.write_text(
                    original.replace("location: road_0002", "location: missing")
                )
                with self.assertRaises(KeyError):
                    self.loader.load()
                self.assertEqual(
                    dict(self.session.execute(select(Image.id, Image.image)).all()),
                    images,
                )
                self.assertEqual(
                    {path: path.read_bytes() for path in self.media.glob("uploads/*")},
                    files,
                )
                if not existing:
                    self.assertIsNone(self.session.scalar(select(Location)))
                self.session.rollback()
                path.write_text(original)

    def test_remove_preserves_unrelated_records_and_shared_files(self) -> None:
        self.loader.load()
        image = self.session.scalar(select(Image).where(Image.label == "Sword"))
        shared_url = image.image
        self.session.add_all(
            [
                Image(label="Unrelated", image=shared_url),
                Location(slug="other", name="Other"),
            ]
        )
        self.session.commit()

        self.loader.remove()
        self.assertEqual(list(self.session.scalars(select(Image.label))), ["Unrelated"])
        self.assertEqual(list(self.session.scalars(select(Location.slug))), ["other"])
        self.assertIsNone(self.session.scalar(select(Character)))
        self.assertEqual(
            list(self.media.glob("uploads/*")),
            [
                self.media / shared_url.removeprefix("/media/"),
            ],
        )

    def test_occupied_location_prevents_partial_removal(self) -> None:
        self.loader.load()
        city = self.session.scalar(select(Location).where(Location.slug == "city_0001"))
        self.session.add(Character(nickname="Hero", location=city))
        self.session.commit()
        files = set(self.media.glob("uploads/*"))
        with self.assertRaises(IntegrityError):
            self.loader.remove()
        self.assertEqual(set(self.media.glob("uploads/*")), files)
        self.assertEqual(
            set(self.session.scalars(select(Character.nickname))), {"Traveler", "Hero"}
        )

    def test_remove_rejects_file_paths_outside_media(self) -> None:
        self.loader.load()
        outside = self.root / "outside.webp"
        outside.write_bytes(b"outside")
        image = self.session.scalar(select(Image).where(Image.label == "City"))
        image.image = "/media/../outside.webp"
        self.session.commit()
        with self.assertRaisesRegex(ValueError, "inside media"):
            self.loader.remove()
        self.assertEqual(outside.read_bytes(), b"outside")
        self.assertIsNotNone(self.session.scalar(select(Character)))
