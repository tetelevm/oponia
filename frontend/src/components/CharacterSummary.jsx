import { Link } from 'react-router';
import Currencies from './Currencies.jsx';
import levelIcon from '../assets/icons/stats/level.webp';
import '../styles/character-summary.css';

export default function CharacterSummary({ character }) {
  if (!character) {
    return null;
  }

  return (
    <div className="character-summary" aria-label="Character">
      <Link
        className="character-stat character-level"
        to="/character"
        title="Level"
      >
        <img src={levelIcon} alt="Level" width="20" height="20" />
        <span>{character.level}</span>
      </Link>
      <Link
        className="character-nickname"
        to="/character"
        title={character.nickname}
      >
        {character.nickname}
      </Link>
      <Currencies coins={character.coins} platinum={character.platinum} bold />
    </div>
  );
}
