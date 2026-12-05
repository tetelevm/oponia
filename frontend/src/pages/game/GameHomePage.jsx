import { useEffect, useRef, useState } from 'react';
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
    location, image, description, sell_multiplier, available_locations, updatePage,
  } = useOutletContext();
  const [movingTo, setMovingTo] = useState(null);
  const [moveError, setMoveError] = useState(null);
  const moveRequest = useRef(null);
  const hasShop = sell_multiplier != null;

  useEffect(() => () => moveRequest.current?.abort(), []);

  async function moveTo(destination) {
    if (moveRequest.current) {
      return;
    }

    const controller = new AbortController();
    moveRequest.current = controller;
    setMovingTo(destination.name);
    setMoveError(null);

    try {
      const response = await fetch(
        `/api/location/${encodeURIComponent(destination.slug)}`,
        { method: 'POST', signal: controller.signal },
      );
      if (controller.signal.aborted) {
        return;
      }
      if (!response.ok) {
        setMoveError(response.status === 404
          ? 'This location is no longer available.'
          : 'Unable to travel. Please try again.');
        return;
      }
      const data = await response.json();
      if (!controller.signal.aborted) {
        updatePage(data);
      }
    } catch {
      if (!controller.signal.aborted) {
        setMoveError('Unable to travel. Please try again.');
      }
    } finally {
      if (!controller.signal.aborted) {
        setMovingTo(null);
      }
      moveRequest.current = null;
    }
  }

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
      {movingTo && <p role="status">Traveling to {movingTo}...</p>}
      {moveError && <p role="alert">{moveError}</p>}
      <ul
        className="location-list"
        aria-label="Available locations"
        aria-busy={movingTo !== null}
      >
        {available_locations.map(destination => (
          <li key={destination.slug}>
            <button
              type="button"
              className="location-destination"
              disabled={movingTo !== null}
              onClick={() => moveTo(destination)}
            >
              {destination.icon && (
                <img src={destination.icon.value} alt="" width="32" height="32" />
              )}
              <span>{destination.name}</span>
            </button>
          </li>
        ))}
      </ul>
    </section>
  );
}
