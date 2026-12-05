from typing import Annotated, Literal
from uuid import UUID

from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session

from database import get_session
from dependencies import get_current_character
from models import Character, CharacterItem, ItemType
from schemas.components import EquipmentItemSummarySchema, ImageFormat, StatsSchema
from schemas.responses import (
    BaseResponseSchema,
    CurrentCharacterSchema,
    InventoryItemResponseSchema,
    InventoryResponseSchema,
)
from services import characters

from .tools.context import get_page_context
from .tools.images import get_image_representation

router = APIRouter(tags=["characters"])


@router.get(
    "/inventory",
    response_model=BaseResponseSchema,
    responses={404: {"description": "Character not found"}},
)
def read_inventory(
    context: Annotated[BaseResponseSchema, Depends(get_page_context)],
) -> BaseResponseSchema:
    return context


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
                id=item_id, name=name, equipped=equipped,
                icon=get_image_representation(icon, image_format),
            )
            for item_id, name, equipped, icon in characters.get_inventory(
                session, character.id, item_type,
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
    entry = characters.get_inventory_item(session, character.id, item_type, item_id)
    if entry is None:
        raise HTTPException(status_code=404, detail="Item not found")
    regular = isinstance(entry, CharacterItem)
    item = entry.item if regular else entry.quest_item
    return InventoryItemResponseSchema(
        **context.model_dump(), id=entry.id, name=item.name, type=item_type,
        equipped=entry.equipped if regular else False,
        image=get_image_representation(item.image, image_format),
        description=item.description,
        stats=StatsSchema.model_validate(item) if regular else None,
    )


@router.get(
    "/character",
    response_model=CurrentCharacterSchema,
    responses={404: {"description": "Character not found"}},
)
def read_current_character(
    character: Annotated[Character, Depends(get_current_character)],
    context: Annotated[BaseResponseSchema, Depends(get_page_context)],
    image_format: ImageFormat = ImageFormat.URL,
) -> CurrentCharacterSchema:
    return CurrentCharacterSchema(
        **context.model_dump(),
        stats=StatsSchema.model_validate(character),
        experience=character.experience,
        image=get_image_representation(character.image, image_format),
    )
