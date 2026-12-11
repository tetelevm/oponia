from models.game.item import ItemType


ITEM_IN_INVENTORY_LIMIT: dict[ItemType, int] = {
    ItemType.WEAPON: 5,
    ItemType.SHIELD: 5,
    ItemType.HELMET: 5,
    ItemType.ARMOR: 5,
    ItemType.GLOVES: 5,
    ItemType.PANTS: 5,
    ItemType.BOOTS: 5,
    ItemType.AMULET: 10,
    ItemType.RING: 10,
    ItemType.POTION: 15,
    ItemType.SCROLL: 15,
}


_EQUIPPED_CONSUMABLE_LIMIT = 4

EQUIPPED_ITEM_LIMITS: dict[ItemType, int] = {
    ItemType.WEAPON: 1,
    ItemType.SHIELD: 1,
    ItemType.HELMET: 1,
    ItemType.ARMOR: 1,
    ItemType.GLOVES: 1,
    ItemType.PANTS: 1,
    ItemType.BOOTS: 1,
    ItemType.AMULET: 1,
    ItemType.RING: 2,
    ItemType.POTION: _EQUIPPED_CONSUMABLE_LIMIT,
    ItemType.SCROLL: _EQUIPPED_CONSUMABLE_LIMIT,
}
