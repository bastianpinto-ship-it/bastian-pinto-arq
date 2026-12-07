import { useEffect, useRef, useState } from 'react';
import * as maplibregl from 'maplibre-gl';
import type { GeoJSONSource, Map as GLMap } from 'maplibre-gl';
import { collection, grid, type RecordFeature, type Polygons } from '../domain';
import 'maplibre-gl/dist/maplibre-gl.css';
import workerUrl from 'maplibre-gl/dist/maplibre-gl-worker.mjs?worker&url';
maplibregl.setWorkerUrl(workerUrl);
export function AtlasMap({
  rows,
  polygons,
  selected,
  onSelect,
  mode,
  showPolygons,
}: {
  rows: RecordFeature[];
  polygons: Polygons | null;
  selected: RecordFeature | null;
  onSelect: (r: RecordFeature) => void;
  mode: 'clusters' | 'heat' | '3d';
  showPolygons: boolean;
}) {
  const el = useRef<HTMLDivElement>(null),
    map = useRef<GLMap | null>(null),
    latest = useRef({ rows, onSelect });
  latest.current = { rows, onSelect };
  const [ready, setReady] = useState(false),
    [error, setError] = useState(''),
    [tip, setTip] = useState('');
  useEffect(() => {
    if (!el.current) return;
    let m: GLMap;
    try {
      m = new maplibregl.Map({
        container: el.current,
        center: [-71, -36],
        zoom: 3.5,
        minZoom: 2,
        maxZoom: 17,
        renderWorldCopies: false,
        attributionControl: false,
        style: {
          version: 8,
          sources: {
            land: {
              type: 'geojson',
              data: import.meta.env.BASE_URL + 'data/context/south-america.geojson',
              attribution:
                'Contexto: <a href="https://www.naturalearthdata.com/">Natural Earth</a> · Dominio público · 1:110m',
            },
          },
          layers: [
            { id: 'ocean', type: 'background', paint: { 'background-color': '#e4e6e6' } },
            {
              id: 'land',
              type: 'fill',
              source: 'land',
              paint: {
                'fill-color': ['case', ['==', ['get', 'iso'], 'CHL'], '#f1f0eb', '#d3d5d5'],
                'fill-outline-color': '#aeb0b0',
              },
            },
            {
              id: 'borders',
              type: 'line',
              source: 'land',
              paint: { 'line-color': '#a4a8a9', 'line-width': 0.7 },
            },
          ],
        },
      });
    } catch (e) {
      setError(
        'No se pudo iniciar WebGL. La tabla y los gráficos siguen disponibles. ' + String(e),
      );
      return;
    }
    map.current = m;
    m.on('idle', () => el.current?.setAttribute('data-render-complete', 'true'));
    m.addControl(new maplibregl.NavigationControl({ visualizePitch: true }), 'top-right');
    m.addControl(new maplibregl.ScaleControl({ unit: 'metric' }), 'bottom-left');
    m.addControl(new maplibregl.AttributionControl({ compact: false }), 'bottom-right');
    m.on('error', () =>
      setTip(
        'Error cartográfico. Los registros, filtros y gráficos locales permanecen disponibles.',
      ),
    );
    m.on('load', () => {
      m.addSource('records', {
        type: 'geojson',
        data: collection(latest.current.rows),
        cluster: true,
        clusterMaxZoom: 14,
        clusterRadius: 36,
      });
      m.addSource('raw', { type: 'geojson', data: collection(latest.current.rows) });
      m.addSource('grid', { type: 'geojson', data: grid(latest.current.rows) });
      for (const id of ['polygons', 'selected'])
        m.addSource(id, { type: 'geojson', data: { type: 'FeatureCollection', features: [] } });
      m.addLayer({
        id: 'aysen-fill',
        source: 'polygons',
        type: 'fill',
        paint: { 'fill-color': '#7752e8', 'fill-opacity': 0.18 },
      });
      m.addLayer({
        id: 'aysen-line',
        source: 'polygons',
        type: 'line',
        paint: { 'line-color': '#6440d2', 'line-width': 1.4 },
      });
      m.addLayer({
        id: 'heat',
        source: 'raw',
        type: 'heatmap',
        layout: { visibility: 'none' },
        paint: {
          'heatmap-radius': 22,
          'heatmap-intensity': 1,
          'heatmap-opacity': 0.78,
          'heatmap-color': [
            'interpolate',
            ['linear'],
            ['heatmap-density'],
            0,
            'rgba(119,82,232,0)',
            0.2,
            '#b5a5e3',
            0.5,
            '#7752e8',
            0.8,
            '#ef715c',
            1,
            '#f24832',
          ],
        },
      });
      m.addLayer({
        id: 'clusters',
        source: 'records',
        type: 'circle',
        filter: ['has', 'point_count'],
        paint: {
          'circle-color': [
            'step',
            ['get', 'point_count'],
            '#a38ae5',
            30,
            '#7752e8',
            300,
            '#f06450',
          ],
          'circle-radius': ['step', ['get', 'point_count'], 8, 30, 13, 300, 21],
          'circle-opacity': 0.88,
          'circle-stroke-width': 1.2,
          'circle-stroke-color': '#f4f2ec',
        },
      });
      m.addLayer({
        id: 'points',
        source: 'records',
        type: 'circle',
        filter: ['!', ['has', 'point_count']],
        paint: {
          'circle-color': '#f06450',
          'circle-radius': 4,
          'circle-stroke-color': '#fbf9f4',
          'circle-stroke-width': 0.7,
        },
      });
      m.addLayer({
        id: 'columns',
        source: 'grid',
        type: 'fill-extrusion',
        layout: { visibility: 'none' },
        paint: {
          'fill-extrusion-color': [
            'interpolate',
            ['linear'],
            ['get', 'count'],
            1,
            '#9e88dd',
            100,
            '#7752e8',
            1000,
            '#f06450',
          ],
          'fill-extrusion-height': ['get', 'height'],
          'fill-extrusion-opacity': 0.8,
        },
      });
      m.addLayer({
        id: 'selected-point',
        source: 'selected',
        type: 'circle',
        paint: {
          'circle-radius': 10,
          'circle-color': 'rgba(255,255,255,0)',
          'circle-stroke-color': '#1b1921',
          'circle-stroke-width': 3,
        },
      });
      m.on('click', 'clusters', async (e) => {
        const f = e.features?.[0];
        if (!f) return;
        try {
          const zoom = await (m.getSource('records') as GeoJSONSource).getClusterExpansionZoom(
            f.properties.cluster_id,
          );
          m.easeTo({
            center: (f.geometry as unknown as { coordinates: [number, number] }).coordinates,
            zoom: Math.min(zoom, 17),
          });
          setTip(
            f.properties.point_count +
              ' registros agrupados. Usa la tabla para distinguir registros coincidentes.',
          );
        } catch {
          setTip('El grupo cambió al aplicar filtros. Selecciónalo de nuevo.');
        }
      });
      m.on('click', 'points', (e) => {
        const f = e.features?.[0];
        const r = latest.current.rows.find(
          (r) => r.properties.objectid === Number(f?.properties.objectid),
        );
        if (r) latest.current.onSelect(r);
      });
      m.on('click', 'columns', (e) => {
        const f = e.features?.[0];
        if (f)
          setTip(
            f.properties.count +
              ' registros en esta celda de 0,25°. Altura simbólica; no es concentración.',
          );
      });
      m.on('click', 'aysen-fill', (e) => {
        const f = e.features?.[0];
        if (f)
          setTip(
            'Sup_Total_Aysén · fila ' +
              f.properties.excel_row +
              ' · SUPERFICIE ' +
              f.properties.SUPERFICIE_original +
              ' (unidad sin reconciliar). CRS inferido EPSG:32718.',
          );
      });
      for (const id of ['clusters', 'points', 'columns', 'aysen-fill']) {
        m.on('mouseenter', id, () => {
          m.getCanvas().style.cursor = 'pointer';
        });
        m.on('mouseleave', id, () => {
          m.getCanvas().style.cursor = '';
        });
      }
      m.fitBounds(
        [
          [-79, -56],
          [-65, -17],
        ],
        { padding: 30, duration: 0 },
      );
      setReady(true);
    });
    const ro = new ResizeObserver(() => m.resize());
    ro.observe(el.current);
    return () => {
      ro.disconnect();
      m.remove();
      map.current = null;
      setReady(false);
    };
  }, []);
  useEffect(() => {
    const m = map.current;
    if (!ready || !m) return;
    (m.getSource('records') as GeoJSONSource).setData(collection(rows));
    (m.getSource('raw') as GeoJSONSource).setData(collection(rows));
    (m.getSource('grid') as GeoJSONSource).setData(grid(rows));
  }, [rows, ready]);
  useEffect(() => {
    if (!ready || !map.current) return;
    (map.current.getSource('polygons') as GeoJSONSource).setData(
      showPolygons && polygons ? polygons : { type: 'FeatureCollection', features: [] },
    );
  }, [showPolygons, polygons, ready]);
  useEffect(() => {
    const m = map.current;
    if (!ready || !m) return;
    for (const id of ['clusters', 'points'])
      m.setLayoutProperty(id, 'visibility', mode === 'clusters' ? 'visible' : 'none');
    m.setLayoutProperty('heat', 'visibility', mode === 'heat' ? 'visible' : 'none');
    m.setLayoutProperty('columns', 'visibility', mode === '3d' ? 'visible' : 'none');
    m.easeTo({ pitch: mode === '3d' ? 50 : 0, bearing: 0, duration: 500 });
  }, [mode, ready]);
  useEffect(() => {
    const m = map.current;
    if (!ready || !m) return;
    (m.getSource('selected') as GeoJSONSource).setData(collection(selected ? [selected] : []));
    if (selected)
      m.easeTo({
        center: selected.geometry.coordinates as [number, number],
        zoom: Math.max(m.getZoom(), 10),
        duration: 500,
      });
  }, [selected, ready]);
  function fit() {
    if (!rows.length) return;
    const xs = rows.map((r) => r.geometry.coordinates[0]),
      ys = rows.map((r) => r.geometry.coordinates[1]);
    map.current?.fitBounds(
      [
        [Math.min(...xs), Math.min(...ys)],
        [Math.max(...xs), Math.max(...ys)],
      ],
      { padding: 55, maxZoom: 11 },
    );
  }
  return (
    <div className="map-shell" data-map-ready={ready}>
      <div
        ref={el}
        className="map"
        aria-label="Mapa interactivo de registros industriales de Chile"
      />
      <div className="map-caption">
        <span>CHILE CONTINENTAL</span>
        <span>WGS 84 · CRS de origen inferido</span>
      </div>
      <div className="map-actions">
        <button
          onClick={() =>
            map.current?.fitBounds(
              [
                [-79, -56],
                [-65, -17],
              ],
              { padding: 30 },
            )
          }
        >
          Vista nacional
        </button>
        <button onClick={fit} disabled={!rows.length}>
          Encuadrar selección
        </button>
        {showPolygons && (
          <button
            onClick={() =>
              map.current?.fitBounds(
                [
                  [-74.8, -46.4],
                  [-72.6, -44.8],
                ],
                { padding: 35 },
              )
            }
          >
            Ver polígonos Aysén
          </button>
        )}
      </div>
      <div className="map-legend">
        {mode === 'clusters' ? (
          <>
            <span className="dot coral" />1 registro <span className="dot purple" />
            2–299 <span className="dot coral large" />
            ≥300 agrupados
          </>
        ) : mode === 'heat' ? (
          'Densidad relativa de registros · baja ↔ alta'
        ) : (
          'Celdas 0,25° · altura ∝ √recuento · escala simbólica'
        )}
      </div>
      {!rows.length && <div className="map-empty">Sin registros para esta combinación.</div>}
      {error && (
        <div className="map-empty" role="alert">
          {error}
        </div>
      )}
      {tip && (
        <button className="map-tip" onClick={() => setTip('')}>
          {tip} ×
        </button>
      )}
    </div>
  );
}
