const stateLabels = {
  'not-ready': 'Not ready',
  ready: 'Ready',
  used: 'Used',
};

export default function FightSuperAttackButton({
  label, icon, state = 'not-ready', onClick,
}) {
  const description = `${label}: ${stateLabels[state]}`;

  return (
    <button
      className={`fight-super-attack-button is-${state}`}
      type="button"
      aria-label={description}
      title={description}
      disabled={state !== 'ready'}
      onClick={onClick}
    >
      <img src={icon} alt="" width="40" height="40" />
      {state === 'used' && <span className="fight-used-mark" aria-hidden="true" />}
    </button>
  );
}
