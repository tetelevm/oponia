import weaponIcon from '../assets/icons/item-types/weapon.webp';
import shieldIcon from '../assets/icons/item-types/shield.webp';
import helmetIcon from '../assets/icons/item-types/helmet.webp';
import armorIcon from '../assets/icons/item-types/armor.webp';
import glovesIcon from '../assets/icons/item-types/gloves.webp';
import pantsIcon from '../assets/icons/item-types/pants.webp';
import bootsIcon from '../assets/icons/item-types/boots.webp';
import amuletIcon from '../assets/icons/item-types/amulet.webp';
import ringIcon from '../assets/icons/item-types/ring.webp';
import potionIcon from '../assets/icons/item-types/potion.webp';
import scrollIcon from '../assets/icons/item-types/scroll.webp';
import enhancementIcon from '../assets/icons/item-types/enhancement.webp';
import questItemIcon from '../assets/icons/item-types/quest_item.webp';

export const itemTypes = [
  ['weapon', 'Weapons', weaponIcon],
  ['shield', 'Shields', shieldIcon],
  ['helmet', 'Helmets', helmetIcon],
  ['armor', 'Armor', armorIcon],
  ['gloves', 'Gloves', glovesIcon],
  ['pants', 'Pants', pantsIcon],
  ['boots', 'Boots', bootsIcon],
  ['amulet', 'Amulets', amuletIcon],
  ['ring', 'Rings', ringIcon],
  ['potion', 'Potions', potionIcon],
  ['scroll', 'Scrolls', scrollIcon],
  ['enhancement', 'Enhancements', enhancementIcon],
];

export const equipmentTypes = [
  ...itemTypes,
  ['quest_item', 'Quest items', questItemIcon],
];
