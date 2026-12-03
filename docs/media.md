# Image storage

Caddy serves repository `media/` as `/media/`; files must be readable by Caddy.
Manual files belong outside `media/uploads/` and need no rebuild. ASCII art is
stored in `Image.ascii_art`.

Uploads use `MEDIA_ROOT/uploads/`, defaulting to repository `media/uploads/`.
Compose mounts `media/` at `/var/lib/oponia/media`, writable by game UID 10001 and
read-only in Caddy. See [launch.md](launch.md) for directory permissions.

`backend/game/services/images.py` accepts JPEG/PNG/WebP up to 10 MiB and
20 million pixels; animations are rejected. `save_image_file` retains original
bytes. `convert_image_to_webp` returns WebP bytes, preserving transparency and
applying EXIF orientation. [Admin uploads](admin.md) use this conversion.

`create_image` writes a file and flushes its record without committing; a flush
failure removes the file. Callers handle cleanup after later failures: admin
cleans up failed saves, and [fixtures](fixtures.md) handle rollback and replacement.
Deleting an image record alone does not delete its file.

`media/` is ignored by Git and survives container and volume removal. Back it up
with the database; database backups contain image references only.
