import unittest

from models import Character, Consumable, Fight, Monster, SuperAttack


class FightModelTests(unittest.TestCase):
    def test_json_round_trip_preserves_participant_types_and_state(self) -> None:
        character = Character(
            health=15,
            hit_count=2,
            normal_attacks_since_super=1,
            super_attacks={"strike": SuperAttack(required_attacks=2, used=True)},
            potions=[Consumable(type="potion", quantity=2, health=5)],
            consumable_used=True,
        )
        monster = Monster(health=10, special_effects={"poison": 3})
        fight = Fight(
            type="pve",
            participants={"players": [character], "monsters": [monster]},
            turn_count=3,
        )

        restored = Fight.model_validate_json(fight.model_dump_json())

        self.assertEqual(restored, fight)
        self.assertIsInstance(restored.participants["players"][0], Character)
        self.assertIsInstance(restored.participants["monsters"][0], Monster)
