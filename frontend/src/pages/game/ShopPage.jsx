import { Link, useLocation, useOutletContext, useParams } from 'react-router';
import ItemCategories from '../../components/ItemCategories.jsx';
import PageHeader from '../../components/PageHeader.jsx';
import NotFoundPage from '../site/NotFoundPage.jsx';
import ShopItemsPage from './ShopItemsPage.jsx';
import ShopItemPage from './ShopItemPage.jsx';
import shopIcon from '../../assets/icons/navigation/shop.webp';
import bankIcon from '../../assets/icons/navigation/bank.webp';
import sellIcon from '../../assets/icons/navigation/sell.webp';
import repairIcon from '../../assets/icons/controls/repair.webp';
import { itemTypes } from '../../data/itemTypes.js';
import { getInventoryItems, getSellItems } from '../../utils/inventory.js';
import '../../styles/shop.css';

export default function ShopPage() {
  const { state } = useLocation();
  const { item_types, has_repairable_items } = useOutletContext();
  const categories = itemTypes.filter(([type]) => item_types.includes(type));

  return (
    <section className="page">
      <PageHeader
        title="Shop"
        icon={shopIcon}
        links={[{ to: '/bank', label: 'Bank', icon: bankIcon }]}
      />
      {state?.notice && <p role="status">{state.notice}</p>}
      <nav aria-label="Shop categories">
        <div className="shop-services">
          <Link className="item-category" to="/shop/sell">
            <img src={sellIcon} alt="" width="32" height="32" />
            <span>Sell items</span>
          </Link>
          {has_repairable_items && (
            <Link className="item-category" to="/shop/repair">
              <img src={repairIcon} alt="" width="32" height="32" />
              <span>Repair items</span>
            </Link>
          )}
        </div>
        <ItemCategories types={categories} basePath="/shop" />
      </nav>
    </section>
  );
}

export function ShopSectionPage() {
  const { itemType, slug } = useParams();
  const { state } = useLocation();
  const data = useOutletContext();
  const isSelling = itemType === 'sell';
  const isRepairing = itemType === 'repair';
  const isOwned = isSelling || isRepairing;
  const action = isSelling ? 'sell' : isRepairing ? 'repair' : 'buy';
  const section = [
    ['sell', 'Sell items', sellIcon],
    ['repair', 'Repair items', repairIcon],
    ...itemTypes,
  ].find(([type]) => type === itemType);

  if (!section || (isOwned && slug)
    || (isSelling && data.sell_multiplier == null)) {
    return <NotFoundPage />;
  }

  const [, title, icon] = section;
  const items = isSelling
    ? getSellItems(state?.id ? [data] : data.items, data.sell_multiplier)
    : isRepairing
      ? getInventoryItems(state?.id ? [data] : data.items)
      : data.items?.map(item => ({
        ...item,
        icon: item.icon?.value ?? icon,
      }));

  if (isOwned ? state?.id : slug) {
    const item = isOwned
      ? items.find(candidate => candidate.id === state.id)
      : {
        ...data,
        ...data.stats,
        type: itemType,
        image: data.image?.value,
      };
    if (!item) {
      return <NotFoundPage />;
    }

    return (
      <ShopItemPage
        item={item}
        backTo={`/shop/${itemType}`}
        action={action}
      />
    );
  }

  return (
    <ShopItemsPage
      itemType={itemType}
      title={title}
      icon={icon}
      items={items}
      action={action}
      notice={state?.notice}
    />
  );
}
