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
    const S: any = [
      ['Residuos_Ind · 2020', '23.971 declaraciones · 6.917 códigos VU', [0, 1, 2]],
      ['Polígonos · Aysén', '349 polígonos · CRS 32718 inferido', [0, 2]],
      ['Listado ACS', '1.344 concesiones · sin coordenadas', [2]],
      ['Data · acuicultura total', '1960–2022 · toneladas', [3]],
      ['Hoja1 · Virus ISA', 'salmón rotulado y brotes · 2000–2023', [3, 4]],
      ['Factores IMTA', 'MO 1,4 · N 0,0565 · P 0,0085 t/t', [4]],
    ];
    const L: any = [
      ['01', 'Cuatro escalas, cuatro unidades', 'celda → punto → polígono'],
      ['02', 'La huella declarada', 'sección longitudinal de Chile'],
      ['03', 'Los canales de Aysén', 'planta y diagramas de apoyo'],
      ['04', 'Tiempo productivo', 'sección temporal 1960–2023'],
      ['05', 'Imaginar la regeneración', 'balance MO · N · P por escenario'],
    ];
    const sy: any = (i: any): any => 352 + i * 46,
      ly: any = (j: any): any => 360 + j * 54;
    const sources: any = S.map(([n, m]: any, i: any): any => ({
      n,
      m,
      y: sy(i),
      ty: sy(i) - 6,
      my: sy(i) + 15,
    }));
    const plates: any = L.map(([k, n, m]: any, j: any): any => ({
      k,
      n,
      m,
      y: ly(j),
      ty: ly(j) - 6,
      my: ly(j) + 15,
    }));
    const links: any = [];
    S.forEach(([, , to]: any, i: any): any =>
      to.forEach((j: any): any => {
        const a: any = sy(i),
          b: any = ly(j);
        links.push('M360,' + a + ' C610,' + a + ' 610,' + b + ' 860,' + b);
      }),
    );
    const steps: any = [
      [
        '01',
        'AUDITAR',
        '19 hojas leídas íntegras',
        '1.062.459 celdas cotejadas',
        '0 discrepancias Excel–CSV',
        'original intacto · SHA-256',
      ],
      [
        '02',
        'PROTEGER',
        'sin RUT, titulares ni',
        'razones sociales',
        'recuentos, no toneladas:',
        'cantidades sin validar',
      ],
      [
        '03',
        'LOCALIZAR',
        'CRS 3857 y 32718 inferidos',
        'ACS sin coordenadas:',
        'no se inventan puntos',
        'polígonos sin vincular',
      ],
      [
        '04',
        'LEER POR ESCALAS',
        'país → sur → Aysén → bahía',
        'celda → punto → polígono',
        'cada escala declara',
        'su unidad y su límite',
      ],
    ].map(([k, t, a, b, c, d]: any, i: any): any => {
      const x: any = 40 + i * 296;
      return {
        k,
        t,
        a,
        b,
        c,
        d,
        x,
        tx: x + 46,
        x2: x + 266,
      };
    });
    return {
      sources,
      plates,
      links,
      steps,
    };
  }
}
export function calculate(data: LaminaData, props: ReferenceProps) {
  return new Component(data, props).renderVals();
}
