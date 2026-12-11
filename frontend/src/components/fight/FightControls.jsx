import FightAttackButton from './FightAttackButton.jsx';
import FightSuperAttackButton from './FightSuperAttackButton.jsx';
import FightConsumableRow from './FightConsumableRow.jsx';

export default function FightControls({ attacks, superAttacks, potions, scrolls }) {
  return (
    <div className="fight-controls">
      <div className="fight-attacks" role="group" aria-label="Attacks">
        {attacks.map(attack => (
          <FightAttackButton key={attack.id} {...attack} />
        ))}
      </div>
      <div className="fight-super-attacks" role="group" aria-label="Super attacks">
        {superAttacks.map(attack => (
          <FightSuperAttackButton key={attack.id} {...attack} />
        ))}
      </div>
      <div className="fight-consumables">
        <FightConsumableRow label="Potions" items={potions} />
        <FightConsumableRow label="Scrolls" items={scrolls} align="end" />
      </div>
    </div>
  );
}
