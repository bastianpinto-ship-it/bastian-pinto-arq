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
      ser: {
        aq: [],
        sal: [],
        isa: [],
      },
    };
    const X: any = (y: any): any => 100 + (y - 1960) * 17,
      K: any = 320 / 1.6e6,
      G: any = 470;
    const years: any = [],
      decades: any = [];
    for (let y: any = 1960; y <= 2023; y++)
      (y % 10 === 0 ? decades : years).push({
        x: X(y).toFixed(1),
        s: String(y),
      });
    const ticks: any = [
      [0.5e6, '0,5 Mt'],
      [1e6, '1,0 Mt'],
      [1.5e6, '1,5 Mt'],
    ].flatMap(([v, s]: any): any => [
      {
        y: (G - v * K).toFixed(1),
        ty: (G - v * K + 4).toFixed(1),
        s,
      },
      ...(v <= 1e6
        ? [
            {
              y: (G + 3 + v * K).toFixed(1),
              ty: (G + 3 + v * K + 4).toFixed(1),
              s,
            },
          ]
        : []),
    ]);
    const aq: any = A.ser.aq
      .filter((d: any): any => d[1] != null)
      .map(([y, v]: any): any => {
        const h: any = Math.max(0.6, v * K);
        return {
          x: (X(y) - 5.5).toFixed(1),
          y: (G - h).toFixed(1),
          h: h.toFixed(1),
        };
      });
    const sal: any = A.ser.sal.map(([y, v]: any): any => ({
      x: (X(y) - 5.5).toFixed(1),
      h: (v * K).toFixed(1),
    }));
    const isa: any = [],
      isaLab: any = [];
    A.ser.isa.forEach(([y, v]: any): any => {
      for (let k: any = 0; k < v; k++)
        isa.push({
          x: X(y).toFixed(1),
          y: (904 - k * 3.6).toFixed(1),
        });
      if (v > 0)
        isaLab.push({
          x: X(y).toFixed(1),
          y: (896 - (v - 1) * 3.6 - 6).toFixed(1),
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
      nullX: (X(2023) - 5.5).toFixed(1),
      nullTx: X(2023).toFixed(1),
      brX0: (X(2007) - 6).toFixed(1),
      brX1: (X(2013) + 6).toFixed(1),
      maxX: (X(2022) - 10).toFixed(1),
      maxY: (G - A.meta.aqLast[1] * K - 8).toFixed(1),
      salX: (X(2012) - 10).toFixed(1),
      salY: (473 + A.meta.salmonMax[1] * K + 4).toFixed(1),
    };
  }
}
export function calculate(data: LaminaData, props: ReferenceProps) {
  return new Component(data, props).renderVals();
}
