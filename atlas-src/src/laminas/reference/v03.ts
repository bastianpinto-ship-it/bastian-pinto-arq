// Port fiel de renderVals/drawVals del diseño aprobado. La frontera dinámica está aislada aquí.
// Las entradas se validan y tipan en data.ts y en los tests de agregación.
import { ReferenceLogic, type ReferenceProps } from '../ReferenceLogic.ts';
import type { LaminaData } from '../data';
class Component extends ReferenceLogic {
  renderVals(): any {
    const A: any = this.visualData || {
      ays: [],
      pol: [],
    };
    const LA0: any = -43.75,
      LA1: any = -46.4,
      LO0: any = -74.75,
      LO1: any = -72.55,
      S: any = 880 / (LA0 - LA1),
      SX: any = S * Math.cos((45.075 * Math.PI) / 180);
    const py: any = (la: any): any => (LA0 - la) * S,
      px: any = (lo: any): any => (lo - LO0) * SX,
      W: any = px(LO1);
    const n: any = (v: any): any => v.toFixed(1);
    const minor: any = [],
      major: any = [],
      majorLab: any = [];
    for (let k: any = 1; k * 0.1 < LA0 - LA1; k++) {
      const la: any = LA0 - k * 0.1 + 0.05,
        y: any = py(la);
      const m: any = Math.abs(la * 2 - Math.round(la * 2)) < 1e-6;
      (m ? major : minor).push({
        x1: '0',
        y1: n(y),
        x2: n(W),
        y2: n(y),
      });
      if (m)
        majorLab.push({
          x: '8',
          y: n(y - 6),
          s: (-la).toFixed(1).replace('.', ',') + '°S',
        });
    }
    for (let k: any = 1; k * 0.1 < LO1 - LO0; k++) {
      const lo: any = LO0 + k * 0.1 - 0.05,
        x: any = px(lo);
      const m: any = Math.abs(lo * 2 - Math.round(lo * 2)) < 1e-6;
      (m ? major : minor).push({
        x1: n(x),
        y1: '0',
        x2: n(x),
        y2: '880',
      });
      if (m)
        majorLab.push({
          x: n(x + 6),
          y: '22',
          s: (-lo).toFixed(1).replace('.', ',') + '°O',
        });
    }
    const rings: any = [],
      dots: any = [];
    A.ays.forEach(([lo, la, t, c]: any): any => {
      const x: any = n(px(lo)),
        y: any = n(py(la));
      if (t === 'M')
        rings.push({
          x,
          y,
          r: n(2 + 1.6 * Math.sqrt(c)),
        });
      else
        dots.push({
          x,
          y,
          fill: t === 'P' ? '#D9513C' : '#1E1C24',
        });
    });
    const pol: any = A.pol.map(([lo, la, a]: any): any => {
      const s: any = 2.5 + Math.sqrt(a);
      return {
        x: n(px(lo) - s / 2),
        y: n(py(la) - s / 2),
        s: n(s),
      };
    });
    const place: any = (la: any, lo: any, s: any, dx: any, dy: any, a: any): any => {
      const x: any = px(lo),
        y: any = py(la);
      return {
        x: n(x),
        y: n(y),
        bx: n(x - 3.5),
        by: n(y - 3.5),
        lx: n(x + dx),
        ly: n(y + dy),
        tx: n(x + dx + (a === 'end' ? -4 : 4)),
        ty: n(y + dy + 5),
        s,
        a,
      };
    };
    const places: any = [
      place(-43.9, -73.74, 'Melinka', 50, -16, 'start'),
      place(-44.73, -72.68, 'Pto. Cisnes', -20, -40, 'end'),
      place(-45.16, -73.53, 'Pto. Aguirre', 70, -24, 'start'),
      place(-45.46, -72.82, 'Pto. Chacabuco', -30, 70, 'end'),
    ];
    const cd: any = A.meta.communes;
    const comunas: any = cd.map(([s, v]: any, k: any): any => {
      const y: any = 54 + k * 54;
      return {
        s,
        n: String(v),
        ty: y,
        y: y + 8,
        w: n(Math.max(2, (404 * v) / 635)),
      };
    });
    const sorted: any = A.pol.map((p: any): any => p[2]).sort((a: any, b: any): any => b - a);
    const bars: any = sorted.map((a: any, k: any): any => {
      const h: any = Math.max(1, 150 * Math.sqrt(a / sorted[0]));
      return {
        x: n(556 + k * 1.157),
        y: n(500 - h),
        h: n(h),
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
      .forEach(([s, v, fill]: any, b: any): any => {
        const x0: any = 560 + b * 143,
          cnt: any = Math.ceil(v / 5);
        for (let i: any = 0; i < cnt; i++)
          acs.push({
            weight: Math.min(5, v - i * 5),
            opacity: Math.min(5, v - i * 5) / 5,
            x: n(x0 + (i % 13) * 9),
            y: n(636 + Math.floor(i / 13) * 9),
            fill,
          });
        acsLab.push({
          x: x0 - 4,
          s,
          n: v.toLocaleString('es-CL'),
        });
      });
    const Wn: any = n(W);
    return {
      mapW: Wn,
      minor,
      major,
      majorLab,
      tr: 'M' + n(W - 14) + ',0 H' + Wn + ' V14',
      br: 'M' + n(W - 14) + ',880 H' + Wn + ' V866',
      rings,
      dots,
      pol,
      places,
      comunas,
      bars,
      acs,
      acsLab,
    };
  }
}
export function calculate(data: LaminaData, props: ReferenceProps) {
  return new Component(data, props).renderVals();
}
