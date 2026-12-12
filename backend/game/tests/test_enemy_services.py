from database_case import DatabaseTestCase
from exceptions import ActionUnavailableError
from db.models import Character, Enemy, EnemyLocation, Location
from gameplay.world.world import get_available_enemies, get_enemy


class AvailableEnemyTests(DatabaseTestCase):
    def test_enemies_are_ordered_and_restricted_to_current_location(self) -> None:
        forest = Location(slug="forest", name="Forest")
        character = Character(nickname="Hero", location=forest)
        self.session.add(character)
        cave = Location(slug="cave", name="Cave")
        for slug, order, location in (
            ("wolf", 2, forest),
            ("bear", -1, forest),
            ("spider", 2, forest),
            ("dragon", 0, cave),
        ):
            self.session.add(
                EnemyLocation(
                    enemy=Enemy(slug=slug, name=slug.title()),
                    location=location,
                    order=order,
                )
            )
        self.session.flush()
        enemies = get_available_enemies(self.session, character)
        self.assertEqual([enemy.slug for enemy in enemies], ["bear", "spider", "wolf"])
        self.assertEqual(get_enemy(self.session, character, "wolf").slug, "wolf")
        with self.assertRaisesRegex(ActionUnavailableError, "Enemy not found"):
            get_enemy(self.session, character, "dragon")
