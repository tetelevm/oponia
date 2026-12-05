from uuid import UUID

from sqlalchemy import select
from sqlalchemy.orm import Session, joinedload

from models import Character, CharacterItem, CharacterQuestItem, Item, QuestItem
from queries import character_items, character_quest_items


def get_current_character(session: Session) -> Character | None:
    # Temporary character selection until authentication is implemented.
    return session.scalar(
        select(Character).options(joinedload(Character.image)).limit(1)
    )


def get_inventory(
    session: Session, character_id: UUID,
) -> list[CharacterItem | CharacterQuestItem]:
    items = session.scalars(
        character_items(character_id, active_only=True)
        .options(
            joinedload(CharacterItem.item).joinedload(Item.icon),
            joinedload(CharacterItem.item).joinedload(Item.image),
        )
        .order_by(Item.name, CharacterItem.id)
    ).all()
    quest_items = session.scalars(
        character_quest_items(character_id, active_only=True)
        .where(QuestItem.visible.is_(True))
        .options(
            joinedload(CharacterQuestItem.quest_item).joinedload(QuestItem.icon),
            joinedload(CharacterQuestItem.quest_item).joinedload(QuestItem.image),
        )
        .order_by(QuestItem.name, CharacterQuestItem.id)
    ).all()
    return [*items, *quest_items]
