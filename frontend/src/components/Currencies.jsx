import platinumIcon from '../assets/icons/currencies/platinum.webp';
import goldIcon from '../assets/icons/currencies/gold.webp';
import silverIcon from '../assets/icons/currencies/silver.webp';
import copperIcon from '../assets/icons/currencies/copper.webp';
import '../styles/currencies.css';

export default function Currencies({ coins = 0, platinum = 0, bold = false }) {
  const currencies = [
    ['Platinum', platinumIcon, platinum],
    ['Gold', goldIcon, Math.floor(coins / 10000)],
    ['Silver', silverIcon, Math.floor(coins / 100) % 100],
    ['Copper', copperIcon, Number((coins % 100).toFixed(8))],
  ].filter(([, , value]) => value > 0);

  return (
    <span className="currencies">
      {currencies.map(([label, icon, value]) => (
        <span className="currency" key={label} title={label}>
          <img src={icon} alt={label} width="20" height="20" />
          {bold ? <strong>{value}</strong> : <span>{value}</span>}
        </span>
      ))}
    </span>
  );
}
