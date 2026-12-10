from enum import StrEnum
from typing import Any, Literal
from uuid import UUID

from pydantic import BaseModel, ConfigDict

from models import ItemType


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


class OwnedItemSummarySchema(BaseModel):
    id: UUID
    name: str
    icon: ImageRepresentationSchema | None


class EquipmentItemSummarySchema(OwnedItemSummarySchema):
    equipped: bool


class EquippedItemSummarySchema(BaseModel):
    id: UUID
    type: ItemType
    name: str


class SellItemSummarySchema(OwnedItemSummarySchema):
    type: ItemType
    price_coins: int | None
    price_platinum: int | None


class RepairItemSummarySchema(OwnedItemSummarySchema):
    type: ItemType
    price_coins: int | None
    durability: int
    max_durability: int


class OwnedItemDetailsSchema(BaseModel):
    id: UUID
    name: str
    type: ItemType | Literal["quest_item"]
    level: int | None
    image: ImageRepresentationSchema | None
    description: str | None
    stats: StatsSchema | None
