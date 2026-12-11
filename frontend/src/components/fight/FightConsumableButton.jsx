export default function FightConsumableButton({
  label, icon, ready = false, onClick,
}) {
  const description = `${label}: ${ready ? 'Ready' : 'Not ready'}`;

  return (
    <button
      className="fight-consumable-button"
      type="button"
      aria-label={description}
      title={description}
      disabled={!ready}
      onClick={onClick}
    >
      {icon && <img src={icon} alt="" width="64" height="64" />}
    </button>
  );
}
