import { useEffect, useState } from 'react';
import { Outlet } from 'react-router';
import AppLayout from './AppLayout.jsx';

export default function GameLayout() {
  const [result, setResult] = useState({ data: null, error: null });
  const [attempt, setAttempt] = useState(0);

  useEffect(() => {
    const controller = new AbortController();
    setResult({ data: null, error: null });

    async function loadCharacter() {
      try {
        const response = await fetch('/api/character', {
          signal: controller.signal,
        });
        if (!response.ok) {
          throw new Error(response.status === 404
            ? 'Character not found.'
            : 'Unable to load character.');
        }
        const data = await response.json();
        if (!controller.signal.aborted) {
          setResult({ data, error: null });
        }
      } catch (error) {
        if (!controller.signal.aborted) {
          setResult({ data: null, error: error.message });
        }
      }
    }

    loadCharacter();
    return () => controller.abort();
  }, [attempt]);

  return (
    <AppLayout
      character={result.data?.character_summary}
      location={result.data?.location}
    >
      {result.error ? (
        <section className="page">
          <p className="panel" role="alert">{result.error}</p>
          <button type="button" onClick={() => setAttempt(value => value + 1)}>
            Try again
          </button>
        </section>
      ) : result.data ? (
        <Outlet context={result.data} />
      ) : (
        <p className="panel" role="status">Loading character...</p>
      )}
    </AppLayout>
  );
}
