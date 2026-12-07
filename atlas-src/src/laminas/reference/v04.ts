// Port fiel de renderVals/drawVals del diseño aprobado. La frontera dinámica está aislada aquí.
// Las entradas se validan y tipan en data.ts y en los tests de agregación.
import { ReferenceLogic, type ReferenceProps } from '../ReferenceLogic.ts';
import type { LaminaData } from '../data';
class Component extends ReferenceLogic {
  renderVals(): any {
    const A: any = this.visualData || {
      ser: {
        aq: [],
        sal: [],
        isa: [],
      },
    };
    const Y: any = (yr: any): any => 20 + (yr - 1960) * 13.6,
      K: any = 360 / 1.6e6,
      n: any = (v: any): any => v.toFixed(1);
    const years: any = [],
      decades: any = [];
    for (let yr: any = 1960; yr <= 2023; yr++)
      (yr % 10 === 0 ? decades : years).push({
        y: n(Y(yr)),
        ty: n(Y(yr) + 5),
        s: String(yr),
      });
    const ticks: any = [
      [-1.5e6, '1,5 Mt'],
      [-1e6, '1 Mt'],
      [-0.5e6, '0,5'],
      [0.5e6, '0,5'],
      [1e6, '1 Mt'],
    ].map(([v, s]: any): any => ({
      x: n(420 + v * K),
      s,
    }));
    const aq: any = A.ser.aq
      .filter((d: any): any => d[1] != null)
      .map(([yr, v]: any): any => {
        const w: any = Math.max(0.8, v * K);
        return {
          x: n(418 - w),
          y: n(Y(yr) - 4.5),
          w: n(w),
        };
      });
    const sal: any = A.ser.sal.map(([yr, v]: any): any => ({
      y: n(Y(yr) - 4.5),
      w: n(v * K),
    }));
    const isa: any = [],
      isaLab: any = [];
    A.ser.isa.forEach(([yr, v]: any): any => {
      for (let k: any = 0; k < v; k++)
        isa.push({
          x: n(690 + k * 4.6),
          y: n(Y(yr)),
        });
      if (v > 0)
        isaLab.push({
          x: n(690 + v * 4.6 + 6),
          y: n(Y(yr) + 5),
          s: String(v),
        });
    });
    return {
      years,
      decades,
      ticks,
      aq,
      sal,
      isa,
      isaLab,
      nullY: n(Y(2023) + 5),
    };
  }
}
export function calculate(data: LaminaData, props: ReferenceProps) {
  return new Component(data, props).renderVals();
}
