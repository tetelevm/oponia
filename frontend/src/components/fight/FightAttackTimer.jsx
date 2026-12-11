import { useEffect, useState } from 'react';

export default function FightAttackTimer({ durationMs }) {
  const [remaining, setRemaining] = useState(durationMs > 0 ? 100 : 0);

  useEffect(() => {
    const startedAt = performance.now();
    let frameId;

    function tick(now) {
      const percent = Math.max(0, 100 * (1 - (now - startedAt) / durationMs));
      setRemaining(percent);
      if (percent > 0) {
        frameId = requestAnimationFrame(tick);
      }
    }

    setRemaining(durationMs > 0 ? 100 : 0);
    if (durationMs > 0) {
      frameId = requestAnimationFrame(tick);
    }
    return () => cancelAnimationFrame(frameId);
  }, [durationMs]);

  const state = remaining > 60 ? 'normal' : remaining > 30 ? 'warning' : 'urgent';

  return (
    <div
      className={`fight-attack-timer is-${state}`}
      role="progressbar"
      aria-label="Time until auto attack"
      aria-valuemin={0}
      aria-valuemax={100}
      aria-valuenow={Math.ceil(remaining)}
    >
      <div
        className="fight-attack-timer-fill"
        style={{ transform: `scaleX(${remaining / 100})` }}
      />
    </div>
  );
}
