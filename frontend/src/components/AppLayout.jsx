import { Link, Outlet } from 'react-router';
import CharacterSummary from './CharacterSummary.jsx';
import Currencies from './Currencies.jsx';
import DevNavigation from './DevNavigation.jsx';
import '../styles/layout.css';

export default function AppLayout({ character, location, children }) {
  return (
    <>
      <a className="skip-link" href="#main-content">Skip to content</a>
      <header className="top-bar">
        <div className="column top-bar-content">
          {location && (
            <Link className="location-link" to="/">
              {location.icon?.format === 'url' && (
                <img src={location.icon.value} alt="" width="24" height="24" />
              )}
              <strong className="current-location">{location.name}</strong>
            </Link>
          )}
          {character && (
            <div className="top-bar-currencies">
              <Currencies
                coins={character.coins}
                platinum={character.platinum}
                bold
              />
            </div>
          )}
          <div className="top-bar-account">
            <CharacterSummary character={character} />
            <Link className="brand" to="/">
              <img src="/logo.webp" alt="Oponia" width="28" height="28" />
            </Link>
          </div>
        </div>
      </header>
      {import.meta.env.DEV && <DevNavigation />}
      <div className="column page-column">
        <main id="main-content" tabIndex={-1}>
          {children ?? <Outlet />}
        </main>
      </div>
    </>
  );
}
