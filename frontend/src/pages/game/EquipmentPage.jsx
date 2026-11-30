import { useLocation, useParams } from 'react-router';
import ItemCategories from '../../components/ItemCategories.jsx';
import ItemRow from '../../components/ItemRow.jsx';
import PageNavigation from '../../components/PageNavigation.jsx';
import EquipmentItemPage from './EquipmentItemPage.jsx';
import NotFoundPage from '../site/NotFoundPage.jsx';
import equipmentIcon from '../../assets/icons/navigation/equipment.webp';
import locationIcon from '../../assets/icons/navigation/location.webp';
import equippedIcon from '../../assets/icons/stats/equipped.webp';
import { equipmentTypes } from '../../data/itemTypes.js';
import '../../styles/equipment.css';

export default function EquipmentPage() {
  return (
    <section className="page">
      <h1 className="page-title">
        <img src={equipmentIcon} alt="" width="32" height="32" />
        <span>Equipment</span>
      </h1>
      <PageNavigation to="/" icon={locationIcon}>Location</PageNavigation>
      <nav aria-label="Equipment categories">
        <ItemCategories types={equipmentTypes} basePath="/equipment" />
      </nav>
    </section>
  );
}

export function EquipmentSectionPage({ inventory, onToggleEquipped }) {
  const { itemType } = useParams();
  const { state } = useLocation();
  const category = equipmentTypes.find(([type]) => type === itemType);

  if (!category) {
    return <NotFoundPage />;
  }

  const [, title, icon] = category;
  const items = inventory.filter(item => item.type === itemType);
  const canEquip = !['enhancement', 'quest_item'].includes(itemType);

  if (state?.id) {
    const item = items.find(candidate => candidate.id === state.id);
    return item
      ? (
        <EquipmentItemPage
          item={item}
          onToggleEquipped={canEquip ? onToggleEquipped : undefined}
        />
      )
      : <NotFoundPage />;
  }

  return (
    <section className="page">
      <h1 className="page-title">
        <img src={icon} alt="" width="32" height="32" />
        <span>{title}</span>
      </h1>
      <PageNavigation backTo="/equipment" to="/" icon={locationIcon}>
        Location
      </PageNavigation>
      {items.length > 0 ? (
        <ul className="item-list">
          {items.map(item => (
            <li key={item.id}>
              <ItemRow
                item={item}
                to={`/equipment/${itemType}`}
                state={{ id: item.id }}
              >
                {canEquip && item.equipped && (
                  <img
                    className="equipment-marker"
                    src={equippedIcon}
                    alt="Equipped"
                    width="24"
                    height="24"
                  />
                )}
              </ItemRow>
            </li>
          ))}
        </ul>
      ) : (
        <p className="panel">No equipment available.</p>
      )}
    </section>
  );
}
