import { SELL_MULTIPLIER_PLATINUM } from '../constants/game.js';
import { equipmentTypes } from '../data/itemTypes.js';

export function getInventoryItems(items) {
  return items.map(item => ({
    ...item,
    ...item.stats,
    image: item.image?.value,
    icon: item.icon?.value
      ?? equipmentTypes.find(([type]) => type === item.type)?.[2],
  }));
}

export function getSellItems(items, multiplier) {
  return getInventoryItems(items)
    .filter(item => item.type !== 'quest_item'
      && (item.price_coins !== null || item.price_platinum !== null))
    .map(item => ({
      ...item,
      price_coins: item.price_coins === null
        ? null
        : Math.max(1, Math.round(item.price_coins * multiplier)),
      price_platinum: item.price_platinum === null
        ? null
        : Math.max(1, Math.round(item.price_platinum * SELL_MULTIPLIER_PLATINUM)),
    }));
}
