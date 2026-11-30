import { Link, useLocation, useParams } from 'react-router';
import ItemCategories from '../../components/ItemCategories.jsx';
import PageNavigation from '../../components/PageNavigation.jsx';
import NotFoundPage from '../site/NotFoundPage.jsx';
import ShopItemsPage from './ShopItemsPage.jsx';
import ShopItemPage from './ShopItemPage.jsx';
import shopIcon from '../../assets/icons/navigation/shop.webp';
import bankIcon from '../../assets/icons/navigation/bank.webp';
import sellIcon from '../../assets/icons/navigation/sell.webp';
import { itemTypes } from '../../data/itemTypes.js';
import '../../styles/shop.css';

export default function ShopPage() {
  return (
    <section className="page">
      <h1 className="page-title">
        <img src={shopIcon} alt="" width="32" height="32" />
        <span>Shop</span>
      </h1>
      <PageNavigation to="/bank" icon={bankIcon}>Bank</PageNavigation>
      <nav aria-label="Shop categories">
        <div className="shop-selling">
          <Link className="item-category" to="/shop/sell">
            <img src={sellIcon} alt="" width="32" height="32" />
            <span>Sell items</span>
          </Link>
        </div>
        <ItemCategories types={itemTypes} basePath="/shop" />
      </nav>
    </section>
  );
}

export function ShopSectionPage({ location }) {
  const { itemType } = useParams();
  const { state } = useLocation();
  const isSelling = itemType === 'sell';
  const section = isSelling
    ? ['sell', 'Sell items', sellIcon]
    : itemTypes.find(([type]) => type === itemType);

  if (!section) {
    return <NotFoundPage />;
  }

  const [, title, icon] = section;

  if (isSelling ? state?.id : state?.slug) {
    return (
      <ShopItemPage
        itemType={itemType}
        id={state.id}
        slug={state.slug}
        location={location}
        selling={isSelling}
      />
    );
  }

  return (
    <ShopItemsPage
      itemType={itemType}
      title={title}
      icon={icon}
      location={location}
      selling={isSelling}
    />
  );
}
