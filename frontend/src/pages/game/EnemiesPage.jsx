import { useOutletContext } from 'react-router';
import ItemRow from '../../components/ItemRow.jsx';
import PageHeader from '../../components/PageHeader.jsx';
import enemiesIcon from '../../assets/icons/navigation/enemies.webp';

export default function EnemiesPage() {
  const { enemies } = useOutletContext();

  return (
    <section className="page">
      <PageHeader title="Enemies" icon={enemiesIcon} />
      {enemies.length > 0 ? (
        <ul className="item-list">
          {enemies.map(enemy => (
            <li key={enemy.slug}>
              <ItemRow
                item={{ ...enemy, icon: enemy.icon?.value ?? enemiesIcon }}
                to={`/enemies/${encodeURIComponent(enemy.slug)}`}
              />
            </li>
          ))}
        </ul>
      ) : (
        <p className="panel">No enemies nearby.</p>
      )}
    </section>
  );
}
