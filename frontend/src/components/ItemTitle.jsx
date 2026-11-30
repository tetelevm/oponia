import { equipmentTypes } from '../data/itemTypes.js';

export default function ItemTitle({ item }) {
  const category = equipmentTypes.find(([type]) => type === item.type);
  const icon = category?.[2];

  return (
    <h1 className="page-title">
      {icon && <img src={icon} alt="" width="32" height="32" />}
      <span>{item.name}</span>
    </h1>
  );
}
