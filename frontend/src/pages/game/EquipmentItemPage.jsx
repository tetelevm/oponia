import { useEffect, useRef, useState } from 'react';
import { useOutletContext } from 'react-router';
import ItemCondition from '../../components/ItemCondition.jsx';
import ItemDescription from '../../components/ItemDescription.jsx';
import ItemHeader from '../../components/ItemHeader.jsx';
import Stats from '../../components/Stats.jsx';
import equippedIcon from '../../assets/icons/stats/equipped.webp';
import '../../styles/equipment.css';

export default function EquipmentItemPage({ item, canEquip }) {
  const { updatePage, character_summary: character } = useOutletContext();
  const [pending, setPending] = useState(false);
  const [error, setError] = useState(null);
  const equipBlocked = !item.equipped
    && (item.durability === 0 || character.level < item.level);
  const request = useRef(null);
  useEffect(() => () => request.current?.abort(), []);

  async function toggleEquipped() {
    if (request.current || equipBlocked) {
      return;
    }
    const controller = new AbortController();
    request.current = controller;
    setPending(true);
    setError(null);

    try {
      const response = await fetch(`/api/inventory/${item.type}/${item.id}`, {
        method: 'POST',
        signal: controller.signal,
      });
      const data = await response.json();
      if (controller.signal.aborted) {
        return;
      }
      if (!response.ok) {
        setError(typeof data.detail === 'string'
          ? data.detail : 'Unable to change equipment.');
        return;
      }
      updatePage(data);
    } catch {
      if (!controller.signal.aborted) {
        setError('Unable to change equipment. Please refresh and try again.');
      }
    } finally {
      if (!controller.signal.aborted) {
        setPending(false);
      }
      request.current = null;
    }
  }

  return (
    <section className="page">
      <ItemHeader item={item} backTo={`/equipment/${item.type}`} />
      <div className="panel">
        <ItemDescription item={item} />
        {item.type !== 'quest_item' && <Stats stats={item} framed />}
        {item.type !== 'quest_item' && (
          <div className="equipment-actions" aria-busy={pending}>
            <ItemCondition item={item} />
            {canEquip && (
              <div className="equipment-toggle">
                {item.equipped && (
                  <span className="equipment-status">
                    <img src={equippedIcon} alt="" width="24" height="24" />
                    <span>Equipped</span>
                  </span>
                )}
                <button
                  type="button"
                  disabled={pending || equipBlocked}
                  onClick={toggleEquipped}
                >
                  {pending
                    ? (item.equipped ? 'Unequipping...' : 'Equipping...')
                    : (item.equipped ? 'Unequip' : 'Equip')}
                </button>
              </div>
            )}
          </div>
        )}
        {error && <p role="alert">{error}</p>}
      </div>
    </section>
  );
}
