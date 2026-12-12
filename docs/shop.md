# Shop and inventory

Routes below are relative to `/api`. Images and icons use
`{"format": "url", "value": "/media/..."}` or null; only URL images are supported.
Inventory entries must be owned, unexpired and have positive quantity.
A shop requires a non-null `sell_multiplier`, including zero.

| Read route | Result |
| --- | --- |
| `/inventory` | Active item counts by type |
| `/inventory/{item_type}` | Summaries and equipped flags for one type |
| `/inventory/{item_type}/{item_id}` | One owned item's card |
| `/shop` | Placed item types and `has_repairable_items` |
| `/shop/{item_type}` | Catalog items placed at the current shop |
| `/shop/{item_type}/{slug}` | Catalog card with `can_buy` |
| `/shop/sell` | Sellable items, catalog prices and sale multiplier |
| `/shop/sell/{item_id}` | One sellable item's card |
| `/shop/repair` | Repairable items and catalog coin prices |
| `/shop/repair/{item_id}` | One repairable item's card |

`quest_item` inventory reads include visible quest items only. Inventory cards expose
current `durability` and `quantity`, plus catalog `max_durability` and `max_quantity`;
quest cards use null for these fields, `level` and `stats`.
Sale reads require a shop; repair reads do not.

Actions lock the character and [commit together](transactions.md); sales and
repairs also lock affected inventory entries. Purchases, sales and repairs
return updated character/location context.

## Equipment

`POST /inventory/{item_type}/{item_id}` takes no body, toggles equipment and
returns the card. The actual item type is used; the path type is not matched.
Limits live in `backend/game/constants.py`; types absent from
`EQUIPPED_ITEM_LIMITS` remain unchanged. At most four potion entries and four
scroll entries can be equipped. Equipping keeps the first `limit - 1`
active equipped entries of that type ordered by UUID and unequips the rest.
The character must meet `Item.level`, and current durability must not be zero.
Check eligibility before replacing equipment. Removal remains allowed after a
level drop or breakage. Repeated requests toggle again; do not retry automatically.

## Purchases

Lists and cards remain visible when buying is blocked. `can_buy` combines
`Item.level` and placement [conditions](conditions.md); the action rechecks it
with the locked character. Prices, balances and inventory limits are separate.

`POST /shop/{item_type}/{slug}` takes `{"quantity": 3}`: a positive integer counting
new inventory entries. Each copies catalog quantity, durability and lifetime
from purchase time, starting unequipped; existing entries are preserved.
A matching type/slug placement must exist at the current shop.
Each non-null price is multiplied by quantity; both configured currencies are charged.
Zero prices are valid; items without prices cannot be bought.
`ITEM_IN_INVENTORY_LIMIT` counts active entries of the same type.

## Sales

`POST /shop/sell/{item_id}` takes an inventory UUID and sells the entire entry
for one catalog price, regardless of quantity. Coins use the location multiplier;
platinum uses `SELL_MULTIPLIER_PLATINUM`. Each non-null price rounds halves up,
minimum 1; null pays nothing. Items without prices cannot be sold.
Success credits balances and deletes the entry; repeated sales cannot pay twice.

## Repair

Eligible items have non-null current durability below a positive maximum.
Prices use only the full catalog coin price, without sale multipliers:
`(maximum - current) * floor(floor(coins / 2) / maximum)`.
Platinum is ignored; items without a coin price are repaired for free.

`POST /shop/repair/{item_id}` takes no body and restores full durability.
`POST /shop/repair/all` repairs all eligible items for the sum of their prices.
Both require a shop, recalculate prices and check the full cost before changing
anything. An all-items repair with no damaged items succeeds for zero coins.

## Frontend

Keep `frontend/src/constants.js` limits in sync with the backend.
Disable pending actions and respect equipment eligibility, `can_buy` and repair
funds. Refresh balances after actions. Purchases retain the card; sales and single
repairs reload their lists; repairing all returns to the shop and reloads its flag.
Repair prices in `frontend/src/utils/repair.js` must match the service calculation.
