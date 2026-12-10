import ItemCondition from '../../components/ItemCondition.jsx';
import ItemDescription from '../../components/ItemDescription.jsx';
import ItemHeader from '../../components/ItemHeader.jsx';
import ShopItemActions from '../../components/ShopItemActions.jsx';
import Stats from '../../components/Stats.jsx';

export default function ShopItemPage({
  item, backTo, action = 'buy',
}) {
  return (
    <section className="page">
      <ItemHeader item={item} backTo={backTo} />
      <div className="panel">
        <ItemDescription item={item} />
        {item.type !== 'quest_item' && <Stats stats={item} framed />}
        <div className="shop-item-condition">
          <ItemCondition item={item} labeled />
        </div>
        <ShopItemActions
          key={action === 'buy' ? item.slug : item.id}
          item={item}
          action={action}
        />
      </div>
    </section>
  );
}
