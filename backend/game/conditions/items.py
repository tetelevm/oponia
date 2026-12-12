from abc import abstractmethod
from collections.abc import Callable
from typing import Any
from uuid import UUID

from sqlalchemy import Select, func, select
from sqlalchemy.orm import Session

from db.models import Character, CharacterItem, CharacterQuestItem, Item, QuestItem

from . import basic
from ._base import _DomainFilter, _PrimitiveFilter


class _ItemFilter(_PrimitiveFilter):
    def __init__(
        self,
        value: UUID,
        *,
        queryset: Callable[[UUID], Select],
        link_model: type[CharacterItem] | type[CharacterQuestItem],
        item_model: type[Item] | type[QuestItem],
        session: Session,
        character: Character,
    ) -> None:
        super().__init__(value, session=session, character=character)
        self.queryset = queryset
        self.item_link_model = link_model
        self.item_model = item_model

    def prepare_value(self, value: Any) -> str:
        if not isinstance(value, str):
            raise ValueError("Expected an item slug")
        return value

    def get_items(self, slugs: tuple[str, ...]) -> Select:
        if self.value is None or self.session is None:
            raise ValueError("Expected a session and character ID")

        return self.queryset(self.value).where(
            self.item_model.slug.in_(slugs),
        )


class _CheckItemsFilter(_ItemFilter):
    @abstractmethod
    def get_statement(self, slugs: tuple[str, ...]) -> Select:
        pass

    def execute(self, *slugs: str) -> bool:
        if not slugs:
            return False

        return bool(self.session.scalar(self.get_statement(slugs)))


class Have(_CheckItemsFilter):
    def get_statement(self, slugs: tuple[str, ...]) -> Select:
        return self.get_items(slugs).with_only_columns(
            func.count(self.item_model.id.distinct()) == len(set(slugs))
        )


class HaveAny(_CheckItemsFilter):
    def get_statement(self, slugs: tuple[str, ...]) -> Select:
        return select(self.get_items(slugs).exists())


class NotHave(_CheckItemsFilter):
    def get_statement(self, slugs: tuple[str, ...]) -> Select:
        return select(~self.get_items(slugs).exists())


class Equipped(_CheckItemsFilter):
    def get_statement(self, slugs: tuple[str, ...]) -> Select:
        return (
            self.get_items(slugs)
            .where(self.item_link_model.equipped.is_(True))
            .with_only_columns(
                func.count(self.item_model.id.distinct()) == len(set(slugs))
            )
        )


class NotEquipped(_CheckItemsFilter):
    def get_statement(self, slugs: tuple[str, ...]) -> Select:
        statement = self.get_items(slugs).where(
            self.item_link_model.equipped.is_(True),
        )
        return select(~statement.exists())


class _QuantityComparison(_DomainFilter):
    allowed = {
        "equal": basic.Equal,
        "not": basic.Not,
        "one_of": basic.OneOf,
        "more": basic.More,
        "less": basic.Less,
        "more_equal": basic.MoreEqual,
        "less_equal": basic.LessEqual,
        "between": basic.Between,
    }

    def __init__(self, value: int) -> None:
        super().__init__()
        self.value = value

    @property
    def self_value(self) -> int:
        return self.value

    def prepare_argument(self, value: Any) -> int:
        return int(value)


class Quantity(_ItemFilter):
    def prepare_value(self, value: Any) -> dict:
        if not isinstance(value, dict) or not value:
            raise ValueError("Expected quantities by item slug")

        for slug in value:
            super().prepare_value(slug)
        return value

    def get_statement(self, requirements: dict) -> Select:
        return self.get_items(tuple(requirements)).with_only_columns(
            self.item_model.slug,
            self.item_link_model.quantity,
        )

    def execute(self, requirements: dict) -> bool:
        quantities = dict(self.session.execute(self.get_statement(requirements)).all())

        return all(
            _QuantityComparison(quantities.get(slug, 0)).check(value)
            for slug, value in requirements.items()
        )
