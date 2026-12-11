import background from '../assets/tests/fight/village.webp';
import enemyImage from '../assets/tests/fight/mermaid.webp';
import topIcon from '../assets/icons/fight/top.webp';
import straightIcon from '../assets/icons/fight/straight.webp';
import bottomIcon from '../assets/icons/fight/bottom.webp';
import superIcon from '../assets/icons/fight/super.webp';
import potionIcon from '../assets/tests/items/it_potion_healthpotion.webp';
import scrollIcon from '../assets/icons/item-types/scroll.webp';

// Layout examples until the fight service provides fight data.
export const previewFight = {
  background,
  attackDurationMs: 10000,
  enemy: { name: 'Mermaid', image: enemyImage },
  attacks: [
    { id: 'attack-1', label: 'Top attack', icon: topIcon, state: 'normal' },
    {
      id: 'attack-2', label: 'Straight attack', icon: straightIcon,
      state: 'warning',
    },
    { id: 'attack-3', label: 'Bottom attack', icon: bottomIcon, state: 'urgent' },
  ],
  superAttacks: [
    { id: 'super-1', label: 'Super attack 1', icon: superIcon, state: 'ready' },
    { id: 'super-2', label: 'Super attack 2', icon: superIcon, state: 'ready' },
    {
      id: 'super-3', label: 'Super attack 3', icon: superIcon,
      state: 'not-ready',
    },
    { id: 'super-4', label: 'Super attack 4', icon: superIcon, state: 'not-ready' },
    { id: 'super-5', label: 'Super attack 5', icon: superIcon, state: 'used' },
  ],
  potions: [
    { label: 'Potion 1', icon: potionIcon, ready: true },
    { label: 'Potion 2', icon: potionIcon, ready: true },
    { label: 'Potion 3', icon: potionIcon, ready: false },
    { label: 'Potion 4', icon: potionIcon, ready: true },
  ],
  scrolls: [
    { label: 'Scroll 1', icon: scrollIcon, ready: true },
    { label: 'Scroll 2', icon: scrollIcon, ready: false },
  ],
};
