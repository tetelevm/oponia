import { useLocation, useOutletContext, useParams } from 'react-router';
import ItemCategories from '../../components/ItemCategories.jsx';
import InventoryCapacity from '../../components/InventoryCapacity.jsx';
import ItemRow from '../../components/ItemRow.jsx';
import PageHeader from '../../components/PageHeader.jsx';
import EquipmentItemPage from './EquipmentItemPage.jsx';
import NotFoundPage from '../site/NotFoundPage.jsx';
import equipmentIcon from '../../assets/icons/navigation/equipment.webp';
import characterIcon from '../../assets/icons/navigation/character.webp';
import equippedIcon from '../../assets/icons/stats/equipped.webp';
import { ITEM_IN_INVENTORY_LIMIT } from '../../constants/inventory.js';
import { equipmentTypes } from '../../data/itemTypes.js';
import { getInventoryItems } from '../../utils/inventory.js';
import '../../styles/equipment.css';

export default function EquipmentPage() {
  const { item_counts } = useOutletContext();

  return (
    <section className="page">
      <PageHeader
        title="Equipment"
        icon={equipmentIcon}
        links={[{ to: '/character', label: 'Character', icon: characterIcon }]}
      />
      <nav aria-label="Equipment categories">
        <ItemCategories
          types={equipmentTypes}
          basePath="/equipment"
          renderTrailing={type => (
            <InventoryCapacity
              count={item_counts[type] ?? 0}
              limit={ITEM_IN_INVENTORY_LIMIT[type]}
            />
          )}
        />
      </nav>
    </section>
  );
}

export function EquipmentSectionPage() {
  const data = useOutletContext();
  const { itemType } = useParams();
  const { state } = useLocation();
  const category = equipmentTypes.find(([type]) => type === itemType);

  if (!category) {
    return <NotFoundPage />;
  }

  const [, title, icon] = category;
  const entries = state?.id ? [data] : data.items;
  const items = getInventoryItems(entries.map(item => ({ ...item, type: itemType })));
  const canEquip = !['enhancement', 'quest_item'].includes(itemType);
  const inventoryLimit = ITEM_IN_INVENTORY_LIMIT[itemType];

  if (state?.id) {
    const item = items.find(candidate => candidate.id === state.id);
    return item
      ? (
        <EquipmentItemPage
          key={item.id}
          item={item}
          canEquip={canEquip}
        />
      )
      : <NotFoundPage />;
  }

  return (
    <section className="page">
      <PageHeader title={title} icon={icon} backTo="/equipment">
        <InventoryCapacity count={items.length} limit={inventoryLimit} />
      </PageHeader>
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
