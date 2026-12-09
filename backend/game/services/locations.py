from uuid import UUID

from sqlalchemy import select
from sqlalchemy.orm import Session, joinedload

from database import with_commit
from exceptions import ActionUnavailableError
from models import Character, Location, LocationConnection
from queries import connected_locations, locked_character


def get_current_location(
    session: Session,
    character_id: UUID,
) -> Location:
    statement = (
        select(Character)
        .where(Character.id == character_id)
        .options(
            joinedload(Character.location).joinedload(Location.image),
            joinedload(Character.location).joinedload(Location.icon),
        )
    )

    character = session.scalar(statement)
    if character is None:
        raise ActionUnavailableError("Character not found")

    return character.location


def get_available_locations(
    session: Session,
    location_id: UUID,
) -> list[Location]:
    statement = (
        connected_locations(location_id)
        .options(joinedload(Location.icon))
        .order_by(LocationConnection.order, Location.slug)
    )
    return list(session.scalars(statement).all())


@with_commit
def move_character(
    session: Session,
    character_id: UUID,
    slug: str,
) -> Location:
    character = session.scalar(locked_character(character_id))
    if character is None:
        raise ActionUnavailableError("Location not available")

    destination = session.scalar(
        connected_locations(character.location_id)
        .where(Location.slug == slug)
        .options(joinedload(Location.image), joinedload(Location.icon))
    )
    if destination is None:
        raise ActionUnavailableError("Location not available")

    character.location = destination
    return destination
