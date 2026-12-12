from io import BytesIO
from pathlib import Path
from secrets import compare_digest

from fastapi import FastAPI
from sqladmin import Admin, ModelView
from sqladmin.authentication import AuthenticationBackend
from sqladmin.filters import AllUniqueStringValuesFilter
from sqlalchemy import Engine
from starlette.concurrency import run_in_threadpool
from starlette.datastructures import FormData, UploadFile
from starlette.requests import Request
from wtforms import DecimalField, FileField, Form, StringField, TextAreaField
from wtforms.validators import DataRequired, Length, NumberRange, Optional

from db.models import (
    Character,
    CharacterItem,
    CharacterQuestItem,
    Enemy,
    EnemyLocation,
    Image,
    Item,
    ItemLocation,
    Location,
    LocationConnection,
    QuestItem,
)
from services.images import MAX_FILE_BYTES, convert_image_to_webp, save_image_file
from settings import Settings


class AdminAuth(AuthenticationBackend):
    def __init__(self, settings: Settings) -> None:
        super().__init__(
            secret_key=settings.admin_secret_key.get_secret_value(),
            session_cookie="oponia_admin",
            same_site="strict",
            max_age=3600,
        )
        self.username = settings.admin_username
        self.password = settings.admin_password.get_secret_value()

    async def login(self, request: Request) -> bool:
        form = await request.form()
        username = str(form.get("username", "")).encode()
        password = str(form.get("password", "")).encode()
        valid_username = compare_digest(username, self.username.encode())
        valid_password = compare_digest(password, self.password.encode())
        request.session.clear()
        if not (valid_username and valid_password):
            return False
        request.session["user_id"] = self.username
        return True

    async def logout(self, request: Request) -> bool:
        request.session.clear()
        return True

    async def authenticate(self, request: Request) -> bool:
        return request.session.get("user_id") == self.username


class GameAdmin(Admin):
    @staticmethod
    async def _handle_form_data(
        request: Request,
        obj: object | None = None,
    ) -> FormData:
        # ImageAdmin handles uploads; image URLs are ordinary text fields.
        form = await request.form()
        values = []
        try:
            for key, value in form.multi_items():
                if isinstance(value, UploadFile):
                    value = UploadFile(
                        BytesIO(await value.read(MAX_FILE_BYTES + 1)),
                        filename=value.filename,
                    )
                values.append((key, value))
        finally:
            await form.close()
        return FormData(values)


class ImageForm(Form):
    label = StringField("Label", validators=[DataRequired(), Length(max=64)])
    image = StringField(
        "Image URL",
        validators=[Optional()],
        description="Enter a /media/... URL or upload a file below.",
    )
    upload = FileField(
        "Upload image",
        description=(
            "JPEG, PNG or WebP, up to 10 MiB and 20 million pixels. "
            "Uploads are converted to WebP and replace the image URL."
        ),
        render_kw={"accept": "image/jpeg,image/png,image/webp"},
    )
    ascii_art = TextAreaField(
        "ASCII art",
        validators=[Optional()],
        render_kw={"rows": 12},
    )

    def validate(self, extra_validators=None) -> bool:
        valid = super().validate(extra_validators=extra_validators)
        upload = self.upload.data
        if not self.image.data and not (
            isinstance(upload, UploadFile) and upload.filename
        ):
            self.image.errors.append("Upload an image or enter an image URL.")
            return False
        return valid


class ImageAdmin(ModelView, model=Image):
    media_root: Path
    column_list = [Image.label, Image.image]
    column_searchable_list = [Image.label, Image.image]
    column_default_sort = "label"
    form = ImageForm

    def _save_upload(self, data: dict) -> Path | None:
        upload = data.pop("upload", None)
        if not isinstance(upload, UploadFile) or not upload.filename:
            return None
        try:
            content = convert_image_to_webp(upload.file)
        finally:
            upload.file.close()
        url = save_image_file(
            BytesIO(content),
            label=data["label"],
            media_root=self.media_root,
        )
        data["image"] = url
        return self.media_root / url.removeprefix("/media/")

    async def _save_model(
        self,
        request: Request,
        data: dict,
        pk: str | None = None,
    ) -> Image:
        path = await run_in_threadpool(self._save_upload, data)
        try:
            if pk is None:
                return await super().insert_model(request, data)
            return await super().update_model(request, pk, data)
        except Exception:
            if path is not None:
                await run_in_threadpool(path.unlink, missing_ok=True)
            raise

    async def insert_model(self, request: Request, data: dict) -> Image:
        return await self._save_model(request, data)

    async def update_model(self, request: Request, pk: str, data: dict) -> Image:
        return await self._save_model(request, data, pk)


