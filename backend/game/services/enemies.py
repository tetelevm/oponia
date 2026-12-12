from sqlalchemy.orm import Session, joinedload

from conditions import check_conditions
from exceptions import ActionUnavailableError
from db.models import Character, Enemy, EnemyLocation
from queries import location_enemies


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
