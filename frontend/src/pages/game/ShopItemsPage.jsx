import ItemRow from '../../components/ItemRow.jsx';
import PageHeader from '../../components/PageHeader.jsx';
import Currencies from '../../components/Currencies.jsx';
import RepairAllAction from '../../components/RepairAllAction.jsx';
import { getRepairCost } from '../../utils/repair.js';
import '../../styles/shop-items.css';

export default function ShopItemsPage({
  itemType, title, icon, items, action = 'buy', notice,
}) {
  const owned = action !== 'buy';
  const repairing = action === 'repair';

  return (
    <section className="page">
      <PageHeader title={title} icon={icon} backTo="/shop" />
      {notice && <p role="status">{notice}</p>}
      {repairing && items.length > 0 && <RepairAllAction items={items} />}
      {items.length > 0 ? (
        <ul className="item-list">
          {items.map(item => {
            const coins = repairing
              ? getRepairCost(item.price_coins, item.durability, item.max_durability)
              : item.price_coins;
            return (
              <li key={owned ? item.id : item.slug}>
                <ItemRow
                  item={item}
                  to={owned ? `/shop/${itemType}`
                    : `/shop/${itemType}/${encodeURIComponent(item.slug)}`}
                  state={owned ? { id: item.id } : undefined}
                >
                  <span
                    className="shop-item-price"
                    aria-label={repairing ? 'Repair price' : 'Price'}
                  >
                    {repairing && coins === 0 ? <span>Free</span> : (
                      <Currencies
                        coins={coins}
                        platinum={repairing ? null : item.price_platinum}
                      />
                    )}
                  </span>
                </ItemRow>
              </li>
            );
          })}
        </ul>
      ) : (
        <p className="panel">No items available.</p>
      )}
    </section>
  );
}
