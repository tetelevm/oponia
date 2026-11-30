import cityImage from '../assets/locations/city.webp';

// Temporary display data until authentication and game API integration.
export const previewCharacter = {
  nickname: 'Traveler',
  level: 1,
  coins: 123456,
  platinum: 3,
};

export const previewLocation = {
  name: 'City',
  image: cityImage,
  availableLocations: [
    { slug: 'road_0002', name: 'Road' },
    { slug: 'river_0005', name: 'River' },
  ],
};
