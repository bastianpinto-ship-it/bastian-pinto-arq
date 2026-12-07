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
      south: [],
      ays: [],
      chl: [],
    };
    const POLY: any = this.data.chacabuco.map((p: any): any => [p.surface, p.ring]);
    const F: any = [
      {
        la0: -17,
        la1: -56,
        lo0: -77,
        lo1: -65,
        h: 700,
      },
      {
        la0: -39,
        la1: -55.6,
        lo0: -77,
        lo1: -67,
        h: 520,
      },
      {
        la0: -43.75,
        la1: -46.4,
        lo0: -74.75,
        lo1: -72.55,
        h: 480,
      },
      {
        la0: -45.3,
        la1: -45.54,
        lo0: -72.96,
        lo1: -72.68,
        h: 460,
      },
    ];
    let cx: any = 40;
    F.forEach((P: any): any => {
      P.s = P.h / (P.la0 - P.la1);
      P.sx = P.s * Math.cos((((P.la0 + P.la1) / 2) * Math.PI) / 180);
      P.w = (P.lo1 - P.lo0) * P.sx;
      P.x = cx;
      P.y = 780 - P.h;
      cx += P.w + 40;
      P.p = (la: any, lo: any): any => [P.x + (lo - P.lo0) * P.sx, P.y + (P.la0 - la) * P.s];
    });
    const n: any = (v: any): any => v.toFixed(1);
    const fr: any = (P: any): any => ({
      x: n(P.x),
      y: n(P.y),
      w: n(P.w),
      h: n(P.h),
      vb: n(P.x) + ' ' + n(P.y) + ' ' + n(P.w) + ' ' + n(P.h),
    });
    const ring: any = (P: any, r: any): any =>
      r
        .map(([lo, la]: any): any => {
          const q: any = P.p(la, lo);
          return n(q[0]) + ',' + n(q[1]);
        })
        .join(' ');
    const sqr: any = (P: any, la: any, lo: any, s: any, extra: any): any => {
      const q: any = P.p(la, lo);
      return Object.assign(
        {
          x: n(q[0] - s / 2),
          y: n(q[1] - s / 2),
          s: n(s),
        },
        extra || {},
      );
    };
    const [P1, P2, P3, P4]: any = F;
    const m1: any = A.nat.map(([i, j, c]: any): any =>
      sqr(P1, j * 0.25, i * 0.25, 0.25 * P1.s * (0.3 + 0.7 * Math.min(1, Math.sqrt(c / 300)))),
    );
    const col: any = {
      M: '#4433B8',
      D: '#1E1C24',
      P: '#D9513C',
    };
    let sum2: any = 0;
    const m2: any = A.south.map(([i, j, c, t]: any): any => {
      sum2 += c;
      return sqr(
        P2,
        j * 0.1,
        i * 0.1,
        0.1 * P2.s * (0.45 + 0.55 * Math.min(1, Math.sqrt(c / 40))),
        {
          fill: col[t],
        },
      );
    });
    let sum3: any = 0;
    const m3: any = A.ays.map(([lo, la, t, c]: any): any => {
      sum3 += c;
      const q: any = P3.p(la, lo);
      return t === 'M'
        ? {
            x: n(q[0]),
            y: n(q[1]),
            r: n(1 + 0.9 * Math.sqrt(c)),
            fill: 'none',
            stroke: '#4433B8',
          }
        : {
            x: n(q[0]),
            y: n(q[1]),
            r: '2.4',
            fill: col[t],
            stroke: 'none',
          };
    });
    const g3: any = [];
    [-44, -44.5, -45, -45.5, -46].forEach((la: any): any => {
      const a: any = P3.p(la, P3.lo0),
        b: any = P3.p(la, P3.lo1);
      g3.push({
        x1: n(a[0]),
        y1: n(a[1]),
        x2: n(b[0]),
        y2: n(b[1]),
      });
    });
    [-74.5, -74, -73.5, -73].forEach((lo: any): any => {
      const a: any = P3.p(P3.la0, lo),
        b: any = P3.p(P3.la1, lo);
      g3.push({
        x1: n(a[0]),
        y1: n(a[1]),
        x2: n(b[0]),
        y2: n(b[1]),
      });
    });
    const g4: any = [];
    [-45.35, -45.4, -45.45, -45.5].forEach((la: any): any => {
      const a: any = P4.p(la, P4.lo0),
        b: any = P4.p(la, P4.lo1);
      g4.push({
        x1: n(a[0]),
        y1: n(a[1]),
        x2: n(b[0]),
        y2: n(b[1]),
      });
    });
    [-72.9, -72.85, -72.8, -72.75, -72.7].forEach((lo: any): any => {
      const a: any = P4.p(P4.la0, lo),
        b: any = P4.p(P4.la1, lo);
      g4.push({
        x1: n(a[0]),
        y1: n(a[1]),
        x2: n(b[0]),
        y2: n(b[1]),
      });
    });
    const m4p: any = POLY.map(([a, r]: any): any => ({
      pts: ring(P4, r),
    }));
    let sum4: any = 0;
    const m4r: any = A.ays
      .filter(([lo, la]: any): any => lo >= P4.lo0 && lo <= P4.lo1 && la <= P4.la0 && la >= P4.la1)
      .map(([lo, la, t, c]: any): any => {
        sum4 += c;
        const q: any = P4.p(la, lo);
        return {
          x: n(q[0]),
          y: n(q[1]),
          r: n(3 + 1.6 * Math.sqrt(c)),
        };
      });
    const wins: any = [],
      links: any = [],
      zl: any = [];
    for (let k: any = 0; k < 3; k++) {
      const P: any = F[k],
        N: any = F[k + 1],
        a: any = P.p(N.la0, N.lo0),
        b: any = P.p(N.la1, N.lo1);
      wins.push({
        x: n(a[0]),
        y: n(a[1]),
        w: n(Math.max(3, b[0] - a[0])),
        h: n(Math.max(3, b[1] - a[1])),
      });
      const sx: any = Math.max(a[0] + 3, b[0]),
        sy: any = (a[1] + b[1]) / 2,
        xm: any = P.x + P.w + 20,
        ty: any = N.y + 26,
        r: any = 8,
        dir: any = ty > sy ? 1 : -1;
      links.push({
        d:
          'M' +
          n(sx) +
          ',' +
          n(sy) +
          ' H' +
          n(xm - r) +
          ' Q' +
          n(xm) +
          ',' +
          n(sy) +
          ' ' +
          n(xm) +
          ',' +
          n(sy + dir * r) +
          ' V' +
          n(ty - dir * r) +
          ' Q' +
          n(xm) +
          ',' +
          n(ty) +
          ' ' +
          n(xm + r) +
          ',' +
          n(ty) +
          ' H' +
          n(N.x + 64),
      });
      zl.push({
        x: n(N.x + 8),
        y: n(ty - 6),
        ex: n(N.x + 64),
        ey: n(ty),
        s: '× ' + (N.s / P.s).toFixed(1).replace('.', ','),
      });
    }
    const guides: any = [
      ...F.flatMap((P: any): any => [P.x, P.x + P.w]).map((x: any): any => ({
        x1: n(x),
        y1: '24',
        x2: n(x),
        y2: '920',
      })),
      {
        x1: '24',
        y1: '780',
        x2: '1220',
        y2: '780',
      },
      {
        x1: '24',
        y1: '200',
        x2: '1220',
        y2: '200',
      },
    ];
    const ticks: any = F.flatMap((P: any): any => {
      const x0: any = P.x,
        y0: any = P.y,
        x1: any = P.x + P.w,
        y1: any = P.y + P.h,
        L: any = 10;
      return [
        'M' + n(x0) + ',' + n(y0 + L) + ' V' + n(y0) + ' H' + n(x0 + L),
        'M' + n(x1 - L) + ',' + n(y0) + ' H' + n(x1) + ' V' + n(y0 + L),
        'M' + n(x0) + ',' + n(y1 - L) + ' V' + n(y1) + ' H' + n(x0 + L),
        'M' + n(x1 - L) + ',' + n(y1) + ' H' + n(x1) + ' V' + n(y1 - L),
      ];
    });
    const lab: any = (la: any, lo: any, dx: any, dy: any, s: any, anchor: any): any => {
      const q: any = P4.p(la, lo),
        len: any = s.length * 6.8 + 6,
        e: any = anchor === 'end';
      return {
        x: n(q[0]),
        y: n(q[1]),
        lx: n(q[0] + dx),
        ly: n(q[1] + dy),
        hx2: n(q[0] + dx + (e ? -len : len)),
        tx: n(q[0] + dx + (e ? -2 : 2)),
        ty: n(q[1] + dy - 4),
        s,
        anchor,
      };
    };
    const labels4: any = [
      lab(-45.3936, -72.8642, 40, -40, '57,75*', 'start'),
      lab(-45.4123, -72.8831, -30, -36, '42,56*', 'end'),
      lab(-45.3801, -72.8113, 30, -24, '28,73*', 'start'),
      lab(-45.465, -72.82, 30, 60, 'Pto. Chacabuco', 'start'),
      lab(-45.403, -72.695, -20, 70, 'Pto. Aysén', 'end'),
    ];
    const fmt: any = (v: any): any => v.toLocaleString('es-CL');
    const kmBar: any = (P: any, km: any): any => n((km / 111.32) * P.s);
    const heads: any = [
      {
        x: n(P1.x),
        y1: n(P1.y - 30),
        y2: n(P1.y - 14),
        n: '01 · PAÍS',
        e: '17°–56° S',
        unit: 'CELDA 0,25°',
        count: A.meta.records.toLocaleString('es-CL') + ' declaraciones',
        bar: kmBar(P1, 500),
        km: '500 km',
      },
      {
        x: n(P2.x),
        y1: n(P2.y - 30),
        y2: n(P2.y - 14),
        n: '02 · SUR',
        e: '39°–55,6° S',
        unit: 'CELDA 0,1°',
        count: fmt(sum2) + ' reg. acuícolas',
        bar: kmBar(P2, 200),
        km: '200 km',
      },
      {
        x: n(P3.x),
        y1: n(P3.y - 30),
        y2: n(P3.y - 14),
        n: '03 · AYSÉN',
        e: 'canales y archipiélago',
        unit: 'PUNTO 0,01°',
        count: fmt(sum3) + ' reg. acuícolas',
        bar: kmBar(P3, 50),
        km: '50 km',
      },
      {
        x: n(P4.x),
        y1: n(P4.y - 30),
        y2: n(P4.y - 14),
        n: '04 · PTO. CHACABUCO',
        e: 'fiordo de Aysén',
        unit: 'POLÍGONO',
        count: POLY.length + ' polígonos · ' + sum4 + ' reg.',
        bar: kmBar(P4, 5),
        km: '5 km',
      },
    ];
    heads.forEach((h: any, k: any): any => {
      const P: any = F[k];
      h.y1 = n(P.y - 30);
      h.hy = n(P.y - 24);
      h.y2 = n(P.y - 10);
      h.hx2 = n(P.x + P.w);
    });
    return {
      guides,
      ticks,
      zl,
      frames: F.map(fr),
      f1: fr(P1),
      f2: fr(P2),
      f3: fr(P3),
      f4: fr(P4),
      chl1: A.chl.map((r: any): any => ring(P1, r)),
      chl2: A.chl.map((r: any): any => ring(P2, r)),
      m1,
      m2,
      m3,
      g3,
      g4,
      m4p,
      m4r,
      wins,
      links,
      labels4,
      heads,
    };
  }
}
export function calculate(data: LaminaData, props: ReferenceProps) {
  return new Component(data, props).renderVals();
}
