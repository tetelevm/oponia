# Local development

Requires Docker Engine and Docker Compose. Linux also needs the `acl` package.
Run from the repository root; create `.env` from `.env.example` if absent and
fill missing values. Credentials initialize new volumes only.

```bash
mkdir -p media/uploads
setfacl -m u:10001:rwx media/uploads
docker compose up --build -d --wait
docker compose exec game alembic upgrade head
docker compose exec game python -m scripts.fixtures load v-test
```

Rebuild after source changes. Startup does not apply migrations.
[Fixtures](fixtures.md) create `Traveler`; the API currently selects the first
character without authentication. Inventory and sale listings use preview data;
buying, selling and battles are not connected.

Default URLs (ports are configurable in `.env`):

- Game: http://localhost:8080/; landing page: `/home`.
- API: http://localhost:8080/api/docs.
- [Admin](admin.md): http://localhost:8080/api/admin/.
- RabbitMQ: http://localhost:15672, credentials from `.env`.

Ports bind to `127.0.0.1`. Use `docker compose logs -f game fight` for logs and
`docker compose down` to stop. Adding `--volumes` deletes database and broker data;
[image files](media.md) remain on disk.

## Frontend

Requires Node.js 24 and npm. From the repository root:

```bash
cd frontend
npm ci
npm run dev -- --host 127.0.0.1 --port 5173 --strictPort
```

Open http://localhost:5173/. Vite forwards `/api` and `/media` to
`http://127.0.0.1:8080`, which must be running.

## Tests

Requires Python 3.12+ and uv. From the repository root:

```bash
cd backend/game
uv sync --locked
uv run python -m unittest discover -s tests
```

Set `TEST_DATABASE_URL=postgresql+psycopg://user:password@localhost/test_db` to
include PostgreSQL tests; otherwise they are skipped. The test user must be able
to create schemas. Tests apply migrations in isolated schemas and drop them afterward.
