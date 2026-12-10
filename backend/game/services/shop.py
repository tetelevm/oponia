from datetime import UTC, datetime
from decimal import Decimal, ROUND_HALF_UP
from typing import Literal
from uuid import UUID

from sqlalchemy import Row, func, select
from sqlalchemy.orm import Session, contains_eager, joinedload

from conditions import check_conditions
from constants.game import SELL_MULTIPLIER_PLATINUM
from constants.inventory import ITEM_IN_INVENTORY_LIMIT
from database import with_commit
from exceptions import ActionUnavailableError
from models import (
    Character,
    CharacterItem,
    Image,
    Item,
    ItemLocation,
    ItemType,
    Location,
)
from queries import (
    character_item,
    character_items,
    location_items,
    locked_character,
    repairable_character_items,
    sellable_character_items,
)


def get_sell_multiplier(location: Location) -> float:
    if location.sell_multiplier is None:
        raise ActionUnavailableError("Shop not found")
    return location.sell_multiplier


def get_shop_item_types(session: Session, location: Location) -> list[ItemType]:
    get_sell_multiplier(location)
    statement = (
        location_items(location.id)
        .with_only_columns(Item.type)
        .distinct()
        .order_by(Item.type)
    )
    return list(session.scalars(statement).all())


def check_repairable_items(session: Session, character: Character) -> bool:
    statement = repairable_character_items(character.id).exists()
    return bool(session.scalar(select(statement)))


def get_repair_items(session: Session, character_id: UUID) -> list[CharacterItem]:
    statement = (
        repairable_character_items(character_id)
        .options(contains_eager(CharacterItem.item).joinedload(Item.icon))
        .order_by(Item.name, CharacterItem.id)
    )
    return list(session.scalars(statement).all())


def get_repair_item(
    session: Session, character_id: UUID, item_id: UUID
) -> CharacterItem:
    statement = (
        repairable_character_items(character_id)
        .where(CharacterItem.id == item_id)
        .options(contains_eager(CharacterItem.item).joinedload(Item.image))
    )
    entry = session.scalar(statement)
    if entry is None:
        raise ActionUnavailableError("Item not found")
    return entry


