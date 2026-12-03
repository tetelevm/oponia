# Game admin

SQLAdmin is at `http://localhost:8080/api/admin/`. Configure in `.env`, then
recreate the game container:

- `ADMIN_USERNAME`: defaults to `admin`.
- `ADMIN_PASSWORD`: empty disables the admin.
- `ADMIN_SECRET_KEY`: required with a password; generate with `openssl rand -hex 32`.

Admin login is separate from game authentication. Edits write stored values
without recalculating stats or expiration. Item lifetimes accept `1 day`;
expiration timestamps use UTC. Conditions are stored but not evaluated.

Images accept `/media/...` URLs or JPEG/PNG/WebP uploads. Uploads become WebP at
quality 85; editing without a new upload preserves the URL. See [media.md](media.md)
for storage and cleanup behavior.
