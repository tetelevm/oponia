import { Link } from 'react-router';
import backIcon from '../assets/icons/navigation/back.webp';
import locationIcon from '../assets/icons/navigation/location.webp';
import '../styles/page-navigation.css';

export default function PageNavigation({
  backTo, links = [], showLocation = true,
}) {
  const buttons = [...links];
  if (backTo) {
    buttons.unshift({ to: backTo, label: 'Back', icon: backIcon });
  }
  if (showLocation) {
    buttons.push({ to: '/', label: 'Location', icon: locationIcon });
  }

  if (buttons.length === 0) {
    return null;
  }

  return (
    <nav className="page-navigation" aria-label="Page navigation">
      {buttons.map(({ to, icon, label }) => (
        <Link
          key={to}
          className="button page-navigation-link"
          to={to}
          aria-label={label}
          title={label}
        >
          {icon && <img src={icon} alt="" width="20" height="20" />}
          <span className={icon ? 'page-navigation-label' : undefined}>
            {label}
          </span>
        </Link>
      ))}
    </nav>
  );
}
