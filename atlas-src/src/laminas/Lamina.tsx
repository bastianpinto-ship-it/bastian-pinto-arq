import { useState } from 'react';
import { Sheet } from './Sheet';
import type { Format } from './routing';
import type { LaminaData } from './data';
import { drawH as indiceH, drawV as indiceV } from './L00Indice';
import { drawH as escalasH, drawV as escalasV } from './L01Escalas';
import { drawH as chileH, drawV as chileV } from './L02Chile';
import { drawH as aysenH, drawV as aysenV } from './L03Aysen';
import { drawH as tiempoH, drawV as tiempoV } from './L04Tiempo';
import { drawH as imtaH, drawV as imtaV } from './L05Imta';
const drawings = [
  [indiceH, indiceV],
  [escalasH, escalasV],
  [chileH, chileV],
  [aysenH, aysenV],
  [tiempoH, tiempoV],
  [imtaH, imtaV],
];
export function Lamina({ id, format, data }: { id: number; format: Format; data: LaminaData }) {
  const [captures, setCaptures] = useState({ capMO: 30, capN: 30, capP: 30 });
  const draw = drawings[id][format === 'h' ? 0 : 1];
  const f = (n: number) => n.toLocaleString('es-CL');
  const note =
    id === 0
      ? 'Pregunta de investigación provisional; programa y universidad pendientes de confirmación.'
      : id === 1
        ? 'Marcos dibujados: sur ' +
          f(data.meta.southVisible) +
          ' de ' +
          f(data.meta.aquaculture) +
          ' registros; Aysén ' +
          f(data.meta.aysenVisible) +
          ' de ' +
          f(data.meta.aysenAquaculture) +
          '. Los registros fuera de marco se conservan. * SUPERFICIE original, unidad sin reconciliar; CRS inferidos.'
        : id === 2
          ? 'Celda = 0,25°. Cinco celdas con operación dominante sin dato se muestran vacías con contorno segmentado. Glifos y perfil suman ' +
            f(data.meta.records) +
            ' registros, no toneladas.'
          : id === 3
            ? 'Marco geográfico: ' +
              f(data.meta.aysenVisible) +
              ' registros visibles de ' +
              f(data.meta.aysenAquaculture) +
              ' acuícolas regionales; ' +
              data.meta.aysenOutside +
              ' quedan fuera. * SUPERFICIE original, unidad sin reconciliar frente a D3 ' +
              f(data.meta.surfaceD3) +
              ' ha. ACS es una matriz sin coordenadas: el último punto se atenúa según su fracción. Los lugares son referencias orientativas.'
            : id === 4
              ? 'Series transcritas, sin certificación externa. Acuicultura total y salmón rotulado no son equivalentes. 2023 total = sin dato; ' +
                data.meta.isaTotal +
                ' brotes según el archivo, sin duplicar Afectados.'
              : 'Esquema sin escala; pendiente de sustituir por la planta y el corte del pontón de la tesis. Capturas hipotéticas independientes; no representan eficacia medida ni un dimensionamiento. Las grillas redondean a unidades gráficas y las cifras a toneladas enteras.';
  return (
    <>
      <Sheet id={id} format={format} caption={note}>
        <foreignObject width={format === 'h' ? 1600 : 1080} height={format === 'h' ? 1000 : 1440}>
          {draw(data, captures)}
        </foreignObject>
      </Sheet>
      {id === 5 && (
        <div className="imta-controls" aria-label="Capturas hipotéticas IMTA">
          {(
            [
              ['capMO', 'MO'],
              ['capN', 'N'],
              ['capP', 'P'],
            ] as const
          ).map(([key, name]) => (
            <label key={key}>
              Captura hipotética {name} · <output>{captures[key]} %</output>
              <input
                type="range"
                aria-label={'Captura hipotética ' + name}
                min={0}
                max={100}
                step={1}
                value={captures[key]}
                onChange={(e) => {
                  const value = Number(e.currentTarget.value);
                  if (Number.isFinite(value) && value >= 0 && value <= 100)
                    setCaptures((v) => ({ ...v, [key]: value }));
                }}
              />
            </label>
          ))}
        </div>
      )}
    </>
  );
}
