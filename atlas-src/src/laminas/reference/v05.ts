// Port fiel de renderVals/drawVals del diseño aprobado. La frontera dinámica está aislada aquí.
// Las entradas se validan y tipan en data.ts y en los tests de agregación.
import { ReferenceLogic, type ReferenceProps } from '../ReferenceLogic.ts';
import type { LaminaData } from '../data';
class Component extends ReferenceLogic {
  renderVals(): any {
    const cl: any = (v: any): any => Math.max(0, Math.min(100, Number(v)));
    const capMO: any = cl(this.props.capMO ?? 30),
      capN: any = cl(this.props.capN ?? 30),
      capP: any = cl(this.props.capP ?? 30);
    const P: any = this.data.meta.imtaProduction,
      fmt: any = (v: any): any => Math.round(v).toLocaleString('es-CL');
    const hatch: any = [];
    for (let x: any = 424; x <= 952; x += 9)
      hatch.push({
        x1: x,
        x2: Math.min(960, x + 12),
      });
    const fronds: any = [];
    for (let x: any = 430; x <= 950; x += 22) fronds.push('M' + x + ',100 q-6,12 0,24 q6,12 0,24');
    const ropes: any = [820, 860, 900, 940];
    const mussels: any = [];
    ropes.forEach((x: any): any => {
      for (let y: any = 160; y <= 330; y += 26)
        mussels.push({
          x,
          y,
        });
    });
    const net: any = [];
    for (let x: any = 464; x < 680; x += 24)
      net.push({
        x1: x,
        y1: 190,
        x2: x,
        y2: 340,
      });
    for (let y: any = 214; y < 340; y += 24)
      net.push({
        x1: 440,
        y1: y,
        x2: 680,
        y2: y,
      });
    const bed: any = [];
    for (let x: any = 284; x <= 946; x += 12)
      bed.push({
        x1: x,
        x2: x + 14,
      });
    const W: any = 26,
      wc: any = (c: any): any => Math.max(0.6, (W * c) / 100).toFixed(1),
      wr: any = (c: any): any => Math.max(0.6, (W * (100 - c)) / 100).toFixed(1);
    const flows: any = [
      {
        d: 'M480,190 V104',
        c: '#4433B8',
        w: wc(capN),
      },
      {
        d: 'M512,190 V150 H960',
        c: '#1E1C24',
        w: wr(capN),
      },
      {
        d: 'M570,190 V104',
        c: '#4433B8',
        w: wc(capP),
      },
      {
        d: 'M680,215 H960',
        c: '#1E1C24',
        w: wr(capP),
      },
      {
        d: 'M680,290 H820',
        c: '#4433B8',
        w: wc(capMO),
      },
      {
        d: 'M560,340 V410',
        c: '#1E1C24',
        w: wr(capMO),
      },
    ];
    const flowLab: any = [
      {
        x: 474,
        y: 180,
        s: 'N ' + capN + '%',
        c: '#4433B8',
        a: 'end',
      },
      {
        x: 582,
        y: 180,
        s: 'P ' + capP + '%',
        c: '#4433B8',
        a: 'start',
      },
      {
        x: 956,
        y: 134,
        s: 'N residual →',
        c: '#1E1C24',
        a: 'end',
      },
      {
        x: 956,
        y: 198,
        s: 'P residual →',
        c: '#1E1C24',
        a: 'end',
      },
      {
        x: 690,
        y: 276,
        s: 'MO ' + capMO + '%',
        c: '#4433B8',
        a: 'start',
      },
      {
        x: 580,
        y: 392,
        s: 'MO residual ↓',
        c: '#1E1C24',
        a: 'start',
      },
    ];
    const defs: any = [
      ['MATERIA ORGÁNICA', 1.4, 10000, capMO],
      ['NITRÓGENO', 0.0565, 500, capN],
      ['FÓSFORO', 0.0085, 100, capP],
    ];
    const squares: any = [],
      subs: any = [];
    defs.forEach(([name, fac, unit, cap]: any, k: any): any => {
      const x0: any = k * 330,
        base: any = P * fac,
        cnt: any = Math.round(base / unit),
        nc: any = Math.round((cnt * cap) / 100);
      for (let i: any = 0; i < cnt; i++) {
        const c: any = i < nc;
        squares.push({
          x: x0 + (i % 10) * 17,
          y: 588 + Math.floor(i / 10) * 17,
          fill: c ? '#4433B8' : 'none',
          sw: c ? 0 : 0.8,
        });
      }
      const bottom: any = 588 + Math.ceil(cnt / 10) * 17;
      subs.push({
        x: x0,
        name,
        base: fmt(base) + ' t',
        unit: unit.toLocaleString('es-CL'),
        cap: fmt((base * cap) / 100),
        res: fmt(base - (base * cap) / 100),
        ty1: bottom + 22,
        ty2: bottom + 44,
      });
    });
    return {
      hatch,
      fronds,
      ropes,
      mussels,
      net,
      bed,
      flows,
      flowLab,
      squares,
      subs,
      capMO,
      capN,
      capP,
    };
  }
}
export function calculate(data: LaminaData, props: ReferenceProps) {
  return new Component(data, props).renderVals();
}
