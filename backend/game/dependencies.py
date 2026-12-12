from typing import Annotated

from fastapi import Depends, HTTPException
from sqlalchemy.orm import Session

from database import get_session
from exceptions import ActionUnavailableError
from db.models import Character, Location
from gameplay.world import characters, world


def get_current_character(
    session: Annotated[Session, Depends(get_session)],
) -> Character:
    try:
        return characters.get_current_character(session)
    except ActionUnavailableError as exc:
        raise HTTPException(status_code=404, detail=str(exc)) from exc


def get_current_location(
    session: Annotated[Session, Depends(get_session)],
    character: Annotated[Character, Depends(get_current_character)],
) -> Location:
    try:
        return world.get_current_location(session, character.id)
    except ActionUnavailableError as exc:
        raise HTTPException(status_code=404, detail=str(exc)) from exc
