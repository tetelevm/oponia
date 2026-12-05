from enum import StrEnum
from typing import Any

from pydantic import BaseModel, ConfigDict


class CharacterSummarySchema(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    level: int
    nickname: str
    coins: int
    platinum: int
    rank: str


class StatsSchema(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    health: int
    damage: int
    armor: int
    special_effects: dict[str, Any]


class ImageFormat(StrEnum):
    URL = "url"
    ASCII = "ascii"


class ImageRepresentationSchema(BaseModel):
    format: ImageFormat
    value: str


class LocationSummarySchema(BaseModel):
    slug: str
    name: str
    icon: ImageRepresentationSchema | None


class LocationSchema(BaseModel):
    name: str
    icon: ImageRepresentationSchema | None


class EnemySummarySchema(BaseModel):
    slug: str
    name: str
    icon: ImageRepresentationSchema | None


class ItemSummarySchema(BaseModel):
    slug: str
    name: str
    icon: ImageRepresentationSchema | None
    price_coins: int | None
    price_platinum: int | None
    quantity: int
