from database_case import DatabaseTestCase
from exceptions import ActionUnavailableError
from db.models import Character, Item, ItemLocation, ItemType, Location
from gameplay.world.shop import get_shop_item, get_shop_items, get_shop_item_types


class ShopItemServiceTests(DatabaseTestCase):
    def test_shop_types_include_only_local_nonempty_categories(self) -> None:
        village = Location(slug="village", name="Village", sell_multiplier=0)
        cave = Location(slug="cave", name="Cave")
        self.session.add_all([village, cave])
        self.session.flush()
        self.assertEqual(get_shop_item_types(self.session, village), [])
        for slug, item_type, location, conditions in (
            ("sword", ItemType.WEAPON, village, {}),
            ("bow", ItemType.WEAPON, village, {}),
            ("potion", ItemType.POTION, village, {"level": 99}),
            ("ring", ItemType.RING, cave, {}),
        ):
            self.session.add(
                ItemLocation(
                    item=Item(slug=slug, name=slug.title(), type=item_type),
                    location=location,
                    conditions=conditions,
                )
            )
        self.session.add(Item(slug="scroll", name="Scroll", type=ItemType.SCROLL))
        self.session.flush()
        self.assertEqual(
            get_shop_item_types(self.session, village),
            [ItemType.WEAPON, ItemType.POTION],
        )
        with self.assertRaisesRegex(ActionUnavailableError, "Shop not found"):
            get_shop_item_types(self.session, cave)

    def test_items_are_ordered_and_restricted_by_location_and_type(self) -> None:
        village = Location(slug="village", name="Village")
        character = Character(nickname="Hero", location=village)
        self.session.add(character)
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
        items = get_shop_items(self.session, character, ItemType.WEAPON)
        self.assertEqual([item.slug for item in items], ["bow", "axe", "sword"])
        item, can_buy = get_shop_item(self.session, character, ItemType.WEAPON, "sword")
        self.assertEqual(item.slug, "sword")
        self.assertTrue(can_buy)
        for item_type, slug in ((ItemType.WEAPON, "spear"), (ItemType.POTION, "sword")):
            with self.assertRaisesRegex(ActionUnavailableError, "Item not found"):
                get_shop_item(self.session, character, item_type, slug)
