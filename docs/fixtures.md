# Game fixtures

After [applying migrations](launch.md), run from the repository root:

```bash
docker compose exec game python -m scripts.fixtures load v-test
docker compose exec game python -m scripts.fixtures remove v-test
```

Loading matches entities by slug, characters by UUID, and images by unique label.
IDs and omitted entity fields are preserved. Connection and placement lists are
replaced; omitting a list clears it. Unlisted entities are preserved.

Use `fixtures/v-test/` as the format reference. Files load in this order:

1. `images.yaml`: labels and paths relative to the fixture directory.
2. `locations.yaml`: directed `outgoing_connections`, targets by slug.
3. `enemies.yaml`: `location_links`, locations by slug.
4. `items/*.yaml`: enum types, `lifetime` in seconds, `location_links`.
5. Optional `characters.yaml`: stable UUID `id` and `location` slug.

Entity `image` and `icon` fields reference image filename stems. Each image directory
needs `ascii.json`: stems map to ASCII rows, preserving spaces. Dimensions are
80 x 20 for locations, 25 x 10 for enemies, 8 x 4 for items; `[]` clears ASCII art.
Link `conditions` are not evaluated. Quest items are not imported.

Each command uses one database transaction. Failed loads remove new files and
preserve existing ones. Replaced files are deleted after commit if unreferenced.
Removal deletes matching records and unreferenced files, preserving other data;
an occupied location blocks removal. File deletion failures after commit leave
DB changes saved. See [media.md](media.md) for storage.
