# Image storage

Caddy serves `media/` as `/media/`. Compose mounts it at `/var/lib/oponia/media`,
writable by game UID 10001 and read-only in Caddy; see [permissions](launch.md).
Uploads use `MEDIA_ROOT/uploads/` (locally `media/uploads/`). Put manual files
outside uploads; no rebuild is needed. ASCII art lives in `Image.ascii_art`.

`backend/game/services/images.py` accepts JPEG/PNG/WebP up to 10 MiB and 20 million
pixels; animations are rejected. `save_image_file` preserves bytes;
`convert_image_to_webp` applies EXIF orientation and preserves transparency at
quality 85. [Admin uploads](admin.md) use this conversion.

`create_image` flushes without committing and removes its file on flush failure.
Callers clean up later failures; [fixtures](fixtures.md) also remove unreferenced
replacements after commit. Deleting a record alone leaves its file.
Git ignores `media/`; it survives container and volume removal. Back it up with the DB.
