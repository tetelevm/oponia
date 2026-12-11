import { useOutletContext } from 'react-router';
import FightArena from '../../components/fight/FightArena.jsx';
import FightControls from '../../components/fight/FightControls.jsx';
import { previewFight } from '../../data/previewFight.js';
import characterImage from '../../assets/tests/character.webp';
import '../../styles/fight.css';

export default function FightPage() {
  const { character_summary: character, image } = useOutletContext();
  const player = {
    name: character.nickname,
    image: image?.value ?? characterImage,
  };

  return (
    <section className="fight-page" aria-label="Fight">
      <FightArena
        player={player}
        enemy={previewFight.enemy}
        background={previewFight.background}
        attackDurationMs={previewFight.attackDurationMs}
      />
      <FightControls
        attacks={previewFight.attacks}
        superAttacks={previewFight.superAttacks}
        potions={previewFight.potions}
        scrolls={previewFight.scrolls}
      />
    </section>
  );
}
