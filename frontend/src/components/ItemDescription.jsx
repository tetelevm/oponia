import '../styles/item-description.css';

export default function ItemDescription({ item }) {
  return (
    <div className="item-description">
      {item.image && (
        <img
          className="item-detail-image"
          src={item.image}
          alt={item.name}
          width="150"
          height="150"
        />
      )}
      {item.description && <p>{item.description}</p>}
    </div>
  );
}
