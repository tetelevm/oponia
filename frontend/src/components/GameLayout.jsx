import { useEffect, useState } from 'react';
import { Outlet, useLocation } from 'react-router';
import AppLayout from './AppLayout.jsx';
import NotFoundPage from '../pages/site/NotFoundPage.jsx';

export default function GameLayout() {
  const { pathname, state } = useLocation();
  const path = pathname.replace(/\/$/, '') || '/';
  const resource = path.split('/')[1];
  const page = path === '/'
    ? 'location'
    : ['shop', 'enemies', 'equipment'].includes(resource) ? resource : 'character';
  const usesPageApi = ['shop', 'enemies', 'equipment'].includes(page);
  const apiPath = page === 'equipment'
    ? path.replace('/equipment', '/inventory') : path;
  const selectedId = ['/shop/sell', '/shop/repair'].includes(path)
    || page === 'equipment' ? state?.id : null;
  const endpoint = usesPageApi
    ? `/api${apiPath}${selectedId ? `/${encodeURIComponent(selectedId)}` : ''}`
    : `/api/${page}`;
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
        if (controller.signal.aborted) {
          return;
        }
        if (response.status === 404 || response.status === 422) {
          setResult({ endpoint, data: null, error: 'not-found' });
          return;
        }
        if (!response.ok) {
          throw new Error(`Unable to load ${page}.`);
        }
        const data = await response.json();
        if (!controller.signal.aborted) {
          setResult({ endpoint, data, error: null });
        }
      } catch {
        if (!controller.signal.aborted) {
          setResult({ endpoint, data: null, error: `Unable to load ${page}.` });
        }
      }
    }

    loadPage();
    return () => controller.abort();
  }, [endpoint, page, path, attempt]);

  function updatePage(data) {
    setResult(current => current.endpoint === endpoint
      ? { endpoint, data: { ...current.data, ...data }, error: null }
      : current);
  }

  return (
    <AppLayout
      character={data?.character_summary}
      location={data?.location}
    >
      {error === 'not-found' ? <NotFoundPage /> : error ? (
        <section className="page">
          <p className="panel" role="alert">{error}</p>
          <button type="button" onClick={() => setAttempt(value => value + 1)}>
            Try again
          </button>
        </section>
      ) : data ? (
        <Outlet context={{ ...data, updatePage }} />
      ) : (
        <p className="panel" role="status">Loading {page}...</p>
      )}
    </AppLayout>
  );
}
