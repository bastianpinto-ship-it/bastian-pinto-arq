import { Fragment } from 'react';
import type { LaminaData } from './data';
import { valuesFor, type DesignValue, type ReferenceProps } from './ReferenceLogic';
import { calculate as calcH } from './reference/h04';
import { calculate as calcV } from './reference/v04';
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
                'Sección temporal 1960–2023: acuicultura total, producción rotulada salmón atlántico y brotes ISA'
              }
            >
              <g stroke={'#E4E0EC'} strokeWidth={'0.5'}>
                {vals.years.map((y: DesignValue, index: number) => (
                  <Fragment key={index}>
                    <line x1={y.x} y1={'120'} x2={y.x} y2={'908'} />
                  </Fragment>
                ))}
              </g>
              <g stroke={'#B9B2C8'} strokeWidth={'0.8'}>
                {vals.decades.map((y: DesignValue, index: number) => (
                  <Fragment key={index}>
                    <line x1={y.x} y1={'112'} x2={y.x} y2={'908'} />
                  </Fragment>
                ))}
              </g>
              <g stroke={'#CFCBD9'} strokeWidth={'0.7'} strokeDasharray={'3 4'}>
                {vals.ticks.map((t: DesignValue, index: number) => (
                  <Fragment key={index}>
                    <line x1={'92'} y1={t.y} x2={'1180'} y2={t.y} />
                  </Fragment>
                ))}
              </g>
              {vals.aq.map((b: DesignValue, index: number) => (
                <Fragment key={index}>
                  <rect x={b.x} y={b.y} width={'11'} height={b.h} fill={'#1E1C24'} />
                </Fragment>
              ))}
              {vals.sal.map((b: DesignValue, index: number) => (
                <Fragment key={index}>
                  <rect x={b.x} y={'473'} width={'11'} height={b.h} fill={'#4433B8'} />
                </Fragment>
              ))}
              <line
                x1={'92'}
                y1={'471.5'}
                x2={'1180'}
                y2={'471.5'}
                stroke={'#1E1C24'}
                strokeWidth={'1.6'}
              />
              {vals.isa.map((d: DesignValue, index: number) => (
                <Fragment key={index}>
                  <circle
                    cx={d.x}
                    cy={d.y}
                    r={'1.5'}
                    fill={'#D9513C'}
                    fillOpacity={d.opacity ?? 1}
                  />
                </Fragment>
              ))}
              <line
                x1={'908'}
                y1={'908'}
                x2={'1180'}
                y2={'908'}
                stroke={'#1E1C24'}
                strokeWidth={'0.8'}
              />
              <rect
                x={vals.nullX}
                y={'380'}
                width={'11'}
                height={'90'}
                fill={'none'}
                stroke={'#1E1C24'}
                strokeWidth={'0.8'}
                strokeDasharray={'2 2'}
              />
              <g fontFamily={'IBM Plex Mono, monospace'} fontSize={'11'} fill={'#5E5B66'}>
                {vals.decades.map((y: DesignValue, index: number) => (
                  <Fragment key={index}>
                    <text x={y.x} y={'102'} textAnchor={'middle'} fill={'#1E1C24'}>
                      {y.s}
                    </text>
                  </Fragment>
                ))}
                {vals.ticks.map((t: DesignValue, index: number) => (
                  <Fragment key={index}>
                    <text x={'86'} y={t.ty} textAnchor={'end'}>
                      {t.s}
                    </text>
                  </Fragment>
                ))}
                {vals.isaLab.map((t: DesignValue, index: number) => (
                  <Fragment key={index}>
                    <text x={t.x} y={t.y} textAnchor={'middle'} fill={'#1E1C24'}>
                      {t.s}
                    </text>
                  </Fragment>
                ))}
                <text x={vals.nullTx} y={'372'} textAnchor={'middle'}>
                  {'s/d'}
                </text>
                <text x={'104'} y={'150'} fill={'#1E1C24'} letterSpacing={'1.4'}>
                  {'ACUICULTURA TOTAL · t'}
                </text>
                <text x={'104'} y={'166'}>
                  {'fuente declarada en el libro: Banco Mundial · sin contraste'}
                </text>
                <text x={'104'} y={'500'} fill={'#4433B8'} letterSpacing={'1.4'}>
                  {'PRODUCCIÓN ROTULADA «SALMÓN ATLÁNTICO» · t'}
                </text>
                <text x={'104'} y={'516'}>
                  {'hoja de tesis · definición de especie pendiente'}
                </text>
                <text x={'104'} y={'760'} fill={'#D9513C'} letterSpacing={'1.4'}>
                  {'BROTES ISA · 1 punto = 1 brote'}
                </text>
                <text x={'104'} y={'776'}>
                  {'según archivo · ceros no prueban ausencia'}
                </text>
                <line
                  x1={vals.brX0}
                  y1={'690'}
                  x2={vals.brX1}
                  y2={'690'}
                  stroke={'#1E1C24'}
                  strokeWidth={'0.8'}
                />
                <line
                  x1={vals.brX0}
                  y1={'690'}
                  x2={vals.brX0}
                  y2={'698'}
                  stroke={'#1E1C24'}
                  strokeWidth={'0.8'}
                />
                <line
                  x1={vals.brX1}
                  y1={'690'}
                  x2={vals.brX1}
                  y2={'698'}
                  stroke={'#1E1C24'}
                  strokeWidth={'0.8'}
                />
                <text x={vals.brX0} y={'682'} fill={'#1E1C24'}>
                  {vals.nIsa + ' brotes · 2007–2013'}
                </text>
                <text x={vals.maxX} y={vals.maxY} textAnchor={'end'} fill={'#1E1C24'}>
                  {vals.nAqLast + ' t · 2022'}
                </text>
                <text x={vals.salX} y={vals.salY} textAnchor={'end'} fill={'#4433B8'}>
                  {vals.nSalmonMax + ' t · 2012'}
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
              <span style={{ color: '#5E5B66' }}>{'04 / 05'}</span>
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
                {'SECCIÓN TEMPORAL · 1960–2023'}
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
                {'Tiempo'}
                <br />
                {'productivo'}
              </h1>
              <p style={{ margin: '0', fontSize: '15px', lineHeight: '1.42', color: '#3B3842' }}>
                {
                  'Seis décadas sobre un mismo eje. Sobre la línea de tierra, la acuicultura total del archivo; bajo ella, la serie rotulada como salmón atlántico, a la misma escala; al fondo, los brotes de virus ISA.'
                }
              </p>
              <div
                style={{ display: 'flex', flexDirection: 'column', gap: '14px', marginTop: '4px' }}
              >
                <div>
                  <div style={{ fontSize: '30px', fontWeight: '300', lineHeight: '1' }}>
                    {vals.nAqFirst + ' t → ' + vals.nAqLastMillion + ' Mt'}
                  </div>
                  <div
                    style={{
                      fontFamily: "'IBM Plex Mono', monospace",
                      fontSize: '11px',
                      color: '#5E5B66',
                      marginTop: '4px',
                    }}
                  >
                    {'acuicultura total · 1960 → 2022'}
                  </div>
                </div>
                <div>
                  <div style={{ fontSize: '30px', fontWeight: '300', lineHeight: '1' }}>
                    {'≈ ' + vals.nAqGrowth + ' ×'}
                  </div>
                  <div
                    style={{
                      fontFamily: "'IBM Plex Mono', monospace",
                      fontSize: '11px',
                      color: '#5E5B66',
                      marginTop: '4px',
                    }}
                  >
                    {'crecimiento en el período'}
                  </div>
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
                {
                  'Series transcritas del libro de tesis, no certificadas contra la fuente. 2023 sin dato en la serie total.'
                }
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
                  {'HOJAS'}
                </div>
                {'Data · Hoja1 · Virus ISA'}
              </div>
              <div style={{ padding: '10px 14px', borderRight: '1px solid #CFCBD9' }}>
                <div
                  style={{
                    fontFamily: "'IBM Plex Mono', monospace",
                    fontSize: '11px',
                    color: '#5E5B66',
                  }}
                >
                  {'ESCALA'}
                </div>
                {'proporción gráfica compartida'}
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
                <span style={{ fontSize: '22px', fontWeight: '600' }}>{'04'}</span>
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
          <span style={{ color: '#5E5B66' }}>{'04 / 05'}</span>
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
            {'SECCIÓN TEMPORAL · 1960–2023'}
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
            {'Tiempo'}
            <br />
            {'productivo'}
          </h1>
          <p style={{ margin: '0', fontSize: '26px', lineHeight: '1.3', color: '#3B3842' }}>
            {'De ' +
              vals.nAqFirst +
              ' t en 1960 a ' +
              vals.nAqLastMillion +
              ' millones de t en 2022. Los brotes de virus ISA del archivo se concentran entre 2007 y 2013.'}
          </p>
        </div>
        <svg
          width={'960'}
          height={'880'}
          viewBox={'0 0 960 880'}
          role={'img'}
          aria-label={
            'Línea de tiempo vertical: acuicultura total a la izquierda, salmón a la derecha y brotes ISA'
          }
        >
          <g stroke={'#E4E0EC'} strokeWidth={'0.6'}>
            {vals.years.map((y: DesignValue, index: number) => (
              <Fragment key={index}>
                <line x1={'56'} y1={y.y} x2={'960'} y2={y.y} />
              </Fragment>
            ))}
          </g>
          <g stroke={'#B9B2C8'} strokeWidth={'0.9'}>
            {vals.decades.map((y: DesignValue, index: number) => (
              <Fragment key={index}>
                <line x1={'56'} y1={y.y} x2={'960'} y2={y.y} />
              </Fragment>
            ))}
          </g>
          <g stroke={'#CFCBD9'} strokeWidth={'0.8'} strokeDasharray={'3 5'}>
            {vals.ticks.map((t: DesignValue, index: number) => (
              <Fragment key={index}>
                <line x1={t.x} y1={'22'} x2={t.x} y2={'880'} />
              </Fragment>
            ))}
          </g>
          {vals.aq.map((b: DesignValue, index: number) => (
            <Fragment key={index}>
              <rect x={b.x} y={b.y} width={b.w} height={'9'} fill={'#1E1C24'} />
            </Fragment>
          ))}
          {vals.sal.map((b: DesignValue, index: number) => (
            <Fragment key={index}>
              <rect x={'422'} y={b.y} width={b.w} height={'9'} fill={'#4433B8'} />
            </Fragment>
          ))}
          <line x1={'420'} y1={'10'} x2={'420'} y2={'880'} stroke={'#1E1C24'} strokeWidth={'1.6'} />
          {vals.isa.map((d: DesignValue, index: number) => (
            <Fragment key={index}>
              <circle cx={d.x} cy={d.y} r={'1.8'} fill={'#D9513C'} fillOpacity={d.opacity ?? 1} />
            </Fragment>
          ))}
          <g fontFamily={'IBM Plex Mono, monospace'} fontSize={'16'}>
            {vals.decades.map((y: DesignValue, index: number) => (
              <Fragment key={index}>
                <text x={'0'} y={y.ty} fill={'#1E1C24'}>
                  {y.s}
                </text>
              </Fragment>
            ))}
            {vals.ticks.map((t: DesignValue, index: number) => (
              <Fragment key={index}>
                <text x={t.x} y={'14'} fill={'#5E5B66'} textAnchor={'middle'}>
                  {t.s}
                </text>
              </Fragment>
            ))}
            {vals.isaLab.map((t: DesignValue, index: number) => (
              <Fragment key={index}>
                <text x={t.x} y={t.y} fill={'#1E1C24'}>
                  {t.s}
                </text>
              </Fragment>
            ))}
            <text x={'410'} y={'140'} fill={'#1E1C24'} textAnchor={'end'} letterSpacing={'1'}>
              {'← ACUICULTURA TOTAL · t'}
            </text>
            <text x={'410'} y={'162'} fill={'#5E5B66'} textAnchor={'end'}>
              {'fuente declarada: Banco Mundial'}
            </text>
            <text x={'430'} y={'140'} fill={'#4433B8'} letterSpacing={'1'}>
              {'SALMÓN «ATLÁNTICO» · t →'}
            </text>
            <text x={'430'} y={'162'} fill={'#5E5B66'}>
              {'rótulo de tesis · 2000–2023'}
            </text>
            <text x={'690'} y={'560'} fill={'#D9513C'} letterSpacing={'1'}>
              {'BROTES ISA'}
            </text>
            <text x={'690'} y={'582'} fill={'#5E5B66'}>
              {'1 punto = 1 brote'}
            </text>
            <text x={'410'} y={vals.nullY} fill={'#5E5B66'} textAnchor={'end'}>
              {'2023 · sin dato'}
            </text>
          </g>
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
          <span>{'Hojas Data, Hoja1 y Virus ISA · series no certificadas'}</span>
          <span>{'Bastián Pinto G.'}</span>
        </div>
      </div>
    </>
  );
}
