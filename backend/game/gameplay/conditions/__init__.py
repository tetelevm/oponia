from sqlalchemy.orm import Session

from db.models import Character

from ._base import _DomainFilter
from .common import Coins, Inventory, Level, Location, QuestItems, Rank

FILTERS: dict[str, type[_DomainFilter]] = {
    "level": Level,
    "rank": Rank,
    "coins": Coins,
    "location": Location,
    "quest_items": QuestItems,
    "inventory": Inventory,
}


def check_conditions(
    session: Session,
    character: Character,
    conditions: dict[str, object],
) -> bool:
    if not isinstance(conditions, dict):
        return False

    try:
        for name, value in conditions.items():
            filter_type = FILTERS.get(name)
            if filter_type is None:
                return False
            if not filter_type(session=session, character=character).check(value):
                return False
    except Exception:
        return False

    return True
