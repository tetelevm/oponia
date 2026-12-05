from uuid import UUID

from sqlalchemy import select
from sqlalchemy.orm import Session, joinedload

from database import with_commit
from exceptions import ActionUnavailableError
from models import Character, Location, LocationConnection


def get_current_location(
    session: Session,
    character_id: UUID,
) -> Location | None:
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
        return None

    return character.location


def get_available_locations(
    session: Session,
    location_id: UUID,
) -> list[Location]:
    statement = (
        select(Location)
        .join(LocationConnection, LocationConnection.target_id == Location.id)
        .where(LocationConnection.source_id == location_id)
        .options(joinedload(Location.icon))
        .order_by(LocationConnection.order, Location.slug)
    )
    return list(session.scalars(statement).all())


@with_commit
def move_character(
    session: Session, character_id: UUID, slug: str,
) -> Location:
    character = session.scalar(
        select(Character)
        .where(Character.id == character_id)
        .with_for_update(of=Character)
        .execution_options(populate_existing=True)
    )
    if character is None:
        raise ActionUnavailableError("Location not available")

    destination = session.scalar(
        select(Location)
        .where(Location.slug == slug)
        .join(LocationConnection, LocationConnection.target_id == Location.id)
        .where(LocationConnection.source_id == character.location_id)
        .options(joinedload(Location.image), joinedload(Location.icon))
    )
    if destination is None:
        raise ActionUnavailableError("Location not available")

    character.location = destination
    return destination
