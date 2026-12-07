import type { RecordFeature, Dimension } from '../domain';
import type { Series } from './Panels';
export const publicDimensions = [
  'region',
  'comuna',
  'ciiu4',
  'rubro',
  'tratamient',
  'eliminacio',
  'ler',
  'region_tra',
] as const;
export type PublicData = {
  version: number;
  step: number;
  dimensions: string[];
  labels: Record<string, string[]>;
  groups: (number | boolean)[][];
  acsRegions: [string, number][];
  series: Series;
};
export function expandPublic(data: PublicData): RecordFeature[] {
  if (
    data.version !== 1 ||
    data.step !== 0.01 ||
    data.dimensions.join() !== publicDimensions.join()
  )
    throw Error('Contrato público desconocido');
  const rows: RecordFeature[] = [];
  for (const g of data.groups) {
    const [x, y, n] = g as number[];
    if (!Number.isInteger(n) || n < 1) throw Error('Recuento inválido');
    const attrs = Object.fromEntries(
      publicDimensions.map((d, i) => [d, data.labels[d][Number(g[i + 3])]]),
    );
    if (Object.values(attrs).some((v) => v === undefined)) throw Error('Categoría inválida');
    for (let j = 0; j < n; j++)
      rows.push({
        type: 'Feature',
        geometry: { type: 'Point', coordinates: [x / 100, y / 100] },
        properties: {
          ...attrs,
          objectid: rows.length + 1,
          codigo_vu_: '',
          ano: 2020,
          excel_row: 0,
          cantidad_t_raw: null,
          cantidad_parseada_no_validada: null,
          cantidad_validada: null,
          alerta_magnitud_ge_1m: Boolean(g[11]),
        } as RecordFeature['properties'],
      });
  }
  if (rows.length !== 23971) throw Error('El agregado público debe conservar 23.971 declaraciones');
  return rows;
}
export type PublicGroup = {
  coordinates: number[];
  count: number;
  attributes: Record<string, string | null>;
};
export function groupPublic(rows: RecordFeature[]): PublicGroup[] {
  const groups = new Map<string, PublicGroup>();
  for (const r of rows) {
    const attributes = Object.fromEntries(publicDimensions.map((d) => [d, r.properties[d]]));
    const key = JSON.stringify([r.geometry.coordinates, attributes]);
    const g = groups.get(key) ?? { coordinates: r.geometry.coordinates, count: 0, attributes };
    g.count++;
    groups.set(key, g);
  }
  return [...groups.values()];
}
export function publicGeoJSON(rows: RecordFeature[]) {
  return {
    type: 'FeatureCollection',
    features: groupPublic(rows).map((g) => ({
      type: 'Feature',
      geometry: { type: 'Point', coordinates: g.coordinates },
      properties: { ...g.attributes, recuento: g.count, paso_grados: 0.01, ano: 2020 },
    })),
  };
}
export function publicCSV(rows: RecordFeature[]) {
  const q = (v: unknown) => {
    let value = String(v ?? '');
    if (typeof v === 'string' && /^[=+@\-\t\r]/.test(value)) value = "'" + value;
    return '"' + value.replaceAll('"', '""') + '"';
  };
  return (
    '\uFEFF' +
    [
      ['longitud', 'latitud', 'recuento', ...publicDimensions].map(q).join(','),
      ...groupPublic(rows).map((g) =>
        [...g.coordinates, g.count, ...publicDimensions.map((d) => g.attributes[d])]
          .map(q)
          .join(','),
      ),
    ].join('\r\n')
  );
}
export type PublicFilter = Dimension;
