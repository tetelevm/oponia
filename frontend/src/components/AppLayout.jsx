import { Link, Outlet } from 'react-router';
import CharacterSummary from './CharacterSummary.jsx';
import DevNavigation from './DevNavigation.jsx';
import '../styles/layout.css';

export default function AppLayout({ character, location, children }) {
  return (
    <>
      <a className="skip-link" href="#main-content">Skip to content</a>
      <header className="top-bar">
        <div className="column top-bar-content">
          <CharacterSummary character={character} />
          <Link className="brand" to="/">
            {location && (
              <strong className="current-location">{location.name}</strong>
            )}
            <img src="/logo.webp" alt="Oponia" width="28" height="28" />
          </Link>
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
