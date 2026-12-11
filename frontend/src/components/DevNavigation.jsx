import { useState } from 'react';
import { NavLink } from 'react-router';
import characterIcon from '../assets/icons/navigation/character.webp';
import shopIcon from '../assets/icons/navigation/shop.webp';
import enemiesIcon from '../assets/icons/navigation/enemies.webp';
import combatIcon from '../assets/icons/navigation/battle.webp';
import resultsIcon from '../assets/icons/navigation/results.webp';
import equipmentIcon from '../assets/icons/navigation/equipment.webp';
import questsIcon from '../assets/icons/navigation/quests.webp';
import bankIcon from '../assets/icons/navigation/bank.webp';
import registrationIcon from '../assets/icons/navigation/registration.webp';
import aboutIcon from '../assets/icons/navigation/about.webp';
import '../styles/dev-navigation.css';

const linkGroups = {
  Site: [
    ['/home', 'Home', '/logo.webp'],
    ['/register', 'Registration', registrationIcon],
    ['/about', 'About', aboutIcon],
  ],
  Game: [
    ['/', 'Game', '/logo.webp'],
    ['/character', 'Character', characterIcon],
    ['/shop', 'Shop', shopIcon],
    ['/enemies', 'Enemies', enemiesIcon],
    ['/battle', 'Battle', combatIcon],
    ['/fight', 'Fight', combatIcon],
    ['/results', 'Results', resultsIcon],
    ['/bank', 'Bank', bankIcon],
    ['/equipment', 'Equipment', equipmentIcon],
    ['/quests', 'Quests', questsIcon],
  ],
};

export default function DevNavigation() {
  const [expanded, setExpanded] = useState(false);

  return (
    <aside className="dev-navigation" aria-label="Development tools">
      <p className="dev-navigation-title">Development</p>
      <button
        className="dev-navigation-toggle"
        type="button"
        aria-expanded={expanded}
        aria-controls="dev-navigation-links"
        onClick={() => setExpanded(!expanded)}
      >
        Dev pages
      </button>
      <nav
        id="dev-navigation-links"
        className={`dev-navigation-links${expanded ? ' is-open' : ''}`}
        aria-label="Development pages"
      >
        {Object.entries(linkGroups).map(([name, links]) => (
          <div
            key={name}
            className="dev-navigation-group"
            role="group"
            aria-label={name}
          >
            {links.map(([to, label, icon]) => (
              <NavLink key={to} to={to} end onClick={() => setExpanded(false)}>
                {icon && <img src={icon} alt="" width="24" height="24" />}
                <span>{label}</span>
              </NavLink>
            ))}
          </div>
        ))}
      </nav>
    </aside>
  );
}
