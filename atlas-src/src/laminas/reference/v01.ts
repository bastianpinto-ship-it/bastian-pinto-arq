// Port fiel de renderVals/drawVals del diseño aprobado. La frontera dinámica está aislada aquí.
// Las entradas se validan y tipan en data.ts y en los tests de agregación.
import { ReferenceLogic, type ReferenceProps } from '../ReferenceLogic.ts';
import type { LaminaData } from '../data';
class Component extends ReferenceLogic {
  renderVals(): any {
    const A: any = this.visualData || {
      nat: [],
      south: [],
      ays: [],
      chl: [],
    };
    const POLY: any = this.data.chacabuco.map((p: any): any => p.ring);
    const rad: any = Math.PI / 180;
    const mk: any = (o: any): any => {
      const c: any = Math.cos(((o.la0 + o.la1) / 2) * rad);
      if (o.h) {
        o.s = o.h / (o.la0 - o.la1);
        o.sx = o.s * c;
        o.w = (o.lo1 - o.lo0) * o.sx;
      } else {
        o.sx = o.w / (o.lo1 - o.lo0);
        o.s = o.sx / c;
        o.h = (o.la0 - o.la1) * o.s;
      }
      o.p = (la: any, lo: any): any => [o.x + (lo - o.lo0) * o.sx, o.y + (o.la0 - la) * o.s];
      return o;
    };
    const P1: any = mk({
      la0: -17,
      la1: -56,
      lo0: -77,
      lo1: -65,
      x: 0,
      y: 3,
      h: 874,
    });
    const P2: any = mk({
      la0: -39,
      la1: -55.6,
      lo0: -77,
      lo1: -67,
      x: 263,
      y: 3,
      h: 874,
    });
    const P3: any = mk({
      la0: -43.75,
      la1: -46.4,
      lo0: -74.75,
      lo1: -72.55,
      x: 666,
      y: 3,
      w: 280,
    });
    const P4: any = mk({
      la0: -45.3,
      la1: -45.54,
      lo0: -72.96,
      lo1: -72.68,
      x: 666,
      y: 520,
      w: 294,
    });
    const F: any = [P1, P2, P3, P4];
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
    const col: any = {
      M: '#4433B8',
      D: '#1E1C24',
      P: '#D9513C',
    };
    const m1: any = A.nat.map(([i, j, c]: any): any =>
      sqr(P1, j * 0.25, i * 0.25, 0.25 * P1.s * (0.3 + 0.7 * Math.min(1, Math.sqrt(c / 300)))),
    );
    let s2: any = 0,
      s3: any = 0,
      s4: any = 0;
    const m2: any = A.south.map(([i, j, c, t]: any): any => {
      s2 += c;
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
    const m3: any = A.ays.map(([lo, la, t, c]: any): any => {
      s3 += c;
      const q: any = P3.p(la, lo);
      return t === 'M'
        ? {
            x: n(q[0]),
            y: n(q[1]),
            r: n(1.2 + 0.9 * Math.sqrt(c)),
            fill: 'none',
            stroke: '#4433B8',
          }
        : {
            x: n(q[0]),
            y: n(q[1]),
            r: '2.6',
            fill: col[t],
            stroke: 'none',
          };
    });
    const m4p: any = POLY.map((r: any): any => ({
      pts: ring(P4, r),
    }));
    const m4r: any = A.ays
      .filter(([lo, la]: any): any => lo >= P4.lo0 && lo <= P4.lo1 && la <= P4.la0 && la >= P4.la1)
      .map(([lo, la, t, c]: any): any => {
        s4 += c;
        const q: any = P4.p(la, lo);
        return {
          x: n(q[0]),
          y: n(q[1]),
          r: n(3 + 1.4 * Math.sqrt(c)),
        };
      });
    const ticks: any = F.flatMap((P: any): any => {
      const x0: any = P.x,
        y0: any = P.y,
        x1: any = P.x + P.w,
        y1: any = P.y + P.h,
        L: any = 12;
      return [
        'M' + n(x0) + ',' + n(y0 + L) + ' V' + n(y0) + ' H' + n(x0 + L),
        'M' + n(x1 - L) + ',' + n(y0) + ' H' + n(x1) + ' V' + n(y0 + L),
        'M' + n(x0) + ',' + n(y1 - L) + ' V' + n(y1) + ' H' + n(x0 + L),
        'M' + n(x1 - L) + ',' + n(y1) + ' H' + n(x1) + ' V' + n(y1 - L),
      ];
    });
    const win: any = (P: any, N: any): any => {
      const a: any = P.p(N.la0, N.lo0),
        b: any = P.p(N.la1, N.lo1);
      return {
        a,
        b,
      };
    };
    const wins: any = [],
      links: any = [];
    const fac: any = (P: any, N: any): any => '×' + (N.s / P.s).toFixed(1).replace('.', ',');
    [
      [P1, P2],
      [P2, P3],
    ].forEach(([P, N]: any): any => {
      const { a, b }: any = win(P, N);
      wins.push({
        x: n(a[0]),
        y: n(a[1]),
        w: n(Math.max(3, b[0] - a[0])),
        h: n(Math.max(3, b[1] - a[1])),
      });
      const sx: any = Math.max(a[0] + 3, b[0]),
        sy: any = (a[1] + b[1]) / 2,
        xm: any = (P.x + P.w + N.x) / 2,
        ty: any = N.y + 92,
        r: any = 10;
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
          n(sy - r) +
          ' V' +
          n(ty + r) +
          ' Q' +
          n(xm) +
          ',' +
          n(ty) +
          ' ' +
          n(xm + r) +
          ',' +
          n(ty) +
          ' H' +
          n(N.x + 40),
        ex: n(N.x + 40),
        ey: n(ty),
        bx: n(xm - 24),
        by: n((sy + ty) / 2 - 15),
        tx: n(xm),
        ty: n((sy + ty) / 2 + 1),
        s: fac(P, N),
      });
    });
    {
      const { a, b }: any = win(P3, P4);
      wins.push({
        x: n(a[0]),
        y: n(a[1]),
        w: n(Math.max(3, b[0] - a[0])),
        h: n(Math.max(3, b[1] - a[1])),
      });
      const cx: any = (a[0] + b[0]) / 2,
        ym: any = 500,
        ex: any = P4.x + 210,
        ey: any = P4.y + 80,
        r: any = 10;
      links.push({
        d:
          'M' +
          n(cx) +
          ',' +
          n(b[1]) +
          ' V' +
          n(ym - r) +
          ' Q' +
          n(cx) +
          ',' +
          n(ym) +
          ' ' +
          n(cx - r) +
          ',' +
          n(ym) +
          ' H' +
          n(ex + r) +
          ' Q' +
          n(ex) +
          ',' +
          n(ym) +
          ' ' +
          n(ex) +
          ',' +
          n(ym + r) +
          ' V' +
          n(ey),
        ex: n(ex),
        ey: n(ey),
        bx: n((cx + ex) / 2 - 24),
        by: n(ym - 11),
        tx: n((cx + ex) / 2),
        ty: n(ym + 5),
        s: fac(P3, P4),
      });
    }
    const fmt: any = (v: any): any => v.toLocaleString('es-CL');
    const hd: any = (P: any, nn: any, u: any, c: any): any => ({
      x: n(P.x + 12),
      y1: n(P.y + 28),
      y2: n(P.y + 50),
      y3: n(P.y + 70),
      n: nn,
      u,
      c,
    });
    const heads: any = [
      hd(P1, '01 · PAÍS', 'celda 0,25°', A.meta.records.toLocaleString('es-CL') + ' decl.'),
      hd(P2, '02 · SUR', 'celda 0,1°', fmt(s2) + ' reg. acuícolas'),
      hd(P3, '03 · AYSÉN', 'punto 0,01°', fmt(s3) + ' reg.'),
      hd(P4, '04 · CHACABUCO', 'polígono', POLY.length + ' polígonos'),
    ];
    const lab: any = (la: any, lo: any, dx: any, dy: any, s: any, anchor: any): any => {
      const q: any = P4.p(la, lo),
        len: any = s.length * 9.6 + 6,
        e: any = anchor === 'end';
      return {
        x: n(q[0]),
        y: n(q[1]),
        lx: n(q[0] + dx),
        ly: n(q[1] + dy),
        hx2: n(q[0] + dx + (e ? -len : len)),
        tx: n(q[0] + dx + (e ? -2 : 2)),
        ty: n(q[1] + dy - 5),
        s,
        anchor,
      };
    };
    const labels4: any = [
      lab(-45.3936, -72.8642, 20, 46, '57,75*', 'start'),
      lab(-45.4123, -72.8831, -10, 60, '42,56*', 'end'),
      lab(-45.465, -72.82, -20, 64, 'Pto. Chacabuco', 'end'),
    ];
    return {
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
      m4p,
      m4r,
      ticks,
      wins,
      links,
      heads,
      labels4,
    };
  }
}
export function calculate(data: LaminaData, props: ReferenceProps) {
  return new Component(data, props).renderVals();
}
