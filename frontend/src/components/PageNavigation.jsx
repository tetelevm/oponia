import { Link } from 'react-router';
import backIcon from '../assets/icons/navigation/back.webp';
import locationIcon from '../assets/icons/navigation/location.webp';
import '../styles/page-navigation.css';

export default function PageNavigation({ backTo = '/', to, icon, children }) {
  return (
    <nav className="page-navigation" aria-label="Page navigation">
      <Link className="button page-navigation-link" to={backTo}>
        <img
          src={backTo === '/' ? locationIcon : backIcon}
          alt=""
          width="24"
          height="24"
        />
        Back
      </Link>
      <Link className="button page-navigation-link" to={to}>
        <img src={icon} alt="" width="24" height="24" />
        {children}
      </Link>
    </nav>
  );
}
