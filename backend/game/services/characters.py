from typing import Literal
from uuid import UUID

from sqlalchemy import Row, func, literal, select, update
from sqlalchemy.orm import Session, contains_eager, defaultload, joinedload

from database import with_commit
from exceptions import ActionUnavailableError
from models import (
    Character,
    CharacterItem,
    CharacterQuestItem,
    Image,
    Item,
    ItemType,
    QuestItem,
)
from constants.inventory import EQUIPPED_ITEM_LIMITS
from queries import (
    locked_character,
    character_item,
    character_items,
    character_quest_item,
    character_quest_items,
)


def get_current_character(session: Session) -> Character:
    # Temporary character selection until authentication is implemented.
    character = session.scalar(
        select(Character).options(joinedload(Character.image)).limit(1)
    )
    if character is None:
        raise ActionUnavailableError("Character not found")
    return character


def get_equipped_items(session: Session, character_id: UUID) -> list[CharacterItem]:
    statement = (
        character_items(character_id)
        .where(CharacterItem.equipped.is_(True))
        .options(contains_eager(CharacterItem.item))
        .order_by(Item.type, CharacterItem.id)
    )
    return list(session.scalars(statement).all())


def get_inventory_counts(session: Session, character_id: UUID) -> dict[ItemType, int]:
    statement = (
        character_items(character_id)
        .with_only_columns(Item.type, func.count(CharacterItem.id))
        .group_by(Item.type)
    )
    return dict(session.execute(statement).all())


def get_inventory(
    session: Session,
    character_id: UUID,
    item_type: ItemType | Literal["quest_item"],
) -> list[Row]:
    if item_type == "quest_item":
        statement = (
            character_quest_items(character_id)
            .where(QuestItem.visible.is_(True))
            .outerjoin(Image, Image.id == QuestItem.icon_id)
            .with_only_columns(
                CharacterQuestItem.id,
                QuestItem.name,
                literal(False),
                Image,
            )
            .order_by(QuestItem.name, CharacterQuestItem.id)
        )
    else:
        statement = (
            character_items(character_id)
            .where(Item.type == item_type)
            .outerjoin(Image, Image.id == Item.icon_id)
            .with_only_columns(
                CharacterItem.id,
                Item.name,
                CharacterItem.equipped,
                Image,
            )
            .order_by(Item.name, CharacterItem.id)
        )
    return list(session.execute(statement).all())


def get_inventory_item(
    session: Session,
    character_id: UUID,
    item_type: ItemType | Literal["quest_item"],
    item_id: UUID,
) -> CharacterItem | CharacterQuestItem:
    if item_type == "quest_item":
        statement = (
            character_quest_item(character_id, item_id)
            .where(QuestItem.visible.is_(True))
            .options(
                defaultload(CharacterQuestItem.quest_item).joinedload(QuestItem.image),
            )
        )
    else:
        statement = (
            character_item(character_id, item_id)
            .where(Item.type == item_type)
            .options(
                defaultload(CharacterItem.item).joinedload(Item.image),
            )
        )
    entry = session.scalar(statement)
    if entry is None:
        raise ActionUnavailableError("Item not found")
    return entry


@with_commit
def equip_inventory_item(
    session: Session,
    character_id: UUID,
    item_id: UUID,
) -> CharacterItem:
    character = session.scalar(locked_character(character_id))
    if character is None:
        raise ActionUnavailableError("Character not found")

    entry = session.scalar(
        character_item(character_id, item_id).execution_options(populate_existing=True)
    )
    if entry is None:
        raise ActionUnavailableError("Item not found")

    if entry.item.type not in EQUIPPED_ITEM_LIMITS:
        return entry

    if entry.equipped:
        entry.equipped = False
        return entry

    if entry.durability == 0:
        raise ActionUnavailableError("Broken items cannot be equipped")

    if character.level < entry.item.level:
        raise ActionUnavailableError(
            f"This item requires level {entry.item.level} to equip."
        )

    equipped_extra_ids = (
        character_items(character_id)
        .where(CharacterItem.equipped.is_(True))
        .where(Item.type == entry.item.type)
        .order_by(CharacterItem.id)
        .offset(EQUIPPED_ITEM_LIMITS[entry.item.type] - 1)
        .with_only_columns(CharacterItem.id)
    )
    session.execute(
        update(CharacterItem)
        .where(CharacterItem.id.in_(equipped_extra_ids))
        .values(equipped=False)
    )
    entry.equipped = True

    return entry
