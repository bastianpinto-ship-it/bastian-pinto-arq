// Port fiel de renderVals/drawVals del diseño aprobado. La frontera dinámica está aislada aquí.
// Las entradas se validan y tipan en data.ts y en los tests de agregación.
import { ReferenceLogic, type ReferenceProps } from '../ReferenceLogic.ts';
import type { LaminaData } from '../data';
class Component extends ReferenceLogic {
  renderVals(): any {
    const v: any = this.props.orient === 'v';
    return Object.assign(this.drawVals(), {
      rootW: v ? '1300px' : '1600px',
      rootH: v ? '1500px' : '1000px',
      dir: v ? 'column' : 'row',
      asW: v ? 'auto' : '300px',
      asDisp: v ? 'grid' : 'flex',
      asCols: v ? 'minmax(0, 1fr) 420px' : 'none',
      asBL: v ? '0' : '1px solid #1E1C24',
      asBB: v ? '1px solid #1E1C24' : '0',
      asOrder: v ? '-1' : '0',
      hdrCol: v ? '1 / -1' : 'auto',
      tbBL: v ? '1px solid #1E1C24' : '0',
      tbBT: v ? '0' : '1px solid #1E1C24',
    });
  }
  drawVals(): any {
    const A: any = this.visualData || {
      ays: [],
      pol: [],
    };
    const LA0: any = -43.75,
      LA1: any = -46.4,
      LO0: any = -74.75,
      LO1: any = -72.55,
      SY: any = 330,
      SX: any = 233;
    const py: any = (la: any): any => 40 + (LA0 - la) * SY,
      px: any = (lo: any): any => 40 + (lo - LO0) * SX;
    const mapR: any = px(LO1),
      mapB: any = py(LA1);
    const minorH: any = [],
      majorH: any = [],
      minorV: any = [],
      majorV: any = [];
    for (let k: any = 1; k * 0.05 < LA0 - LA1; k++) {
      const la: any = LA0 - k * 0.05,
        v: any = py(la).toFixed(1);
      if (Math.abs(la * 2 - Math.round(la * 2)) < 1e-6)
        majorH.push({
          v,
          t: (py(la) - 4).toFixed(1),
          s: (-la).toFixed(1).replace('.', ',') + '°S',
        });
      else
        minorH.push({
          v,
        });
    }
    for (let k: any = 1; k * 0.05 < LO1 - LO0; k++) {
      const lo: any = LO0 + k * 0.05,
        v: any = px(lo).toFixed(1);
      if (Math.abs(lo * 2 - Math.round(lo * 2)) < 1e-6)
        majorV.push({
          v,
          t: v,
          s: (-lo).toFixed(1).replace('.', ',') + '°O',
        });
      else
        minorV.push({
          v,
        });
    }
    const rings: any = [],
      dots: any = [];
    A.ays.forEach(([lo, la, t, c]: any): any => {
      const x: any = px(lo).toFixed(1),
        y: any = py(la).toFixed(1);
      if (t === 'M')
        rings.push({
          x,
          y,
          r: (1.8 + 1.5 * Math.sqrt(c)).toFixed(1),
        });
      else
        dots.push({
          x,
          y,
          r: '3.5',
          fill: t === 'P' ? '#D9513C' : '#1E1C24',
        });
    });
    const pol: any = A.pol.map(([lo, la, a]: any): any => {
      const s: any = 2 + 0.9 * Math.sqrt(a);
      return {
        x: (px(lo) - s / 2).toFixed(1),
        y: (py(la) - s / 2).toFixed(1),
        s: s.toFixed(1),
      };
    });
    const sorted: any = A.pol.map((p: any): any => p[2]).sort((a: any, b: any): any => b - a);
    const bars: any = sorted.map((a: any, k: any): any => {
      const h: any = Math.max(1, 200 * Math.sqrt(a / sorted[0]));
      return {
        x: (620 + k * 1.66).toFixed(2),
        y: (290 - h).toFixed(1),
        h: h.toFixed(1),
      };
    });
    const cdata: any = A.meta.communes;
    const comunas: any = cdata.map(([s, n]: any, k: any): any => {
      const w: any = Math.max(2, (400 * n) / 635),
        y: any = 392 + k * 38;
      return {
        s,
        n: String(n),
        y,
        ty: y + 11,
        w: w.toFixed(1),
        nx: (738 + w).toFixed(1),
      };
    });
    const acs: any = [],
      acsLab: any = [];
    A.meta.acsRegions
      .map(([name, count]: any, index: any): any => [
        name,
        count,
        index === 0 ? '#4433B8' : '#1E1C24',
      ])
      .forEach(([s, n, fill]: any, b: any): any => {
        const x0: any = 624 + b * 196,
          cnt: any = Math.round(n / 3);
        for (let i: any = 0; i < cnt; i++)
          acs.push({
            weight: 3,
            opacity: 1,
            x: (x0 + (i % 14) * 9).toFixed(1),
            y: (608 + Math.floor(i / 14) * 9).toFixed(1),
            fill,
          });
        acsLab.push({
          x: x0 - 3,
          s: s.toUpperCase(),
          n: n.toLocaleString('es-CL') + ' concesiones',
        });
      });
    const place: any = (la: any, lo: any, s: any, dx: any, dy: any): any => {
      const x: any = px(lo),
        y: any = py(la);
      return {
        x: x.toFixed(1),
        y: y.toFixed(1),
        bx: (x - 3).toFixed(1),
        by: (y - 3).toFixed(1),
        lx: (x + dx).toFixed(1),
        ly: (y + dy).toFixed(1),
        tx: (x + dx + 4).toFixed(1),
        s,
      };
    };
    const places: any = [
      place(-43.9, -73.74, 'Melinka', 40, -22),
      place(-44.73, -72.68, 'Pto. Cisnes', -10, -40),
      place(-45.16, -73.53, 'Pto. Aguirre', 60, -30),
      place(-45.46, -72.82, 'Pto. Chacabuco', -30, 60),
    ];
    return {
      mapW: (mapR - 40).toFixed(1),
      mapH: (mapB - 40).toFixed(1),
      mapR: mapR.toFixed(1),
      mapB: mapB.toFixed(1),
      minorH,
      majorH,
      minorV,
      majorV,
      rings,
      dots,
      pol,
      bars,
      comunas,
      acs,
      acsLab,
      places,
    };
  }
}
export function calculate(data: LaminaData, props: ReferenceProps) {
  return new Component(data, props).renderVals();
}
