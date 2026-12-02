import { useEffect, useState } from 'react';
import { Outlet, useLocation } from 'react-router';
import AppLayout from './AppLayout.jsx';

export default function GameLayout() {
  const { pathname } = useLocation();
  const page = pathname === '/' ? 'location' : 'character';
  const endpoint = `/api/${page}`;
  const [result, setResult] = useState({ endpoint: null, data: null, error: null });
  const [attempt, setAttempt] = useState(0);
  const { data, error } = result.endpoint === endpoint
    ? result
    : { data: null, error: null };

  useEffect(() => {
    const controller = new AbortController();
    setResult({ endpoint, data: null, error: null });

    async function loadPage() {
      try {
        const response = await fetch(endpoint, {
          signal: controller.signal,
        });
        if (!response.ok) {
          throw new Error(response.status === 404
            ? 'Character not found.'
            : `Unable to load ${page}.`);
        }
        const data = await response.json();
        if (!controller.signal.aborted) {
          setResult({ endpoint, data, error: null });
        }
      } catch (error) {
        if (!controller.signal.aborted) {
          setResult({ endpoint, data: null, error: error.message });
        }
      }
    }

    loadPage();
    return () => controller.abort();
  }, [endpoint, page, attempt]);

  return (
    <AppLayout
      character={data?.character_summary}
      location={data?.location}
    >
      {error ? (
        <section className="page">
          <p className="panel" role="alert">{error}</p>
          <button type="button" onClick={() => setAttempt(value => value + 1)}>
            Try again
          </button>
        </section>
      ) : data ? (
        <Outlet context={data} />
      ) : (
        <p className="panel" role="status">Loading {page}...</p>
      )}
    </AppLayout>
  );
}
