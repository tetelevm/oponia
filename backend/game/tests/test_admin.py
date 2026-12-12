from io import BytesIO
from pathlib import Path
from tempfile import TemporaryDirectory
import unittest
from unittest.mock import patch

from fastapi import FastAPI
from fastapi.testclient import TestClient
from PIL import Image as PillowImage
from sqlalchemy import create_engine, select
from sqlalchemy.orm import Session

from api.admin import setup_admin
from db.models import Image
from settings import Settings


def admin_settings() -> Settings:
    return Settings(
        _env_file=None,
        postgres_db="test",
        postgres_user="test",
        postgres_password="test",
        admin_username="editor",
        admin_password="test-password",
        admin_secret_key="test-session-secret",
    )


class AdminAuthTests(unittest.TestCase):
    def test_login_protects_writes_and_logout_revokes_access(self) -> None:
        app = FastAPI()
        engine = create_engine("sqlite://")
        self.addCleanup(engine.dispose)
        setup_admin(app, engine, admin_settings())
        with TestClient(app, root_path="/api", follow_redirects=False) as client:
            for method, path in (
                ("GET", "/api/admin/"),
                ("POST", "/api/admin/image/create"),
                ("DELETE", "/api/admin/image/delete?pks=missing"),
            ):
                response = client.request(method, path)
                self.assertEqual(response.status_code, 302)
                self.assertTrue(
                    response.headers["location"].endswith(
                        "/api/admin/login",
                    )
                )
            response = client.post(
                "/api/admin/login",
                data={
                    "username": "editor",
                    "password": "wrong",
                },
            )
            self.assertEqual(response.status_code, 400)
            response = client.post(
                "/api/admin/login",
                data={
                    "username": "editor",
                    "password": "test-password",
                },
            )
            self.assertEqual(response.status_code, 302)
            self.assertEqual(client.get("/api/admin/").status_code, 200)
            client.get("/api/admin/logout")
            self.assertEqual(client.get("/api/admin/").status_code, 302)


class AdminImageUploadTests(unittest.TestCase):
    def setUp(self) -> None:
        directory = self.enterContext(TemporaryDirectory())
        self.root = Path(directory) / "media"
        self.engine = create_engine(f"sqlite:///{directory}/admin.sqlite3")
        self.addCleanup(self.engine.dispose)
        Image.__table__.create(self.engine)
        settings = admin_settings().model_copy(update={"media_root": self.root})
        app = FastAPI()
        setup_admin(app, self.engine, settings)
        self.client = self.enterContext(
            TestClient(
                app,
                root_path="/api",
                follow_redirects=False,
            )
        )
        self.client.post(
            "/api/admin/login",
            data={
                "username": "editor",
                "password": "test-password",
            },
        )
        data = BytesIO()
        with PillowImage.new("RGBA", (16, 8), (255, 0, 0, 128)) as image:
            image.save(data, "PNG")
        self.png = data.getvalue()

    def test_upload_create_replace_and_edit_without_a_new_file(self) -> None:
        response = self.client.post(
            "/api/admin/image/create",
            data={"label": "City"},
            files={"upload": ("city.png", self.png, "image/png")},
        )
        self.assertEqual(response.status_code, 302, response.text)
        with Session(self.engine) as session:
            image = session.scalar(select(Image))
            image_id, url = image.id, image.image
        self.assertTrue(url.endswith(".webp"))
        with PillowImage.open(self.root / url.removeprefix("/media/")) as image:
            self.assertEqual(image.format, "WEBP")

        response = self.client.post(
            f"/api/admin/image/edit/{image_id}",
            data={"label": "Updated City", "image": url, "ascii_art": "O"},
            files={"upload": ("", b"", "application/octet-stream")},
        )
        self.assertEqual(response.status_code, 302, response.text)
        with Session(self.engine) as session:
            image = session.get(Image, image_id)
            self.assertEqual(image.image, url)
            self.assertEqual(image.label, "Updated City")
            self.assertEqual(image.ascii_art, "O")

        response = self.client.post(
            f"/api/admin/image/edit/{image_id}",
            data={"label": "Updated City", "image": url},
            files={"upload": ("replacement.png", self.png, "image/png")},
        )
        self.assertEqual(response.status_code, 302, response.text)
        with Session(self.engine) as session:
            image = session.get(Image, image_id)
            self.assertNotEqual(image.image, url)
            self.assertTrue(image.image.endswith(".webp"))

    def test_invalid_upload_and_failed_database_save_leave_no_files(self) -> None:
        with self.assertLogs(level="ERROR"):
            response = self.client.post(
                "/api/admin/image/create",
                data={"label": "Invalid"},
                files={"upload": ("fake.png", b"not an image", "image/png")},
            )
        self.assertEqual(response.status_code, 400)
        self.assertFalse(self.root.exists())

        with (
            patch(
                "api.admin.ModelView.insert_model",
                side_effect=RuntimeError(
                    "Database unavailable",
                ),
            ),
            self.assertLogs(level="ERROR"),
        ):
            response = self.client.post(
                "/api/admin/image/create",
                data={"label": "City"},
                files={"upload": ("city.png", self.png, "image/png")},
            )
        self.assertEqual(response.status_code, 400)
        self.assertEqual(list((self.root / "uploads").iterdir()), [])
        with Session(self.engine) as session:
            self.assertIsNone(session.scalar(select(Image)))
