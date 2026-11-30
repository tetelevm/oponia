import { Link } from 'react-router';
import '../styles/page-navigation.css';

export default function PageNavigation({ to, icon, children }) {
  return (
    <nav className="page-navigation" aria-label="Page navigation">
      <Link className="button page-navigation-link" to="/">
        <span aria-hidden="true">←</span>
        Back
      </Link>
      <Link className="button page-navigation-link" to={to}>
        <img src={icon} alt="" width="24" height="24" />
        {children}
      </Link>
    </nav>
  );
}
