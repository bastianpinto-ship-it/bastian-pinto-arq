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
      nat: [],
      chl: [],
    };
    const S: any = 28,
      X0: any = 70,
      LA0: any = -17,
      SV: any = 23,
      Y0: any = 540,
      LOM: any = -71;
    const px: any = (la: any): any => X0 + (LA0 - la) * S;
    const py: any = (lo: any): any => Y0 - (lo - LOM) * SV;
    const bins: any = {};
    A.nat.forEach(([i, j, c]: any): any => {
      bins[j] = (bins[j] || 0) + c;
    });
    const mx: any = Math.max(1, ...(Object.values(bins) as any[]));
    const bars: any = Object.keys(bins).map((j: any): any => {
      const h: any = 230 * Math.sqrt(bins[j] / mx);
      return {
        x: (px(j * 0.25) - 2.5).toFixed(1),
        y: (340 - h).toFixed(1),
        h: h.toFixed(1),
      };
    });
    const sq: any = [],
      ci: any = [],
      tr: any = [];
    A.nat.forEach(([i, j, c, op]: any): any => {
      const x: any = px(j * 0.25),
        y: any = py(i * 0.25),
        r: any = Math.min(6.5, 1.4 + 4.6 * Math.sqrt(c / 600));
      if (op === 'V')
        ci.push({
          cx: x.toFixed(1),
          cy: y.toFixed(1),
          r: r.toFixed(1),
        });
      else if (op === 'R')
        tr.push({
          pts: [
            [x - r, y + r * 0.8],
            [x + r, y + r * 0.8],
            [x, y - r],
          ]
            .map((q: any): any => q[0].toFixed(1) + ',' + q[1].toFixed(1))
            .join(' '),
        });
      else
        sq.push({
          unknown: op === 'U',
          x: (x - r * 0.85).toFixed(1),
          y: (y - r * 0.85).toFixed(1),
          s: (r * 1.7).toFixed(1),
        });
    });
    const minor: any = [],
      major: any = [];
    for (let la: any = -18; la >= -56; la--) {
      (la % 5 === 0 ? major : minor).push({
        x: px(la).toFixed(1),
        s: -la + '°S',
      });
    }
    const lonLines: any = [-75, -70, -65].map((lo: any): any => ({
      y: py(lo).toFixed(1),
      ty: (py(lo) + 4).toFixed(1),
      s: -lo + '°O',
    }));
    const chl: any = A.chl.map((r: any): any =>
      r.map(([lo, la]: any): any => px(la).toFixed(1) + ',' + py(lo).toFixed(1)).join(' '),
    );
    const call: any = (la: any, n: any, s: any): any => {
      const x: any = px(la),
        h: any = 230 * Math.sqrt((bins[Math.round(la / 0.25)] || 0) / mx);
      return {
        x: x.toFixed(1),
        y0: (340 - h - 4).toFixed(1),
        y1: (340 - h - 30).toFixed(1),
        tx: (x + 6).toFixed(1),
        ty: (340 - h - 30).toFixed(1),
        ty2: (340 - h - 16).toFixed(1),
        n,
        s,
      };
    };
    const calls: any = [
      call(-33.5, 'R. METROPOLITANA', '11.087 declaraciones'),
      call(-41.5, 'LOS LAGOS', '2.339'),
      call(-45.5, 'AYSÉN', '1.315'),
    ];
    const city: any = (la: any, lo: any, s: any): any => ({
      x: px(la).toFixed(1),
      y: py(lo).toFixed(1),
      s,
    });
    const cities: any = [
      city(-18.48, -70.31, 'Arica'),
      city(-23.65, -70.4, 'Antofagasta'),
      city(-33.45, -70.66, 'Santiago'),
      city(-36.83, -73.05, 'Concepción'),
      city(-41.47, -72.94, 'Pto. Montt'),
      city(-45.4, -72.69, 'Pto. Aysén'),
      city(-53.16, -70.91, 'Punta Arenas'),
    ];
    const arrow: any = (la: any, c: any): any => {
      const x0: any = px(la),
        cx: any = Number(c.x),
        cy: any = Number(c.y) - 9,
        my: any = (346 + cy) / 2;
      return {
        d:
          'M' +
          x0.toFixed(1) +
          ',346 C' +
          x0.toFixed(1) +
          ',' +
          my.toFixed(1) +
          ' ' +
          cx.toFixed(1) +
          ',' +
          my.toFixed(1) +
          ' ' +
          cx.toFixed(1) +
          ',' +
          (cy - 6).toFixed(1),
        head: cx - 4 + ',' + (cy - 7) + ' ' + (cx + 4) + ',' + (cy - 7) + ' ' + cx + ',' + (cy + 1),
      };
    };
    const arrows: any = [arrow(-33.5, cities[2]), arrow(-41.5, cities[4]), arrow(-45.5, cities[5])];
    return {
      bars,
      sq,
      ci,
      tr,
      minor,
      major,
      lonLines,
      chl,
      calls,
      cities,
      arrows,
    };
  }
}
export function calculate(data: LaminaData, props: ReferenceProps) {
  return new Component(data, props).renderVals();
}
