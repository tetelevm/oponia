import durabilityIcon from '../assets/icons/stats/durability.webp';
import brokenIcon from '../assets/icons/stats/durability_broken.webp';
import quantityIcon from '../assets/icons/controls/quantity.webp';
import '../styles/item-condition.css';

export default function ItemCondition({ item, labeled = false }) {
  const showQuantity = item.quantity != null
    && ((item.max_quantity ?? item.quantity) > 1
      || ['potion', 'scroll'].includes(item.type));

  return (
    <>
      {item.durability != null && (
        <span className="item-condition" title="Durability">
          {labeled && <span>Durability:</span>}
          <img
            src={item.durability === 0 ? brokenIcon : durabilityIcon}
            alt={item.durability === 0 ? 'Broken' : 'Durability'}
            width="24"
            height="24"
          />
          <span>
            {item.durability}
            {item.max_durability != null && ` / ${item.max_durability}`}
          </span>
        </span>
      )}
      {showQuantity && (
        <span className="item-condition" title="Remaining quantity">
          {labeled && <span>Quantity:</span>}
          <img src={quantityIcon} alt="Remaining quantity" width="24" height="24" />
          <span>
            {item.quantity}
            {item.max_quantity != null && ` / ${item.max_quantity}`}
          </span>
        </span>
      )}
    </>
  );
}
