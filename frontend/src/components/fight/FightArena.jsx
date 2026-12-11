import FightFighterImage from './FightFighterImage.jsx';
import FightFighterLabel from './FightFighterLabel.jsx';
import FightAttackTimer from './FightAttackTimer.jsx';

export default function FightArena({ player, enemy, background, attackDurationMs }) {
  return (
    <div className="fight-arena">
      <div className="fight-scene" role="group" aria-label="Fight arena">
        <img className="fight-background" src={background} alt="" />
        <FightAttackTimer durationMs={attackDurationMs} />
        <FightFighterImage {...player} />
        <FightFighterImage {...enemy} opponent />
        <div className="fight-fighters">
          <FightFighterLabel {...player} />
          <FightFighterLabel {...enemy} opponent />
        </div>
      </div>
    </div>
  );
}
