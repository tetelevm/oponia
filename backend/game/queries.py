from datetime import UTC, datetime
from typing import Protocol
from uuid import UUID

from sqlalchemy import Select, select

from models import CharacterItem, CharacterQuestItem


class QuerySet[T](Protocol):
    def __call__(
        self, character_id: UUID, *, active_only: bool = False,
    ) -> Select[tuple[T]]: ...


def character_items(
    character_id: UUID, *, active_only: bool = False,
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


def character_quest_items(
    character_id: UUID, *, active_only: bool = False,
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
