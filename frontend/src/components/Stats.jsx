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

export default function Stats({ stats, level, framed = false }) {
  const showZeroValues = level != null;
  const visibleStats = statTypes.filter(([key]) => showZeroValues
    || (stats[key] ?? 0) !== 0);
  const effects = Object.entries(stats.special_effects ?? {})
    .filter(([, value]) => showZeroValues || value !== 0);

  if (visibleStats.length === 0 && effects.length === 0) {
    return null;
  }

  return (
    <table className={framed ? 'stats stats-framed' : 'stats'}>
      <tbody>
        {visibleStats.map(([key, label, icon]) => {
          const value = stats[key] ?? 0;
          const displayValue = key === 'damage' && level != null
            ? `${value} ~ ${value + level}`
            : value;

          return (
            <tr key={key}>
              <th scope="row">{label}</th>
              <td>
                <span className="stats-value">
                  <img src={icon} alt="" width="24" height="24" />
                  <span>{displayValue}</span>
                </span>
              </td>
            </tr>
          );
        })}
        {effects.length > 0 && (
          <tr className="stats-effects">
            <td colSpan={2}>
              <img src={effectsIcon} alt="Effects" width="24" height="24" />
            </td>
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
