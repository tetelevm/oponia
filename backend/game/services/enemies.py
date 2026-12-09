from uuid import UUID

from sqlalchemy.orm import Session, joinedload

from exceptions import ActionUnavailableError
from models import Enemy, EnemyLocation
from queries import location_enemies


def get_available_enemies(session: Session, location_id: UUID) -> list[Enemy]:
    statement = (
        location_enemies(location_id)
        .options(joinedload(Enemy.icon))
        .order_by(EnemyLocation.order, Enemy.slug)
    )
    return list(session.scalars(statement).all())


def get_enemy(session: Session, location_id: UUID, slug: str) -> Enemy:
    statement = (
        location_enemies(location_id)
        .where(Enemy.slug == slug)
        .options(joinedload(Enemy.icon), joinedload(Enemy.image))
    )
    enemy = session.scalar(statement)
    if enemy is None:
        raise ActionUnavailableError("Enemy not found")
    return enemy
