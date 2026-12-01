import { LEVEL_EXPERIENCE } from '../constants/game.js';

export function getCharacterLevel(character) {
  if (character.experience == null) {
    return character.level;
  }

  const level = Object.entries(LEVEL_EXPERIENCE)
    .sort(([, left], [, right]) => right - left)
    .find(([, minimum]) => character.experience >= minimum)?.[0];

  return Number(level ?? 1);
}
