// Port fiel de renderVals/drawVals del diseño aprobado. La frontera dinámica está aislada aquí.
// Las entradas se validan y tipan en data.ts y en los tests de agregación.
import { ReferenceLogic, type ReferenceProps } from '../ReferenceLogic.ts';
import type { LaminaData } from '../data';
class Component extends ReferenceLogic {
  renderVals(): any {
    return {
      items: [
        {
          k: '01',
          n: 'Cuatro escalas, cuatro unidades',
          u: 'celda · punto · polígono',
        },
        {
          k: '02',
          n: 'La huella declarada',
          u: 'Chile · 2020',
        },
        {
          k: '03',
          n: 'Los canales de Aysén',
          u: 'planta',
        },
        {
          k: '04',
          n: 'Tiempo productivo',
          u: '1960–2023',
        },
        {
          k: '05',
          n: 'Imaginar la regeneración',
          u: 'escenario IMTA',
        },
      ],
    };
  }
}
export function calculate(data: LaminaData, props: ReferenceProps) {
  return new Component(data, props).renderVals();
}
