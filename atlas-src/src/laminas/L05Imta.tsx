import { Fragment } from 'react';
import type { LaminaData } from './data';
import { valuesFor, type DesignValue, type ReferenceProps } from './ReferenceLogic';
import { calculate as calcH } from './reference/h05';
import { calculate as calcV } from './reference/v05';
// PENDIENTE: reemplazar el corte genérico por la planta y el corte del pontón de la tesis
export function drawH(data: LaminaData, props: ReferenceProps = {}) {
  const vals = valuesFor(data, props, calcH);
  return (
    <>
      <div
        style={{
          width: vals.rootW,
          height: vals.rootH,
          boxSizing: 'border-box',
          padding: '28px',
          background: '#F3F1EA',
          color: '#1E1C24',
          fontFamily: "'IBM Plex Sans Condensed', sans-serif",
        }}
      >
        <div
          style={{
            width: '100%',
            height: '100%',
            boxSizing: 'border-box',
            border: '1.5px solid #1E1C24',
            display: 'flex',
            flexDirection: vals.dir,
          }}
        >
          <div style={{ flex: '1', minWidth: '0' }}>
            <svg
              width={'1240'}
              height={'940'}
              viewBox={'0 0 1240 940'}
              role={'img'}
              aria-label={
                'Corte esquemático de la columna de agua con flujos de N, P y materia orgánica, y balance separado por sustancia'
              }
            >
              <rect x={'40'} y={'200'} width={'480'} height={'660'} fill={'#EEF0F2'} />
              <g stroke={'#DADDE2'} strokeWidth={'0.6'}>
                {vals.depth.map((d: DesignValue, index: number) => (
                  <Fragment key={index}>
                    <line x1={'40'} y1={d} x2={'520'} y2={d} />
                  </Fragment>
                ))}
              </g>
              <line
                x1={'40'}
                y1={'200'}
                x2={'520'}
                y2={'200'}
                stroke={'#1E1C24'}
                strokeWidth={'1.4'}
              />
              <rect
                x={'190'}
                y={'182'}
                width={'330'}
                height={'18'}
                fill={'#F3F1EA'}
                stroke={'#1E1C24'}
                strokeWidth={'1'}
              />
              <g stroke={'#1E1C24'} strokeWidth={'0.6'}>
                {vals.hatch.map((h: DesignValue, index: number) => (
                  <Fragment key={index}>
                    <line x1={h.x1} y1={'200'} x2={h.x2} y2={'182'} />
                  </Fragment>
                ))}
              </g>
              <line
                x1={'190'}
                y1={'232'}
                x2={'520'}
                y2={'232'}
                stroke={'#4433B8'}
                strokeWidth={'1.2'}
              />
              <g stroke={'#4433B8'} strokeWidth={'1'}>
                {vals.fronds.map((f: DesignValue, index: number) => (
                  <Fragment key={index}>
                    <path d={f} fill={'none'} />
                  </Fragment>
                ))}
              </g>
              <g stroke={'#1E1C24'} strokeWidth={'0.8'}>
                {vals.ropes.map((r: DesignValue, index: number) => (
                  <Fragment key={index}>
                    <line x1={r} y1={'200'} x2={r} y2={'650'} />
                  </Fragment>
                ))}
              </g>
              {vals.mussels.map((m: DesignValue, index: number) => (
                <Fragment key={index}>
                  <ellipse cx={m.x} cy={m.y} rx={'3'} ry={'5'} fill={'#8F86D6'} />
                </Fragment>
              ))}
              <rect
                x={'200'}
                y={'520'}
                width={'170'}
                height={'200'}
                fill={'none'}
                stroke={'#1E1C24'}
                strokeWidth={'1.2'}
              />
              <g stroke={'#9A93B5'} strokeWidth={'0.5'}>
                {vals.net.map((l: DesignValue, index: number) => (
                  <Fragment key={index}>
                    <line x1={l.x1} y1={l.y1} x2={l.x2} y2={l.y2} />
                  </Fragment>
                ))}
              </g>
              <line
                x1={'200'}
                y1={'520'}
                x2={'200'}
                y2={'200'}
                stroke={'#1E1C24'}
                strokeWidth={'0.6'}
                strokeDasharray={'2 3'}
              />
              <line
                x1={'370'}
                y1={'520'}
                x2={'370'}
                y2={'200'}
                stroke={'#1E1C24'}
                strokeWidth={'0.6'}
                strokeDasharray={'2 3'}
              />
              {vals.flows.map((f: DesignValue, index: number) => (
                <Fragment key={index}>
                  <path
                    d={f.d}
                    fill={'none'}
                    stroke={f.c}
                    strokeWidth={f.w}
                    strokeLinecap={'butt'}
                    strokeLinejoin={'miter'}
                  />
                </Fragment>
              ))}
              <line
                x1={'40'}
                y1={'860'}
                x2={'520'}
                y2={'860'}
                stroke={'#1E1C24'}
                strokeWidth={'1.4'}
              />
              <g stroke={'#1E1C24'} strokeWidth={'0.6'}>
                {vals.bed.map((h: DesignValue, index: number) => (
                  <Fragment key={index}>
                    <line x1={h.x1} y1={'860'} x2={h.x2} y2={'878'} />
                  </Fragment>
                ))}
              </g>
              <g fontFamily={'IBM Plex Mono, monospace'} fontSize={'11'}>
                <text x={'40'} y={'52'} fill={'#1E1C24'} letterSpacing={'1.4'}>
                  {'CORTE ESQUEMÁTICO · SIN ESCALA'}
                </text>
                <text x={'40'} y={'68'} fill={'#5E5B66'}>
                  {'reemplazar por el corte del pontón de la tesis'}
                </text>
                <text x={'190'} y={'174'} fill={'#1E1C24'}>
                  {'PONTÓN (esquema)'}
                </text>
                <text x={'44'} y={'226'} fill={'#1E1C24'} fontWeight={'500'} letterSpacing={'1.2'}>
                  {'MACROALGAS'}
                </text>
                <text x={'44'} y={'242'} fill={'#5E5B66'}>
                  {'captan N y P'}
                </text>
                <text x={'44'} y={'256'} fill={'#5E5B66'}>
                  {'disueltos'}
                </text>
                <text x={'44'} y={'420'} fill={'#1E1C24'} fontWeight={'500'} letterSpacing={'1.2'}>
                  {'BIVALVOS'}
                </text>
                <text x={'44'} y={'436'} fill={'#5E5B66'}>
                  {'filtran MO'}
                </text>
                <text x={'44'} y={'450'} fill={'#5E5B66'}>
                  {'particulada'}
                </text>
                <text x={'44'} y={'610'} fill={'#1E1C24'} fontWeight={'500'} letterSpacing={'1.2'}>
                  {'SALMÓN'}
                </text>
                <text x={'44'} y={'626'} fill={'#5E5B66'}>
                  {'fuente: alimento'}
                </text>
                <text x={'44'} y={'640'} fill={'#5E5B66'}>
                  {'→ MO, N, P'}
                </text>
                <text x={'44'} y={'848'} fill={'#1E1C24'} fontWeight={'500'} letterSpacing={'1.2'}>
                  {'FONDO'}
                </text>
                <text x={'44'} y={'900'} fill={'#5E5B66'}>
                  {'MO residual sedimenta'}
                </text>
                {vals.flowLab.map((t: DesignValue, index: number) => (
                  <Fragment key={index}>
                    <text x={t.x} y={t.y} fill={t.c} textAnchor={t.a}>
                      {t.s}
                    </text>
                  </Fragment>
                ))}
              </g>
              <line
                x1={'540'}
                y1={'40'}
                x2={'540'}
                y2={'900'}
                stroke={'#1E1C24'}
                strokeWidth={'0.6'}
              />
              <g fontFamily={'IBM Plex Mono, monospace'} fontSize={'11'}>
                {vals.subs.map((s: DesignValue, index: number) => (
                  <Fragment key={index}>
                    <text x={s.x} y={'64'} fill={'#1E1C24'} letterSpacing={'1.4'}>
                      {s.name}
                    </text>
                    <text
                      x={s.x}
                      y={'108'}
                      fill={'#1E1C24'}
                      fontFamily={'IBM Plex Sans Condensed, sans-serif'}
                      fontSize={'32'}
                      fontWeight={'300'}
                    >
                      {s.base}
                    </text>
                    <text x={s.x} y={'130'} fill={'#5E5B66'}>
                      {'factor ' + s.factor + ' t/t'}
                    </text>
                    <text x={s.x} y={'146'} fill={'#5E5B66'}>
                      {'1 □ = ' + s.unit + ' t'}
                    </text>
                    <text x={s.x} y={s.ty1} fill={'#4433B8'}>
                      {'capturado ' + s.cap + ' t'}
                    </text>
                    <text x={s.x} y={s.ty2} fill={'#1E1C24'}>
                      {'residual ' + s.res + ' t'}
                    </text>
                  </Fragment>
                ))}
              </g>
              {vals.squares.map((q: DesignValue, index: number) => (
                <Fragment key={index}>
                  <rect
                    x={q.x}
                    y={q.y}
                    width={'15'}
                    height={'15'}
                    fill={q.fill}
                    stroke={'#1E1C24'}
                    strokeWidth={q.sw}
                  />
                </Fragment>
              ))}
              <g fontFamily={'IBM Plex Mono, monospace'} fontSize={'11'}>
                <text x={'570'} y={'560'} fill={'#1E1C24'} letterSpacing={'1.4'}>
                  {'PROPORCIÓN CAPTURADA · CADA BARRA ES INDEPENDIENTE'}
                </text>
                {vals.rows.map((r: DesignValue, index: number) => (
                  <Fragment key={index}>
                    <text x={'570'} y={r.ty} fill={'#1E1C24'}>
                      {r.n}
                    </text>
                    <rect
                      x={'700'}
                      y={r.y}
                      width={'480'}
                      height={'18'}
                      fill={'none'}
                      stroke={'#1E1C24'}
                      strokeWidth={'0.8'}
                    />
                    <rect x={'700'} y={r.y} width={r.w} height={'18'} fill={'#4433B8'} />
                    <text x={'1188'} y={r.ty} fill={'#1E1C24'}>
                      {r.pct}
                    </text>
                  </Fragment>
                ))}
                <text x={'570'} y={'740'} fill={'#1E1C24'} letterSpacing={'1.4'}>
                  {'CÁLCULO POR SUSTANCIA'}
                </text>
                <text x={'570'} y={'764'} fill={'#3B3842'}>
                  {'base = P × factor'}
                </text>
                <text x={'570'} y={'782'} fill={'#3B3842'}>
                  {'captura = base × eficiencia'}
                </text>
                <text x={'570'} y={'800'} fill={'#3B3842'}>
                  {'residual = base − captura'}
                </text>
                <text x={'570'} y={'830'} fill={'#5E5B66'}>
                  {'P = ' + vals.nProduction + ' t · Hoja1 2023 · rótulo pendiente de validar'}
                </text>
                <text x={'570'} y={'848'} fill={'#5E5B66'}>
                  {'MO, N y P no se suman: son variables distintas.'}
                </text>
                <text x={'570'} y={'866'} fill={'#5E5B66'}>
                  {'Factores de tesis sin validación experimental.'}
                </text>
              </g>
            </svg>
          </div>
          <aside
            style={{
              width: vals.asW,
              flex: 'none',
              display: vals.asDisp,
              flexDirection: 'column',
              gridTemplateColumns: vals.asCols,
              borderLeft: vals.asBL,
              borderBottom: vals.asBB,
              order: vals.asOrder,
            }}
          >
            <div
              style={{
                gridColumn: vals.hdrCol,
                padding: '18px 22px',
                borderBottom: '1px solid #1E1C24',
                display: 'flex',
                justifyContent: 'space-between',
                alignItems: 'baseline',
                fontFamily: "'IBM Plex Mono', monospace",
                fontSize: '11px',
                letterSpacing: '0.12em',
              }}
            >
              <span>{'CHILE ENVIRONMENTAL ATLAS'}</span>
              <span style={{ color: '#5E5B66' }}>{'05 / 05'}</span>
            </div>
            <div
              style={{
                padding: '26px 22px',
                display: 'flex',
                flexDirection: 'column',
                gap: '18px',
                flex: '1',
              }}
            >
              <span
                style={{
                  fontFamily: "'IBM Plex Mono', monospace",
                  fontSize: '11px',
                  letterSpacing: '0.14em',
                  color: '#4433B8',
                }}
              >
                {'LABORATORIO DE HIPÓTESIS'}
              </span>
              <h1
                style={{
                  margin: '0',
                  fontWeight: '300',
                  fontSize: '54px',
                  lineHeight: '0.94',
                  letterSpacing: '-0.01em',
                }}
              >
                {'Imaginar la'}
                <br />
                {'regeneración'}
              </h1>
              <p style={{ margin: '0', fontSize: '15px', lineHeight: '1.42', color: '#3B3842' }}>
                {
                  'En un sistema multitrófico integrado, los desechos de una especie alimentan a otra. El corte muestra dónde ocurre cada captura; las grillas, cuánto representa en toneladas.'
                }
              </p>
              <div
                style={{
                  display: 'flex',
                  flexDirection: 'column',
                  gap: '9px',
                  fontFamily: "'IBM Plex Mono', monospace",
                  fontSize: '11px',
                }}
              >
                <div style={{ display: 'flex', gap: '10px', alignItems: 'center' }}>
                  <svg width={'14'} height={'14'} aria-hidden={'true'}>
                    <rect x={'1'} y={'4'} width={'12'} height={'6'} fill={'#4433B8'} />
                  </svg>
                  <span>{'Flujo capturado · ancho ∝ %'}</span>
                </div>
                <div style={{ display: 'flex', gap: '10px', alignItems: 'center' }}>
                  <svg width={'14'} height={'14'} aria-hidden={'true'}>
                    <rect x={'1'} y={'4'} width={'12'} height={'6'} fill={'#1E1C24'} />
                  </svg>
                  <span>{'Flujo residual'}</span>
                </div>
                <div style={{ display: 'flex', gap: '10px', alignItems: 'center' }}>
                  <svg width={'14'} height={'14'} aria-hidden={'true'}>
                    <rect
                      x={'1.5'}
                      y={'1.5'}
                      width={'11'}
                      height={'11'}
                      fill={'none'}
                      stroke={'#1E1C24'}
                    />
                  </svg>
                  <span>{'Tonelada residual (grilla)'}</span>
                </div>
              </div>
              <p
                style={{
                  margin: '0',
                  fontFamily: "'IBM Plex Mono', monospace",
                  fontSize: '11px',
                  lineHeight: '1.5',
                  color: '#5E5B66',
                }}
              >
                {'Escenario ilustrativo: capturas de ' +
                  vals.capMO +
                  ' % / ' +
                  vals.capN +
                  ' % / ' +
                  vals.capP +
                  ' %, ajustables bajo la lámina. No modela hidrodinámica, capacidad de carga ni costos.'}
              </p>
            </div>
            <div
              style={{
                display: 'grid',
                gridTemplateColumns: 'repeat(2, minmax(0, 1fr))',
                alignContent: 'start',
                borderTop: vals.tbBT,
                borderLeft: vals.tbBL,
                fontSize: '13px',
              }}
            >
              <div
                style={{
                  gridColumn: 'span 2',
                  padding: '10px 14px',
                  borderBottom: '1px solid #CFCBD9',
                }}
              >
                <div
                  style={{
                    fontFamily: "'IBM Plex Mono', monospace",
                    fontSize: '11px',
                    color: '#5E5B66',
                  }}
                >
                  {'PROYECTO'}
                </div>
                {'Infraestructura regenerativa · Pontón mitigador IMTA, Aysén'}
              </div>
              <div
                style={{
                  padding: '10px 14px',
                  borderRight: '1px solid #CFCBD9',
                  borderBottom: '1px solid #CFCBD9',
                }}
              >
                <div
                  style={{
                    fontFamily: "'IBM Plex Mono', monospace",
                    fontSize: '11px',
                    color: '#5E5B66',
                  }}
                >
                  {'AUTOR'}
                </div>
                {'Bastián Pinto G.'}
              </div>
              <div style={{ padding: '10px 14px', borderBottom: '1px solid #CFCBD9' }}>
                <div
                  style={{
                    fontFamily: "'IBM Plex Mono', monospace",
                    fontSize: '11px',
                    color: '#5E5B66',
                  }}
                >
                  {'ESTADO'}
                </div>
                {'Hipótesis'}
              </div>
              <div style={{ padding: '10px 14px', borderRight: '1px solid #CFCBD9' }}>
                <div
                  style={{
                    fontFamily: "'IBM Plex Mono', monospace",
                    fontSize: '11px',
                    color: '#5E5B66',
                  }}
                >
                  {'BASE'}
                </div>
                {'Hoja1 · 2023'}
              </div>
              <div style={{ padding: '10px 14px' }}>
                <div
                  style={{
                    fontFamily: "'IBM Plex Mono', monospace",
                    fontSize: '11px',
                    color: '#5E5B66',
                  }}
                >
                  {'LÁMINA'}
                </div>
                <span style={{ fontSize: '22px', fontWeight: '600' }}>{'05'}</span>
              </div>
            </div>
          </aside>
        </div>
      </div>
    </>
  );
}
export function drawV(data: LaminaData, props: ReferenceProps = {}) {
  const vals = valuesFor(data, props, calcV);
  return (
    <>
      <div
        style={{
          width: '1080px',
          height: '1440px',
          boxSizing: 'border-box',
          padding: '56px 60px',
          background: '#F3F1EA',
          color: '#1E1C24',
          fontFamily: "'IBM Plex Sans Condensed', sans-serif",
          display: 'flex',
          flexDirection: 'column',
        }}
      >
        <div
          style={{
            display: 'flex',
            justifyContent: 'space-between',
            fontFamily: "'IBM Plex Mono', monospace",
            fontSize: '18px',
            letterSpacing: '0.12em',
            paddingBottom: '14px',
            borderBottom: '1.5px solid #1E1C24',
          }}
        >
          <span>{'CHILE ENVIRONMENTAL ATLAS'}</span>
          <span style={{ color: '#5E5B66' }}>{'05 / 05'}</span>
        </div>
        <div
          style={{ display: 'flex', flexDirection: 'column', gap: '14px', padding: '30px 0 28px' }}
        >
          <span
            style={{
              fontFamily: "'IBM Plex Mono', monospace",
              fontSize: '18px',
              letterSpacing: '0.14em',
              color: '#4433B8',
            }}
          >
            {'LABORATORIO DE HIPÓTESIS · IMTA'}
          </span>
          <h1
            style={{
              margin: '0',
              fontWeight: '300',
              fontSize: '84px',
              lineHeight: '0.95',
              letterSpacing: '-0.01em',
            }}
          >
            {'Imaginar la'}
            <br />
            {'regeneración'}
          </h1>
          <p style={{ margin: '0', fontSize: '26px', lineHeight: '1.3', color: '#3B3842' }}>
            {'Con capturas de ' +
              vals.capMO +
              ' % de MO, ' +
              vals.capN +
              ' % de N y ' +
              vals.capP +
              ' % de P, ¿cuánto se retiene? Materia orgánica, nitrógeno y fósforo se calculan por separado.'}
          </p>
        </div>
        <svg
          width={'960'}
          height={'880'}
          viewBox={'0 0 960 880'}
          role={'img'}
          aria-label={
            'Corte esquemático de la columna de agua con flujos de N, P y materia orgánica, y grillas de toneladas por sustancia'
          }
        >
          <rect x={'280'} y={'70'} width={'680'} height={'340'} fill={'#EEF0F2'} />
          <line x1={'280'} y1={'70'} x2={'960'} y2={'70'} stroke={'#1E1C24'} strokeWidth={'1.6'} />
          <rect
            x={'420'}
            y={'50'}
            width={'540'}
            height={'20'}
            fill={'#F3F1EA'}
            stroke={'#1E1C24'}
            strokeWidth={'1'}
          />
          <g stroke={'#1E1C24'} strokeWidth={'0.6'}>
            {vals.hatch.map((h: DesignValue, index: number) => (
              <Fragment key={index}>
                <line x1={h.x1} y1={'70'} x2={h.x2} y2={'50'} />
              </Fragment>
            ))}
          </g>
          <line
            x1={'420'}
            y1={'100'}
            x2={'960'}
            y2={'100'}
            stroke={'#4433B8'}
            strokeWidth={'1.4'}
          />
          <g stroke={'#4433B8'} strokeWidth={'1.1'}>
            {vals.fronds.map((f: DesignValue, index: number) => (
              <Fragment key={index}>
                <path d={f} fill={'none'} />
              </Fragment>
            ))}
          </g>
          <g stroke={'#1E1C24'} strokeWidth={'0.9'}>
            {vals.ropes.map((r: DesignValue, index: number) => (
              <Fragment key={index}>
                <line x1={r} y1={'70'} x2={r} y2={'340'} />
              </Fragment>
            ))}
          </g>
          {vals.mussels.map((m: DesignValue, index: number) => (
            <Fragment key={index}>
              <ellipse cx={m.x} cy={m.y} rx={'4'} ry={'6.5'} fill={'#8F86D6'} />
            </Fragment>
          ))}
          <rect
            x={'440'}
            y={'190'}
            width={'240'}
            height={'150'}
            fill={'none'}
            stroke={'#1E1C24'}
            strokeWidth={'1.4'}
          />
          <g stroke={'#9A93B5'} strokeWidth={'0.6'}>
            {vals.net.map((l: DesignValue, index: number) => (
              <Fragment key={index}>
                <line x1={l.x1} y1={l.y1} x2={l.x2} y2={l.y2} />
              </Fragment>
            ))}
          </g>
          {vals.flows.map((f: DesignValue, index: number) => (
            <Fragment key={index}>
              <path d={f.d} fill={'none'} stroke={f.c} strokeWidth={f.w} strokeLinejoin={'miter'} />
            </Fragment>
          ))}
          <line
            x1={'280'}
            y1={'410'}
            x2={'960'}
            y2={'410'}
            stroke={'#1E1C24'}
            strokeWidth={'1.6'}
          />
          <g stroke={'#1E1C24'} strokeWidth={'0.6'}>
            {vals.bed.map((h: DesignValue, index: number) => (
              <Fragment key={index}>
                <line x1={h.x1} y1={'410'} x2={h.x2} y2={'426'} />
              </Fragment>
            ))}
          </g>
          <g stroke={'#1E1C24'} strokeOpacity={'0.5'} strokeWidth={'0.8'} strokeDasharray={'3 3'}>
            <line x1={'236'} y1={'104'} x2={'420'} y2={'104'} />
            <line x1={'236'} y1={'230'} x2={'820'} y2={'230'} />
            <line x1={'236'} y1={'290'} x2={'440'} y2={'290'} />
            <line x1={'236'} y1={'404'} x2={'280'} y2={'404'} />
          </g>
          <g fontFamily={'IBM Plex Mono, monospace'} fontSize={'16'}>
            <text x={'420'} y={'40'} fill={'#1E1C24'}>
              {'PONTÓN · esquema sin escala'}
            </text>
            <text x={'0'} y={'100'} fill={'#1E1C24'} fontWeight={'500'} letterSpacing={'1'}>
              {'MACROALGAS'}
            </text>
            <text x={'0'} y={'122'} fill={'#5E5B66'}>
              {'captan N y P'}
            </text>
            <text x={'0'} y={'226'} fill={'#1E1C24'} fontWeight={'500'} letterSpacing={'1'}>
              {'BIVALVOS'}
            </text>
            <text x={'0'} y={'248'} fill={'#5E5B66'}>
              {'filtran MO'}
            </text>
            <text x={'0'} y={'286'} fill={'#1E1C24'} fontWeight={'500'} letterSpacing={'1'}>
              {'SALMÓN'}
            </text>
            <text x={'0'} y={'308'} fill={'#5E5B66'}>
              {'fuente: MO, N, P'}
            </text>
            <text x={'0'} y={'400'} fill={'#1E1C24'} fontWeight={'500'} letterSpacing={'1'}>
              {'FONDO'}
            </text>
            <text x={'0'} y={'422'} fill={'#5E5B66'}>
              {'MO residual'}
            </text>
            {vals.flowLab.map((t: DesignValue, index: number) => (
              <Fragment key={index}>
                <text x={t.x} y={t.y} fill={t.c} textAnchor={t.a}>
                  {t.s}
                </text>
              </Fragment>
            ))}
            <line
              x1={'0'}
              y1={'460'}
              x2={'960'}
              y2={'460'}
              stroke={'#1E1C24'}
              strokeWidth={'0.8'}
            />
            {vals.subs.map((s: DesignValue, index: number) => (
              <Fragment key={index}>
                <text x={s.x} y={'492'} fill={'#1E1C24'} letterSpacing={'1'}>
                  {s.name}
                </text>
                <text
                  x={s.x}
                  y={'540'}
                  fill={'#1E1C24'}
                  fontFamily={'IBM Plex Sans Condensed, sans-serif'}
                  fontSize={'40'}
                  fontWeight={'300'}
                >
                  {s.base}
                </text>
                <text x={s.x} y={'566'} fill={'#5E5B66'}>
                  {'1 □ = ' + s.unit + ' t'}
                </text>
                <text x={s.x} y={s.ty1} fill={'#4433B8'}>
                  {'capturado ' + s.cap + ' t'}
                </text>
                <text x={s.x} y={s.ty2} fill={'#1E1C24'}>
                  {'residual ' + s.res + ' t'}
                </text>
              </Fragment>
            ))}
            <text x={'0'} y={'872'} fill={'#5E5B66'}>
              {'MO, N y P no se suman · factores de tesis sin validación experimental'}
            </text>
          </g>
          {vals.squares.map((q: DesignValue, index: number) => (
            <Fragment key={index}>
              <rect
                x={q.x}
                y={q.y}
                width={'14'}
                height={'14'}
                fill={q.fill}
                stroke={'#1E1C24'}
                strokeWidth={q.sw}
              />
            </Fragment>
          ))}
        </svg>
        <div
          style={{
            marginTop: 'auto',
            borderTop: '1px solid #1E1C24',
            paddingTop: '14px',
            display: 'flex',
            justifyContent: 'space-between',
            fontFamily: "'IBM Plex Mono', monospace",
            fontSize: '16px',
            color: '#5E5B66',
          }}
        >
          <span>{'Base ' + vals.nProduction + ' t · Hoja1 2023 · escenario ilustrativo'}</span>
          <span>{'Bastián Pinto G.'}</span>
        </div>
      </div>
    </>
  );
}