class DisplayAdmin(ModelView):
    column_list = ["name", "slug"]
    column_searchable_list = ["name", "slug"]
    column_sortable_list = ["name", "slug"]
    column_default_sort = "name"
    category = "World"


class LocationAdmin(DisplayAdmin, model=Location):
    form_overrides = {"sell_multiplier": DecimalField}
    form_args = {
        "sell_multiplier": {
            "places": None,
            "validators": [Optional(), NumberRange(min=0, max=1)],
        },
    }
    form_excluded_columns = [
        "characters",
        "enemy_links",
        "item_links",
        "outgoing_connections",
    ]


class EnemyAdmin(DisplayAdmin, model=Enemy):
    form_excluded_columns = ["location_links"]


class ItemAdmin(DisplayAdmin, model=Item):
    column_list = [Item.name, Item.slug, Item.type, Item.price_coins]
    column_filters = [AllUniqueStringValuesFilter(Item.type)]
    form_excluded_columns = ["character_links", "location_links"]


class QuestItemAdmin(DisplayAdmin, model=QuestItem):
    name = "Quest item"
    name_plural = "Quest items"
    form_excluded_columns = ["character_links"]


class CharacterAdmin(ModelView, model=Character):
    category = "Characters"
    column_list = [Character.nickname, Character.level, Character.location]
    column_searchable_list = [Character.nickname]
    column_sortable_list = [Character.nickname, Character.level]
    column_default_sort = "nickname"
    form_excluded_columns = ["item_links", "quest_item_links"]


class LocationConnectionAdmin(ModelView, model=LocationConnection):
    name = "Location connection"
    name_plural = "Location connections"
    category = "World links"
    column_list = ["source", "target", "order", "conditions"]


class EnemyLocationAdmin(ModelView, model=EnemyLocation):
    name = "Enemy placement"
    name_plural = "Enemy placements"
    category = "World links"
    column_list = ["enemy", "location", "order", "conditions"]


class ItemLocationAdmin(ModelView, model=ItemLocation):
    name = "Shop item"
    name_plural = "Shop items"
    category = "World links"
    column_list = ["item", "location", "order", "conditions"]


class CharacterItemAdmin(ModelView, model=CharacterItem):
    name = "Inventory item"
    name_plural = "Inventory items"
    category = "Characters"
    column_list = ["character", "item", "quantity", "equipped"]


class CharacterQuestItemAdmin(ModelView, model=CharacterQuestItem):
    name = "Quest inventory item"
    name_plural = "Quest inventory items"
    category = "Characters"
    column_list = ["character", "quest_item", "quantity"]


def setup_admin(app: FastAPI, engine: Engine, settings: Settings) -> Admin:
    class ConfiguredImageAdmin(ImageAdmin):
        media_root = settings.media_root

    admin = GameAdmin(
        app,
        engine,
        title="Oponia Game",
        authentication_backend=AdminAuth(settings),
    )
    admin.add_view(ConfiguredImageAdmin)
    admin.add_view(LocationAdmin)
    admin.add_view(EnemyAdmin)
    admin.add_view(ItemAdmin)
    admin.add_view(QuestItemAdmin)
    admin.add_view(CharacterAdmin)
    admin.add_view(LocationConnectionAdmin)
    admin.add_view(EnemyLocationAdmin)
    admin.add_view(ItemLocationAdmin)
    admin.add_view(CharacterItemAdmin)
    admin.add_view(CharacterQuestItemAdmin)

    return admin
