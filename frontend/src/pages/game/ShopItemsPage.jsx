import { Link } from 'react-router';
import PageNavigation from '../../components/PageNavigation.jsx';
import Currencies from '../../components/Currencies.jsx';
import locationIcon from '../../assets/icons/navigation/location.webp';
import { getPreviewShopItems } from '../../data/previewShop.js';
import '../../styles/shop-items.css';

export default function ShopItemsPage({ itemType, title, icon, location }) {
  const items = getPreviewShopItems(itemType, location.slug);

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
        <ul className="shop-items">
          {items.map(item => (
            <li key={item.slug}>
              <Link className="shop-item" to={`/shop/${itemType}/${item.slug}`}>
                <img
                  className="shop-item-image"
                  src={item.icon}
                  alt=""
                  width="64"
                  height="64"
                />
                <div className="shop-item-details">
                  <strong>{item.name}</strong>
                </div>
                <span className="shop-item-price" aria-label="Price">
                  <Currencies
                    coins={item.price_coins}
                    platinum={item.price_platinum}
                  />
                </span>
              </Link>
            </li>
          ))}
        </ul>
      ) : (
        <p className="panel">No items available.</p>
      )}
    </section>
  );
}
