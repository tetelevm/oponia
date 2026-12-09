import { Link } from 'react-router';
import '../styles/item-categories.css';

export default function ItemCategories({ types, basePath, renderTrailing }) {
  return (
    <ul className="item-categories">
      {types.map(([type, label, icon]) => (
        <li key={type}>
          <Link className="item-category" to={`${basePath}/${type}`}>
            <img src={icon} alt="" width="32" height="32" />
            <span>{label}</span>
            {renderTrailing?.(type)}
          </Link>
        </li>
      ))}
    </ul>
  );
}
