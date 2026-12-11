export default function FightFighterImage({ name, image, opponent = false }) {
  return (
    <img
      className={`fight-fighter-image${opponent ? ' is-opponent' : ''}`}
      src={image}
      alt={name}
      width="300"
      height="300"
    />
  );
}
