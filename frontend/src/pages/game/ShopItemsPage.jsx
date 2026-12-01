import ItemRow from '../../components/ItemRow.jsx';
import PageHeader from '../../components/PageHeader.jsx';
import Currencies from '../../components/Currencies.jsx';
import { getPreviewSellItems, getPreviewShopItems } from '../../data/previewShop.js';
import '../../styles/shop-items.css';

export default function ShopItemsPage({
  itemType, title, icon, location, selling = false,
}) {
  const items = selling
    ? getPreviewSellItems(location)
    : getPreviewShopItems(itemType, location.slug);

  return (
    <section className="page">
      <PageHeader title={title} icon={icon} backTo="/shop" />
      {items.length > 0 ? (
        <ul className="item-list">
          {items.map(item => (
            <li key={selling ? item.id : item.slug}>
              <ItemRow
                item={item}
                to={`/shop/${itemType}`}
                state={selling ? { id: item.id } : { slug: item.slug }}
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
