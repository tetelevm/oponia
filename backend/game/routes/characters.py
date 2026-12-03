from typing import Annotated

from fastapi import APIRouter, Depends

from dependencies import get_current_character
from models import Character
from schemas.components import ImageFormat, StatsSchema
from schemas.responses import BaseResponseSchema, CurrentCharacterSchema

from .tools.context import get_page_context
from .tools.images import get_image_representation

router = APIRouter(tags=["characters"])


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
