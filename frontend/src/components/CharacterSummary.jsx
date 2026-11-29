import { Link } from 'react-router';

export default function CharacterSummary({ character }) {
  if (!character) {
    return null;
  }

  return (
    <div className="character-summary" aria-label="Character">
      <Link to="/character">{character.name}</Link>
    </div>
  );
}
