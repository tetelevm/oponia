from models.game.item import ItemType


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
    ItemType.POTION: 5,
    ItemType.SCROLL: 5,
}
