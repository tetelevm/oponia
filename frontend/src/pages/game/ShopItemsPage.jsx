import ItemRow from '../../components/ItemRow.jsx';
import PageNavigation from '../../components/PageNavigation.jsx';
import Currencies from '../../components/Currencies.jsx';
import locationIcon from '../../assets/icons/navigation/location.webp';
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
      <h1 className="page-title">
        <img src={icon} alt="" width="32" height="32" />
        <span>{title}</span>
      </h1>
      <PageNavigation backTo="/shop" to="/" icon={locationIcon}>
        Location
      </PageNavigation>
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
