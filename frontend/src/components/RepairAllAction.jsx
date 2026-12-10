import { useEffect, useRef, useState } from 'react';
import { useNavigate, useOutletContext } from 'react-router';
import Currencies from './Currencies.jsx';
import repairIcon from '../assets/icons/controls/repair.webp';
import { getRepairCost } from '../utils/repair.js';
import '../styles/shop-item.css';

export default function RepairAllAction({ items }) {
  const { character_summary, updatePage } = useOutletContext();
  const navigate = useNavigate();
  const [pending, setPending] = useState(false);
  const [error, setError] = useState(null);
  const request = useRef(null);
  useEffect(() => () => request.current?.abort(), []);

  const coins = items.reduce((total, item) => total + getRepairCost(
    item.price_coins, item.durability, item.max_durability,
  ), 0);
  const insufficientFunds = character_summary.coins < coins;

  async function repairAll() {
    if (request.current || insufficientFunds || items.length === 0) {
      return;
    }
    const controller = new AbortController();
    request.current = controller;
    setPending(true);
    setError(null);
    try {
      const response = await fetch('/api/shop/repair/all', {
        method: 'POST', signal: controller.signal,
      });
      const data = await response.json();
      if (controller.signal.aborted) {
        return;
      }
      if (!response.ok) {
        setError(typeof data.detail === 'string'
          ? data.detail : 'Unable to repair items.');
        return;
      }
      updatePage(data);
      navigate('/shop', {
        replace: true, state: { notice: 'Repaired all items.' },
      });
    } catch {
      if (!controller.signal.aborted) {
        setError('Unable to repair items. Please refresh and try again.');
      }
    } finally {
      if (!controller.signal.aborted) {
        setPending(false);
      }
      request.current = null;
    }
  }

  return (
    <div className="repair-all panel" aria-busy={pending}>
      <div className="item-purchase item-repair">
        <div className="item-purchase-price" aria-label="Total repair price">
          <span>Total:</span>
          {coins > 0 ? <Currencies coins={coins} /> : <span>Free</span>}
        </div>
        <div className="item-purchase-actions">
          <button
            className="item-buy-button"
            type="button"
            disabled={pending || insufficientFunds}
            onClick={repairAll}
          >
            <img src={repairIcon} alt="" width="24" height="24" />
            {pending ? 'Repairing...' : 'Repair all'}
          </button>
        </div>
      </div>
      {insufficientFunds && <p className="item-purchase-message">
        Insufficient funds.
      </p>}
      {error && <p className="item-purchase-message" role="alert">{error}</p>}
    </div>
  );
}
