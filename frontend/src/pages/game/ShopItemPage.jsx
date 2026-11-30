import { useState } from 'react';
import { useParams } from 'react-router';
import Currencies from '../../components/Currencies.jsx';
import PageNavigation from '../../components/PageNavigation.jsx';
import QuantitySelector from '../../components/QuantitySelector.jsx';
import locationIcon from '../../assets/icons/navigation/location.webp';
import { getPreviewShopItems } from '../../data/previewShop.js';
import NotFoundPage from '../site/NotFoundPage.jsx';
import '../../styles/shop-item.css';

function ItemPurchase({ item }) {
  const [quantity, setQuantity] = useState(1);
  const canChooseQuantity = item.type === 'potion' || item.type === 'scroll';
  const coins = item.price_coins === null ? null : item.price_coins * quantity;
  const platinum = item.price_platinum === null
    ? null
    : item.price_platinum * quantity;

  return (
    <div className="item-purchase">
      <div className="item-purchase-price" aria-label="Price">
        <Currencies coins={coins} platinum={platinum} />
      </div>
      <div className="item-purchase-actions">
        {canChooseQuantity && (
          <QuantitySelector value={quantity} onChange={setQuantity} />
        )}
        <button className="item-buy-button" type="button">Buy</button>
      </div>
    </div>
  );
}

export default function ShopItemPage({ location }) {
  const { itemType, slug } = useParams();
  const item = getPreviewShopItems(itemType, location.slug)
    .find(candidate => candidate.slug === slug);

  if (!item) {
    return <NotFoundPage />;
  }

  return (
    <section className="page">
      <h1>{item.name}</h1>
      <PageNavigation backTo={`/shop/${itemType}`} to="/" icon={locationIcon}>
        Location
      </PageNavigation>
      <div className="panel">
        <div className="item-description">
          <img
            className="item-detail-image"
            src={item.image}
            alt={item.name}
            width="150"
            height="150"
          />
          <p>{item.description}</p>
        </div>
        <ItemPurchase key={item.slug} item={item} />
      </div>
    </section>
  );
}
