const images = import.meta.glob('../assets/icons/ranks/rank_*.webp', {
  eager: true,
  query: '?url',
  import: 'default',
});

const rankGroups = {
  '01': ['Newcomer', 'Novice', 'Apprentice', 'Recruit', 'Contender'],
  '02': ['Fighter', 'Warden', 'Warrior', 'Legionnaire', 'Veteran'],
  '03': ['Centurion', 'Gladiator', 'Knight', 'Crusader', 'Paladin'],
  '04': ['Master', 'Grandmaster', 'Champion', 'Exemplar', 'Hero'],
  '05': ['Vanquisher', 'Reaper', 'Ravager', 'Overlord', 'Legend'],
  '06': ['Mythic', 'Ascendant', 'Celestial', 'Titan', 'Demigod'],
  'extra': ['Deity'],
  'nephilim': ['Nephilim'],
  'cataclysm': ['Cataclysm'],
  'unbound': ['Unbound'],
};

export function getRankIcon(name) {
  const icon = Object.entries(rankGroups)
    .find(([, ranks]) => ranks.includes(name))?.[0];
  return icon ? images[`../assets/icons/ranks/rank_${icon}.webp`] : undefined;
}
