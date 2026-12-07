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
    const cl: any = (v: any): any => Math.max(0, Math.min(100, Number(v)));
    const capMO: any = cl(this.props.capMO ?? 30),
      capN: any = cl(this.props.capN ?? 30),
      capP: any = cl(this.props.capP ?? 30);
    const P: any = this.data.meta.imtaProduction,
      fmt: any = (n: any): any => Math.round(n).toLocaleString('es-CL');
    const depth: any = [];
    for (let y: any = 260; y < 860; y += 60) depth.push(y);
    const hatch: any = [];
    for (let x: any = 196; x <= 520; x += 8)
      hatch.push({
        x1: x,
        x2: Math.min(520, x + 10),
      });
    const fronds: any = [];
    for (let x: any = 200; x <= 512; x += 16) fronds.push('M' + x + ',232 q-5,10 0,20 q5,10 0,20');
    const ropes: any = [420, 450, 480, 510];
    const mussels: any = [];
    ropes.forEach((x: any): any => {
      for (let y: any = 290; y <= 640; y += 22)
        mussels.push({
          x,
          y,
        });
    });
    const net: any = [];
    for (let x: any = 220; x < 370; x += 20)
      net.push({
        x1: x,
        y1: 520,
        x2: x,
        y2: 720,
      });
    for (let y: any = 540; y < 720; y += 20)
      net.push({
        x1: 200,
        y1: y,
        x2: 370,
        y2: y,
      });
    const bed: any = [];
    for (let x: any = 44; x <= 506; x += 10)
      bed.push({
        x1: x,
        x2: x + 12,
      });
    const W: any = 22,
      wc: any = (c: any): any => Math.max(0.5, (W * c) / 100),
      wr: any = (c: any): any => Math.max(0.5, (W * (100 - c)) / 100);
    const flows: any = [];
    const flowLab: any = [];
    // N: dissolved, rises to the algae line; residual escapes sideways
    flows.push({
      d: 'M244,520 V236',
      c: '#4433B8',
      w: wc(capN).toFixed(1),
    });
    flows.push({
      d: 'M268,520 V300 H520',
      c: '#1E1C24',
      w: wr(capN).toFixed(1),
    });
    flowLab.push({
      x: 232,
      y: 470,
      s: 'N ' + capN + ' %',
      c: '#4433B8',
      a: 'end',
    });
    flowLab.push({
      x: 516,
      y: 290,
      s: 'N residual →',
      c: '#1E1C24',
      a: 'end',
    });
    // P: same logic, beside N
    flows.push({
      d: 'M304,520 V236',
      c: '#4433B8',
      w: wc(capP).toFixed(1),
    });
    flows.push({
      d: 'M328,520 V350 H520',
      c: '#1E1C24',
      w: wr(capP).toFixed(1),
    });
    flowLab.push({
      x: 342,
      y: 470,
      s: 'P ' + capP + ' %',
      c: '#4433B8',
      a: 'start',
    });
    flowLab.push({
      x: 516,
      y: 340,
      s: 'P residual →',
      c: '#1E1C24',
      a: 'end',
    });
    // MO: particulate, sideways to the mussel ropes; residual sinks to the bed
    flows.push({
      d: 'M370,600 H420',
      c: '#4433B8',
      w: wc(capMO).toFixed(1),
    });
    flows.push({
      d: 'M285,720 V860',
      c: '#1E1C24',
      w: wr(capMO).toFixed(1),
    });
    flowLab.push({
      x: 380,
      y: 584,
      s: 'MO ' + capMO + ' %',
      c: '#4433B8',
      a: 'start',
    });
    flowLab.push({
      x: 300,
      y: 800,
      s: 'MO residual ↓',
      c: '#1E1C24',
      a: 'start',
    });
    const defs: any = [
      ['MATERIA ORGÁNICA', 1.4, 10000, capMO, '1,4'],
      ['NITRÓGENO', 0.0565, 500, capN, '0,0565'],
      ['FÓSFORO', 0.0085, 100, capP, '0,0085'],
    ];
    const squares: any = [],
      subs: any = [],
      rows: any = [];
    defs.forEach(([name, fac, unit, cap, facS]: any, k: any): any => {
      const x0: any = 570 + k * 220,
        base: any = P * fac,
        n: any = Math.round(base / unit),
        nc: any = Math.round((n * cap) / 100);
      for (let i: any = 0; i < n; i++) {
        const capd: any = i < nc;
        squares.push({
          x: x0 + (i % 10) * 18,
          y: 170 + Math.floor(i / 10) * 18,
          fill: capd ? '#4433B8' : 'none',
          sw: capd ? 0 : 0.8,
        });
      }
      const bottom: any = 170 + Math.ceil(n / 10) * 18;
      subs.push({
        x: x0,
        name,
        base: fmt(base) + ' t',
        factor: facS,
        unit: unit.toLocaleString('es-CL'),
        cap: fmt((base * cap) / 100),
        res: fmt(base - (base * cap) / 100),
        ty1: bottom + 22,
        ty2: bottom + 38,
      });
      const y: any = 584 + k * 40;
      rows.push({
        n: ['MO', 'N', 'P'][k],
        y,
        ty: y + 13,
        w: ((480 * cap) / 100).toFixed(1),
        pct: cap + ' %',
      });
    });
    return {
      depth,
      hatch,
      fronds,
      ropes,
      mussels,
      net,
      bed,
      flows,
      flowLab,
      subs,
      squares,
      rows,
      capMO,
      capN,
      capP,
    };
  }
}
export function calculate(data: LaminaData, props: ReferenceProps) {
  return new Component(data, props).renderVals();
}
