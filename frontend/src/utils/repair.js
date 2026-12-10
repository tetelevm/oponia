export function getRepairCost(coins, durability, maximum) {
  if (durability == null || maximum == null || maximum <= 0) {
    return null;
  }

  const missing = Math.max(0, maximum - durability);
  return missing * Math.floor(Math.floor((coins ?? 0) / 2) / maximum);
}
