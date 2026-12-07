import type { GeoPoint } from './data';
export interface Plane {
  la0: number;
  la1: number;
  lo0: number;
  lo1: number;
  x: number;
  y: number;
  s: number;
  sx: number;
  w: number;
  h: number;
  project: (lat: number, lon: number) => GeoPoint;
}
export function makePlane(p: {
  la0: number;
  la1: number;
  lo0: number;
  lo1: number;
  x: number;
  y: number;
  h?: number;
  w?: number;
}): Plane {
  const cos = Math.cos((((p.la0 + p.la1) / 2) * Math.PI) / 180);
  const s = p.h !== undefined ? p.h / (p.la0 - p.la1) : p.w! / (p.lo1 - p.lo0) / cos;
  const sx = s * cos;
  return {
    ...p,
    s,
    sx,
    w: (p.lo1 - p.lo0) * sx,
    h: (p.la0 - p.la1) * s,
    project: (lat, lon) => [p.x + (lon - p.lo0) * sx, p.y + (p.la0 - lat) * s],
  };
}
export const scaleRatio = (a: Plane, b: Plane) => b.s / a.s;
