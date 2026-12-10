from typing import Annotated, Literal
from uuid import UUID

from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session

from database import get_session
from dependencies import get_current_character, get_current_location
from exceptions import ActionUnavailableError
from models import Character, ItemType, Location
from schemas.components import (
    ImageFormat,
    ItemSummarySchema,
    RepairItemSummarySchema,
    SellItemSummarySchema,
    StatsSchema,
)
from schemas.requests import BuyItemRequestSchema
from schemas.responses import (
    BaseResponseSchema,
    ItemResponseSchema,
    RepairItemResponseSchema,
    RepairItemsResponseSchema,
    SellItemResponseSchema,
    SellItemsResponseSchema,
    ShopItemsResponseSchema,
    ShopResponseSchema,
)
from services import shop

from .tools.context import get_page_context
from .tools.images import get_image_representation

router = APIRouter(tags=["shop"])


@router.get(
    "/shop",
    response_model=ShopResponseSchema,
    responses={404: {"description": "Character or shop not found"}},
)
def read_shop(
    session: Annotated[Session, Depends(get_session)],
    context: Annotated[BaseResponseSchema, Depends(get_page_context)],
    location: Annotated[Location, Depends(get_current_location)],
    character: Annotated[Character, Depends(get_current_character)],
) -> ShopResponseSchema:
    try:
        item_types = shop.get_shop_item_types(session, location)
        has_repairable_items = shop.check_repairable_items(session, character)
    except ActionUnavailableError as exc:
        raise HTTPException(status_code=404, detail=str(exc)) from exc

    return ShopResponseSchema(
        **context.model_dump(),
        item_types=item_types,
        has_repairable_items=has_repairable_items,
    )


@router.get(
    "/shop/sell",
    response_model=SellItemsResponseSchema,
    responses={404: {"description": "Character or shop not found"}},
)
def read_sell_items(
    session: Annotated[Session, Depends(get_session)],
    character: Annotated[Character, Depends(get_current_character)],
    location: Annotated[Location, Depends(get_current_location)],
    context: Annotated[BaseResponseSchema, Depends(get_page_context)],
    image_format: ImageFormat = ImageFormat.URL,
) -> SellItemsResponseSchema:
    try:
        sell_multiplier = shop.get_sell_multiplier(location)
    except ActionUnavailableError as exc:
        raise HTTPException(status_code=404, detail=str(exc)) from exc

    return SellItemsResponseSchema(
        **context.model_dump(),
        sell_multiplier=sell_multiplier,
        items=[
            SellItemSummarySchema(
                id=item_id,
                type=item_type,
                name=name,
                icon=get_image_representation(icon, image_format),
                price_coins=coins,
                price_platinum=platinum,
            )
            for item_id, item_type, name, icon, coins, platinum in shop.get_sell_items(
                session,
                character.id,
            )
        ],
    )


@router.get(
    "/shop/sell/{item_id}",
    response_model=SellItemResponseSchema,
    responses={404: {"description": "Character, owned item or shop not found"}},
)
def read_sell_item(
    item_id: UUID,
    session: Annotated[Session, Depends(get_session)],
    character: Annotated[Character, Depends(get_current_character)],
    location: Annotated[Location, Depends(get_current_location)],
    context: Annotated[BaseResponseSchema, Depends(get_page_context)],
    image_format: ImageFormat = ImageFormat.URL,
) -> SellItemResponseSchema:
    try:
        sell_multiplier = shop.get_sell_multiplier(location)
        entry = shop.get_sell_item(session, character.id, item_id)
    except ActionUnavailableError as exc:
        raise HTTPException(status_code=404, detail=str(exc)) from exc

    item = entry.item
    return SellItemResponseSchema(
        **context.model_dump(),
        sell_multiplier=sell_multiplier,
        id=entry.id,
        name=item.name,
        type=item.type,
        level=item.level,
        image=get_image_representation(item.image, image_format),
        description=item.description,
        stats=StatsSchema.model_validate(item),
        price_coins=item.price_coins,
        price_platinum=item.price_platinum,
    )


@router.get(
    "/shop/repair",
    response_model=RepairItemsResponseSchema,
    responses={404: {"description": "Character not found"}},
)
def read_repair_items(
    session: Annotated[Session, Depends(get_session)],
    character: Annotated[Character, Depends(get_current_character)],
    context: Annotated[BaseResponseSchema, Depends(get_page_context)],
    image_format: ImageFormat = ImageFormat.URL,
) -> RepairItemsResponseSchema:
    return RepairItemsResponseSchema(
        **context.model_dump(),
        items=[
            RepairItemSummarySchema(
                id=entry.id,
                type=entry.item.type,
                name=entry.item.name,
                icon=get_image_representation(entry.item.icon, image_format),
                price_coins=entry.item.price_coins,
                durability=entry.durability,
                max_durability=entry.item.durability,
            )
            for entry in shop.get_repair_items(session, character.id)
        ],
    )


