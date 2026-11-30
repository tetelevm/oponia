import { Link } from 'react-router';
import '../styles/item-list.css';

export default function ItemRow({ item, to, state, children }) {
  return (
    <Link className="item-row" to={to} state={state} replace={false}>
      <img
        className="item-row-image"
        src={item.icon}
        alt=""
        width="64"
        height="64"
      />
      <div className="item-row-details">
        <strong>{item.name}</strong>
      </div>
      {children}
    </Link>
  );
}
