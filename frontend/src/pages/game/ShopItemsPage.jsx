import ItemRow from '../../components/ItemRow.jsx';
import PageHeader from '../../components/PageHeader.jsx';
import Currencies from '../../components/Currencies.jsx';
import '../../styles/shop-items.css';

export default function ShopItemsPage({
  itemType, title, icon, items, selling = false, notice,
}) {
  return (
    <section className="page">
      <PageHeader title={title} icon={icon} backTo="/shop" />
      {notice && <p role="status">{notice}</p>}
      {items.length > 0 ? (
        <ul className="item-list">
          {items.map(item => (
            <li key={selling ? item.id : item.slug}>
              <ItemRow
                item={item}
                to={selling ? '/shop/sell'
                  : `/shop/${itemType}/${encodeURIComponent(item.slug)}`}
                state={selling ? { id: item.id } : undefined}
              >
                <span className="shop-item-price" aria-label="Price">
                  <Currencies
                    coins={item.price_coins}
                    platinum={item.price_platinum}
                  />
                </span>
              </ItemRow>
            </li>
          ))}
        </ul>
      ) : (
        <p className="panel">No items available.</p>
      )}
    </section>
  );
}
