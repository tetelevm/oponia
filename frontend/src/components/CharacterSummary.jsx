import { Link } from 'react-router';
import levelIcon from '../assets/icons/stats/level.webp';
import platinumIcon from '../assets/icons/currencies/platinum.webp';
import goldIcon from '../assets/icons/currencies/gold.webp';
import silverIcon from '../assets/icons/currencies/silver.webp';
import copperIcon from '../assets/icons/currencies/copper.webp';
import '../styles/character-summary.css';

export default function CharacterSummary({ character }) {
  if (!character) {
    return null;
  }

  const currencies = [
    ['Platinum', platinumIcon, character.platinum],
    ['Gold', goldIcon, Math.floor(character.coins / 10000)],
    ['Silver', silverIcon, Math.floor(character.coins / 100) % 100],
    ['Copper', copperIcon, character.coins % 100],
  ];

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
      {currencies.map(([label, icon, value]) => (
        <span className="character-stat" key={label} title={label}>
          <img src={icon} alt={label} width="20" height="20" />
          <span>{value}</span>
        </span>
      ))}
    </div>
  );
}
