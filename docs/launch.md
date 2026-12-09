# Local development

Requires Docker Engine, Compose and, on Linux, `acl`. Run from the repository root.
Copy `.env.example` to `.env` if absent and fill values; credentials initialize
new volumes only.

```bash
mkdir -p media/uploads
setfacl -m u:10001:rwx media/uploads
docker compose up --build -d --wait
docker compose exec game alembic upgrade head
docker compose exec game python -m scripts.fixtures load v-test
```

Rebuild after source changes; migrations are manual. The API selects the first
character without authentication. See [fixtures](fixtures.md) and [shop](shop.md).
Battles are not connected.

Default URLs; ports are configured in `.env` and bind to `127.0.0.1`:

- Game: http://localhost:8080/; landing page `/home`.
- API: http://localhost:8080/api/docs; [admin](admin.md): `/api/admin/`.
- RabbitMQ: http://localhost:15672; credentials from `.env`.

Logs: `docker compose logs -f game fight`; stop: `docker compose down`.
`down --volumes` deletes DB and broker data; [images](media.md) remain on disk.

## Frontend

Node.js 24 and npm; from the repository root:

```bash
cd frontend
npm ci
npm run dev -- --host 127.0.0.1 --port 5173 --strictPort
```

Open http://localhost:5173/; `/api` and `/media` proxy to the running app on port 8080.

## Tests

Python 3.12+ and uv; from the repository root:

```bash
cd backend/game
uv run --locked python -m unittest discover -s tests
```

PostgreSQL tests require `TEST_DATABASE_URL` (e.g.
`postgresql+psycopg://user:password@localhost/test_db`); otherwise they are skipped.
The user needs schema creation rights; tests migrate and drop isolated schemas.
