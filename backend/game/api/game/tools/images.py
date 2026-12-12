from db.models import Image
from api.game.schemas.components import ImageRepresentationSchema


def get_image_representation(image: Image | None) -> ImageRepresentationSchema | None:
    return ImageRepresentationSchema(value=image.image) if image is not None else None
