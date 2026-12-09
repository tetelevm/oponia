from database_case import DatabaseTestCase
from models import Item, ItemLocation, ItemType, Location
from services.shop import get_shop_item, get_shop_items


class ShopItemServiceTests(DatabaseTestCase):
    def test_items_are_ordered_and_restricted_by_location_and_type(self) -> None:
        village = Location(slug="village", name="Village")
        cave = Location(slug="cave", name="Cave")
        for slug, item_type, order, location in (
            ("sword", ItemType.WEAPON, 2, village),
            ("bow", ItemType.WEAPON, -1, village),
            ("axe", ItemType.WEAPON, 2, village),
            ("potion", ItemType.POTION, -2, village),
            ("spear", ItemType.WEAPON, 0, cave),
        ):
            self.session.add(
                ItemLocation(
                    item=Item(slug=slug, name=slug.title(), type=item_type),
                    location=location,
                    order=order,
                )
            )
        self.session.flush()
        items = get_shop_items(self.session, village.id, ItemType.WEAPON)
        self.assertEqual([item.slug for item in items], ["bow", "axe", "sword"])
        self.assertEqual(
            get_shop_item(self.session, village.id, ItemType.WEAPON, "sword").slug,
            "sword",
        )
        for item_type, slug in ((ItemType.WEAPON, "spear"), (ItemType.POTION, "sword")):
            self.assertIsNone(get_shop_item(self.session, village.id, item_type, slug))
