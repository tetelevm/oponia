import previewItems from './previewItems.json';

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

// Temporary fixture data until shop API integration.
export function getPreviewShopItems(itemType, locationSlug) {
  return previewItems
    .filter(item => item.type === itemType)
    .flatMap(item => item.location_links
      .filter(link => link.location === locationSlug)
      .map(link => ({
        ...item,
        order: link.order,
        image: itemImages[`../assets/tests/items/${item.image}.webp`]
          ?? typeIcons[`../assets/icons/item-types/${item.type}.webp`],
        icon: itemImages[`../assets/tests/items/${item.icon}.webp`]
          ?? typeIcons[`../assets/icons/item-types/${item.type}.webp`],
      })))
    .sort((left, right) => left.order - right.order
      || left.slug.localeCompare(right.slug));
}
