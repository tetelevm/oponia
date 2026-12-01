import { equipmentTypes } from '../data/itemTypes.js';
import PageHeader from './PageHeader.jsx';

export default function ItemHeader({ item, backTo }) {
  const category = equipmentTypes.find(([type]) => type === item.type);
  const icon = category?.[2];

  return (
    <PageHeader title={item.name} icon={icon} backTo={backTo} />
  );
}
