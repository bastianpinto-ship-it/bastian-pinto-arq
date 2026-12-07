import type { ReactNode } from 'react';
import type { Format } from './routing';
export const sheetTitles = [
  'Leer la huella',
  'Cuatro escalas, cuatro unidades',
  'La huella declarada',
  'Los canales de Aysén',
  'Tiempo productivo',
  'Imaginar la regeneración',
];
export function Sheet({
  id,
  format,
  children,
  caption,
}: {
  id: number;
  format: Format;
  children?: ReactNode;
  caption?: ReactNode;
}) {
  const [w, h] = format === 'h' ? [1600, 1000] : [1080, 1440];
  return (
    <section
      className="sheet-wrap"
      data-sheet={String(id).padStart(2, '0')}
      data-format={format}
      aria-label={'Lámina ' + String(id).padStart(2, '0') + ' · ' + sheetTitles[id]}
    >
      <svg
        className="sheet-svg"
        xmlns="http://www.w3.org/2000/svg"
        viewBox={'0 0 ' + w + ' ' + h}
        role="img"
        aria-label={sheetTitles[id]}
      >
        <title>{sheetTitles[id]}</title>
        {children ?? (
          <>
            <rect width={w} height={h} fill="var(--paper)" />
            <path
              d={'M50 80V50H80 M' + (w - 80) + ' 50H' + (w - 50) + 'V80'}
              fill="none"
              stroke="var(--hair)"
            />
            <text x={70} y={130} fontFamily="var(--mono)" fontSize={20} fill="var(--violet)">
              CHILE ENVIRONMENTAL ATLAS · {String(id).padStart(2, '0')}
            </text>
            <text x={70} y={240} fontFamily="var(--sans)" fontWeight={300} fontSize={64}>
              {sheetTitles[id]}
            </text>
            <text x={70} y={310} fontFamily="var(--mono)" fontSize={18} fill="var(--muted)">
              Marco de lámina preparado · dibujo en fase de implementación
            </text>
          </>
        )}
      </svg>
      <div className="sheet-meta">
        <span>
          {String(id).padStart(2, '0')} · {sheetTitles[id]} ·{' '}
          {format === 'h' ? '1600 × 1000' : '1080 × 1440'}
        </span>
        {id === 0 ? (
          <a href="#/explorar/Metodolog%C3%ADa">Método y límites</a>
        ) : (
          <a href="#/explorar">Explorar los datos</a>
        )}
      </div>
      {caption && <p className="sheet-caveat">{caption}</p>}
    </section>
  );
}
