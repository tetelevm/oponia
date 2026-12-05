import { Link, useLocation, useOutletContext, useParams } from 'react-router';
import ItemCategories from '../../components/ItemCategories.jsx';
import PageHeader from '../../components/PageHeader.jsx';
import NotFoundPage from '../site/NotFoundPage.jsx';
import ShopItemsPage from './ShopItemsPage.jsx';
import ShopItemPage from './ShopItemPage.jsx';
import shopIcon from '../../assets/icons/navigation/shop.webp';
import bankIcon from '../../assets/icons/navigation/bank.webp';
import sellIcon from '../../assets/icons/navigation/sell.webp';
import { itemTypes } from '../../data/itemTypes.js';
import { getSellItems } from '../../utils/inventory.js';
import '../../styles/shop.css';

export default function ShopPage() {
  const { item_types } = useOutletContext();
  const categories = itemTypes.filter(([type]) => item_types.includes(type));

  return (
    <section className="page">
      <PageHeader
        title="Shop"
        icon={shopIcon}
        links={[{ to: '/bank', label: 'Bank', icon: bankIcon }]}
      />
      <nav aria-label="Shop categories">
        <div className="shop-selling">
          <Link className="item-category" to="/shop/sell">
            <img src={sellIcon} alt="" width="32" height="32" />
            <span>Sell items</span>
          </Link>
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
  const section = isSelling
    ? ['sell', 'Sell items', sellIcon]
    : itemTypes.find(([type]) => type === itemType);

  if (!section || (isSelling && (slug || data.sell_multiplier == null))) {
    return <NotFoundPage />;
  }

  const [, title, icon] = section;
  const items = isSelling
    ? getSellItems(state?.id ? [data] : data.items, data.sell_multiplier)
    : data.items?.map(item => ({
      ...item,
      icon: item.icon?.value ?? icon,
    }));

  if (isSelling ? state?.id : slug) {
    const item = isSelling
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
        selling={isSelling}
      />
    );
  }

  return (
    <ShopItemsPage
      itemType={itemType}
      title={title}
      icon={icon}
      items={items}
      selling={isSelling}
      notice={state?.notice}
    />
  );
}
