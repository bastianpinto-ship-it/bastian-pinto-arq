import type { LaminaData } from './data';
import { imta } from '../domain.ts';
/** Boundary for the approved editor's heterogeneous drawing-value dictionaries.
 * Aggregated inputs are strictly typed; visual values mix strings, tuples and marks.
 * The source formulas are preserved, not evaluated as strings at runtime. */
export type DesignValue = any;
export interface ReferenceProps {
  orient?: 'h' | 'v';
  capMO?: number;
  capN?: number;
  capP?: number;
}
export class ReferenceLogic {
  readonly data: LaminaData;
  readonly props: ReferenceProps;
  constructor(data: LaminaData, props: ReferenceProps) {
    this.data = data;
    this.props = props;
  }
  get visualData() {
    return { ...this.data, south: this.data.southView, ays: this.data.aysView };
  }
}
export function valuesFor(
  data: LaminaData,
  props: ReferenceProps,
  calculate: (d: LaminaData, p: ReferenceProps) => DesignValue,
): DesignValue {
  imta(
    data.meta.imtaProduction,
    1.4,
    0.0565,
    0.0085,
    props.capMO ?? 30,
    props.capN ?? 30,
    props.capP ?? 30,
  );
  const m = data.meta,
    fmt = (v: number, max = 2) => v.toLocaleString('es-CL', { maximumFractionDigits: max });
  const drawing = calculate(data, { ...props, orient: 'h' });
  const mapTicks = drawing.mapR
    ? 'M40 52V40H52 M' +
      (Number(drawing.mapR) - 12) +
      ' 40H' +
      drawing.mapR +
      'V52 M40 ' +
      (Number(drawing.mapB) - 12) +
      'V' +
      drawing.mapB +
      'H52 M' +
      (Number(drawing.mapR) - 12) +
      ' ' +
      drawing.mapB +
      'H' +
      drawing.mapR +
      'V' +
      (Number(drawing.mapB) - 12)
    : '';
  return {
    ...drawing,
    mapTicks,
    nRecords: fmt(m.records),
    nEstablishments: fmt(m.establishments),
    nComparedCells: fmt(m.comparedCells),
    nComparedMillion: fmt(m.comparedCells / 1e6),
    nAcs: fmt(m.acsTotal),
    nAysen: fmt(m.aysenAquaculture),
    nCisnesAysen: fmt(m.cisnesAysen),
    nAysenPercent: fmt(m.cisnesAysenPercent) + ' %',
    nAqFirst: fmt(m.aqFirst[1]),
    nAqLast: fmt(m.aqLast[1]),
    nAqLastMillion: fmt(m.aqLast[1] / 1e6),
    nAqGrowth: fmt(m.aqGrowth, 0),
    nSalmonMax: fmt(m.salmonMax[1]),
    nProduction: fmt(m.imtaProduction),
    nIsa: fmt(m.isaTotal),
    nPolygons: fmt(m.polygons),
    nAlerts: fmt(m.alerts),
    nSurface: fmt(m.surfaceRawSum),
    nSurfaceMax: fmt(m.surfaceRawMax),
  };
}
