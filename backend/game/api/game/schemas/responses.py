from datetime import timedelta

from pydantic import BaseModel

from db.models import ItemType

from .components import (
    CharacterSummarySchema,
    EnemySummarySchema,
    EquipmentItemSummarySchema,
    EquippedItemSummarySchema,
    ImageRepresentationSchema,
    ItemSummarySchema,
    LocationSchema,
    LocationSummarySchema,
    OwnedItemDetailsSchema,
    RepairItemSummarySchema,
    SellItemSummarySchema,
    StatsSchema,
)


class BaseResponseSchema(BaseModel):
    character_summary: CharacterSummarySchema
    location: LocationSchema


class CurrentLocationSchema(BaseResponseSchema):
    image: ImageRepresentationSchema | None
    description: str | None
    sell_multiplier: float | None
    available_locations: list[LocationSummarySchema]


class CurrentCharacterSchema(BaseResponseSchema):
    stats: StatsSchema
    experience: int
    image: ImageRepresentationSchema | None
    equipped_items: list[EquippedItemSummarySchema]


class InventorySummaryResponseSchema(BaseResponseSchema):
    item_counts: dict[ItemType, int]


class InventoryResponseSchema(BaseResponseSchema):
    items: list[EquipmentItemSummarySchema]


class InventoryItemResponseSchema(OwnedItemDetailsSchema, BaseResponseSchema):
    equipped: bool
    durability: int | None
    max_durability: int | None
    quantity: int | None
    max_quantity: int | None


class SellItemsResponseSchema(BaseResponseSchema):
    sell_multiplier: float
    items: list[SellItemSummarySchema]


class SellItemResponseSchema(OwnedItemDetailsSchema, BaseResponseSchema):
    sell_multiplier: float
    price_coins: int | None
    price_platinum: int | None


class RepairItemsResponseSchema(BaseResponseSchema):
    items: list[RepairItemSummarySchema]


class RepairItemResponseSchema(OwnedItemDetailsSchema, BaseResponseSchema):
    price_coins: int | None
    durability: int
    max_durability: int


class EnemiesResponseSchema(BaseResponseSchema):
    enemies: list[EnemySummarySchema]


class EnemyResponseSchema(EnemySummarySchema, BaseResponseSchema):
    image: ImageRepresentationSchema | None
    description: str | None
    stats: StatsSchema


class ShopResponseSchema(BaseResponseSchema):
    item_types: list[ItemType]
    has_repairable_items: bool


class ShopItemsResponseSchema(BaseResponseSchema):
    items: list[ItemSummarySchema]


class ItemResponseSchema(ItemSummarySchema, BaseResponseSchema):
    level: int
    can_buy: bool
    image: ImageRepresentationSchema | None
    description: str | None
    stats: StatsSchema
    lifetime: timedelta | None
    durability: int | None
