# Availability conditions

`LocationConnection`, `EnemyLocation` and `ItemLocation` store JSONB objects in
`conditions`. `{}` permits access. For example, `{"level": {"more_equal": 2}}`
requires level 2. Supported domains live in `gameplay.conditions.FILTERS`; unknown or
invalid conditions fail the check.

Services call `check_conditions(session, character, conditions)` in Python after
selecting the entity and its link conditions. Location and enemy lists retain
database ordering and omit unavailable entries. Direct enemy cards reject
unavailable enemies with the same error as missing entries.

Shop placement conditions affect [purchase eligibility](shop.md#purchases),
leaving lists and cards visible. They do not restrict already owned items.

Movement and purchases check conditions again with the locked character before
changing location, balances or inventory. A move checks its source connection;
the returned destination list uses the character's new location.

ORM mutation tracking covers top-level keys. Replace a top-level value or assign
a new dictionary when changing nested conditions.
