import ItemCondition from '../../components/ItemCondition.jsx';
import ItemDescription from '../../components/ItemDescription.jsx';
import ItemHeader from '../../components/ItemHeader.jsx';
import ShopItemActions from '../../components/ShopItemActions.jsx';
import Stats from '../../components/Stats.jsx';

export default function ShopItemPage({
  item, backTo, selling = false,
}) {
  return (
    <section className="page">
      <ItemHeader item={item} backTo={backTo} />
      <div className="panel">
        <ItemDescription item={item} />
        {item.type !== 'quest_item' && <Stats stats={item} framed />}
        {!selling && (
          <div className="shop-item-condition">
            <ItemCondition item={item} labeled />
          </div>
        )}
        <ShopItemActions
          key={selling ? item.id : item.slug}
          item={item}
          selling={selling}
        />
      </div>
    </section>
  );
}
