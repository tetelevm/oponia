from dataclasses import dataclass
from typing import Any

from sqlalchemy.orm import Session

from db.models import Character, CharacterItem, Item, ItemType
from constants import MIN_HEALTH, MIN_DAMAGE
from queries import character_items


@dataclass
class CharacterStats:
    health: int
    damage: int
    armor: int
    special_effects: dict[str, Any]


def calculate_character_stats(session: Session, character: Character) -> CharacterStats:
    statement = (
        character_items(character.id)
        .where(Item.type.not_in((ItemType.POTION, ItemType.SCROLL)))
        .where(CharacterItem.equipped.is_(True) | (Item.type == ItemType.ENHANCEMENT))
        .with_only_columns(Item)
    )
    stats = CharacterStats(
        health=character.health,
        damage=character.damage,
        armor=character.armor,
        special_effects=character.special_effects.copy(),
    )

    for item in session.scalars(statement).all():
        stats.health += item.health
        stats.damage += item.damage
        stats.armor += item.armor
        for key, value in item.special_effects.items():
            stats.special_effects[key] = stats.special_effects.get(key, 0) + value

    stats.health = max(MIN_HEALTH, stats.health)
    stats.damage = max(MIN_DAMAGE, stats.damage)

    return stats