@router.get(
    "/shop/repair/{item_id}",
    response_model=RepairItemResponseSchema,
    responses={404: {"description": "Character or repairable owned item not found"}},
)
def read_repair_item(
    item_id: UUID,
    session: Annotated[Session, Depends(get_session)],
    character: Annotated[Character, Depends(get_current_character)],
    context: Annotated[BaseResponseSchema, Depends(get_page_context)],
    image_format: ImageFormat = ImageFormat.URL,
) -> RepairItemResponseSchema:
    try:
        entry = shop.get_repair_item(session, character.id, item_id)
    except ActionUnavailableError as exc:
        raise HTTPException(status_code=404, detail=str(exc)) from exc

    item = entry.item
    return RepairItemResponseSchema(
        **context.model_dump(),
        id=entry.id,
        type=item.type,
        name=item.name,
        level=item.level,
        image=get_image_representation(item.image, image_format),
        description=item.description,
        stats=StatsSchema.model_validate(item),
        price_coins=item.price_coins,
        durability=entry.durability,
        max_durability=item.durability,
    )


@router.post(
    "/shop/repair/{item_id}",
    response_model=BaseResponseSchema,
    responses={
        400: {"description": "Repair unavailable or insufficient funds"},
        404: {"description": "Character not found"},
    },
)
def repair_item(
    item_id: UUID | Literal["all"],
    session: Annotated[Session, Depends(get_session)],
    character: Annotated[Character, Depends(get_current_character)],
) -> BaseResponseSchema:
    try:
        character = shop.repair_items(session, character.id, item_id)
    except ActionUnavailableError as exc:
        raise HTTPException(status_code=400, detail=str(exc)) from exc

    return get_page_context(character=character, location=character.location)


@router.post(
    "/shop/sell/{item_id}",
    response_model=BaseResponseSchema,
    responses={404: {"description": "Character, owned item or shop unavailable"}},
)
def sell_item(
    item_id: UUID,
    session: Annotated[Session, Depends(get_session)],
    character: Annotated[Character, Depends(get_current_character)],
) -> BaseResponseSchema:
    try:
        character = shop.sell_item(session, character.id, item_id)
    except ActionUnavailableError as exc:
        raise HTTPException(status_code=404, detail=str(exc)) from exc

    return get_page_context(character=character, location=character.location)


@router.get(
    "/shop/{item_type}",
    response_model=ShopItemsResponseSchema,
    responses={404: {"description": "Character or shop not found"}},
)
def read_shop_items(
    item_type: ItemType,
    session: Annotated[Session, Depends(get_session)],
    character: Annotated[Character, Depends(get_current_character)],
    context: Annotated[BaseResponseSchema, Depends(get_page_context)],
    location: Annotated[Location, Depends(get_current_location)],
    image_format: ImageFormat = ImageFormat.URL,
) -> ShopItemsResponseSchema:
    try:
        shop.get_sell_multiplier(location)
        items = shop.get_shop_items(session, character, item_type)
    except ActionUnavailableError as exc:
        raise HTTPException(status_code=404, detail=str(exc)) from exc
    return ShopItemsResponseSchema(
        **context.model_dump(),
        items=[
            ItemSummarySchema(
                name=item.name,
                slug=item.slug,
                icon=get_image_representation(item.icon, image_format),
                price_coins=item.price_coins,
                price_platinum=item.price_platinum,
                quantity=item.quantity,
            )
            for item in items
        ],
    )


@router.get(
    "/shop/{item_type}/{slug}",
    response_model=ItemResponseSchema,
    responses={404: {"description": "Character, shop or item not found"}},
)
def read_shop_item(
    item_type: ItemType,
    slug: str,
    session: Annotated[Session, Depends(get_session)],
    character: Annotated[Character, Depends(get_current_character)],
    context: Annotated[BaseResponseSchema, Depends(get_page_context)],
    location: Annotated[Location, Depends(get_current_location)],
    image_format: ImageFormat = ImageFormat.URL,
) -> ItemResponseSchema:
    try:
        shop.get_sell_multiplier(location)
        item, can_buy = shop.get_shop_item(session, character, item_type, slug)
    except ActionUnavailableError as exc:
        raise HTTPException(status_code=404, detail=str(exc)) from exc

    return ItemResponseSchema(
        **context.model_dump(),
        name=item.name,
        slug=item.slug,
        icon=get_image_representation(item.icon, image_format),
        price_coins=item.price_coins,
        price_platinum=item.price_platinum,
        quantity=item.quantity,
        image=get_image_representation(item.image, image_format),
        level=item.level,
        can_buy=can_buy,
        description=item.description,
        stats=StatsSchema.model_validate(item),
        lifetime=item.lifetime,
        durability=item.durability,
    )


@router.post(
    "/shop/{item_type}/{slug}",
    response_model=BaseResponseSchema,
    responses={
        400: {"description": "Purchase unavailable or insufficient funds"},
        404: {"description": "Character not found"},
    },
)
def buy_item(
    item_type: ItemType,
    slug: str,
    purchase: BuyItemRequestSchema,
    session: Annotated[Session, Depends(get_session)],
    character: Annotated[Character, Depends(get_current_character)],
) -> BaseResponseSchema:
    try:
        character = shop.buy_item(
            session,
            character.id,
            item_type,
            slug,
            purchase.quantity,
        )
    except ActionUnavailableError as exc:
        raise HTTPException(status_code=400, detail=str(exc)) from exc

    return get_page_context(character=character, location=character.location)
