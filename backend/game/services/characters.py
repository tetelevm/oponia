from typing import Literal
from uuid import UUID

from sqlalchemy import Row, literal, select
from sqlalchemy.orm import Session, joinedload, load_only

from models import (
    Character, CharacterItem, CharacterQuestItem, Image, Item, ItemType, QuestItem,
)
from queries import character_items, character_quest_items


def get_current_character(session: Session) -> Character | None:
    # Temporary character selection until authentication is implemented.
    return session.scalar(
        select(Character).options(joinedload(Character.image)).limit(1)
    )


def get_inventory(
    session: Session, character_id: UUID, item_type: ItemType | Literal["quest_item"],
) -> list[Row]:
    if item_type == "quest_item":
        statement = (
            character_quest_items(character_id, active_only=True)
            .where(QuestItem.visible.is_(True))
            .outerjoin(Image, Image.id == QuestItem.icon_id)
            .with_only_columns(
                CharacterQuestItem.id, QuestItem.name, literal(False), Image,
            )
            .order_by(QuestItem.name, CharacterQuestItem.id)
        )
    else:
        statement = (
            character_items(character_id, active_only=True)
            .where(Item.type == item_type)
            .outerjoin(Image, Image.id == Item.icon_id)
            .with_only_columns(
                CharacterItem.id, Item.name, CharacterItem.equipped, Image,
            )
            .order_by(Item.name, CharacterItem.id)
        )
    return list(session.execute(statement).all())


def get_inventory_item(
    session: Session, character_id: UUID, item_type: ItemType | Literal["quest_item"],
    item_id: UUID,
) -> CharacterItem | CharacterQuestItem | None:
    if item_type == "quest_item":
        statement = (
            character_quest_items(character_id, active_only=True)
            .where(CharacterQuestItem.id == item_id, QuestItem.visible.is_(True))
            .options(
                load_only(CharacterQuestItem.id),
                joinedload(CharacterQuestItem.quest_item)
                .load_only(QuestItem.name, QuestItem.description)
                .joinedload(QuestItem.image),
            )
        )
    else:
        statement = (
            character_items(character_id, active_only=True)
            .where(CharacterItem.id == item_id, Item.type == item_type)
            .options(
                load_only(CharacterItem.id, CharacterItem.equipped),
                joinedload(CharacterItem.item)
                .load_only(
                    Item.name, Item.type, Item.description, Item.health, Item.damage,
                    Item.armor, Item.special_effects,
                )
                .joinedload(Item.image),
            )
        )
    return session.scalar(statement)
