# Game admin

SQLAdmin: `/api/admin/`. Set `.env` values and recreate the game container:
`ADMIN_USERNAME` defaults to `admin`; empty `ADMIN_PASSWORD` disables admin.
With a password, set `ADMIN_SECRET_KEY` (`openssl rand -hex 32`).

Login is separate from game authentication. Edits bypass game actions and condition
checks. Catalog lifetime changes do not update owned expiration.
Lifetimes accept `1 day`; timestamps use UTC.

Images accept `/media/...` URLs or [uploads](media.md). Editing without a new
upload preserves the URL.
