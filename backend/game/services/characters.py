from sqlalchemy import select
from sqlalchemy.orm import Session, joinedload

from constants.game import RANK_FAME
from models import Character


def get_current_character(session: Session) -> Character | None:
    # Temporary character selection until authentication is implemented.
    return session.scalar(
        select(Character).options(joinedload(Character.image)).limit(1)
    )


def get_character_rank(fame: int) -> str:
    for name, minimum in reversed(RANK_FAME.items()):
        if fame >= minimum:
            return name

    raise ValueError("Fame is below the first rank threshold")
