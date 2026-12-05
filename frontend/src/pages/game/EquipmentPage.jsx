import { useLocation, useOutletContext, useParams } from 'react-router';
import ItemCategories from '../../components/ItemCategories.jsx';
import ItemRow from '../../components/ItemRow.jsx';
import PageHeader from '../../components/PageHeader.jsx';
import EquipmentItemPage from './EquipmentItemPage.jsx';
import NotFoundPage from '../site/NotFoundPage.jsx';
import equipmentIcon from '../../assets/icons/navigation/equipment.webp';
import characterIcon from '../../assets/icons/navigation/character.webp';
import equippedIcon from '../../assets/icons/stats/equipped.webp';
import { equipmentTypes } from '../../data/itemTypes.js';
import { getInventoryItems } from '../../utils/inventory.js';
import '../../styles/equipment.css';

export default function EquipmentPage() {
  return (
    <section className="page">
      <PageHeader
        title="Equipment"
        icon={equipmentIcon}
        links={[{ to: '/character', label: 'Character', icon: characterIcon }]}
      />
      <nav aria-label="Equipment categories">
        <ItemCategories types={equipmentTypes} basePath="/equipment" />
      </nav>
    </section>
  );
}

export function EquipmentSectionPage({ equippedOverrides, onToggleEquipped }) {
  const data = useOutletContext();
  const { itemType } = useParams();
  const { state } = useLocation();
  const category = equipmentTypes.find(([type]) => type === itemType);

  if (!category) {
    return <NotFoundPage />;
  }

  const [, title, icon] = category;
  const entries = state?.id ? [data] : data.items;
  const items = getInventoryItems(entries.map(item => ({ ...item, type: itemType })))
    .map(item => ({
      ...item, equipped: equippedOverrides[item.id] ?? item.equipped,
    }));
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
      <PageHeader title={title} icon={icon} backTo="/equipment" />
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
