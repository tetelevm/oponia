import healthIcon from '../assets/icons/stats/health.webp';
import damageIcon from '../assets/icons/stats/damage.webp';
import armorIcon from '../assets/icons/stats/armor.webp';
import effectsIcon from '../assets/icons/stats/effects.webp';
import '../styles/stats.css';

const statTypes = [
  ['health', 'Health', healthIcon],
  ['damage', 'Damage', damageIcon],
  ['armor', 'Armor', armorIcon],
];

export default function Stats({ stats }) {
  const effects = Object.entries(stats.special_effects ?? {});

  return (
    <table className="stats">
      <tbody>
        {statTypes.map(([key, label, icon]) => (
          <tr key={key}>
            <th scope="row">{label}</th>
            <td>
              <span className="stats-value">
                <img src={icon} alt="" width="24" height="24" />
                <span>{stats[key] ?? 0}</span>
              </span>
            </td>
          </tr>
        ))}
        {effects.length > 0 && (
          <tr className="stats-effects">
            <th scope="row">Effects</th>
            <td><img src={effectsIcon} alt="" width="24" height="24" /></td>
          </tr>
        )}
        {effects.map(([name, value]) => (
          <tr key={name}>
            <th className="stats-effect-name" scope="row">
              {name.replaceAll('_', ' ')}
            </th>
            <td>{value}</td>
          </tr>
        ))}
      </tbody>
    </table>
  );
}
