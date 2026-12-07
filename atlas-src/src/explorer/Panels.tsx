import { useEffect, useState } from 'react';
import { Chart } from './Chart';
import {
  counts,
  download,
  flow,
  fmt,
  label,
  shortRegion,
  type Filters,
  type RecordFeature,
} from '../domain';
export { SeriesSection, Mitigation, Quality, Methodology } from './Scenes';
export type ACS = { code: string; acs: string; region: string; excel_row: number };
export type SeriesPoint = {
  year: number;
  value: number | null;
  excel_row?: number;
  organic?: number | null;
  nutrients?: number | null;
};
export type Series = Record<'aquaculture' | 'salmon' | 'isa', SeriesPoint[]>;
export type Audit = {
  records: number;
  establishments: number;
  regions: Record<string, number>;
  activities: number;
  geometries: number;
  polygons: number;
  acs: number;
  alerts: number;
  integerCells: number;
  missingTreatment: number;
  originalSurfaceSum: number;
  declaredSurfaceD3: number;
  sheets: {
    sheet: string;
    rows: number;
    cellsCompared: number;
    errorsCached: number;
    formulas: number;
  }[];
  csvMismatches: unknown[];
  extent: number[];
  status: string;
};
export type Library = { sheet: string; rows: Record<string, string>[]; status: string }[];
export function Metric({
  value,
  label,
  testId,
}: {
  value: number;
  label: string;
  testId?: string;
}) {
  return (
    <div className="kpi">
      <strong data-testid={testId}>{fmt(value)}</strong>
      <span>{label}</span>
    </div>
  );
}
export function Empty() {
  return (
    <p className="empty" role="status">
      No hay datos para esta selección. Ajusta o restablece los filtros.
    </p>
  );
}
export function Pagination({
  count,
  page,
  size,
  setPage,
}: {
  count: number;
  page: number;
  size: number;
  setPage: (v: number) => void;
}) {
  return (
    <div className="pagination">
      <span>
        {count ? fmt(page * size + 1) + '–' + fmt(Math.min((page + 1) * size, count)) : '0'} de{' '}
        {fmt(count)}
      </span>
      <button disabled={page === 0} onClick={() => setPage(page - 1)}>
        Anterior
      </button>
      <button disabled={(page + 1) * size >= count} onClick={() => setPage(page + 1)}>
        Siguiente
      </button>
    </div>
  );
}
export function Charts({
  rows,
  setFilter,
}: {
  rows: RecordFeature[];
  setFilter: (key: keyof Filters, v: string) => void;
}) {
  const regions = counts(rows, 'region').reverse(),
    treat = counts(rows, 'tratamient').slice(0, 8).reverse();
  const acts = counts(rows, 'ciiu4')
      .slice(0, 6)
      .map((r) => r.name),
    regs = counts(rows, 'region').map((r) => r.name),
    cells = new Map<string, number>();
  for (const r of rows) {
    const x = regs.indexOf(label(r.properties.region)),
      y = acts.indexOf(label(r.properties.ciiu4));
    if (y >= 0) {
      const k = x + ',' + y;
      cells.set(k, (cells.get(k) ?? 0) + 1);
    }
  }
  const values = regs.flatMap((_, x) => acts.map((_, y) => [x, y, cells.get(x + ',' + y) ?? 0]));
  return (
    <>
      <section className="charts-grid">
        <section className="chart-panel">
          <p className="eyebrow">COMPARACIÓN REGIONAL</p>
          <h2>Una geografía desigual.</h2>
          <p className="muted">Recuento de registros. Pulsa una barra para seleccionar región.</p>
          {!rows.length ? (
            <Empty />
          ) : (
            <Chart
              height={410}
              label="Registros por región de la selección"
              onSelect={(v) => setFilter('region', v)}
              option={{
                grid: { left: 120, right: 45, top: 8, bottom: 25 },
                tooltip: { trigger: 'axis' },
                xAxis: {
                  type: 'value',
                  splitNumber: 3,
                  axisLabel: { hideOverlap: true },
                  splitLine: { lineStyle: { color: '#dedbd5' } },
                },
                yAxis: {
                  type: 'category',
                  data: regions.map((r) => r.name),
                  axisLabel: { formatter: shortRegion, width: 110, overflow: 'truncate' },
                  axisLine: { show: false },
                  axisTick: { show: false },
                },
                series: [
                  {
                    type: 'bar',
                    data: regions.map((r) => ({ value: r.value, name: r.name })),
                    barMaxWidth: 14,
                    itemStyle: { color: '#7752e8' },
                    label: { show: true, position: 'right', fontSize: 12 },
                  },
                ],
              }}
            />
          )}
        </section>
        <section className="chart-panel">
          <p className="eyebrow">GESTIÓN DECLARADA</p>
          <h2>Destinos de tratamiento.</h2>
          <p className="muted">Ocho categorías más frecuentes. Cantidades sin ponderar.</p>
          {!rows.length ? (
            <Empty />
          ) : (
            <Chart
              height={280}
              label="Recuento por tratamiento declarado"
              onSelect={(v) => setFilter('tratamient', v)}
              option={{
                grid: { left: 180, right: 45, top: 8, bottom: 25 },
                tooltip: { trigger: 'axis' },
                xAxis: { type: 'value', splitNumber: 3, axisLabel: { hideOverlap: true } },
                yAxis: {
                  type: 'category',
                  data: treat.map((r) => r.name),
                  axisLabel: { width: 170, overflow: 'truncate' },
                  axisLine: { show: false },
                  axisTick: { show: false },
                },
                series: [
                  {
                    type: 'bar',
                    data: treat.map((r) => ({ value: r.value, name: r.name })),
                    barMaxWidth: 16,
                    itemStyle: { color: '#ef715c' },
                    label: { show: true, position: 'right', fontSize: 12 },
                  },
                ],
              }}
            />
          )}
          <div className="editorial-callout">
            <span>{fmt(rows.length)}</span>
            <p>
              declaraciones, no mediciones
              <br />
              de contaminación ambiental.
            </p>
          </div>
        </section>
      </section>
      <section className="chart-panel">
        <div className="panel-heading">
          <div>
            <p className="eyebrow">MATRIZ TERRITORIAL</p>
            <h2>Región × actividad</h2>
          </div>
          <p className="muted">Seis actividades más frecuentes de la selección · recuentos</p>
        </div>
        {!rows.length ? (
          <Empty />
        ) : (
          <Chart
            height={380}
            label="Matriz de recuentos región por actividad"
            option={{
              tooltip: {
                position: 'top',
                formatter: (p: unknown) => {
                  const v = (p as { value: number[] }).value;
                  return regs[v[0]] + '<br/>' + acts[v[1]] + '<br/>' + fmt(v[2]) + ' registros';
                },
              },
              grid: { left: 190, right: 15, top: 15, bottom: 110 },
              xAxis: {
                type: 'category',
                data: regs.map(shortRegion),
                axisLabel: { rotate: 42, fontSize: 12 },
              },
              yAxis: {
                type: 'category',
                data: acts,
                axisLabel: { width: 180, overflow: 'truncate' },
              },
              visualMap: {
                min: 0,
                max: Math.max(1, ...values.map((v) => v[2])),
                orient: 'horizontal',
                left: 'center',
                bottom: 0,
                inRange: { color: ['#f3f0fa', '#ba9ce6', '#7752e8', '#ed725e'] },
                text: ['más registros', '0'],
              },
              series: [
                {
                  type: 'heatmap',
                  data: values,
                  itemStyle: { borderColor: '#f5f3ed', borderWidth: 2 },
                  emphasis: { itemStyle: { borderColor: '#25232b' } },
                },
              ],
            }}
          />
        )}
      </section>
      <section className="chart-panel">
        <p className="eyebrow">RELACIONES DECLARADAS</p>
        <h2>Origen / tratamiento / destino</h2>
        <p className="muted">
          Número de registros en cada tramo. Seis categorías principales por dimensión; el resto se
          conserva como «Otras». No representa rutas físicas.
        </p>
        {!rows.length ? (
          <Empty />
        ) : (
          <Chart
            label="Flujos de registros por origen tratamiento y destino"
            height={430}
            option={{
              tooltip: { trigger: 'item' },
              series: [
                {
                  type: 'sankey',
                  ...flow(rows),
                  left: 5,
                  right: 200,
                  top: 20,
                  bottom: 20,
                  nodeWidth: 9,
                  nodeGap: 14,
                  lineStyle: { color: 'source', opacity: 0.2 },
                  label: { fontSize: 12, width: 180, overflow: 'truncate' },
                  itemStyle: { color: '#7752e8', borderWidth: 0 },
                  emphasis: { focus: 'adjacency' },
                },
              ],
            }}
          />
        )}
      </section>
    </>
  );
}
export function RecordDetail({
  row,
  matches,
  onClose,
  onSelect,
}: {
  row: RecordFeature;
  matches: RecordFeature[];
  onClose: () => void;
  onSelect: (r: RecordFeature) => void;
}) {
  const p = row.properties;
  useEffect(() => {
    const handler = (e: KeyboardEvent) => {
      if (e.key === 'Escape') onClose();
    };
    document.addEventListener('keydown', handler);
    return () => document.removeEventListener('keydown', handler);
  }, [onClose]);
  return (
    <aside className="record-detail" aria-label="Ficha de registro">
      <div className="panel-heading">
        <span className="eyebrow">REGISTRO · 2020</span>
        <button autoFocus onClick={onClose} aria-label="Cerrar ficha">
          Cerrar ×
        </button>
      </div>
      <h2>
        Establecimiento
        <br />
        {p.codigo_vu_}
      </h2>
      <p>
        ID {p.objectid} · Residuos_Ind · fila {p.excel_row}
      </p>
      <dl>
        {[
          ['Región', p.region],
          ['Comuna', p.comuna],
          ['Actividad', p.ciiu4],
          ['Rubro', p.rubro],
          ['Residuo LER', p.ler],
          ['Tratamiento', p.tratamient],
          ['Operación', p.eliminacio],
          ['Destino declarado', p.region_tra],
          ['Coordenadas WGS84', row.geometry.coordinates.map((v) => v.toFixed(6)).join(', ')],
          ['CRS de origen', 'EPSG:3857 inferido'],
        ].map(([k, v]) => (
          <div key={k}>
            <dt>{k}</dt>
            <dd>{label(v)}</dd>
          </div>
        ))}
      </dl>
      <details>
        <summary>Inspeccionar cantidad no validada</summary>
        <p>
          Original: {label(p.cantidad_t_raw)}
          <br />
          Parseada: {label(p.cantidad_parseada_no_validada)}
          <br />
          Validada: pendiente
          <br />
          Alerta ≥1M: {p.alerta_magnitud_ge_1m ? 'sí' : 'no'}
        </p>
        <p className="small-note">
          No sumar ni interpretar como toneladas confirmadas. Sin correcciones arbitrarias.
        </p>
      </details>
      <h3>{fmt(matches.length)} registros de este código en la selección</h3>
      <div className="related">
        {matches.map((r) => (
          <button key={r.properties.objectid} onClick={() => onSelect(r)}>
            ID {r.properties.objectid}
          </button>
        ))}
      </div>
      <p className="small-note">
        Nombres y razones sociales omitidos. No se atribuye daño ni incumplimiento al
        establecimiento.
      </p>
    </aside>
  );
}
export function ACSSection({ rows }: { rows: ACS[] }) {
  const [region, setRegion] = useState(''),
    [acs, setAcs] = useState(''),
    [query, setQuery] = useState(''),
    [page, setPage] = useState(0);
  const filtered = rows.filter(
    (r) =>
      (!region || r.region === region) &&
      (!acs || r.acs === acs) &&
      (!query || r.code.includes(query)),
  );
  useEffect(() => setPage(0), [region, acs, query]);
  return (
    <section className="records-section">
      <p className="eyebrow">OBSERVATORIO ACUÍCOLA · ARCHIVO INDEPENDIENTE</p>
      <h2>Concesiones por ACS</h2>
      <p>
        1.344 códigos centro: Aysén 717 · Los Lagos 498 · Magallanes 129. Sin coordenadas
        individuales ni vinculación con códigos VU.
      </p>
      <div className="inline-controls">
        <label>
          Región ACS
          <select
            value={region}
            onChange={(e) => {
              setRegion(e.target.value);
              setAcs('');
            }}
          >
            <option value="">Todas</option>
            {[...new Set(rows.map((r) => r.region))].sort().map((r) => (
              <option key={r}>{r}</option>
            ))}
          </select>
        </label>
        <label>
          Agrupación ACS
          <select value={acs} onChange={(e) => setAcs(e.target.value)}>
            <option value="">Todas</option>
            {[...new Set(rows.filter((r) => !region || r.region === region).map((r) => r.acs))]
              .sort((a, b) => a.localeCompare(b, 'es', { numeric: true }))
              .map((a) => (
                <option key={a}>{a}</option>
              ))}
          </select>
        </label>
        <label>
          Código centro
          <input value={query} onChange={(e) => setQuery(e.target.value)} />
        </label>
        <button
          onClick={() =>
            download(
              JSON.stringify(
                {
                  source: 'Concesiones por ACS',
                  locationStatus: 'sin coordenadas individuales',
                  records: filtered,
                },
                null,
                2,
              ),
              'acs-seleccion-privada.json',
              'application/json',
            )
          }
        >
          Exportar listado
        </button>
      </div>
      <p aria-live="polite">
        {fmt(filtered.length)} concesiones en la selección ACS. Filtros independientes de los
        residuos.
      </p>
      <div className="table-scroll">
        <table>
          <thead>
            <tr>
              <th>Código centro</th>
              <th>ACS</th>
              <th>Región</th>
              <th>Fila Excel</th>
            </tr>
          </thead>
          <tbody>
            {filtered.slice(page * 25, (page + 1) * 25).map((r) => (
              <tr key={r.code}>
                <td>{r.code}</td>
                <td>{r.acs}</td>
                <td>{r.region}</td>
                <td>{r.excel_row}</td>
              </tr>
            ))}
          </tbody>
        </table>
      </div>
      {!filtered.length && <Empty />}
      <Pagination count={filtered.length} size={25} page={page} setPage={setPage} />
    </section>
  );
}
