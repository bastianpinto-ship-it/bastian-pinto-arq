import { useState } from 'react';
import { Chart } from './Chart';
import { Metric, Empty, type Series, type Audit, type Library } from './Panels';
import { download, csvText, fmt, imta, type RecordFeature } from '../domain';
export function SeriesSection({ series }: { series: Series }) {
  const [k, setK] = useState<keyof Series>('aquaculture'),
    [from, setFrom] = useState(1960),
    [to, setTo] = useState(2023);
  const definitions = {
    aquaculture: {
      name: 'Producción acuícola total de Chile',
      unit: 'toneladas métricas',
      source: 'Data · filas 4–5 · fuente declarada Banco Mundial ER.FSH.AQUA.MT',
      status:
        'Serie transcrita, no actualizada. 1960–2022; 2023 sin dato. Acuicultura total no equivale a salmón.',
    },
    salmon: {
      name: 'Producción rotulada «Salmón Atlántico»',
      unit: 'toneladas métricas',
      source: 'Hoja1 · A2:B25',
      status: 'Especie y fuente pendientes de verificación. No homologar con acuicultura total.',
    },
    isa: {
      name: 'Número de brotes ISA según archivo',
      unit: 'brotes por año (rótulo original)',
      source: 'Virus ISA (2) · A2:B25',
      status:
        'Sin contrastar con registros oficiales. Los ceros se conservan; no prueban ausencia de eventos. Afectados contiene duplicados que no se suman.',
    },
  };
  const meta = definitions[k],
    rows = series[k].filter((r) => r.year >= from && r.year <= to),
    valid = rows.filter((r) => r.value !== null);
  return (
    <section className="wide-section">
      <div className="inline-controls">
        <label>
          Serie histórica
          <select value={k} onChange={(e) => setK(e.target.value as keyof Series)}>
            {Object.entries(definitions).map(([key, d]) => (
              <option key={key} value={key}>
                {d.name}
              </option>
            ))}
          </select>
        </label>
        <label>
          Desde
          <input
            type="number"
            min={1960}
            max={2023}
            value={from}
            onChange={(e) => setFrom(Number(e.target.value))}
          />
        </label>
        <label>
          Hasta
          <input
            type="number"
            min={1960}
            max={2023}
            value={to}
            onChange={(e) => setTo(Number(e.target.value))}
          />
        </label>
        <button
          disabled={!rows.length}
          onClick={() =>
            download(
              JSON.stringify({ definition: meta, records: rows }, null, 2),
              'serie-historica.json',
              'application/json',
            )
          }
        >
          Exportar serie
        </button>
      </div>
      <div className="source-note">
        <b>{meta.name}</b>
        <p>{meta.status}</p>
        <small>
          {meta.source} · unidad: {meta.unit}
        </small>
      </div>
      {valid.length ? (
        <Chart
          height={420}
          label={meta.name}
          option={{
            tooltip: { trigger: 'axis' },
            grid: { left: 90, right: 30, top: 45, bottom: 40 },
            xAxis: { type: 'category', data: rows.map((r) => r.year) },
            yAxis: {
              type: 'value',
              name: meta.unit,
              axisLabel: { formatter: (v: number) => fmt(v) },
            },
            series: [
              {
                type: k === 'isa' ? 'bar' : 'line',
                data: rows.map((r) => r.value),
                connectNulls: false,
                symbolSize: 5,
                lineStyle: { width: 2, color: '#7752e8' },
                itemStyle: { color: '#7752e8' },
                areaStyle: k === 'isa' ? undefined : { color: '#7752e8', opacity: 0.08 },
              },
            ],
          }}
        />
      ) : (
        <Empty />
      )}
      <div className="table-scroll">
        <table>
          <thead>
            <tr>
              <th>Año</th>
              <th>Valor original</th>
              <th>Unidad</th>
              <th>Procedencia</th>
            </tr>
          </thead>
          <tbody>
            {rows.map((r) => (
              <tr key={r.year}>
                <td>{r.year}</td>
                <td>{r.value === null ? 'Sin dato' : fmt(r.value)}</td>
                <td>{meta.unit}</td>
                <td>{r.excel_row ? 'fila ' + r.excel_row : 'Serie del archivo de tesis'}</td>
              </tr>
            ))}
          </tbody>
        </table>
      </div>
      <p className="small-note">
        Las estimaciones de Hoja1 se consultan en Mitigación. PIB AYSEN y costos ISA quedan como
        antecedentes no certificados.
      </p>
    </section>
  );
}
export function Mitigation({ series }: { series: Series }) {
  const last = series.salmon.at(-1);
  const [inputs, setInputs] = useState({
    production: String(last?.value ?? ''),
    organic: '1.4',
    n: '0.0565',
    p: '0.0085',
    organicCapture: '0',
    nCapture: '0',
    pCapture: '0',
  });
  const values = Object.values(inputs).map((v) => (v.trim() === '' ? NaN : Number(v)));
  let results: ReturnType<typeof imta> | null = null;
  try {
    results = imta(...(values as [number, number, number, number, number, number, number]));
  } catch {
    /* show invalid input */
  }
  const names: Record<keyof typeof inputs, string> = {
    production: 'Producción base (t)',
    organic: 'Materia orgánica (t / t producción)',
    n: 'Nitrógeno (t N / t producción)',
    p: 'Fósforo (t P / t producción)',
    organicCapture: 'Captura hipotética MO (%)',
    nCapture: 'Captura hipotética N (%)',
    pCapture: 'Captura hipotética P (%)',
  };
  return (
    <section className="wide-section">
      <div className="source-note">
        <b>ESCENARIO EXPLORATORIO · NO VALIDADO EN TERRENO</b>
        <p>
          Base inicial: {last?.year} · {fmt(last?.value ?? 0)} t, serie nacional rotulada «Salmón
          Atlántico» (Hoja1{last?.excel_row ? ', fila ' + last.excel_row : ''}). No corresponde a un
          centro individual. Factores iniciales del archivo de tesis; eficiencias de captura
          iniciales 0%, editables como hipótesis.
        </p>
      </div>
      <div className="scenario-layout">
        <div className="scenario-inputs">
          {(Object.keys(inputs) as (keyof typeof inputs)[]).map((key) => (
            <label key={key}>
              {names[key]}
              <input
                type="number"
                min="0"
                max={key.endsWith('Capture') ? 100 : undefined}
                step="any"
                value={inputs[key]}
                onChange={(e) => setInputs((v) => ({ ...v, [key]: e.target.value }))}
              />
            </label>
          ))}
          <button
            disabled={!results}
            onClick={() =>
              download(
                JSON.stringify(
                  {
                    status: 'hipótesis no calibrada',
                    source: 'Hoja1',
                    inputs,
                    formulas: [
                      'base = producción × factor',
                      'capturado = base × captura / 100',
                      'residual = base − capturado',
                    ],
                    results,
                  },
                  null,
                  2,
                ),
                'escenario-imta.json',
                'application/json',
              )
            }
          >
            Exportar escenario
          </button>
        </div>
        <div>
          <h2>Balances separados.</h2>
          <p>
            Base = producción × factor
            <br />
            Capturado = base × captura / 100
            <br />
            Residual = base − capturado
          </p>
          {!results ? (
            <p role="alert" className="warning">
              Completa entradas no negativas; capturas entre 0% y 100%.
            </p>
          ) : (
            results.map((r) => (
              <div className="balance" key={r.name}>
                <h3>{r.name}</h3>
                <div>
                  <span>
                    <b>{fmt(r.baseline)}</b> t base estimada
                  </span>
                  <span>
                    <b>{fmt(r.recovered)}</b> t capturadas hipotéticas
                  </span>
                  <span>
                    <b>{fmt(r.residual)}</b> t residuales estimadas
                  </span>
                </div>
                <div className="balance-track">
                  <span style={{ width: r.capture + '%' }} />
                </div>
                <p className="small-note">
                  {r.capture}% de captura hipotética; factor {r.factor} t/t.
                </p>
              </div>
            ))
          )}
          <p className="small-note">
            N, P y materia orgánica son variables distintas; no se suman. No se modela
            hidrodinámica, capacidad de carga, área de cultivo ni biomasa requerida. No es una
            predicción ni un dimensionamiento validado.
          </p>
        </div>
      </div>
      <details className="source-note">
        <summary>Estimaciones históricas originales de Hoja1</summary>
        <p>
          Valores almacenados: materia orgánica = producción × 1,4; N+P = producción × 0,065. Son
          estimaciones, no mediciones; no cambian al editar el escenario.
        </p>
        <div className="table-scroll">
          <table>
            <thead>
              <tr>
                <th>Año</th>
                <th>Producción rotulada (t)</th>
                <th>MO estimada (t)</th>
                <th>N+P estimados (t)</th>
              </tr>
            </thead>
            <tbody>
              {series.salmon.map((r) => (
                <tr key={r.year}>
                  <td>{r.year}</td>
                  <td>{r.value === null ? 'Sin dato' : fmt(r.value)}</td>
                  <td>{r.organic == null ? 'Sin dato' : fmt(r.organic)}</td>
                  <td>{r.nutrients == null ? 'Sin dato' : fmt(r.nutrients)}</td>
                </tr>
              ))}
            </tbody>
          </table>
        </div>
      </details>
    </section>
  );
}
export function Quality({
  audit,
  rows,
  onInspect,
}: {
  audit: Audit;
  rows: RecordFeature[];
  onInspect: () => void;
}) {
  return (
    <section className="wide-section">
      <div className="kpis">
        <Metric value={audit.alerts} label="alertas de magnitud" />
        <Metric value={audit.integerCells} label="cantidades enteras en origen" />
        <Metric value={audit.geometries} label="geometrías originales distintas" />
        <Metric value={audit.missingTreatment} label="tratamientos sin dato" />
      </div>
      <div className="quality-grid">
        <article>
          <h2>Cantidades en revisión.</h2>
          <p>
            482 valores parseados ≥ 1.000.000 y 8.220 celdas enteras. Señal exploratoria, no
            evidencia suficiente de error. No se han ajustado separadores ni unidades.
          </p>
          <button onClick={onInspect}>Explorar registros con alerta</button>
          <button
            onClick={() =>
              download(
                csvText(rows.filter((r) => r.properties.alerta_magnitud_ge_1m)),
                'revision-cantidades.csv',
                'text/csv;charset=utf-8',
              )
            }
          >
            Exportar lista de revisión
          </button>
        </article>
        <article>
          <h2>CRS inferidos.</h2>
          <p>
            Puntos: EPSG:3857 → WGS84. Polígonos: EPSG:32718 → WGS84. Hipótesis coherentes con
            rangos, pendientes de metadatos oficiales. Los 23.971 puntos coinciden con el CSV
            alternativo.
          </p>
        </article>
        <article>
          <h2>Una superficie, dos cifras.</h2>
          <p>
            SUPERFICIE suma {fmt(audit.originalSurfaceSum)}. La celda D3 declara{' '}
            {fmt(audit.declaredSurfaceD3)} ha. No se reconciliaron automáticamente ni se adjudicó
            una unidad confirmada al total.
          </p>
        </article>
        <article>
          <h2>Inconsistencias del archivo.</h2>
          <p>
            Chacabuco: 619 hombres + 629 mujeres = 1.248 frente a 1.239 habitantes declarados. Los
            resúmenes regionales contienen denominadores desplazados y no se usan para tasas per
            cápita. ISA y PIB contienen duplicados.
          </p>
        </article>
      </div>
      <h2>Auditoría de las 19 hojas.</h2>
      <p>
        {fmt(audit.sheets.reduce((s, r) => s + r.cellsCompared, 0))} celdas contrastadas con CSV.{' '}
        {audit.csvMismatches.length} diferencias. Valores almacenados; las fórmulas del Excel no se
        recalcularon.
      </p>
      <div className="table-scroll">
        <table>
          <thead>
            <tr>
              <th>Hoja</th>
              <th>Filas no vacías</th>
              <th>Celdas comparadas</th>
              <th>Fórmulas</th>
              <th>Errores almacenados</th>
            </tr>
          </thead>
          <tbody>
            {audit.sheets.map((s) => (
              <tr key={s.sheet}>
                <td>{s.sheet}</td>
                <td>{fmt(s.rows)}</td>
                <td>{fmt(s.cellsCompared)}</td>
                <td>{s.formulas}</td>
                <td>{s.errorsCached}</td>
              </tr>
            ))}
          </tbody>
        </table>
      </div>
      <button
        onClick={() =>
          download(JSON.stringify(audit, null, 2), 'auditoria-atlas.json', 'application/json')
        }
      >
        Exportar auditoría
      </button>
    </section>
  );
}
export function Methodology({ library, audit }: { library: Library; audit: Audit }) {
  return (
    <section className="wide-section method">
      <div className="method-intro">
        <h2>
          Un atlas de declaraciones.
          <br />
          Una lectura crítica del territorio.
        </h2>
        <p>
          Bastián Pinto Gallardo · Tesis «Infraestructura regenerativa: Pontón mitigador como
          solución basada en el sistema multitrófico para la salmonicultura de Aysén».
        </p>
      </div>
      <div className="quality-grid">
        <article>
          <h3>Unidad de análisis</h3>
          <p>
            Una fila es un registro declarado en 2020. {fmt(audit.records)} registros corresponden a{' '}
            {fmt(audit.establishments)} códigos VU. No representan empresas únicas ni episodios de
            contaminación.
          </p>
        </article>
        <article>
          <h3>Trazabilidad</h3>
          <p>
            objectid, excel_row y código VU conservados. CSV contrastados con las 19 hojas.
            Geometrías del paquete original, sin reconstrucción para la visualización.
          </p>
        </article>
        <article>
          <h3>Tiempo y comparabilidad</h3>
          <p>
            La capa industrial solo contiene 2020. Las series acuícolas cubren otros períodos. No se
            fabrican tasas con población histórica ni se identifica acuicultura total con salmón.
          </p>
        </article>
        <article>
          <h3>Escenarios y estimaciones</h3>
          <p>
            Factores IMTA de Hoja1, sin calibrar. Materia orgánica, N y P separados. Las capturas
            son parámetros del usuario, no eficiencias observadas.
          </p>
        </article>
        <article>
          <h3>Cartografía</h3>
          <p>
            Natural Earth, 1:110 millones, dominio público. Contexto generalizado, sin límites
            regionales oficiales. Los filtros territoriales usan atributos del archivo.
          </p>
          <a
            href="https://www.naturalearthdata.com/about/terms-of-use/"
            target="_blank"
            rel="noreferrer"
          >
            Fuente y condiciones de Natural Earth
          </a>
        </article>
        <article>
          <h3>Privacidad y licencias</h3>
          <p>
            Originales inmutables y privados. Nombres, titulares y RUT excluidos de los datos
            operativos. Redistribución sin autorizar. El build local contiene datos privados.
          </p>
        </article>
      </div>
      <h2>Biblioteca de antecedentes</h2>
      <p>
        Lectura documental: citas, afirmaciones legales, unidades económicas y rendimientos
        requieren revisión de fuentes primarias antes de emplearse como evidencia. Letras de
        columnas y filas Excel preservadas. No se presenta esta biblioteca como normativa vigente.
      </p>
      {library.map((item) => (
        <details className="library-entry" key={item.sheet}>
          <summary>
            {item.sheet} <span>{item.rows.length} filas · sin verificación independiente</span>
          </summary>
          <div className="table-scroll">
            <table>
              <thead>
                <tr>
                  {Object.keys(item.rows[0] ?? {}).map((k) => (
                    <th key={k}>{k}</th>
                  ))}
                </tr>
              </thead>
              <tbody>
                {item.rows.map((r) => (
                  <tr key={r.excel_row}>
                    {Object.entries(r).map(([k, v]) => (
                      <td key={k}>{v || '—'}</td>
                    ))}
                  </tr>
                ))}
              </tbody>
            </table>
          </div>
        </details>
      ))}
    </section>
  );
}
