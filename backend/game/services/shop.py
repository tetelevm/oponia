from datetime import UTC, datetime
from decimal import Decimal, ROUND_HALF_UP
from uuid import UUID

from sqlalchemy import Row, select
from sqlalchemy.orm import Session, joinedload

from constants.game import SELL_MULTIPLIER_PLATINUM
from database import with_commit
from exceptions import ActionUnavailableError
from models import (
    Character, CharacterItem, Image, Item, ItemLocation, ItemType, Location,
)
from queries import character_items


def get_shop_item_types(location: Location) -> list[ItemType] | None:
    if location.sell_multiplier is None:
        return None
    return list(ItemType)


def get_shop_items(
    session: Session, location_id: UUID, item_type: ItemType,
) -> list[Item]:
    statement = (
        select(Item)
        .where(ItemLocation.location_id == location_id, Item.type == item_type)
        .join(ItemLocation, ItemLocation.item_id == Item.id)
        .options(joinedload(Item.icon))
        .order_by(ItemLocation.order, Item.slug)
    )
    return list(session.scalars(statement).all())


def get_shop_item(
    session: Session, location_id: UUID, item_type: ItemType, slug: str,
) -> Item | None:
    statement = (
        select(Item)
        .where(
            ItemLocation.location_id == location_id,
            Item.type == item_type,
            Item.slug == slug,
        )
        .join(ItemLocation, ItemLocation.item_id == Item.id)
        .options(joinedload(Item.icon), joinedload(Item.image))
    )
    return session.scalar(statement)


def get_sell_items(session: Session, character_id: UUID) -> list[Row]:
    statement = (
        character_items(character_id, active_only=True)
        .where(Item.price_coins.is_not(None) | Item.price_platinum.is_not(None))
        .outerjoin(Image, Image.id == Item.icon_id)
        .with_only_columns(
            CharacterItem.id, Item.type, Item.name, Image,
            Item.price_coins, Item.price_platinum,
        )
        .order_by(Item.name, CharacterItem.id)
    )
    return list(session.execute(statement).all())


def get_sell_item(
    session: Session, character_id: UUID, item_id: UUID,
) -> CharacterItem | None:
    statement = (
        character_items(character_id, active_only=True)
        .where(
            CharacterItem.id == item_id,
            Item.price_coins.is_not(None) | Item.price_platinum.is_not(None),
        )
        .options(joinedload(CharacterItem.item).joinedload(Item.image))
    )
    return session.scalar(statement)


def _sell_price(price: int | None, multiplier: float) -> int:
    if price is None:
        return 0
    amount = Decimal(price) * Decimal(str(multiplier))
    return max(1, int(amount.quantize(Decimal(1), rounding=ROUND_HALF_UP)))


@with_commit
def sell_item(
    session: Session, character_id: UUID, item_id: UUID,
) -> Character:
    character = session.scalar(
        select(Character)
        .where(Character.id == character_id)
        .with_for_update(of=Character)
        .execution_options(populate_existing=True)
    )
    if character is None:
        raise ActionUnavailableError("Character not found")

    owned_item = session.scalar(
        character_items(character.id, active_only=True)
        .where(CharacterItem.id == item_id)
        .options(joinedload(CharacterItem.item))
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
    session: Session, character_id: UUID, item_type: ItemType, slug: str,
    quantity: int,
) -> Character:
    if quantity < 1:
        raise ActionUnavailableError("Quantity must be positive")

    character = session.scalar(
        select(Character)
        .where(Character.id == character_id)
        .with_for_update(of=Character)
        .execution_options(populate_existing=True)
    )
    if character is None:
        raise ActionUnavailableError("Character not found")

    multiplier = session.scalar(
        select(Location.sell_multiplier).where(Location.id == character.location_id)
    )
    if multiplier is None:
        raise ActionUnavailableError("Shop not found")

    item = get_shop_item(session, character.location_id, item_type, slug)
    if item is None:
        raise ActionUnavailableError("Item not found")
    if item.price_coins is None and item.price_platinum is None:
        raise ActionUnavailableError("Item cannot be bought")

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
