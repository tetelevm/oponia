import countIcon from '../assets/icons/controls/count.webp';
import '../styles/item-quantity.css';

export default function ItemQuantity({ value }) {
  return (
    <span className="item-quantity" title="Available quantity">
      <img src={countIcon} alt="Available quantity" width="20" height="20" />
      <span>{value}</span>
    </span>
  );
}
