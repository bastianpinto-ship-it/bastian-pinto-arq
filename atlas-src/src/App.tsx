import { Lamina } from './laminas/Lamina';
import type { LaminaData } from './laminas/data';
import { lazy, Suspense, useEffect, useState } from 'react';
const Explorer = lazy(() =>
  import.meta.env.VITE_ATLAS_PUBLIC === 'true'
    ? import('./explorer/PublicExplorer')
    : import('./explorer/Explorer'),
);
import { sheetTitles } from './laminas/Sheet';
import { parseRoute, sheetPath } from './laminas/routing';
import { useFormat } from './laminas/useFormat';
export default function App() {
  const [route, setRoute] = useState(() => parseRoute(location.hash));
  const { format, pref, choose } = useFormat();
  const [data, setData] = useState<LaminaData | null>(null),
    [dataError, setDataError] = useState('');
  useEffect(() => {
    if (route.kind === 'explorer' || data) return;
    const controller = new AbortController();
    fetch(
      import.meta.env.BASE_URL +
        (import.meta.env.VITE_ATLAS_DATA_PATH ?? 'data/local') +
        '/laminas.json',
      { signal: controller.signal },
    )
      .then((r) => {
        if (!r.ok) throw Error('Faltan agregados locales. Ejecuta npm run prepare:data.');
        return r.json();
      })
      .then((d) => setData(d))
      .catch((e) => {
        if (e.name !== 'AbortError') setDataError(String(e));
      });
    return () => controller.abort();
  }, [route.kind, data]);
  useEffect(() => {
    const change = () => {
      setRoute(parseRoute(location.hash));
      window.scrollTo(0, 0);
    };
    window.addEventListener('hashchange', change);
    return () => window.removeEventListener('hashchange', change);
  }, []);
  useEffect(() => {
    const key = (e: KeyboardEvent) => {
      if (
        e.ctrlKey ||
        e.altKey ||
        e.metaKey ||
        e.target instanceof HTMLInputElement ||
        e.target instanceof HTMLSelectElement ||
        e.target instanceof HTMLTextAreaElement ||
        route.kind === 'explorer'
      )
        return;
      if (e.key.toLowerCase() === 'h') choose('h');
      if (e.key.toLowerCase() === 'v') choose('v');
      if (e.key === 'ArrowRight' || e.key === 'ArrowLeft') {
        e.preventDefault();
        const current = route.kind === 'sheet' ? route.id : 0;
        location.hash = sheetPath(
          Math.max(0, Math.min(5, current + (e.key === 'ArrowRight' ? 1 : -1))),
        ).slice(1);
      }
    };
    window.addEventListener('keydown', key);
    return () => window.removeEventListener('keydown', key);
  }, [route, choose]);
  return (
    <>
      <header className="portfolio-toolbar">
        <a className="portfolio-brand" href="#/">
          CHILE ENVIRONMENTAL ATLAS
        </a>
        <div className="plate-index" aria-label="Índice de láminas">
          {sheetTitles.map((t, id) => (
            <a
              href={sheetPath(id)}
              key={id}
              aria-label={'Lámina ' + String(id).padStart(2, '0') + ' · ' + t}
              aria-current={
                (route.kind === 'sheet' ? route.id === id : route.kind === 'home' && id === 0)
                  ? 'page'
                  : undefined
              }
            >
              {String(id).padStart(2, '0')}
            </a>
          ))}
        </div>
        <div className="format-controls" aria-label="Formato de las láminas">
          {(['h', 'v', 'auto'] as const).map((f) => (
            <button key={f} aria-pressed={pref === f} onClick={() => choose(f)}>
              {f === 'auto' ? 'Auto' : f.toUpperCase()}
            </button>
          ))}
        </div>
        <a className="explorer-link" href="#/explorar">
          Explorar datos
        </a>
      </header>
      {route.kind === 'explorer' ? (
        <Suspense
          fallback={
            <p className="portfolio-loading" role="status">
              Abriendo explorador de datos…
            </p>
          }
        >
          <div className="explorer">
            <Explorer />
          </div>
        </Suspense>
      ) : (
        <>
          <main className="portfolio-main">
            {(route.kind === 'home' ? [0, 1, 2, 3, 4, 5] : [route.id]).map((id) =>
              data ? (
                <Lamina key={id} id={id} format={format} data={data} />
              ) : (
                <p key={id} className="portfolio-loading" role={dataError ? 'alert' : 'status'}>
                  {dataError || 'Cargando agregados del archivo de tesis…'}
                </p>
              ),
            )}
            {route.kind === 'sheet' && (
              <div className="sheet-navigation">
                {route.id > 0 ? (
                  <a href={sheetPath(route.id - 1)}>Lámina anterior</a>
                ) : (
                  <a href="#/">Índice</a>
                )}
                {route.id < 5 && <a href={sheetPath(route.id + 1)}>Lámina siguiente</a>}
              </div>
            )}
            <p className="portfolio-help">
              Flechas: cambiar de lámina · H / V: formato · Auto: según pantalla
            </p>
          </main>
          <div className="portfolio-footer">
            Bastián Pinto Gallardo · Investigación de magíster en arquitectura
            <br />
            Declaraciones, estimaciones e hipótesis conservan sus límites. Datos y visualizaciones
            {import.meta.env.VITE_ATLAS_PUBLIC === 'true'
              ? 'públicas con agregados autorizados.'
              : 'locales; edición privada de investigación.'}
          </div>
        </>
      )}
    </>
  );
}
