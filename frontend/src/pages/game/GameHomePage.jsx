import { Link } from 'react-router';
import enemiesIcon from '../../assets/icons/navigation/enemies.webp';
import questsIcon from '../../assets/icons/navigation/quests.webp';
import shopIcon from '../../assets/icons/navigation/shop.webp';
import equipmentIcon from '../../assets/icons/navigation/equipment.webp';
import battleIcon from '../../assets/icons/navigation/battle.webp';
import '../../styles/location.css';

export default function GameHomePage({ location }) {
  return (
    <section className="location-page" aria-label={location.name}>
      <div className="location-image">
        <img src={location.image} alt="" width="800" height="400" />
      </div>
      <div className="location-shortcuts">
        <Link
          className="location-shortcut"
          to="/shop"
          aria-label="Shop"
          title="Shop"
        >
          <img src={shopIcon} alt="" width="32" height="32" />
          <span>Shop</span>
        </Link>
        <Link
          className="location-shortcut"
          to="/equipment"
          aria-label="Equipment"
          title="Equipment"
        >
          <img src={equipmentIcon} alt="" width="32" height="32" />
          <span>Equipment</span>
        </Link>
        <button
          className="location-shortcut"
          type="button"
          aria-label="Reserved shortcut"
          disabled
        />
        <button
          className="location-shortcut"
          type="button"
          aria-label="Duels"
          title="Duels"
          disabled
        >
          <img src={battleIcon} alt="" width="32" height="32" />
          <span>Duels</span>
        </button>
      </div>
      <div className="location-actions">
        <Link className="button location-action" to="/quests">
          <img src={questsIcon} alt="" width="24" height="24" />
          Quests
        </Link>
        <Link className="button location-action" to="/enemies">
          <img src={enemiesIcon} alt="" width="24" height="24" />
          Enemies
        </Link>
      </div>
      <ul className="location-list" aria-label="Available locations">
        {location.availableLocations.map(destination => (
          <li key={destination.slug}>{destination.name}</li>
        ))}
      </ul>
    </section>
  );
}
