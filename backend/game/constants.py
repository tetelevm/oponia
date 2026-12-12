from db.models.game.item import ItemType

# Keep in sync with frontend/src/constants.js.

SELL_MULTIPLIER_PLATINUM = 0.2

# Cumulative minimums for reaching each level or rank.
LEVEL_EXPERIENCE: dict[int, int] = {
    1: 0,
    2: 100,
    3: 200,
    4: 500,
    5: 800,
    6: 1_200,
    7: 1_700,
    8: 2_500,
    9: 3_500,
    10: 5_000,
    11: 10_000,
    12: 13_000,
    13: 16_000,
    14: 20_000,
    15: 25_000,
    16: 30_000,
    17: 35_000,
    18: 40_000,
    19: 45_000,
    20: 50_000,
    21: 65_000,
    22: 72_000,
    23: 81_000,
    24: 90_000,
    25: 100_000,
    26: 110_000,
    27: 121_000,
    28: 132_000,
    29: 143_000,
    30: 155_000,
    31: 175_000,
}


RANK_FAME: dict[str, int] = {
    # recruit rank
    "Newcomer": 0,
    "Novice": 10,
    "Apprentice": 60,
    "Recruit": 150,
    "Contender": 300,
    # warrior rank
    "Fighter": 600,
    "Warden": 1_000,
    "Warrior": 1_500,
    "Legionnaire": 2_000,
    "Veteran": 2_500,
    # knight rank
    "Centurion": 3_200,
    "Gladiator": 4_000,
    "Knight": 5_000,
    "Crusader": 6_666,
    "Paladin": 8_888,
    # master rank
    "Master": 11_111,
    "Grandmaster": 14_000,
    "Champion": 17_000,
    "Exemplar": 21_000,
    "Hero": 25_000,
    # legend rank
    "Vanquisher": 32_000,
    "Reaper": 40_000,
    "Ravager": 50_000,
    "Overlord": 60_000,
    "Legend": 75_000,
    # mythic rank
    "Mythic": 100_000,
    "Ascendant": 160_000,
    "Celestial": 240_000,
    "Titan": 333_333,
    "Demigod": 500_000,
    # max rank
    "Deity": 1_000_000,
    # unique
    "Nephilim": 1_000_001,
    "Cataclysm": 1_000_002,
    "Unbound": 1_000_003,
}


FAME_PER_LEVEL: dict[int, int] = {
    1: 0,  # Newcomer
    2: 1,
    3: 2,
    4: 2,
    5: 3,
    6: 3,  # Novice
    7: 5,
    8: 7,
    9: 10,
    10: 15,
    11: 40,  # Apprentice
    12: 20,
    13: 20,
    14: 25,  # Recruit
    15: 30,
    16: 35,
    17: 40,
    18: 45,  # Contender
    19: 50,
    20: 50,
    21: 200,  # Fighter
    22: 60,
    23: 70,
    24: 75,
    25: 80,
    26: 85,
    27: 90,  # Warden
    28: 95,
    29: 100,
    30: 100,
    31: 300,  # Warrior
}

MIN_HEALTH = 5
MIN_DAMAGE = 1


# Keep inventory limits in sync with frontend/src/constants.js.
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


# Exchange amounts per one source currency unit, by character level.
GOLD_PER_PLATINUM: dict[int, int] = {
    1: 5,
    2: 5,
    3: 5,
    4: 5,
    5: 5,
    6: 5,
    7: 5,
    8: 5,
    9: 5,
    10: 5,
    11: 5,
    12: 5,
    13: 5,
    14: 5,
    15: 5,
    16: 5,
    17: 5,
    18: 5,
    19: 5,
    20: 5,
    21: 5,
    22: 5,
    23: 5,
    24: 5,
    25: 5,
    26: 5,
}

PLATINUM_PER_COUPON: dict[int, int] = {
    1: 5,
    2: 5,
    3: 5,
    4: 5,
    5: 5,
    6: 5,
    7: 5,
    8: 5,
    9: 5,
    10: 5,
    11: 5,
    12: 5,
    13: 5,
    14: 5,
    15: 5,
    16: 5,
    17: 5,
    18: 5,
    19: 5,
    20: 5,
    21: 5,
    22: 5,
    23: 5,
    24: 5,
    25: 5,
    26: 5,
}
