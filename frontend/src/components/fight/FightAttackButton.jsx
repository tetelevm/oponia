const stateLabels = {
  normal: 'Plenty of time',
  warning: 'Some time remaining',
  urgent: 'Almost out of time',
};

export default function FightAttackButton({
  label, icon, state = 'normal', disabled = false, onClick,
}) {
  const description = `${label}: ${stateLabels[state]}`;

  return (
    <button
      className={`fight-attack-button is-${state}`}
      type="button"
      aria-label={description}
      title={description}
      disabled={disabled}
      onClick={onClick}
    >
      <img src={icon} alt="" width="64" height="64" />
    </button>
  );
}
