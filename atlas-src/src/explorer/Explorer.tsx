import './explorer.css';
import { useEffect, useMemo, useState } from 'react';
import { AtlasMap } from './AtlasMap';
import {
  Charts,
  ACSSection,
  SeriesSection,
  Mitigation,
  Quality,
  Methodology,
  RecordDetail,
  Metric,
  Empty,
  Pagination,
  type ACS,
  type Series,
  type Audit,
  type Library,
} from './Panels';
import {
  aquaActivities,
  collection,
  download,
  csvText,
  fmt,
  initialFilters,
  label,
  metrics,
  selectRecords,
  shortRegion,
  type Dimension,
  type Filters,
  type RecordFeature,
  type Records,
  type Polygons,
} from '../domain';
type Tab = 'Atlas' | 'Acuicultura' | 'Series' | 'Mitigación' | 'Calidad' | 'Metodología';
type Loaded = {
  records: Records;
  polygons: Polygons | null;
  acs: ACS[];
  series: Series;
  audit: Audit;
  library: Library;
  warnings: string[];
};
const tabs: Tab[] = ['Atlas', 'Acuicultura', 'Series', 'Mitigación', 'Calidad', 'Metodología'];
const dimensions: { key: Dimension; name: string }[] = [
  { key: 'region', name: 'Región' },
  { key: 'comuna', name: 'Comuna' },
  { key: 'ciiu4', name: 'Actividad CIIU4' },
  { key: 'rubro', name: 'Rubro' },
  { key: 'tratamient', name: 'Tratamiento declarado' },
  { key: 'ler', name: 'Tipo de residuo · LER' },
  { key: 'eliminacio', name: 'Operación declarada' },
];
async function loadData(): Promise<Loaded> {
  const warnings: string[] = [];
  async function get<T>(name: string, fallback?: T): Promise<T> {
    try {
      const r = await fetch(
        import.meta.env.BASE_URL +
          (import.meta.env.VITE_ATLAS_DATA_PATH ?? 'data/local') +
          '/' +
          name,
      );
      if (!r.ok) throw Error('HTTP ' + r.status);
      return (await r.json()) as T;
    } catch (e) {
      if (fallback !== undefined) {
        warnings.push('No se cargó ' + name + ': ' + String(e));
        return fallback;
      }
      throw Error('No se pudo cargar ' + name + '. Ejecuta npm run prepare:data. ' + String(e));
    }
  }
  const records = await get<Records>('residuos.geojson');
  if (records.type !== 'FeatureCollection' || records.features.length !== 23971)
    throw Error('La capa principal no coincide con los 23.971 registros auditados.');
  const [polygons, acs, series, audit, library] = await Promise.all([
    get<Polygons | null>('aysen.geojson', null),
    get<ACS[]>('acs.json', []),
    get<Series>('series.json', { aquaculture: [], salmon: [], isa: [] }),
    get<Audit>('audit.json'),
    get<Library>('library.json', []),
  ]);
  return { records, polygons, acs, series, audit, library, warnings };
}
export default function App() {
  const [data, setData] = useState<Loaded | null>(null),
    [error, setError] = useState(''),
    [reload, setReload] = useState(0);
  const getTab = () =>
    tabs.find(
      (t) => encodeURIComponent(t) === location.hash.replace(/^#\/explorar\/?/, '').split('?')[0],
    ) ?? 'Atlas';
  const [tab, setTab] = useState<Tab>(getTab),
    [filters, setFilters] = useState<Filters>({ ...initialFilters }),
    [selected, setSelected] = useState<RecordFeature | null>(null),
    [mode, setMode] = useState<'clusters' | 'heat' | '3d'>('clusters'),
    [showPolygons, setShowPolygons] = useState(false),
    [page, setPage] = useState(0);
  useEffect(() => {
    let alive = true;
    setError('');
    loadData()
      .then((d) => {
        if (alive) setData(d);
      })
      .catch((e) => {
        if (alive) setError(String(e));
      });
    return () => {
      alive = false;
    };
  }, [reload]);
  useEffect(() => {
    const f = () => setTab(getTab());
    window.addEventListener('hashchange', f);
    return () => window.removeEventListener('hashchange', f);
  }, []);
  const aquatic = tab === 'Acuicultura',
    rows = useMemo(
      () => selectRecords(data?.records.features ?? [], filters, aquatic),
      [data, filters, aquatic],
    ),
    stats = useMemo(() => metrics(rows), [rows]);
  useEffect(() => {
    setPage(0);
    setSelected(null);
  }, [filters, aquatic]);
  const setFilter = (key: keyof Filters, value: string) =>
    setFilters((f) => ({ ...f, [key]: value, ...(key === 'region' ? { comuna: '' } : {}) }));
  function selectRow(r: RecordFeature) {
    setSelected(r);
    const index = rows.findIndex((v) => v.properties.objectid === r.properties.objectid);
    if (index >= 0) setPage(Math.floor(index / 25));
  }
  function navigate(t: Tab) {
    location.hash = '/explorar/' + encodeURIComponent(t);
    setTab(t);
    setFilters({ ...initialFilters });
    setSelected(null);
  }
  const titles: Record<Tab, [string, string]> = {
    Atlas: ['La huella', 'declarada.'],
    Acuicultura: ['Territorios', 'acuícolas.'],
    Series: ['El tiempo', 'productivo.'],
    Mitigación: ['Imaginar', 'la regeneración.'],
    Calidad: ['La evidencia,', 'con sus límites.'],
    Metodología: ['Cómo leer', 'este atlas.'],
  };
  return (
    <>
      <header className="masthead">
        <a className="brand" href="#/explorar" onClick={() => navigate('Atlas')}>
          <span className="brand-mark">
            C<span>EA</span>
          </span>
          <span>
            CHILE
            <br />
            ENVIRONMENTAL ATLAS
          </span>
        </a>
        <div className="edition">
          INDUSTRIAL WASTE & AQUACULTURE
          <br />
          <span>Investigación territorial · Bastián Pinto Gallardo</span>
        </div>
        <span className="private-label">EDICIÓN LOCAL / DATOS DE TESIS</span>
      </header>
      <nav aria-label="Secciones del atlas">
        {tabs.map((t) => (
          <button
            key={t}
            className={t === tab ? 'active' : ''}
            aria-current={t === tab ? 'page' : undefined}
            onClick={() => navigate(t)}
          >
            {t}
          </button>
        ))}
      </nav>
      {error ? (
        <main className="loading" role="alert">
          <h1>No fue posible abrir los datos.</h1>
          <p>{error}</p>
          <button onClick={() => setReload((n) => n + 1)}>Reintentar carga</button>
        </main>
      ) : !data ? (
        <main className="loading" role="status">
          <h1>Leer el territorio.</h1>
          <p>Cargando los registros locales…</p>
        </main>
      ) : (
        <main>
          {data.warnings.length > 0 && (
            <div role="alert" className="warning">
              {data.warnings.join(' · ')}
            </div>
          )}
          <section className="hero">
            <div>
              <p className="eyebrow">ARQUITECTURA / ECOLOGÍAS PRODUCTIVAS / CHILE</p>
              <h1>
                {titles[tab][0]}
                <br />
                <em>{titles[tab][1]}</em>
              </h1>
            </div>
            <div className="hero-note">
              <span className="section-tag">
                {tab === 'Atlas' || aquatic
                  ? 'CORTE INDUSTRIAL · 2020'
                  : tab === 'Series'
                    ? 'ARCHIVO HISTÓRICO · 1960–2023'
                    : tab === 'Mitigación'
                      ? 'LABORATORIO DE HIPÓTESIS'
                      : 'PROTOCOLO DE INVESTIGACIÓN'}
              </span>
              <p>
                {tab === 'Atlas'
                  ? 'Un registro territorial de la gestión declarada de residuos. Explora establecimientos, actividades y relaciones regionales a partir de la investigación original.'
                  : aquatic
                    ? 'Tres actividades distintas, un territorio compartido. Las declaraciones industriales, las concesiones ACS y los polígonos de Aysén conservan sus propias identidades.'
                    : tab === 'Mitigación'
                      ? 'Explora la sensibilidad de un sistema multitrófico integrado. Cada resultado es un escenario calculado; la capacidad real debe comprobarse experimentalmente.'
                      : tab === 'Series'
                        ? 'Series contenidas en el archivo de tesis. Definiciones, coberturas y estimaciones se muestran por separado; las fuentes requieren validación independiente.'
                        : 'La trazabilidad y la incertidumbre forman parte del resultado. Este prototipo no es un sistema oficial de monitoreo ni representa datos actuales.'}
              </p>
            </div>
          </section>
          {tab === 'Atlas' || aquatic ? (
            <>
              <section className="kpis" aria-label="Indicadores de selección">
                <Metric value={stats.records} label="registros declarados" testId="records-count" />
                <Metric
                  value={stats.establishments}
                  label="códigos de establecimiento"
                  testId="establishments-count"
                />
                <Metric value={stats.regions} label="regiones en selección" />
                <Metric value={stats.activities} label="actividades CIIU4" />
                <div className="kpi quality-kpi">
                  <strong>{fmt(stats.alerts)}</strong>
                  <span>
                    alertas de magnitud
                    <br />
                    <b>cantidad sin validar</b>
                  </span>
                </div>
              </section>
              <div className="atlas-layout">
                <aside className="filters">
                  <div className="panel-heading">
                    <h2>Delimitar</h2>
                    <button
                      className="text-button"
                      onClick={() => setFilters({ ...initialFilters })}
                    >
                      Restablecer
                    </button>
                  </div>
                  <p className="muted">Filtros compartidos por mapa, gráficos y tabla.</p>
                  <label>
                    Buscar código VU o ID
                    <input
                      type="search"
                      value={filters.search}
                      onChange={(e) => setFilter('search', e.target.value)}
                      placeholder="Código de establecimiento"
                    />
                  </label>
                  {dimensions.map((d) => {
                    let base = data.records.features;
                    if (aquatic)
                      base = base.filter((r) => aquaActivities.includes(r.properties.ciiu4 ?? ''));
                    if (d.key === 'comuna' && filters.region)
                      base = base.filter((r) => r.properties.region === filters.region);
                    const options = [...new Set(base.map((r) => label(r.properties[d.key])))].sort(
                      (a, b) => a.localeCompare(b, 'es'),
                    );
                    return (
                      <label key={d.key}>
                        {d.name}
                        <select
                          aria-label={d.name}
                          value={filters[d.key]}
                          onChange={(e) => setFilter(d.key, e.target.value)}
                        >
                          <option value="">Todas las opciones</option>
                          {options.map((o) => (
                            <option key={o} value={o}>
                              {o}
                            </option>
                          ))}
                        </select>
                      </label>
                    );
                  })}
                  <label>
                    Alerta de cantidad
                    <select
                      value={filters.alert}
                      onChange={(e) => setFilter('alert', e.target.value)}
                    >
                      <option value="">Todos los registros</option>
                      <option value="yes">Con alerta ≥ 1.000.000</option>
                      <option value="no">Sin esta alerta</option>
                    </select>
                  </label>
                  <div className="filter-status" aria-live="polite">
                    {Object.values(filters).filter(Boolean).length} filtros activos ·{' '}
                    {fmt(stats.records)} resultados
                  </div>
                  <p className="small-note">
                    Sin alerta no significa validado. Un registro no equivale a una empresa única,
                    una descarga ni una infracción.
                  </p>
                </aside>
                <section className="map-panel">
                  <div className="panel-heading">
                    <div>
                      <p className="eyebrow">DISTRIBUCIÓN ESPACIAL</p>
                      <h2>{filters.region ? shortRegion(filters.region) : 'Atlas nacional'}</h2>
                    </div>
                    <div className="segmented" aria-label="Representación del mapa">
                      {(
                        [
                          ['clusters', 'Puntos'],
                          ['heat', 'Calor'],
                          ['3d', '3D'],
                        ] as const
                      ).map(([v, l]) => (
                        <button
                          key={v}
                          aria-pressed={mode === v}
                          className={mode === v ? 'active' : ''}
                          onClick={() => setMode(v)}
                        >
                          {l}
                        </button>
                      ))}
                    </div>
                  </div>
                  <AtlasMap
                    rows={rows}
                    polygons={data.polygons}
                    selected={selected}
                    onSelect={selectRow}
                    mode={mode}
                    showPolygons={showPolygons}
                  />
                  <div className="map-foot">
                    <label className="checkbox">
                      <input
                        type="checkbox"
                        checked={showPolygons}
                        disabled={!data.polygons}
                        onChange={(e) => setShowPolygons(e.target.checked)}
                      />
                      349 polígonos provisionales de Aysén
                    </label>
                    <span>Residuos_Ind · 2020 · {fmt(rows.length)} registros</span>
                  </div>
                  <p className="small-note">
                    Calor y altura representan recuentos; no concentración, toxicidad ni
                    profundidad. Contexto 1:110m; sin límites regionales oficiales.
                  </p>
                </section>
              </div>
              <Charts rows={rows} setFilter={setFilter} />
              <section className="records-section">
                <div className="panel-heading">
                  <div>
                    <p className="eyebrow">ARCHIVO EXPLORABLE</p>
                    <h2>Registros y establecimientos</h2>
                  </div>
                  <div className="export-actions">
                    <button
                      disabled={!rows.length}
                      onClick={() =>
                        download(
                          csvText(rows),
                          'atlas-seleccion-2020.csv',
                          'text/csv;charset=utf-8',
                        )
                      }
                    >
                      Exportar CSV
                    </button>
                    <button
                      disabled={!rows.length}
                      onClick={() =>
                        download(
                          JSON.stringify(collection(rows)),
                          'atlas-seleccion-2020.geojson',
                          'application/geo+json',
                        )
                      }
                    >
                      GeoJSON
                    </button>
                    <button
                      onClick={() =>
                        download(
                          JSON.stringify(
                            {
                              filters,
                              aquatic,
                              metrics: stats,
                              year: 2020,
                              unit: 'recuento de registros',
                              quantityStatus: 'sin validar',
                              crs: 'origen inferido; salida WGS84',
                            },
                            null,
                            2,
                          ),
                          'atlas-resultados.json',
                          'application/json',
                        )
                      }
                    >
                      Resultados
                    </button>
                  </div>
                </div>
                <p className="small-note">
                  Exportación privada de la selección completa. Conserva cantidades originales y
                  alertas. Códigos y coordenadas requieren revisión antes de redistribuir.
                </p>
                <div className="table-scroll">
                  <table>
                    <thead>
                      <tr>
                        {[
                          'ID / fila',
                          'Establecimiento VU',
                          'Región / comuna',
                          'Actividad',
                          'Tratamiento',
                          'Calidad',
                        ].map((s) => (
                          <th key={s}>{s}</th>
                        ))}
                      </tr>
                    </thead>
                    <tbody>
                      {rows.slice(page * 25, (page + 1) * 25).map((r) => (
                        <tr
                          key={r.properties.objectid}
                          aria-selected={selected?.properties.objectid === r.properties.objectid}
                        >
                          <td>
                            <button className="record-button" onClick={() => setSelected(r)}>
                              ID {r.properties.objectid}
                            </button>
                            <small>fila {r.properties.excel_row}</small>
                          </td>
                          <td>{r.properties.codigo_vu_}</td>
                          <td>
                            {shortRegion(r.properties.region ?? 'Sin dato')}
                            <small>{label(r.properties.comuna)}</small>
                          </td>
                          <td>{label(r.properties.ciiu4)}</td>
                          <td>{label(r.properties.tratamient)}</td>
                          <td>
                            <span
                              className={
                                r.properties.alerta_magnitud_ge_1m ? 'badge warning-badge' : 'badge'
                              }
                            >
                              {r.properties.alerta_magnitud_ge_1m
                                ? 'Alerta ≥1M'
                                : 'Sin esta alerta'}
                            </span>
                          </td>
                        </tr>
                      ))}
                    </tbody>
                  </table>
                </div>
                {!rows.length && <Empty />}
                <Pagination count={rows.length} page={page} size={25} setPage={setPage} />
              </section>
              {aquatic && <ACSSection rows={data.acs} />}
              {selected && (
                <RecordDetail
                  row={selected}
                  matches={rows.filter(
                    (r) =>
                      String(r.properties.codigo_vu_) === String(selected.properties.codigo_vu_),
                  )}
                  onClose={() => setSelected(null)}
                  onSelect={selectRow}
                />
              )}
            </>
          ) : tab === 'Series' ? (
            <SeriesSection series={data.series} />
          ) : tab === 'Mitigación' ? (
            <Mitigation series={data.series} />
          ) : tab === 'Calidad' ? (
            <Quality
              audit={data.audit}
              rows={data.records.features}
              onInspect={() => {
                navigate('Atlas');
                setFilters({ ...initialFilters, alert: 'yes' });
              }}
            />
          ) : (
            <Methodology library={data.library} audit={data.audit} />
          )}
          <footer>
            <div className="footer-title">
              Chile
              <br />
              Environmental Atlas
            </div>
            <p>
              Investigación de magíster en arquitectura · Bastián Pinto Gallardo
              <br />
              Infraestructura regenerativa y sistemas multitróficos · Prototipo científico local
            </p>
            <p>
              Declaraciones ≠ estimaciones ≠ hipótesis.
              <br />
              Fuentes y límites en Metodología. Sin publicación autorizada.
            </p>
          </footer>
        </main>
      )}
    </>
  );
}
