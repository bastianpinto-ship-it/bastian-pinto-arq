import './explorer.css';
import { useEffect, useMemo, useState } from 'react';
import { AtlasMap } from './AtlasMap';
import { Charts, Metric, Pagination, SeriesSection, Mitigation } from './Panels';
import {
  fmt,
  initialFilters,
  label,
  selectRecords,
  metrics,
  shortRegion,
  download,
  type Filters,
  type Dimension,
  type RecordFeature,
  type Polygons,
} from '../domain';
import { expandPublic, groupPublic, publicGeoJSON, publicCSV, type PublicData } from './publicData';
import type { LaminaData } from '../laminas/data';
type Tab = 'Atlas' | 'Acuicultura' | 'Series' | 'Mitigación' | 'Método';
const tabs: Tab[] = ['Atlas', 'Acuicultura', 'Series', 'Mitigación', 'Método'];
const dims: [Dimension, string][] = [
  ['region', 'Región'],
  ['comuna', 'Comuna'],
  ['ciiu4', 'Actividad CIIU4'],
  ['rubro', 'Rubro'],
  ['tratamient', 'Tratamiento declarado'],
  ['ler', 'Tipo de residuo · LER'],
  ['eliminacio', 'Operación declarada'],
];
export default function PublicExplorer() {
  const [data, setData] = useState<PublicData | null>(null),
    [lam, setLam] = useState<LaminaData | null>(null),
    [error, setError] = useState('');
  const [tab, setTab] = useState<Tab>('Atlas'),
    [filters, setFilters] = useState<Filters>({ ...initialFilters }),
    [mode, setMode] = useState<'clusters' | 'heat' | '3d'>('clusters'),
    [polygons, setPolygons] = useState(false),
    [selected, setSelected] = useState<RecordFeature | null>(null),
    [page, setPage] = useState(0);
  useEffect(() => {
    const controller = new AbortController();
    const get = async (name: string) => {
      const r = await fetch(import.meta.env.BASE_URL + 'data/public/' + name, {
        signal: controller.signal,
      });
      if (!r.ok) throw Error('No se pudo cargar ' + name);
      return r.json();
    };
    Promise.all([get('explorer.json'), get('laminas.json')])
      .then(([d, l]) => {
        expandPublic(d);
        setData(d);
        setLam(l);
      })
      .catch((e) => {
        if (e.name !== 'AbortError') setError(String(e));
      });
    return () => controller.abort();
  }, []);
  const all = useMemo(() => (data ? expandPublic(data) : []), [data]);
  const rows = useMemo(
    () => selectRecords(all, filters, tab === 'Acuicultura'),
    [all, filters, tab],
  );
  const groups = useMemo(() => groupPublic(rows), [rows]),
    stats = useMemo(() => metrics(rows), [rows]);
  const geometry: Polygons | null = useMemo(
    () =>
      lam
        ? {
            type: 'FeatureCollection',
            features: lam.chacabuco.map((p) => ({
              type: 'Feature',
              properties: {
                estado: 'Provisional; sin vínculo ACS',
                superficie_sin_unidad: p.surface,
              },
              geometry: { type: 'MultiPolygon', coordinates: [[p.ring]] },
            })),
          }
        : null,
    [lam],
  );
  const setFilter = (key: keyof Filters, value: string) => {
    setFilters((f) => ({ ...f, [key]: value, ...(key === 'region' ? { comuna: '' } : {}) }));
    setSelected(null);
    setPage(0);
  };
  const navigate = (value: Tab) => {
    setTab(value);
    setFilters({ ...initialFilters });
    setSelected(null);
    setPage(0);
  };
  if (error)
    return (
      <main role="alert">
        <h1>No fue posible abrir la edición pública.</h1>
        <p>{error}</p>
      </main>
    );
  if (!data || !lam) return <main role="status">Cargando agregados públicos…</main>;
  return (
    <>
      <header className="masthead">
        <a className="brand" href="#/">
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
          <span>Bastián Pinto Gallardo · investigación territorial</span>
        </div>
        <span className="private-label">EDICIÓN PÚBLICA / AGREGADOS</span>
      </header>
      <nav aria-label="Secciones del explorador">
        {tabs.map((t) => (
          <button
            key={t}
            onClick={() => navigate(t)}
            aria-current={t === tab ? 'page' : undefined}
            className={t === tab ? 'active' : ''}
          >
            {t}
          </button>
        ))}
      </nav>
      <main>
        <section className="hero">
          <div>
            <p className="eyebrow">ARQUITECTURA / ECOLOGÍAS PRODUCTIVAS / CHILE</p>
            <h1>
              {tab === 'Atlas'
                ? 'La huella'
                : tab === 'Acuicultura'
                  ? 'Territorios'
                  : tab === 'Series'
                    ? 'El tiempo'
                    : tab === 'Mitigación'
                      ? 'Imaginar'
                      : 'Leer con'}
              <br />
              <em>
                {tab === 'Atlas'
                  ? 'declarada.'
                  : tab === 'Acuicultura'
                    ? 'acuícolas.'
                    : tab === 'Series'
                      ? 'productivo.'
                      : tab === 'Mitigación'
                        ? 'la regeneración.'
                        : 'sus límites.'}
              </em>
            </h1>
          </div>
          <div className="hero-note">
            <span className="section-tag">ARCHIVO DE TESIS · EDICIÓN PÚBLICA</span>
            <p>
              Declaraciones industriales de 2020 agrupadas a 0,01°. Cada punto representa una
              posición generalizada: no identifica un establecimiento ni una descarga. Filtros y
              gráficos comparten la selección.
            </p>
          </div>
        </section>
        {tab === 'Atlas' || tab === 'Acuicultura' ? (
          <>
            <section className="kpis" aria-label="Indicadores de selección">
              <Metric value={stats.records} label="registros declarados" testId="records-count" />
              <Metric value={groups.length} label="agregados en selección" />
              <Metric value={stats.regions} label="regiones" />
              <Metric value={stats.activities} label="actividades CIIU4" />
              <Metric value={stats.alerts} label="alertas exploratorias de cantidad" />
            </section>
            <div className="atlas-layout">
              <aside className="filters">
                <div className="panel-heading">
                  <h2>Delimitar</h2>
                  <button
                    onClick={() => {
                      setFilters({ ...initialFilters });
                      setPage(0);
                      setSelected(null);
                    }}
                  >
                    Restablecer
                  </button>
                </div>
                {dims.map(([key, name]) => (
                  <label key={key}>
                    {name}
                    <select
                      aria-label={name}
                      value={filters[key]}
                      onChange={(e) => setFilter(key, e.target.value)}
                    >
                      <option value="">Todas las opciones</option>
                      {data.labels[key]
                        .filter(
                          (o) =>
                            key !== 'comuna' ||
                            !filters.region ||
                            all.some(
                              (r) =>
                                r.properties.comuna === o && r.properties.region === filters.region,
                            ),
                        )
                        .map((o) => (
                          <option key={o}>{o}</option>
                        ))}
                    </select>
                  </label>
                ))}
                <label>
                  Alerta exploratoria
                  <select
                    aria-label="Alerta exploratoria"
                    value={filters.alert}
                    onChange={(e) => setFilter('alert', e.target.value)}
                  >
                    <option value="">Todos</option>
                    <option value="yes">Con alerta ≥ 1.000.000</option>
                    <option value="no">Sin esta alerta</option>
                  </select>
                </label>
                <p className="small-note">
                  Cantidad sin validar. Sin alerta no significa validado. El recuento de
                  establecimientos por selección requiere identificadores que permanecen privados.
                </p>
                <div className="filter-status" aria-live="polite">
                  {fmt(rows.length)} resultados
                </div>
              </aside>
              <section className="map-panel">
                <div className="panel-heading">
                  <h2>{filters.region ? shortRegion(filters.region) : 'Atlas nacional'}</h2>
                  <div className="segmented" aria-label="Representación del mapa">
                    {(
                      [
                        ['clusters', 'Puntos'],
                        ['heat', 'Calor'],
                        ['3d', '3D'],
                      ] as const
                    ).map(([value, name]) => (
                      <button
                        key={value}
                        aria-pressed={mode === value}
                        onClick={() => setMode(value)}
                      >
                        {name}
                      </button>
                    ))}
                  </div>
                </div>
                <AtlasMap
                  rows={rows}
                  polygons={geometry}
                  selected={selected}
                  onSelect={setSelected}
                  mode={mode}
                  showPolygons={polygons}
                />
                <div className="map-foot">
                  <label className="checkbox">
                    <input
                      type="checkbox"
                      checked={polygons}
                      onChange={(e) => setPolygons(e.target.checked)}
                    />
                    27 polígonos provisionales · Chacabuco
                  </label>
                  <span>{fmt(rows.length)} declaraciones · 2020</span>
                </div>
                <p className="small-note">
                  Coordenadas generalizadas a 0,01°, WGS84. CRS de origen inferidos. Calor y 3D
                  expresan recuentos, no toxicidad, profundidad o contaminación. Contexto Natural
                  Earth 1:110m.
                </p>
              </section>
            </div>
            {selected && (
              <section className="source-note" role="region" aria-label="Celda seleccionada">
                <button onClick={() => setSelected(null)}>Cerrar celda</button>
                <h2>Celda generalizada</h2>
                <p>
                  {selected.geometry.coordinates.join(', ')} ·{' '}
                  {fmt(
                    rows.filter(
                      (r) => r.geometry.coordinates.join() === selected.geometry.coordinates.join(),
                    ).length,
                  )}{' '}
                  declaraciones en la selección. No corresponde a una ficha individual.
                </p>
              </section>
            )}
            <Charts rows={rows} setFilter={setFilter} />
            <section className="records-section">
              <div className="panel-heading">
                <h2>Agregados territoriales</h2>
                <div className="export-actions">
                  <button
                    disabled={!rows.length}
                    onClick={() =>
                      download(publicCSV(rows), 'atlas-agregados.csv', 'text/csv;charset=utf-8')
                    }
                  >
                    Exportar CSV
                  </button>
                  <button
                    disabled={!rows.length}
                    onClick={() =>
                      download(
                        JSON.stringify(publicGeoJSON(rows)),
                        'atlas-agregados.geojson',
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
                            records: stats.records,
                            regions: stats.regions,
                            activities: stats.activities,
                            step: 0.01,
                            year: 2020,
                            unit: 'recuentos declarados',
                            crs: 'origen inferido; WGS84',
                            status: 'cantidades sin validar',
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
                La exportación contiene únicamente agregados autorizados. No incluye códigos de
                establecimientos, identificadores originales, RUT, nombres ni cantidades
                industriales.
              </p>
              <div className="table-scroll">
                <table>
                  <thead>
                    <tr>
                      {[
                        'Celda (lon, lat)',
                        'Recuento',
                        'Región / comuna',
                        'Actividad',
                        'Tratamiento',
                      ].map((s) => (
                        <th key={s}>{s}</th>
                      ))}
                    </tr>
                  </thead>
                  <tbody>
                    {groups.slice(page * 25, (page + 1) * 25).map((g, i) => (
                      <tr key={i}>
                        <td>{g.coordinates.join(', ')}</td>
                        <td>{fmt(g.count)}</td>
                        <td>
                          {shortRegion(g.attributes.region ?? 'Sin dato')}
                          <small>{label(g.attributes.comuna)}</small>
                        </td>
                        <td>{label(g.attributes.ciiu4)}</td>
                        <td>{label(g.attributes.tratamient)}</td>
                      </tr>
                    ))}
                  </tbody>
                </table>
              </div>
              {!groups.length && <p role="status">Sin resultados para estos filtros.</p>}
              <Pagination count={groups.length} page={page} size={25} setPage={setPage} />
            </section>
            {tab === 'Acuicultura' && (
              <section className="wide-section">
                <h2>Observatorio ACS</h2>
                <p>
                  1.344 códigos de centro en el archivo original, sin coordenadas individuales ni
                  unión validada con VU. Se publica el recuento regional, con independencia de los
                  filtros industriales.
                </p>
                <div className="kpis">
                  {data.acsRegions.map(([name, n]) => (
                    <Metric key={name} value={n} label={shortRegion(name)} />
                  ))}
                </div>
              </section>
            )}
          </>
        ) : tab === 'Series' ? (
          <SeriesSection series={data.series} />
        ) : tab === 'Mitigación' ? (
          <Mitigation series={data.series} />
        ) : (
          <section className="wide-section">
            <h2>Método y límites de los datos</h2>
            <p>
              Derivado de «Infraestructura regenerativa: Pontón mitigador como solución basada en el
              sistema multitrófico para la salmonicultura de Aysén», investigación de magíster en
              arquitectura de Bastián Pinto Gallardo.
            </p>
            <p>
              23.971 declaraciones de 2020; 6.917 códigos VU únicos en el archivo privado. No
              equivalen a empresas, mediciones de contaminación o infracciones. Cantidades sin
              validar: la edición pública usa recuentos.
            </p>
            <p>
              Agregación: coordenadas al centro más próximo de una cuadrícula de 0,01 grados,
              agrupadas por atributos categóricos. El redondeo generaliza posiciones, pero no
              garantiza anonimato estadístico. Las fichas y códigos individuales se conservan
              exclusivamente en la edición privada.
            </p>
            <p>
              349 polígonos provisionales de Aysén en el original; la capa pública contiene los 27
              de Chacabuco autorizados. SUPERFICIE suma 2.532,85 en el original con unidad
              pendiente, frente a D3=1.104 ha. No equiparar ambas cifras.
            </p>
            <p>
              CRS originales inferidos EPSG:3857 y EPSG:32718. Contexto Natural Earth de dominio
              público. Series acuícolas, salmón e ISA sin verificación independiente. 2023
              acuicultura total permanece sin dato. MO, N y P se calculan por separado bajo
              hipótesis IMTA; no representan eficacia medida.
            </p>
            <p>
              La lámina 05 es esquemática y está pendiente de la planta y corte reales del pontón.
              Programa, universidad y pregunta definitiva pendientes de confirmación. No se asigna
              licencia abierta a datos de terceros.
            </p>
          </section>
        )}
        <footer>
          <div className="footer-title">
            Chile
            <br />
            Environmental Atlas
          </div>
          <p>
            Bastián Pinto Gallardo
            <br />
            Investigación de magíster en arquitectura
          </p>
          <p>
            Declaraciones ≠ estimaciones ≠ hipótesis.
            <br />
            Edición pública con agregados autorizados.
          </p>
        </footer>
      </main>
    </>
  );
}
