from fastapi import APIRouter

from .characters import router as characters_router
from .inventory import router as inventory_router
from .shop import router as shop_router
from .world import router as world_router

router = APIRouter()
router.include_router(characters_router)
router.include_router(inventory_router)
router.include_router(world_router)
router.include_router(shop_router)
