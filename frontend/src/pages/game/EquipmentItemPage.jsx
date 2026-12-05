import ItemDescription from '../../components/ItemDescription.jsx';
import ItemHeader from '../../components/ItemHeader.jsx';
import Stats from '../../components/Stats.jsx';
import equippedIcon from '../../assets/icons/stats/equipped.webp';
import '../../styles/equipment.css';

export default function EquipmentItemPage({ item, onToggleEquipped }) {
  return (
    <section className="page">
      <ItemHeader item={item} backTo={`/equipment/${item.type}`} />
      <div className="panel">
        <ItemDescription item={item} />
        {item.type !== 'quest_item' && <Stats stats={item} />}
        {onToggleEquipped && (
          <div className="equipment-actions">
            <span className="equipment-status">
              {item.equipped && (
                <>
                  <img src={equippedIcon} alt="" width="24" height="24" />
                  <span>Equipped</span>
                </>
              )}
            </span>
            <button
              type="button"
              onClick={() => onToggleEquipped(item.id, item.equipped)}
            >
              {item.equipped ? 'Unequip' : 'Equip'}
            </button>
          </div>
        )}
      </div>
    </section>
  );
}
