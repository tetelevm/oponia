import previewItems from './previewItems.json';
import previewInventory from './previewInventory.json';

const itemImages = import.meta.glob('../assets/tests/items/*.webp', {
  eager: true,
  query: '?url',
  import: 'default',
});

const typeIcons = import.meta.glob('../assets/icons/item-types/*.webp', {
  eager: true,
  query: '?url',
  import: 'default',
});

const items = previewItems.map(item => ({
  ...item,
  image: itemImages[`../assets/tests/items/${item.image}.webp`]
    ?? typeIcons[`../assets/icons/item-types/${item.type}.webp`],
  icon: itemImages[`../assets/tests/items/${item.icon}.webp`]
    ?? typeIcons[`../assets/icons/item-types/${item.type}.webp`],
}));

// Temporary fixture data until shop API integration.
export function getPreviewShopItems(itemType, locationSlug) {
  return items
    .filter(item => item.type === itemType)
    .flatMap(item => item.location_links
      .filter(link => link.location === locationSlug)
      .map(link => ({
        ...item,
        order: link.order,
      })))
    .sort((left, right) => left.order - right.order
      || left.slug.localeCompare(right.slug));
}

export function getPreviewInventoryItems() {
  return previewInventory.flatMap(entry => {
    const item = items.find(candidate => candidate.slug === entry.slug);
    if (!item) {
      return [];
    }

    return [{ ...item, ...entry }];
  });
}

export function getPreviewSellItems(location) {
  if (location.sell_multiplier == null) {
    return [];
  }

  return getPreviewInventoryItems().map(item => ({
    ...item,
    price_coins: item.price_coins === null
      ? null
      : Number((item.price_coins * location.sell_multiplier).toFixed(8)),
    price_platinum: item.price_platinum === null
      ? null
      : Number((item.price_platinum * location.sell_multiplier).toFixed(8)),
  }));
}
