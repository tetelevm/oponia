export default function FightFighterLabel({ name, image, opponent = false }) {
  return (
    <h2 className={`fight-fighter-label${opponent ? ' is-opponent' : ''}`}>
      <img src={image} alt="" width="16" height="16" />
      <span title={name}>{name}</span>
    </h2>
  );
}
