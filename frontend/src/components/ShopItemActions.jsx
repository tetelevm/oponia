import { useEffect, useRef, useState } from 'react';
import { useNavigate, useOutletContext } from 'react-router';
import Currencies from './Currencies.jsx';
import QuantitySelector from './QuantitySelector.jsx';
import '../styles/shop-item.css';

export default function ShopItemActions({ item, selling }) {
  const { updatePage } = useOutletContext();
  const navigate = useNavigate();
  const [quantity, setQuantity] = useState(1);
  const [pending, setPending] = useState(false);
  const [error, setError] = useState(null);
  const [notice, setNotice] = useState(null);
  const request = useRef(null);
  useEffect(() => () => request.current?.abort(), []);

  const canChooseQuantity = !selling
    && (item.type === 'potion' || item.type === 'scroll');
  const purchaseBlocked = !selling && !item.can_buy;
  const coins = item.price_coins === null
    ? null
    : Number((item.price_coins * quantity).toFixed(8));
  const platinum = item.price_platinum === null
    ? null
    : Number((item.price_platinum * quantity).toFixed(8));

  async function transact() {
    if (request.current || purchaseBlocked) {
      return;
    }
    const controller = new AbortController();
    request.current = controller;
    setPending(true);
    setError(null);
    setNotice(null);

    try {
      const endpoint = selling
        ? `/api/shop/sell/${item.id}`
        : `/api/shop/${item.type}/${encodeURIComponent(item.slug)}`;
      const response = await fetch(endpoint, {
        method: 'POST',
        headers: { 'Content-Type': 'application/json' },
        body: selling ? undefined : JSON.stringify({ quantity }),
        signal: controller.signal,
      });
      const data = await response.json();
      if (controller.signal.aborted) {
        return;
      }
      if (!response.ok) {
        setError(typeof data.detail === 'string'
          ? data.detail : 'Unable to complete this transaction.');
        return;
      }
      if (selling) {
        updatePage(data);
        navigate('/shop/sell', {
          replace: true, state: { notice: `Sold ${item.name}.` },
        });
      } else {
        updatePage(data);
        setNotice(`Purchased ${quantity} × ${item.name}.`);
      }
    } catch {
      if (!controller.signal.aborted) {
        setError('Unable to complete this transaction. Please refresh and try again.');
      }
    } finally {
      if (!controller.signal.aborted) {
        setPending(false);
      }
      request.current = null;
    }
  }

  return (
    <div className="item-purchase" aria-busy={pending}>
      <div className="item-purchase-price" aria-label="Price">
        <span>Price:</span>
        <Currencies coins={coins} platinum={platinum} />
      </div>
      <div className="item-purchase-actions">
        {canChooseQuantity && (
          <div className="item-quantity-control">
            <span>Quantity:</span>
            <QuantitySelector
              value={quantity}
              onChange={setQuantity}
              disabled={pending || purchaseBlocked}
            />
          </div>
        )}
        <button
          className="item-buy-button"
          type="button"
          disabled={pending
            || purchaseBlocked
            || (item.price_coins === null && item.price_platinum === null)}
          onClick={transact}
        >
          {pending
            ? (selling ? 'Selling...' : 'Buying...')
            : (selling ? 'Sell' : 'Buy')}
        </button>
      </div>
      {error && <p className="item-purchase-message" role="alert">{error}</p>}
      {notice && <p className="item-purchase-message" role="status">{notice}</p>}
    </div>
  );
}
