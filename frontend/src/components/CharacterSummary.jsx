import { Link } from 'react-router';
import Currencies from './Currencies.jsx';
import { getRankIcon } from '../data/rankIcons.js';
import { getCharacterLevel } from '../utils/character.js';
import levelIcon from '../assets/icons/stats/level.webp';
import '../styles/character-summary.css';

export default function CharacterSummary({ character }) {
  if (!character) {
    return null;
  }

  const rankIcon = getRankIcon(character.rank);

  return (
    <div className="character-summary" aria-label="Character">
      <Link
        className="character-link"
        to="/character"
        title={character.nickname}
      >
        <span className="character-nickname">
          {rankIcon && (
            <img
              src={rankIcon}
              alt={character.rank}
              title={character.rank}
              width="20"
              height="20"
            />
          )}
          <span>{character.nickname}</span>
        </span>
        <span className="character-stat character-level" title="Level">
          <img src={levelIcon} alt="Level" width="20" height="20" />
          <strong>{getCharacterLevel(character)}</strong>
        </span>
      </Link>
      <Currencies coins={character.coins} platinum={character.platinum} bold />
    </div>
  );
}
