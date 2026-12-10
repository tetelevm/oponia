from typing import Annotated

from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session

from database import get_session
from dependencies import get_current_character
from exceptions import ActionUnavailableError
from models import Character
from schemas.components import (
    EnemySummarySchema,
    ImageFormat,
    StatsSchema,
)
from schemas.responses import (
    BaseResponseSchema,
    EnemiesResponseSchema,
    EnemyResponseSchema,
)
from services import enemies

from .tools.context import get_page_context
from .tools.images import get_image_representation

router = APIRouter(tags=["enemies"])


@router.get(
    "/enemies",
    response_model=EnemiesResponseSchema,
    responses={404: {"description": "Character not found"}},
)
def read_enemies(
    session: Annotated[Session, Depends(get_session)],
    context: Annotated[BaseResponseSchema, Depends(get_page_context)],
    character: Annotated[Character, Depends(get_current_character)],
    image_format: ImageFormat = ImageFormat.URL,
) -> EnemiesResponseSchema:
    available_enemies = enemies.get_available_enemies(session, character)
    return EnemiesResponseSchema(
        **context.model_dump(),
        enemies=[
            EnemySummarySchema(
                name=enemy.name,
                slug=enemy.slug,
                icon=get_image_representation(enemy.icon, image_format),
            )
            for enemy in available_enemies
        ],
    )


@router.get(
    "/enemies/{slug}",
    response_model=EnemyResponseSchema,
    responses={404: {"description": "Character or enemy not found"}},
)
def read_enemy(
    slug: str,
    session: Annotated[Session, Depends(get_session)],
    context: Annotated[BaseResponseSchema, Depends(get_page_context)],
    character: Annotated[Character, Depends(get_current_character)],
    image_format: ImageFormat = ImageFormat.URL,
) -> EnemyResponseSchema:
    try:
        enemy = enemies.get_enemy(session, character, slug)
    except ActionUnavailableError as exc:
        raise HTTPException(status_code=404, detail=str(exc)) from exc

    return EnemyResponseSchema(
        **context.model_dump(),
        name=enemy.name,
        slug=enemy.slug,
        icon=get_image_representation(enemy.icon, image_format),
        image=get_image_representation(enemy.image, image_format),
        description=enemy.description,
        stats=StatsSchema.model_validate(enemy),
    )
