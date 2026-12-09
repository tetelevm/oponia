import PageNavigation from './PageNavigation.jsx';
import '../styles/page-header.css';

export default function PageHeader({
  title, icon, backTo, links, showLocation = true, children,
}) {
  return (
    <header className="page-header">
      <h1 className="page-title">
        {icon && <img src={icon} alt="" width="32" height="32" />}
        <span>{title}</span>
        {children}
      </h1>
      <PageNavigation
        backTo={backTo}
        links={links}
        showLocation={showLocation}
      />
    </header>
  );
}
