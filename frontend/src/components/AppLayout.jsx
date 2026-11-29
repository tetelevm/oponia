import { Link, NavLink, Outlet } from 'react-router';
import CharacterSummary from './CharacterSummary.jsx';

export default function AppLayout({ character }) {
  return (
    <>
      <a className="skip-link" href="#main-content">Skip to content</a>
      <header className="top-bar">
        <div className="column top-bar-content">
          <Link className="brand" to="/">Oponia</Link>
          <CharacterSummary character={character} />
        </div>
      </header>
      <div className="column page-column">
        <nav className="site-nav" aria-label="Site">
          <NavLink to="/" end>Home</NavLink>
          <NavLink to="/game">Game</NavLink>
          <NavLink to="/about">About</NavLink>
        </nav>
        <main id="main-content" tabIndex={-1}>
          <Outlet />
        </main>
      </div>
    </>
  );
}
