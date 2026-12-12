# Character stats

`gameplay.world.characters.calculate_character_stats` returns a `CharacterStats`
dataclass.
The character route converts it to `api.game.schemas.components.StatsSchema`.
Values include base character stats plus one contribution per active equipped
inventory entry, excluding potions and scrolls.
Active `enhancement` entries contribute regardless of equipment.
Quantity does not multiply a contribution.
Activity uses `gameplay.queries.character_items`.

Special effects add values by key, including character effects. Clamp health to 5
and damage to 1 after summing; armor may be negative. Calculation does not modify
stored character or item stats. `GET /character` returns the calculated values.
Its `equipped_items` list contains active equipped entries with ID, type and name;
the character page hides enhancements from its equipment table.
