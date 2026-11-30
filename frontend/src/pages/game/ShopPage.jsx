import { Link, useLocation, useParams } from 'react-router';
import PageNavigation from '../../components/PageNavigation.jsx';
import NotFoundPage from '../site/NotFoundPage.jsx';
import ShopItemsPage from './ShopItemsPage.jsx';
import ShopItemPage from './ShopItemPage.jsx';
import shopIcon from '../../assets/icons/navigation/shop.webp';
import bankIcon from '../../assets/icons/navigation/bank.webp';
import sellIcon from '../../assets/icons/navigation/sell.webp';
import weaponIcon from '../../assets/icons/item-types/weapon.webp';
import shieldIcon from '../../assets/icons/item-types/shield.webp';
import helmetIcon from '../../assets/icons/item-types/helmet.webp';
import armorIcon from '../../assets/icons/item-types/armor.webp';
import glovesIcon from '../../assets/icons/item-types/gloves.webp';
import pantsIcon from '../../assets/icons/item-types/pants.webp';
import bootsIcon from '../../assets/icons/item-types/boots.webp';
import amuletIcon from '../../assets/icons/item-types/amulet.webp';
import ringIcon from '../../assets/icons/item-types/ring.webp';
import potionIcon from '../../assets/icons/item-types/potion.webp';
import scrollIcon from '../../assets/icons/item-types/scroll.webp';
import enhancementIcon from '../../assets/icons/item-types/enhancement.webp';
import '../../styles/shop.css';

const itemTypes = [
  ['weapon', 'Weapons', weaponIcon],
  ['shield', 'Shields', shieldIcon],
  ['helmet', 'Helmets', helmetIcon],
  ['armor', 'Armor', armorIcon],
  ['gloves', 'Gloves', glovesIcon],
  ['pants', 'Pants', pantsIcon],
  ['boots', 'Boots', bootsIcon],
  ['amulet', 'Amulets', amuletIcon],
  ['ring', 'Rings', ringIcon],
  ['potion', 'Potions', potionIcon],
  ['scroll', 'Scrolls', scrollIcon],
  ['enhancement', 'Enhancements', enhancementIcon],
];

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
          <Link className="shop-link" to="/shop/sell">
            <img src={sellIcon} alt="" width="32" height="32" />
            <span>Sell items</span>
          </Link>
        </div>
        <ul className="shop-list">
          {itemTypes.map(([type, label, icon]) => (
            <li key={type}>
              <Link className="shop-link" to={`/shop/${type}`}>
                <img src={icon} alt="" width="32" height="32" />
                <span>{label}</span>
              </Link>
            </li>
          ))}
        </ul>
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
