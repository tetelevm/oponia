import slashIcon from '../assets/icons/controls/slash.webp';
import redSlashIcon from '../assets/icons/controls/red_slash.webp';
import '../styles/inventory-capacity.css';

const digits = import.meta.glob('../assets/icons/numbers/*.webp', {
  eager: true, query: '?url', import: 'default',
});
const specialNumbers = import.meta.glob('../assets/icons/controls/[0-9]*.webp', {
  eager: true, query: '?url', import: 'default',
});

function renderDigits(value) {
  return String(value).split('').map((digit, index) => (
    <img
      key={index}
      src={digits[`../assets/icons/numbers/${digit}.webp`]}
      alt=""
      width="32"
      height="32"
    />
  ));
}

export default function InventoryCapacity({ count, limit }) {
  if (limit == null) {
    return null;
  }

  const maximumIcon = specialNumbers[`../assets/icons/controls/${limit}.webp`];

  return (
    <span
      className="inventory-capacity"
      role="img"
      aria-label={`${count} of ${limit} slots used`}
    >
      <span className="inventory-capacity-number">
        {count === limit && maximumIcon
          ? <img src={maximumIcon} alt="" width="32" height="32" />
          : renderDigits(count)}
      </span>
      <img
        src={count >= limit ? redSlashIcon : slashIcon}
        alt=""
        width="32"
        height="32"
      />
      <span className="inventory-capacity-number">
        {maximumIcon
          ? <img src={maximumIcon} alt="" width="32" height="32" />
          : renderDigits(limit)}
      </span>
    </span>
  );
}
