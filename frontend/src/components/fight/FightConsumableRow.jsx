import FightConsumableButton from './FightConsumableButton.jsx';
import { EQUIPPED_CONSUMABLE_LIMIT } from '../../constants/inventory.js';

export default function FightConsumableRow({ label, items, align = 'start' }) {
  return (
    <div
      className={`fight-consumable-row is-${align}`}
      style={{ '--consumable-slots': EQUIPPED_CONSUMABLE_LIMIT }}
      role="group"
      aria-label={label}
    >
      {Array.from({ length: EQUIPPED_CONSUMABLE_LIMIT }, (_, index) => (
        <FightConsumableButton
          key={index}
          label={`Empty ${label.toLowerCase()} slot ${index + 1}`}
          {...items[index]}
        />
      ))}
    </div>
  );
}
