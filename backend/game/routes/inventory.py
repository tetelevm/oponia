from typing import Annotated, Literal
from uuid import UUID

from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session

from database import get_session
from dependencies import get_current_character
from exceptions import ActionUnavailableError
from models import Character, CharacterItem, ItemType
from schemas.components import EquipmentItemSummarySchema, ImageFormat, StatsSchema
from schemas.responses import (
    BaseResponseSchema,
    InventoryItemResponseSchema,
    InventoryResponseSchema,
    InventorySummaryResponseSchema,
)
from services import characters

from .tools.context import get_page_context
from .tools.images import get_image_representation

router = APIRouter(tags=["inventory"])


@router.get(
    "/inventory",
    response_model=InventorySummaryResponseSchema,
    responses={404: {"description": "Character not found"}},
)
def read_inventory(
    session: Annotated[Session, Depends(get_session)],
    character: Annotated[Character, Depends(get_current_character)],
    context: Annotated[BaseResponseSchema, Depends(get_page_context)],
) -> InventorySummaryResponseSchema:
    return InventorySummaryResponseSchema(
        **context.model_dump(),
        item_counts=characters.get_inventory_counts(session, character.id),
    )


@router.get(
    "/inventory/{item_type}",
    response_model=InventoryResponseSchema,
    responses={404: {"description": "Character not found"}},
)
def read_inventory_items(
    item_type: ItemType | Literal["quest_item"],
    session: Annotated[Session, Depends(get_session)],
    character: Annotated[Character, Depends(get_current_character)],
    context: Annotated[BaseResponseSchema, Depends(get_page_context)],
    image_format: ImageFormat = ImageFormat.URL,
) -> InventoryResponseSchema:
    return InventoryResponseSchema(
        **context.model_dump(),
        items=[
            EquipmentItemSummarySchema(
                id=item_id,
                name=name,
                equipped=equipped,
                icon=get_image_representation(icon, image_format),
            )
            for item_id, name, equipped, icon in characters.get_inventory(
                session,
                character.id,
                item_type,
            )
        ],
    )


@router.get(
    "/inventory/{item_type}/{item_id}",
    response_model=InventoryItemResponseSchema,
    responses={404: {"description": "Character or owned item not found"}},
)
def read_inventory_item(
    item_type: ItemType | Literal["quest_item"],
    item_id: UUID,
    session: Annotated[Session, Depends(get_session)],
    character: Annotated[Character, Depends(get_current_character)],
    context: Annotated[BaseResponseSchema, Depends(get_page_context)],
    image_format: ImageFormat = ImageFormat.URL,
) -> InventoryItemResponseSchema:
    try:
        entry = characters.get_inventory_item(session, character.id, item_type, item_id)
    except ActionUnavailableError as exc:
        raise HTTPException(status_code=404, detail=str(exc)) from exc

    regular = isinstance(entry, CharacterItem)
    item = entry.item if regular else entry.quest_item
    return InventoryItemResponseSchema(
        **context.model_dump(),
        id=entry.id,
        name=item.name,
        type=item_type,
        level=item.level if regular else None,
        equipped=entry.equipped if regular else False,
        durability=entry.durability if regular else None,
        max_durability=item.durability if regular else None,
        quantity=entry.quantity if regular else None,
        max_quantity=item.quantity if regular else None,
        image=get_image_representation(item.image, image_format),
        description=item.description,
        stats=StatsSchema.model_validate(item) if regular else None,
    )


@router.post(
    "/inventory/{item_type}/{item_id}",
    response_model=InventoryItemResponseSchema,
    responses={404: {"description": "Character or owned item not found"}},
)
def equip_item(
    item_type: ItemType,
    item_id: UUID,
    session: Annotated[Session, Depends(get_session)],
    character: Annotated[Character, Depends(get_current_character)],
    context: Annotated[BaseResponseSchema, Depends(get_page_context)],
    image_format: ImageFormat = ImageFormat.URL,
) -> InventoryItemResponseSchema:
    try:
        entry = characters.equip_inventory_item(session, character.id, item_id)
    except ActionUnavailableError as exc:
        raise HTTPException(status_code=404, detail=str(exc)) from exc

    return InventoryItemResponseSchema(
        **context.model_dump(),
        id=entry.id,
        name=entry.item.name,
        type=entry.item.type,
        level=entry.item.level,
        equipped=entry.equipped,
        durability=entry.durability,
        max_durability=entry.item.durability,
        quantity=entry.quantity,
        max_quantity=entry.item.quantity,
        image=get_image_representation(entry.item.image, image_format),
        description=entry.item.description,
        stats=StatsSchema.model_validate(entry.item),
    )
