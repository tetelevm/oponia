from uuid import UUID

from sqlalchemy import select
from sqlalchemy.orm import Session, joinedload

from gameplay.conditions import check_conditions
from database import with_commit
from exceptions import ActionUnavailableError
from db.models import Character, Enemy, EnemyLocation, Location, LocationConnection
from gameplay.queries import connected_locations, location_enemies, locked_character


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
    character: Character,
) -> list[Location]:
    statement = (
        connected_locations(character.location_id)
        .add_columns(LocationConnection.conditions)
        .options(joinedload(Location.icon))
        .order_by(LocationConnection.order, Location.slug)
    )
    return [
        location
        for location, conditions in session.execute(statement).all()
        if check_conditions(session, character, conditions)
    ]


@with_commit
def move_character(
    session: Session,
    character_id: UUID,
    slug: str,
) -> Location:
    character = session.scalar(locked_character(character_id))
    if character is None:
        raise ActionUnavailableError("Location not available")

    row = session.execute(
        connected_locations(character.location_id)
        .add_columns(LocationConnection.conditions)
        .where(Location.slug == slug)
        .options(joinedload(Location.image), joinedload(Location.icon))
    ).one_or_none()
    if row is None or not check_conditions(session, character, row[1]):
        raise ActionUnavailableError("Location not available")

    destination = row[0]
    character.location = destination
    return destination


def get_available_enemies(session: Session, character: Character) -> list[Enemy]:
    statement = (
        location_enemies(character.location_id)
        .add_columns(EnemyLocation.conditions)
        .options(joinedload(Enemy.icon))
        .order_by(EnemyLocation.order, Enemy.slug)
    )
    return [
        enemy
        for enemy, conditions in session.execute(statement).all()
        if check_conditions(session, character, conditions)
    ]


def get_enemy(session: Session, character: Character, slug: str) -> Enemy:
    statement = (
        location_enemies(character.location_id)
        .add_columns(EnemyLocation.conditions)
        .where(Enemy.slug == slug)
        .options(joinedload(Enemy.icon), joinedload(Enemy.image))
    )
    row = session.execute(statement).one_or_none()
    if row is None or not check_conditions(session, character, row[1]):
        raise ActionUnavailableError("Enemy not found")
    return row[0]
