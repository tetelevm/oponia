from typing import Annotated

from fastapi import Depends

from dependencies import get_current_character, get_current_location
from models import Character, Location
from schemas.components import CharacterSummarySchema, ImageFormat, LocationSchema
from schemas.responses import BaseResponseSchema

from .images import get_image_representation


def get_page_context(
    character: Annotated[Character, Depends(get_current_character)],
    location: Annotated[Location, Depends(get_current_location)],
    image_format: ImageFormat = ImageFormat.URL,
) -> BaseResponseSchema:
    return BaseResponseSchema(
        character_summary=CharacterSummarySchema(
            level=character.level,
            nickname=character.nickname,
            coins=character.coins,
            platinum=character.platinum,
            rank=character.rank,
        ),
        location=LocationSchema(
            name=location.name,
            icon=get_image_representation(location.icon, image_format),
        ),
    )
