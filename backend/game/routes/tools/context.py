from typing import Annotated

from fastapi import Depends

from dependencies import get_current_character, get_current_location
from models import Character, Location
from schemas.components import CharacterSummarySchema, LocationSchema
from schemas.responses import BaseResponseSchema
from services.characters import get_character_rank


def get_page_context(
    character: Annotated[Character, Depends(get_current_character)],
    location: Annotated[Location, Depends(get_current_location)],
) -> BaseResponseSchema:
    return BaseResponseSchema(
        character_summary=CharacterSummarySchema(
            level=character.level,
            nickname=character.nickname,
            coins=character.coins,
            platinum=character.platinum,
            rank=get_character_rank(character.fame),
        ),
        location=LocationSchema(name=location.name),
    )
