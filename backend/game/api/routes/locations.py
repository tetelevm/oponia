from typing import Annotated

from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session

from database import get_session
from dependencies import get_current_character, get_current_location
from exceptions import ActionUnavailableError
from db.models import Character, Location
from api.schemas.components import LocationSummarySchema
from api.schemas.responses import BaseResponseSchema, CurrentLocationSchema
from services import locations

from .tools.context import get_page_context
from .tools.images import get_image_representation

router = APIRouter(tags=["locations"])


def _location_response(
    session: Session,
    character: Character,
    context: BaseResponseSchema,
    location: Location,
) -> CurrentLocationSchema:
    available_locations = locations.get_available_locations(session, character)
    return CurrentLocationSchema(
        **context.model_dump(),
        image=get_image_representation(location.image),
        description=location.description,
        sell_multiplier=location.sell_multiplier,
        available_locations=[
            LocationSummarySchema(
                slug=destination.slug,
                name=destination.name,
                icon=get_image_representation(destination.icon),
            )
            for destination in available_locations
        ],
    )


@router.get(
    "/location",
    response_model=CurrentLocationSchema,
    responses={404: {"description": "Character not found"}},
)
def read_current_location(
    session: Annotated[Session, Depends(get_session)],
    character: Annotated[Character, Depends(get_current_character)],
    context: Annotated[BaseResponseSchema, Depends(get_page_context)],
    location: Annotated[Location, Depends(get_current_location)],
) -> CurrentLocationSchema:
    return _location_response(session, character, context, location)


@router.post(
    "/location/{slug}",
    response_model=CurrentLocationSchema,
    responses={404: {"description": "Character not found or location unavailable"}},
)
def move_to_location(
    slug: str,
    session: Annotated[Session, Depends(get_session)],
    character: Annotated[Character, Depends(get_current_character)],
) -> CurrentLocationSchema:
    try:
        destination = locations.move_character(session, character.id, slug)
    except ActionUnavailableError as exc:
        raise HTTPException(status_code=404, detail=str(exc)) from exc

    context = get_page_context(
        character=character,
        location=destination,
    )
    return _location_response(session, character, context, destination)
