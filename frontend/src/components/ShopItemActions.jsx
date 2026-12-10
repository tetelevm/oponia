import { useEffect, useRef, useState } from 'react';
import { useNavigate, useOutletContext } from 'react-router';
import Currencies from './Currencies.jsx';
import QuantitySelector from './QuantitySelector.jsx';
import repairIcon from '../assets/icons/controls/repair.webp';
import { getRepairCost } from '../utils/repair.js';
import '../styles/shop-item.css';

export default function ShopItemActions({ item, action = 'buy' }) {
  const { character_summary, updatePage } = useOutletContext();
  const navigate = useNavigate();
  const [quantity, setQuantity] = useState(1);
  const [pending, setPending] = useState(null);
  const [error, setError] = useState(null);
  const [notice, setNotice] = useState(null);
  const request = useRef(null);
  useEffect(() => () => request.current?.abort(), []);

  const selling = action === 'sell';
  const repairing = action === 'repair';
  const canChooseQuantity = action === 'buy'
    && (item.type === 'potion' || item.type === 'scroll');
  const purchaseBlocked = action === 'buy' && !item.can_buy;
  const canRepair = item.durability != null
    && item.max_durability > 0 && item.durability < item.max_durability;
  const coins = repairing
    ? getRepairCost(item.price_coins, item.durability, item.max_durability)
    : item.price_coins === null
      ? null
      : Number((item.price_coins * quantity).toFixed(8));
  const platinum = repairing || item.price_platinum === null
    ? null
    : Number((item.price_platinum * quantity).toFixed(8));
  const insufficientFunds = repairing && character_summary.coins < coins;
  const unavailable = purchaseBlocked || insufficientFunds || (repairing
    ? !canRepair || coins == null
    : item.price_coins === null && item.price_platinum === null);

  async function transact() {
    if (request.current || unavailable) {
      return;
    }
    const controller = new AbortController();
    request.current = controller;
    setPending(action);
    setError(null);
    setNotice(null);

    try {
      const endpoint = action === 'buy'
        ? `/api/shop/${item.type}/${encodeURIComponent(item.slug)}`
        : `/api/shop/${action}/${item.id}`;
      const response = await fetch(endpoint, {
        method: 'POST',
        headers: { 'Content-Type': 'application/json' },
        body: action === 'buy' ? JSON.stringify({ quantity }) : undefined,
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
      if (action === 'sell') {
        updatePage(data);
        navigate('/shop/sell', {
          replace: true, state: { notice: `Sold ${item.name}.` },
        });
      } else if (action === 'repair') {
        updatePage(data);
        navigate('/shop/repair', {
          replace: true, state: { notice: `Repaired ${item.name}.` },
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
        setPending(null);
      }
      request.current = null;
    }
  }

  return (
    <div className="item-transactions" aria-busy={pending != null}>
      <div className={`item-purchase${repairing ? ' item-repair' : ''}`}>
        <div
          className="item-purchase-price"
          aria-label={repairing ? 'Repair price' : 'Price'}
        >
          <span>{repairing ? 'Repair:' : 'Price:'}</span>
          {repairing && coins === 0 ? <span>Free</span> : (
            <Currencies coins={coins} platinum={platinum} />
          )}
        </div>
        <div className="item-purchase-actions">
          {canChooseQuantity && (
            <div className="item-quantity-control">
              <span>Quantity:</span>
              <QuantitySelector
                value={quantity}
                onChange={setQuantity}
                disabled={pending != null || purchaseBlocked}
              />
            </div>
          )}
          <button
            className="item-buy-button"
            type="button"
            disabled={pending != null || unavailable}
            onClick={transact}
          >
            {repairing && (
              <img src={repairIcon} alt="" width="24" height="24" />
            )}
            {repairing
              ? (pending === 'repair' ? 'Repairing...' : 'Repair')
              : selling
                ? (pending === 'sell' ? 'Selling...' : 'Sell')
                : (pending === 'buy' ? 'Buying...' : 'Buy')}
          </button>
        </div>
      </div>
      {insufficientFunds && <p className="item-purchase-message">
        Insufficient funds.
      </p>}
      {error && <p className="item-purchase-message" role="alert">{error}</p>}
      {notice && <p className="item-purchase-message" role="status">{notice}</p>}
    </div>
  );
}
