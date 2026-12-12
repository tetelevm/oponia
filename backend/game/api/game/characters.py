from typing import Annotated

from fastapi import APIRouter, Depends
from sqlalchemy.orm import Session

from database import get_session
from dependencies import get_current_character
from db.models import Character
from api.game.schemas.components import EquippedItemSummarySchema, StatsSchema
from api.game.schemas.responses import BaseResponseSchema, CurrentCharacterSchema
from gameplay.world.inventory import get_equipped_items
from gameplay.world.characters import calculate_character_stats

from .tools.context import get_page_context
from .tools.images import get_image_representation

router = APIRouter(tags=["characters"])


@router.get(
    "/character",
    response_model=CurrentCharacterSchema,
    responses={404: {"description": "Character not found"}},
)
def read_current_character(
    session: Annotated[Session, Depends(get_session)],
    character: Annotated[Character, Depends(get_current_character)],
    context: Annotated[BaseResponseSchema, Depends(get_page_context)],
) -> CurrentCharacterSchema:
    return CurrentCharacterSchema(
        **context.model_dump(),
        stats=StatsSchema.model_validate(calculate_character_stats(session, character)),
        experience=character.experience,
        image=get_image_representation(character.image),
        equipped_items=[
            EquippedItemSummarySchema(
                id=entry.id, type=entry.item.type, name=entry.item.name
            )
            for entry in get_equipped_items(session, character.id)
        ],
    )
