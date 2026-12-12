from collections.abc import Callable
from typing import Any
from uuid import UUID

from sqlalchemy import Select

from constants import RANK_FAME
from db.models import CharacterItem, CharacterQuestItem, Item, QuestItem
from gameplay.queries import character_items, character_quest_items

from . import basic
from . import items as item_conditions
from ._base import _DomainFilter


class Level(_DomainFilter):
    allowed = {
        "equal": basic.Equal,
        "not": basic.Not,
        "is": basic.Equal,
        "one_of": basic.OneOf,
        "more": basic.More,
        "less": basic.Less,
        "more_equal": basic.MoreEqual,
        "less_equal": basic.LessEqual,
        "between": basic.Between,
    }

    @property
    def self_value(self) -> int:
        return self.character.level

    def prepare_argument(self, value: Any) -> int:
        return int(value)


class Rank(_DomainFilter):
    allowed = {
        "equal": basic.Equal,
        "not": basic.Not,
        "is": basic.Equal,
        "one_of": basic.OneOf,
        "more": basic.More,
        "less": basic.Less,
        "more_equal": basic.MoreEqual,
        "less_equal": basic.LessEqual,
        "between": basic.Between,
    }

    @property
    def self_value(self) -> int:
        return RANK_FAME[self.character.rank]

    def prepare_argument(self, value: Any) -> int:
        return RANK_FAME[value]


class Coins(_DomainFilter):
    default_check = "more"
    allowed = {
        "equal": basic.Equal,
        "not": basic.Not,
        "is": basic.Equal,
        "one_of": basic.OneOf,
        "more": basic.More,
        "less": basic.Less,
        "more_equal": basic.MoreEqual,
        "less_equal": basic.LessEqual,
        "between": basic.Between,
    }

    @property
    def self_value(self) -> int:
        return self.character.coins

    def prepare_argument(self, value: Any) -> int:
        return int(value)


class Location(_DomainFilter):
    allowed = {
        "equal": basic.Is,
        "is": basic.Is,
        "not": basic.NotNonum,
        "not_nonum": basic.NotNonum,
        "one_of": basic.OneOf,
    }

    @property
    def self_value(self) -> str:
        return self.character.location.slug

    def prepare_argument(self, value: Any) -> str:
        if not isinstance(value, str):
            raise ValueError("Expected a location slug")
        return value


class _ItemDomainFilter(_DomainFilter):
    item_queryset: Callable[[UUID], Select]
    link_model: type[CharacterItem] | type[CharacterQuestItem]
    item_model: type[Item] | type[QuestItem]

    @property
    def self_value(self) -> UUID:
        return self.character.id

    def prepare_value(self, value: Any) -> dict:
        if not isinstance(value, dict):
            raise ValueError("Expected item conditions")
        return value

    def make_check(
        self,
        check_type: type[item_conditions._ItemFilter],
        value: UUID,
    ) -> item_conditions._ItemFilter:
        return check_type(
            value,
            queryset=self.item_queryset,
            link_model=self.link_model,
            item_model=self.item_model,
            session=self.session,
            character=self.character,
        )


class QuestItems(_ItemDomainFilter):
    allowed = {
        "have": item_conditions.Have,
        "have_any": item_conditions.HaveAny,
        "not_have": item_conditions.NotHave,
        "expired": item_conditions.NotHave,
        "quantity": item_conditions.Quantity,
    }

    item_queryset = staticmethod(character_quest_items)
    link_model = CharacterQuestItem
    item_model = QuestItem


class Inventory(_ItemDomainFilter):
    allowed = {
        "have": item_conditions.Have,
        "have_any": item_conditions.HaveAny,
        "not_have": item_conditions.NotHave,
        "expired": item_conditions.NotHave,
        "equipped": item_conditions.Equipped,
        "not_equipped": item_conditions.NotEquipped,
    }

    item_queryset = staticmethod(character_items)
    link_model = CharacterItem
    item_model = Item
