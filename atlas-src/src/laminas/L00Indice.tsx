import { Fragment } from 'react';
import type { LaminaData } from './data';
import { valuesFor, type DesignValue, type ReferenceProps } from './ReferenceLogic';
import { calculate as calcH } from './reference/h00';
import { calculate as calcV } from './reference/v00';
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
                'Índice del atlas: pregunta, fuentes del archivo de tesis conectadas a cada lámina, método y límites de la evidencia'
              }
            >
              <g stroke={'#D3CEDC'} strokeWidth={'0.7'} strokeDasharray={'2 6'}>
                <line x1={'24'} y1={'262'} x2={'1220'} y2={'262'} />
                <line x1={'24'} y1={'626'} x2={'1220'} y2={'626'} />
                <line x1={'600'} y1={'24'} x2={'600'} y2={'250'} />
              </g>
              <g fontFamily={'IBM Plex Mono, monospace'} fontSize={'11'} fill={'#1E1C24'}>
                <text x={'40'} y={'54'} letterSpacing={'1.4'}>
                  {'PREGUNTA DEL ATLAS'}
                </text>
                <line
                  x1={'40'}
                  y1={'62'}
                  x2={'560'}
                  y2={'62'}
                  stroke={'#1E1C24'}
                  strokeWidth={'0.6'}
                />
                <text x={'640'} y={'54'} letterSpacing={'1.4'}>
                  {'TESIS DE ORIGEN'}
                </text>
                <line
                  x1={'640'}
                  y1={'62'}
                  x2={'1200'}
                  y2={'62'}
                  stroke={'#1E1C24'}
                  strokeWidth={'0.6'}
                />
                <text x={'640'} y={'206'} fill={'#5E5B66'}>
                  {'Tesis de magíster · programa por confirmar'}
                </text>
                <text x={'640'} y={'222'} fill={'#5E5B66'}>
                  {'Bastián Pinto Gallardo'}
                </text>
              </g>
              <g
                fontFamily={'IBM Plex Sans Condensed, sans-serif'}
                fontWeight={'300'}
                fill={'#1E1C24'}
              >
                <text x={'40'} y={'104'} fontSize={'28'}>
                  {'¿Cómo se distribuye la huella declarada'}
                </text>
                <text x={'40'} y={'140'} fontSize={'28'}>
                  {'de la acuicultura en el sur de Chile, y a'}
                </text>
                <text x={'40'} y={'176'} fontSize={'28'}>
                  {'qué escala podría intervenirla una'}
                </text>
                <text x={'40'} y={'212'} fontSize={'28'} fill={'#4433B8'}>
                  {'infraestructura regenerativa?'}
                </text>
                <text x={'640'} y={'100'} fontSize={'21'}>
                  {'Infraestructura regenerativa: Pontón mitigador'}
                </text>
                <text x={'640'} y={'128'} fontSize={'21'}>
                  {'como solución basada en el sistema multitrófico'}
                </text>
                <text x={'640'} y={'156'} fontSize={'21'}>
                  {'para la salmonicultura de Aysén'}
                </text>
              </g>
              <g fontFamily={'IBM Plex Mono, monospace'} fontSize={'11'} fill={'#1E1C24'}>
                <text x={'40'} y={'300'} letterSpacing={'1.4'}>
                  {'FUENTES · ARCHIVO DE TESIS'}
                </text>
                <text
                  x={'610'}
                  y={'300'}
                  letterSpacing={'1.4'}
                  textAnchor={'middle'}
                  fill={'#4433B8'}
                >
                  {'19 HOJAS → 5 LECTURAS'}
                </text>
                <text x={'860'} y={'300'} letterSpacing={'1.4'}>
                  {'LÁMINAS'}
                </text>
              </g>
              <g
                stroke={'#4433B8'}
                strokeOpacity={'0.45'}
                strokeWidth={'0.9'}
                strokeDasharray={'4 4'}
                fill={'none'}
              >
                {vals.links.map((l: DesignValue, index: number) => (
                  <Fragment key={index}>
                    <path d={l} />
                  </Fragment>
                ))}
              </g>
              <g fontFamily={'IBM Plex Mono, monospace'} fontSize={'11'}>
                {vals.sources.map((s: DesignValue, index: number) => (
                  <Fragment key={index}>
                    <text x={'40'} y={s.ty} fill={'#1E1C24'} fontWeight={'500'}>
                      {s.n}
                    </text>
                    <line
                      x1={'40'}
                      y1={s.y}
                      x2={'360'}
                      y2={s.y}
                      stroke={'#1E1C24'}
                      strokeWidth={'0.6'}
                    />
                    <circle cx={'360'} cy={s.y} r={'2.6'} fill={'#1E1C24'} />
                    <text x={'40'} y={s.my} fill={'#5E5B66'}>
                      {s.m}
                    </text>
                  </Fragment>
                ))}
                {vals.plates.map((p: DesignValue, index: number) => (
                  <Fragment key={index}>
                    <circle cx={'860'} cy={p.y} r={'2.6'} fill={'#4433B8'} />
                    <line
                      x1={'860'}
                      y1={p.y}
                      x2={'1200'}
                      y2={p.y}
                      stroke={'#1E1C24'}
                      strokeWidth={'0.6'}
                    />
                    <text x={'872'} y={p.ty} fill={'#4433B8'} fontWeight={'500'}>
                      {p.k}
                    </text>
                    <text
                      x={'900'}
                      y={p.ty}
                      fill={'#1E1C24'}
                      fontFamily={'IBM Plex Sans Condensed, sans-serif'}
                      fontSize={'16'}
                    >
                      {p.n}
                    </text>
                    <text x={'872'} y={p.my} fill={'#5E5B66'}>
                      {p.m}
                    </text>
                  </Fragment>
                ))}
              </g>
              <g fontFamily={'IBM Plex Mono, monospace'} fontSize={'11'}>
                <text x={'40'} y={'664'} fill={'#1E1C24'} letterSpacing={'1.4'}>
                  {'MÉTODO'}
                </text>
                {vals.steps.map((s: DesignValue, index: number) => (
                  <Fragment key={index}>
                    <text
                      x={s.x}
                      y={'716'}
                      fill={'#4433B8'}
                      fontFamily={'IBM Plex Sans Condensed, sans-serif'}
                      fontSize={'34'}
                      fontWeight={'300'}
                    >
                      {s.k}
                    </text>
                    <text
                      x={s.tx}
                      y={'712'}
                      fill={'#1E1C24'}
                      fontWeight={'500'}
                      letterSpacing={'1.2'}
                    >
                      {s.t}
                    </text>
                    <line
                      x1={s.x}
                      y1={'724'}
                      x2={s.x2}
                      y2={'724'}
                      stroke={'#1E1C24'}
                      strokeWidth={'0.6'}
                    />
                    <text x={s.x} y={'746'} fill={'#3B3842'}>
                      {s.a}
                    </text>
                    <text x={s.x} y={'762'} fill={'#3B3842'}>
                      {s.b}
                    </text>
                    <text x={s.x} y={'778'} fill={'#3B3842'}>
                      {s.c}
                    </text>
                    <text x={s.x} y={'794'} fill={'#3B3842'}>
                      {s.d}
                    </text>
                  </Fragment>
                ))}
                <text x={'40'} y={'852'} fill={'#1E1C24'} letterSpacing={'1.4'}>
                  {'LÍMITES DE LA EVIDENCIA'}
                </text>
                <line
                  x1={'40'}
                  y1={'860'}
                  x2={'1200'}
                  y2={'860'}
                  stroke={'#1E1C24'}
                  strokeWidth={'0.6'}
                />
                <text x={'40'} y={'882'} fill={'#5E5B66'}>
                  {'Declaración ≠ contaminación, descarga ni infracción  ·  ' +
                    vals.nAlerts +
                    ' cantidades con alerta de magnitud ≥ 1.000.000  ·  CRS de origen inferidos'}
                </text>
                <text x={'40'} y={'900'} fill={'#5E5B66'}>
                  {
                    'Concesiones ACS sin coordenadas  ·  series transcritas, no certificadas  ·  factores IMTA de tesis, sin validación experimental'
                  }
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
              <span style={{ color: '#5E5B66' }}>{'00 / 05'}</span>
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
                {'ÍNDICE Y MÉTODO'}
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
                {'Leer la'}
                <br />
                {'huella'}
              </h1>
              <p style={{ margin: '0', fontSize: '15px', lineHeight: '1.42', color: '#3B3842' }}>
                {
                  'Un atlas construido desde el archivo de una tesis de magíster: qué datos existen, cómo se trataron y qué se puede afirmar con ellos. Cada lámina declara su unidad de lectura y su límite.'
                }
              </p>
              <div
                style={{
                  display: 'grid',
                  gridTemplateColumns: 'repeat(2, minmax(0, 1fr))',
                  gap: '14px 12px',
                  marginTop: '4px',
                }}
              >
                <div>
                  <div style={{ fontSize: '30px', fontWeight: '300', lineHeight: '1' }}>{'19'}</div>
                  <div
                    style={{
                      fontFamily: "'IBM Plex Mono', monospace",
                      fontSize: '11px',
                      color: '#5E5B66',
                      marginTop: '4px',
                    }}
                  >
                    {'hojas auditadas'}
                  </div>
                </div>
                <div>
                  <div style={{ fontSize: '30px', fontWeight: '300', lineHeight: '1' }}>
                    {vals.nComparedMillion}
                  </div>
                  <div
                    style={{
                      fontFamily: "'IBM Plex Mono', monospace",
                      fontSize: '11px',
                      color: '#5E5B66',
                      marginTop: '4px',
                    }}
                  >
                    {'celdas cotejadas'}
                  </div>
                </div>
                <div>
                  <div style={{ fontSize: '30px', fontWeight: '300', lineHeight: '1' }}>{'0'}</div>
                  <div
                    style={{
                      fontFamily: "'IBM Plex Mono', monospace",
                      fontSize: '11px',
                      color: '#5E5B66',
                      marginTop: '4px',
                    }}
                  >
                    {'discrepancias'}
                  </div>
                </div>
                <div>
                  <div style={{ fontSize: '30px', fontWeight: '300', lineHeight: '1' }}>{'5'}</div>
                  <div
                    style={{
                      fontFamily: "'IBM Plex Mono', monospace",
                      fontSize: '11px',
                      color: '#5E5B66',
                      marginTop: '4px',
                    }}
                  >
                    {'lecturas'}
                  </div>
                </div>
              </div>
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
                  {'ARCHIVO'}
                </div>
                {'Excel de tesis'}
              </div>
              <div style={{ padding: '10px 14px', borderRight: '1px solid #CFCBD9' }}>
                <div
                  style={{
                    fontFamily: "'IBM Plex Mono', monospace",
                    fontSize: '11px',
                    color: '#5E5B66',
                  }}
                >
                  {'ESTADO'}
                </div>
                {'Prototipo local'}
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
                <span style={{ fontSize: '22px', fontWeight: '600' }}>{'00'}</span>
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
          <span style={{ color: '#5E5B66' }}>{'00 / 05'}</span>
        </div>
        <div
          style={{ display: 'flex', flexDirection: 'column', gap: '18px', padding: '40px 0 34px' }}
        >
          <span
            style={{
              fontFamily: "'IBM Plex Mono', monospace",
              fontSize: '18px',
              letterSpacing: '0.14em',
              color: '#4433B8',
            }}
          >
            {'ÍNDICE Y MÉTODO'}
          </span>
          <h1
            style={{
              margin: '0',
              fontWeight: '300',
              fontSize: '156px',
              lineHeight: '0.9',
              letterSpacing: '-0.02em',
            }}
          >
            {'Leer la'}
            <br />
            {'huella'}
          </h1>
        </div>
        <p
          style={{
            margin: '0',
            fontSize: '38px',
            fontWeight: '300',
            lineHeight: '1.22',
            maxWidth: '900px',
          }}
        >
          {
            '¿Cómo se distribuye la huella declarada de la acuicultura en el sur de Chile, y a qué escala podría intervenirla '
          }
          <span style={{ color: '#4433B8' }}>{'una infraestructura regenerativa?'}</span>
        </p>
        <div
          style={{
            display: 'flex',
            flexDirection: 'column',
            gap: '6px',
            marginTop: '36px',
            paddingTop: '14px',
            borderTop: '1px solid #1E1C24',
          }}
        >
          <span
            style={{
              fontFamily: "'IBM Plex Mono', monospace",
              fontSize: '16px',
              letterSpacing: '0.12em',
              color: '#5E5B66',
            }}
          >
            {'TESIS DE ORIGEN · PROGRAMA POR CONFIRMAR'}
          </span>
          <span style={{ fontSize: '26px', lineHeight: '1.25' }}>
            {
              'Infraestructura regenerativa: Pontón mitigador como solución basada en el sistema multitrófico para la salmonicultura de Aysén'
            }
          </span>
        </div>
        <div style={{ display: 'flex', flexDirection: 'column', marginTop: '40px' }}>
          {vals.items.map((it: DesignValue, index: number) => (
            <Fragment key={index}>
              <div
                style={{
                  display: 'grid',
                  gridTemplateColumns: '70px minmax(0, 1fr) auto',
                  alignItems: 'baseline',
                  gap: '16px',
                  padding: '14px 0',
                  borderTop: '1px solid #CFCBD9',
                }}
              >
                <span
                  style={{
                    fontFamily: "'IBM Plex Mono', monospace",
                    fontSize: '22px',
                    color: '#4433B8',
                    fontWeight: '500',
                  }}
                >
                  {it.k}
                </span>
                <span style={{ fontSize: '32px', fontWeight: '300' }}>{it.n}</span>
                <span
                  style={{
                    fontFamily: "'IBM Plex Mono', monospace",
                    fontSize: '16px',
                    color: '#5E5B66',
                  }}
                >
                  {it.u}
                </span>
              </div>
            </Fragment>
          ))}
        </div>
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
          <span>{'Método · auditar · proteger · localizar · leer por escalas'}</span>
          <span style={{ color: '#1E1C24' }}>{'Desliza →'}</span>
        </div>
      </div>
    </>
  );
}
