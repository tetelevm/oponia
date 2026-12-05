import minusIcon from '../assets/icons/controls/minus.webp';
import plusIcon from '../assets/icons/controls/plus.webp';
import '../styles/quantity-selector.css';

export default function QuantitySelector({
  value, onChange, max = Infinity, disabled = false,
}) {
  return (
    <div className="quantity-selector" role="group" aria-label="Quantity">
      <button
        type="button"
        aria-label="Decrease quantity"
        disabled={disabled || value <= 1}
        onClick={() => onChange(Math.max(1, value - 1))}
      >
        <img src={minusIcon} alt="" width="24" height="24" />
      </button>
      <output aria-live="polite">{value}</output>
      <button
        type="button"
        aria-label="Increase quantity"
        disabled={disabled || value >= max}
        onClick={() => onChange(Math.min(max, value + 1))}
      >
        <img src={plusIcon} alt="" width="24" height="24" />
      </button>
    </div>
  );
}
