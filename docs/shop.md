# Shop and inventory

Routes below are relative to `/api`; reads accept `image_format=url|ascii`.
Inventory entries must be owned, unexpired and have positive quantity.
A shop requires a non-null `sell_multiplier`, including zero. Placement conditions
are not evaluated.

| Read route | Result |
| --- | --- |
| `/inventory` | Character and location context |
| `/inventory/{item_type}` | IDs, names, icons, equipped flags for one type |
| `/inventory/{item_type}/{item_id}` | One owned item's card |
| `/shop/sell` | Sellable regular items, catalog prices and sale multiplier |
| `/shop/sell/{item_id}` | One sellable item's card and catalog prices |

`quest_item` reads include visible quest items only. Lists load summaries and
icons; cards load images, descriptions and stats. Sale reads require a shop.

Actions lock the character and [commit together](transactions.md); sales also
lock the inventory entry. Purchases and sales return updated character/location
context. The frontend disables pending actions, shows errors in the card and
refreshes balances. Purchases retain the card; sales reload the sale list.

## Equipment

`POST /inventory/{item_type}/{item_id}` takes no body, toggles equipment and
returns the card. The actual item type is used; the path type is not matched.
Types absent from `EQUIPPED_ITEM_LIMITS` remain unchanged. Equipping keeps the
first `limit - 1` active equipped entries of that type ordered by UUID and
unequips the rest. Missing or unavailable entries return 404; invalid paths,
including `quest_item`, return 422. Repeats toggle again: do not retry automatically.
Returning to a category fetches the updated list.

## Purchases

`POST /shop/{item_type}/{slug}` takes `{"quantity": 3}`: a positive integer counting
new inventory entries. Each copies catalog quantity, durability and lifetime
from purchase time, starting unequipped; existing entries are preserved.
A matching type/slug placement must exist at the current shop.
Each non-null price is multiplied by quantity; both configured currencies are charged.
Zero prices are valid; items without prices cannot be bought. Unavailability or
insufficient funds returns 400 without changes; invalid quantities return 422.

## Sales

`POST /shop/sell/{item_id}` takes an inventory UUID and sells the entire entry
for one catalog price, regardless of quantity. Coins use the location multiplier;
platinum uses `SELL_MULTIPLIER_PLATINUM`. Each non-null price rounds halves up,
minimum 1; null pays nothing. Missing ownership, shop or prices returns 404
without changes. Success credits balances and deletes the entry; repeated sales
cannot pay twice.
