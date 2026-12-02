import { Link, useOutletContext } from 'react-router';
import enemiesIcon from '../../assets/icons/navigation/enemies.webp';
import questsIcon from '../../assets/icons/navigation/quests.webp';
import shopIcon from '../../assets/icons/navigation/shop.webp';
import equipmentIcon from '../../assets/icons/navigation/equipment.webp';
import battleIcon from '../../assets/icons/navigation/battle.webp';
import eyesIcon from '../../assets/icons/navigation/eyes.webp';
import '../../styles/location.css';

export default function GameHomePage() {
  const {
    location, image, description, sell_multiplier, available_locations,
  } = useOutletContext();
  const hasShop = sell_multiplier > 0;

  return (
    <section className="location-page" aria-label={location.name}>
      {image && (
        <figure className="location-image" tabIndex={description ? 0 : undefined}>
          <img src={image.value} alt="" width="800" height="400" />
          {description && (
            <figcaption className="location-description">
              <p>{description}</p>
            </figcaption>
          )}
        </figure>
      )}
      <div className="location-shortcuts">
        {hasShop ? (
          <Link
            className="location-shortcut"
            to="/shop"
            aria-label="Shop"
            title="Shop"
          >
            <img src={shopIcon} alt="" width="32" height="32" />
            <span>Shop</span>
          </Link>
        ) : (
          <button
            className="location-shortcut"
            type="button"
            aria-label="Shop unavailable"
            disabled
          >
            <img src={eyesIcon} alt="" width="32" height="32" />
          </button>
        )}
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
        >
          <img src={eyesIcon} alt="" width="32" height="32" />
        </button>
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
        {available_locations.map(destination => (
          <li key={destination.slug}>
            {destination.icon && (
              <img src={destination.icon.value} alt="" width="32" height="32" />
            )}
            <span>{destination.name}</span>
          </li>
        ))}
      </ul>
    </section>
  );
}
