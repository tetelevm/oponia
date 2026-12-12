from datetime import UTC, datetime
from uuid import UUID

from sqlalchemy import Select, select
from sqlalchemy.orm import contains_eager

from db.models import (
    Character,
    CharacterItem,
    CharacterQuestItem,
    Enemy,
    EnemyLocation,
    Item,
    ItemLocation,
    Location,
    LocationConnection,
)


def locked_character(character_id: UUID) -> Select[tuple[Character]]:
    return (
        select(Character)
        .where(Character.id == character_id)
        .with_for_update(of=Character)
        .execution_options(populate_existing=True)
    )


def location_items(location_id: UUID) -> Select[tuple[Item]]:
    return (
        select(Item)
        .join(ItemLocation, ItemLocation.item_id == Item.id)
        .where(ItemLocation.location_id == location_id)
    )


def location_enemies(location_id: UUID) -> Select[tuple[Enemy]]:
    return (
        select(Enemy)
        .join(EnemyLocation, EnemyLocation.enemy_id == Enemy.id)
        .where(EnemyLocation.location_id == location_id)
    )


def connected_locations(source_id: UUID) -> Select[tuple[Location]]:
    return (
        select(Location)
        .join(LocationConnection, LocationConnection.target_id == Location.id)
        .where(LocationConnection.source_id == source_id)
    )


def character_items(
    character_id: UUID,
    *,
    active_only: bool = True,
) -> Select[tuple[CharacterItem]]:
    statement = (
        select(CharacterItem)
        .join(CharacterItem.item)
        .where(CharacterItem.character_id == character_id)
    )
    if active_only:
        statement = statement.where(
            CharacterItem.quantity > 0,
            (CharacterItem.expires_at > datetime.now(UTC))
            | CharacterItem.expires_at.is_(None),
        )
    return statement


def character_item(character_id: UUID, item_id: UUID) -> Select[tuple[CharacterItem]]:
    return (
        character_items(character_id)
        .where(CharacterItem.id == item_id)
        .options(contains_eager(CharacterItem.item))
    )


def sellable_character_items(character_id: UUID) -> Select[tuple[CharacterItem]]:
    return character_items(character_id).where(
        Item.price_coins.is_not(None) | Item.price_platinum.is_not(None),
    )


def repairable_character_items(character_id: UUID) -> Select[tuple[CharacterItem]]:
    return character_items(character_id).where(
        Item.durability > 0,
        CharacterItem.durability < Item.durability,
    )


def character_quest_items(
    character_id: UUID,
    *,
    active_only: bool = True,
) -> Select[tuple[CharacterQuestItem]]:
    statement = (
        select(CharacterQuestItem)
        .join(CharacterQuestItem.quest_item)
        .where(CharacterQuestItem.character_id == character_id)
    )
    if active_only:
        statement = statement.where(
            CharacterQuestItem.quantity > 0,
            (CharacterQuestItem.expires_at > datetime.now(UTC))
            | CharacterQuestItem.expires_at.is_(None),
        )
    return statement


def character_quest_item(
    character_id: UUID,
    item_id: UUID,
) -> Select[tuple[CharacterQuestItem]]:
    return (
        character_quest_items(character_id)
        .where(CharacterQuestItem.id == item_id)
        .options(contains_eager(CharacterQuestItem.quest_item))
    )
