import { NavLink, Outlet } from 'react-router';

const links = [
  ['/game', 'Overview'],
  ['/character', 'Character'],
  ['/shop', 'Shop'],
  ['/enemies', 'Enemies'],
  ['/battle', 'Battle'],
  ['/results', 'Battle results'],
  ['/bank', 'Bank'],
  ['/equipment', 'Equipment'],
  ['/quests', 'Quests'],
];

export default function GameLayout() {
  return (
    <>
      <nav className="game-nav" aria-label="Game">
        {links.map(([to, label]) => (
          <NavLink key={to} to={to} end>
            {label}
          </NavLink>
        ))}
      </nav>
      <Outlet />
    </>
  );
}
