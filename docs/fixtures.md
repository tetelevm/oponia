# Game fixtures

After [migrations](launch.md), run from the repository root:

```bash
docker compose exec game python -m scripts.fixtures load v-test
docker compose exec game python -m scripts.fixtures remove v-test
```

Loading matches entities by slug, characters by UUID and images by unique label.
IDs, omitted fields and unlisted entities survive. Connection and placement lists
are replaced; omitted lists are cleared. `v-test` creates `Traveler`.

Format reference: `fixtures/v-test/`. Load order:

1. `images.yaml`: paths relative to the fixture directory.
2. `locations.yaml`: directed `outgoing_connections`, targets by slug.
3. `enemies.yaml`: `location_links`, locations by slug.
4. `items/*.yaml`: enum types, `lifetime` in seconds, `location_links`.
5. Optional `characters.yaml`: stable UUID `id`, `location` slug.

`image`/`icon` reference filename stems. Each image directory needs `ascii.json`,
mapping stems to ASCII rows with spaces preserved: locations 80 x 20, enemies
25 x 10, items 8 x 4; `[]` clears art. Link `conditions` must be a mapping,
defaulting to `{}`; see [conditions](conditions.md).
Quest items are not imported.

Each command is one transaction. Failed loads remove new files; replacements
are deleted after commit if unreferenced. Removal preserves unrelated records
and shared files; occupied locations block it. File deletion failures after commit
leave DB changes saved. See [storage](media.md).
