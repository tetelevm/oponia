from dataclasses import dataclass
from typing import Any

from sqlalchemy import select
from sqlalchemy.orm import Session, joinedload

from db.models import Character, CharacterItem, Item, ItemType
from constants import MIN_HEALTH, MIN_DAMAGE
from exceptions import ActionUnavailableError
from gameplay.queries import character_items


@dataclass
class CharacterStats:
    health: int
    damage: int
    armor: int
    special_effects: dict[str, Any]


def get_current_character(session: Session) -> Character:
    # Temporary character selection until authentication is implemented.
    character = session.scalar(
        select(Character).options(joinedload(Character.image)).limit(1)
    )
    if character is None:
        raise ActionUnavailableError("Character not found")
    return character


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
