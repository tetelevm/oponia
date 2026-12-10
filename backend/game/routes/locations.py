from typing import Annotated

from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session

from database import get_session
from dependencies import get_current_character, get_current_location
from exceptions import ActionUnavailableError
from models import Character, Location
from schemas.components import ImageFormat, LocationSummarySchema
from schemas.responses import BaseResponseSchema, CurrentLocationSchema
from services import locations

from .tools.context import get_page_context
from .tools.images import get_image_representation

router = APIRouter(tags=["locations"])


def _location_response(
    session: Session,
    character: Character,
    context: BaseResponseSchema,
    location: Location,
    image_format: ImageFormat,
) -> CurrentLocationSchema:
    available_locations = locations.get_available_locations(session, character)
    return CurrentLocationSchema(
        **context.model_dump(),
        image=get_image_representation(location.image, image_format),
        description=location.description,
        sell_multiplier=location.sell_multiplier,
        available_locations=[
            LocationSummarySchema(
                slug=destination.slug,
                name=destination.name,
                icon=get_image_representation(destination.icon, image_format),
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
    image_format: ImageFormat = ImageFormat.URL,
) -> CurrentLocationSchema:
    return _location_response(session, character, context, location, image_format)


@router.post(
    "/location/{slug}",
    response_model=CurrentLocationSchema,
    responses={404: {"description": "Character not found or location unavailable"}},
)
def move_to_location(
    slug: str,
    session: Annotated[Session, Depends(get_session)],
    character: Annotated[Character, Depends(get_current_character)],
    image_format: ImageFormat = ImageFormat.URL,
) -> CurrentLocationSchema:
    try:
        destination = locations.move_character(session, character.id, slug)
    except ActionUnavailableError as exc:
        raise HTTPException(status_code=404, detail=str(exc)) from exc

    context = get_page_context(
        character=character,
        location=destination,
        image_format=image_format,
    )
    return _location_response(session, character, context, destination, image_format)
