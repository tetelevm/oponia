import { itemTypes } from '../data/itemTypes.js';
import '../styles/stats.css';

const categories = itemTypes.filter(([type]) => type !== 'enhancement');

export default function CharacterEquipment({ items }) {
  const equippedByType = Object.groupBy(items, item => item.type);

  return (
    <table className="stats character-equipment" aria-label="Equipped items">
      <tbody>
        {categories.map(([type, label, icon]) => (
          <tr key={type}>
            <th scope="row">
              <span className="character-equipment-type">
                <img src={icon} alt="" width="24" height="24" />
                <span>{label}:</span>
              </span>
            </th>
            <td>
              {equippedByType[type]?.length ? (
                <ul className="character-equipment-items">
                  {equippedByType[type].map(item => (
                    <li key={item.id}>{item.name}</li>
                  ))}
                </ul>
              ) : '—'}
            </td>
          </tr>
        ))}
      </tbody>
    </table>
  );
}
