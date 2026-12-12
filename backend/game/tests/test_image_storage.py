from io import BytesIO
from pathlib import Path
from tempfile import TemporaryDirectory
import unittest
from unittest.mock import Mock, patch

from PIL import Image as PillowImage
from sqlalchemy.orm import Session

from db.models import Image
from services.images import MAX_FILE_BYTES, convert_image_to_webp, create_image


def image_bytes(image_format: str, *, animated: bool = False) -> bytes:
    result = BytesIO()
    with PillowImage.new("RGB", (8, 4), "red") as image:
        options = {}
        if animated:
            options = {
                "save_all": True,
                "append_images": [PillowImage.new("RGB", (8, 4), "blue")],
            }
        image.save(result, format=image_format, **options)
    return result.getvalue()


class ImageStorageTests(unittest.TestCase):
    def setUp(self) -> None:
        directory = TemporaryDirectory()
        self.addCleanup(directory.cleanup)
        self.root = Path(directory.name)
        self.session = Mock(spec=Session)

    def create(self, data: bytes) -> Image:
        return create_image(
            self.session,
            BytesIO(data),
            label="Test image",
            media_root=self.root,
        )

    def test_rejects_invalid_oversized_and_animated_files_without_saving(self) -> None:
        for data in (
            b"<svg></svg>",
            image_bytes("PNG")[:40],
            b"x" * (MAX_FILE_BYTES + 1),
            image_bytes("WEBP", animated=True),
        ):
            with self.subTest(size=len(data)):
                with self.assertRaises(ValueError):
                    self.create(data)
        with patch("services.images.MAX_PIXELS", 16):
            with self.assertRaisesRegex(ValueError, "pixels"):
                self.create(image_bytes("PNG"))
        self.assertEqual(list(self.root.iterdir()), [])

    def test_webp_conversion_preserves_dimensions_and_transparency(self) -> None:
        source = BytesIO()
        with PillowImage.new("RGBA", (16, 8), (255, 0, 0, 0)) as image:
            image.paste((0, 255, 0, 128), (4, 2, 12, 6))
            alpha = image.getchannel("A").tobytes()
            image.save(source, "PNG")
        source.seek(0)
        with PillowImage.open(BytesIO(convert_image_to_webp(source))) as image:
            self.assertEqual(image.format, "WEBP")
            self.assertEqual(image.size, (16, 8))
            self.assertEqual(image.getchannel("A").tobytes(), alpha)

    def test_removes_file_if_database_flush_fails(self) -> None:
        self.session.flush.side_effect = RuntimeError("Database unavailable")
        with self.assertRaisesRegex(RuntimeError, "Database unavailable"):
            self.create(image_bytes("PNG"))
        self.assertEqual(list((self.root / "uploads").iterdir()), [])