@with_commit
def repair_items(
    session: Session, character_id: UUID, item_id: UUID | Literal["all"]
) -> Character:
    character = session.scalar(locked_character(character_id))
    if character is None:
        raise ActionUnavailableError("Character not found")

    multiplier = session.scalar(
        select(Location.sell_multiplier).where(Location.id == character.location_id)
    )
    if multiplier is None:
        raise ActionUnavailableError("Shop not found")

    statement = repairable_character_items(character.id)
    if item_id != "all":
        statement = statement.where(CharacterItem.id == item_id)
    entries = list(
        session.scalars(
            statement.options(contains_eager(CharacterItem.item))
            .order_by(CharacterItem.id)
            .with_for_update(of=CharacterItem)
            .execution_options(populate_existing=True)
        ).all()
    )
    if item_id != "all" and not entries:
        raise ActionUnavailableError("Item not found")

    coins = sum(
        (entry.item.durability - entry.durability)
        * ((entry.item.price_coins or 0) // 2 // entry.item.durability)
        for entry in entries
    )
    if character.coins < coins:
        raise ActionUnavailableError("Insufficient funds")

    character.coins -= coins
    for entry in entries:
        entry.durability = entry.item.durability
    return character


def get_shop_items(
    session: Session,
    character: Character,
    item_type: ItemType,
) -> list[Item]:
    statement = (
        location_items(character.location_id)
        .where(Item.type == item_type)
        .options(joinedload(Item.icon))
        .order_by(ItemLocation.order, Item.slug)
    )
    return list(session.scalars(statement).all())


def get_shop_item(
    session: Session,
    character: Character,
    item_type: ItemType,
    slug: str,
) -> tuple[Item, bool]:
    statement = (
        location_items(character.location_id)
        .add_columns(ItemLocation.conditions)
        .where(Item.type == item_type, Item.slug == slug)
        .options(joinedload(Item.icon), joinedload(Item.image))
    )
    row = session.execute(statement).one_or_none()
    if row is None:
        raise ActionUnavailableError("Item not found")
    item, conditions = row
    can_buy = character.level >= item.level and check_conditions(
        session, character, conditions
    )
    return item, can_buy


def get_sell_items(session: Session, character_id: UUID) -> list[Row]:
    statement = (
        sellable_character_items(character_id)
        .outerjoin(Image, Image.id == Item.icon_id)
        .with_only_columns(
            CharacterItem.id,
            Item.type,
            Item.name,
            Image,
            Item.price_coins,
            Item.price_platinum,
        )
        .order_by(Item.name, CharacterItem.id)
    )
    return list(session.execute(statement).all())


def get_sell_item(
    session: Session,
    character_id: UUID,
    item_id: UUID,
) -> CharacterItem:
    statement = (
        sellable_character_items(character_id)
        .where(CharacterItem.id == item_id)
        .options(joinedload(CharacterItem.item).joinedload(Item.image))
    )
    entry = session.scalar(statement)
    if entry is None:
        raise ActionUnavailableError("Item not found")
    return entry


def _sell_price(price: int | None, multiplier: float) -> int:
    if price is None:
        return 0
    amount = Decimal(price) * Decimal(str(multiplier))
    return max(1, int(amount.quantize(Decimal(1), rounding=ROUND_HALF_UP)))


@with_commit
def sell_item(
    session: Session,
    character_id: UUID,
    item_id: UUID,
) -> Character:
    character = session.scalar(locked_character(character_id))
    if character is None:
        raise ActionUnavailableError("Character not found")

    owned_item = session.scalar(
        character_item(character.id, item_id)
        .with_for_update(of=CharacterItem)
        .execution_options(populate_existing=True)
    )
    if owned_item is None:
        raise ActionUnavailableError("Item not found")

    multiplier = session.scalar(
        select(Location.sell_multiplier).where(Location.id == character.location_id)
    )
    if multiplier is None:
        raise ActionUnavailableError("Shop not found")

    item = owned_item.item
    if item.price_coins is None and item.price_platinum is None:
        raise ActionUnavailableError("Item cannot be sold")

    character.coins += _sell_price(item.price_coins, multiplier)
    character.platinum += _sell_price(item.price_platinum, SELL_MULTIPLIER_PLATINUM)
    session.delete(owned_item)

    return character


@with_commit
def buy_item(
    session: Session,
    character_id: UUID,
    item_type: ItemType,
    slug: str,
    quantity: int,
) -> Character:
    if quantity < 1:
        raise ActionUnavailableError("Quantity must be positive")

    character = session.scalar(locked_character(character_id))
    if character is None:
        raise ActionUnavailableError("Character not found")

    multiplier = session.scalar(
        select(Location.sell_multiplier).where(Location.id == character.location_id)
    )
    if multiplier is None:
        raise ActionUnavailableError("Shop not found")

    item, can_buy = get_shop_item(session, character, item_type, slug)
    if not can_buy or (item.price_coins is None and item.price_platinum is None):
        raise ActionUnavailableError("Item cannot be bought")

    if item_type in ITEM_IN_INVENTORY_LIMIT:
        item_in_inventory = session.scalar(
            character_items(character_id)
            .where(Item.type == item_type)
            .with_only_columns(func.count(CharacterItem.id))
        )
        limit = ITEM_IN_INVENTORY_LIMIT[item_type]
        if item_in_inventory + quantity > limit:
            raise ActionUnavailableError(
                f"Inventory limit exceeded for {item_type.value} items."
            )

    coins = (item.price_coins or 0) * quantity
    platinum = (item.price_platinum or 0) * quantity
    if character.coins < coins or character.platinum < platinum:
        raise ActionUnavailableError("Insufficient funds")

    character.coins -= coins
    character.platinum -= platinum
    expires_at = datetime.now(UTC) + item.lifetime if item.lifetime else None
    session.add_all(
        CharacterItem(
            character_id=character.id,
            item_id=item.id,
            quantity=item.quantity,
            durability=item.durability,
            expires_at=expires_at,
        )
        for _ in range(quantity)
    )

    return character
