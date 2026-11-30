import cityImage from '../assets/tests/city.webp';
import characterImage from '../assets/tests/character.webp';

// Temporary display data until authentication and game API integration.
export const previewCharacter = {
  nickname: 'Traveler',
  image: characterImage,
  level: 1,
  experience: 123,
  next_level_experience: 200,
  fame: 42,
  health: 123,
  damage: 67,
  armor: 23,
  special_effects: {
    piercing: 14,
    penetration: 27,
  },
  coins: 123456,
  platinum: 3,
};

export const previewLocation = {
  slug: 'city_0001',
  name: 'City',
  image: cityImage,
  sell_multiplier: 0.5,
  availableLocations: [
    { slug: 'road_0002', name: 'Road' },
    { slug: 'river_0005', name: 'River' },
  ],
};
