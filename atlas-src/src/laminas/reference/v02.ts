// Port fiel de renderVals/drawVals del diseño aprobado. La frontera dinámica está aislada aquí.
// Las entradas se validan y tipan en data.ts y en los tests de agregación.
import { ReferenceLogic, type ReferenceProps } from '../ReferenceLogic.ts';
import type { LaminaData } from '../data';
class Component extends ReferenceLogic {
  renderVals(): any {
    const A: any = this.visualData || {
      nat: [],
      chl: [],
    };
    const S: any = 860 / 39,
      SX: any = S * 0.8;
    const py: any = (la: any): any => 10 + (-17 - la) * S,
      px: any = (lo: any): any => 60 + (lo + 77) * SX;
    const bins: any = {};
    A.nat.forEach(([i, j, c]: any): any => {
      bins[j] = (bins[j] || 0) + c;
    });
    const mx: any = Math.max(1, ...(Object.values(bins) as any[]));
    const bars: any = Object.keys(bins).map((j: any): any => ({
      y: (py(j * 0.25) - 2.3).toFixed(1),
      w: (470 * Math.sqrt(bins[j] / mx)).toFixed(1),
    }));
    const sq: any = [],
      ci: any = [],
      tr: any = [];
    A.nat.forEach(([i, j, c, op]: any): any => {
      const x: any = px(i * 0.25),
        y: any = py(j * 0.25),
        r: any = Math.min(7, 1.6 + 5 * Math.sqrt(c / 600));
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
    const grat: any = [-20, -25, -30, -35, -40, -45, -50, -55].map((la: any): any => ({
      y: py(la).toFixed(1),
      ty: (py(la) - 6).toFixed(1),
      s: -la + '°S',
    }));
    const chl: any = A.chl.map((r: any): any =>
      r.map(([lo, la]: any): any => px(lo).toFixed(1) + ',' + py(la).toFixed(1)).join(' '),
    );
    const call: any = (la: any, nn: any, s: any): any => {
      const y: any = py(la),
        w: any = 470 * Math.sqrt((bins[Math.round(la / 0.25)] || 0) / mx);
      return {
        x0: (326 + w).toFixed(1),
        y: y.toFixed(1),
        y1: (y - 4).toFixed(1),
        y2: (y + 16).toFixed(1),
        n: nn,
        s,
      };
    };
    const calls: any = [
      call(-33.5, 'R. METROPOLITANA', '11.087 decl.'),
      call(-41.5, 'LOS LAGOS', '2.339 decl.'),
      call(-45.5, 'AYSÉN', '1.315 decl.'),
    ];
    return {
      bars,
      sq,
      ci,
      tr,
      grat,
      chl,
      calls,
    };
  }
}
export function calculate(data: LaminaData, props: ReferenceProps) {
  return new Component(data, props).renderVals();
}
