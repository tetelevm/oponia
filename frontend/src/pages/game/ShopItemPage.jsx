import { useState } from 'react';
import ItemDescription from '../../components/ItemDescription.jsx';
import ItemHeader from '../../components/ItemHeader.jsx';
import Currencies from '../../components/Currencies.jsx';
import QuantitySelector from '../../components/QuantitySelector.jsx';
import Stats from '../../components/Stats.jsx';
import { getPreviewSellItems, getPreviewShopItems } from '../../data/previewShop.js';
import NotFoundPage from '../site/NotFoundPage.jsx';
import '../../styles/shop-item.css';

function ItemPurchase({ item, selling }) {
  const [quantity, setQuantity] = useState(1);
  const canChooseQuantity = !selling
    && (item.type === 'potion' || item.type === 'scroll');
  const coins = item.price_coins === null
    ? null
    : Number((item.price_coins * quantity).toFixed(8));
  const platinum = item.price_platinum === null
    ? null
    : Number((item.price_platinum * quantity).toFixed(8));

  return (
    <div className="item-purchase">
      <div className="item-purchase-price" aria-label="Price">
        <span>Price:</span>
        <Currencies coins={coins} platinum={platinum} />
      </div>
      <div className="item-purchase-actions">
        {canChooseQuantity && (
          <div className="item-quantity-control">
            <span>Quantity:</span>
            <QuantitySelector value={quantity} onChange={setQuantity} />
          </div>
        )}
        <button className="item-buy-button" type="button">
          {selling ? 'Sell' : 'Buy'}
        </button>
      </div>
    </div>
  );
}

export default function ShopItemPage({
  itemType, id, slug, location, selling = false,
}) {
  const items = selling
    ? getPreviewSellItems(location)
    : getPreviewShopItems(itemType, location.slug);
  const item = items.find(candidate => selling
    ? candidate.id === id
    : candidate.slug === slug);

  if (!item) {
    return <NotFoundPage />;
  }

  return (
    <section className="page">
      <ItemHeader item={item} backTo={`/shop/${itemType}`} />
      <div className="panel">
        <ItemDescription item={item} />
        {item.type !== 'quest_item' && <Stats stats={item} />}
        <ItemPurchase
          key={`${itemType}:${selling ? item.id : item.slug}`}
          item={item}
          selling={selling}
        />
      </div>
    </section>
  );
}
