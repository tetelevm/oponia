import { useOutletContext } from 'react-router';
import ItemDescription from '../../components/ItemDescription.jsx';
import PageHeader from '../../components/PageHeader.jsx';
import Stats from '../../components/Stats.jsx';
import enemiesIcon from '../../assets/icons/navigation/enemies.webp';

export default function EnemyPage() {
  const enemy = useOutletContext();

  return (
    <section className="page">
      <PageHeader
        title={enemy.name}
        icon={enemy.icon?.value ?? enemiesIcon}
        backTo="/enemies"
      />
      <div className="panel">
        <ItemDescription item={{ ...enemy, image: enemy.image?.value }} />
        <Stats stats={enemy.stats} />
      </div>
    </section>
  );
}
