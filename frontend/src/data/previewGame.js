import cityImage from '../assets/tests/city.webp';

// Temporary display data until authentication and game API integration.
export const previewCharacter = {
  nickname: 'Traveler',
  level: 1,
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
