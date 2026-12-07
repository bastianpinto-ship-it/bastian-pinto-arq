import { Fragment } from 'react';
import type { LaminaData } from './data';
import { valuesFor, type DesignValue, type ReferenceProps } from './ReferenceLogic';
import { calculate as calcH } from './reference/h02';
import { calculate as calcV } from './reference/v02';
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
                'Chile rotado: perfil de declaraciones por latitud y mapa de glifos por operación declarada'
              }
            >
              <g stroke={'#E2DEEA'} strokeWidth={'0.6'}>
                {vals.minor.map((l: DesignValue, index: number) => (
                  <Fragment key={index}>
                    <line x1={l.x} y1={'70'} x2={l.x} y2={'700'} />
                  </Fragment>
                ))}
              </g>
              <g stroke={'#B9B2C8'} strokeWidth={'0.8'}>
                {vals.major.map((l: DesignValue, index: number) => (
                  <Fragment key={index}>
                    <line x1={l.x} y1={'60'} x2={l.x} y2={'712'} />
                  </Fragment>
                ))}
              </g>
              <g stroke={'#E2DEEA'} strokeWidth={'0.6'}>
                {vals.lonLines.map((l: DesignValue, index: number) => (
                  <Fragment key={index}>
                    <line x1={'50'} y1={l.y} x2={'1180'} y2={l.y} />
                  </Fragment>
                ))}
              </g>
              <line
                x1={'50'}
                y1={'340'}
                x2={'1180'}
                y2={'340'}
                stroke={'#1E1C24'}
                strokeWidth={'1'}
              />
              {vals.bars.map((b: DesignValue, index: number) => (
                <Fragment key={index}>
                  <rect x={b.x} y={b.y} width={'5'} height={b.h} fill={'#4433B8'} />
                </Fragment>
              ))}
              {vals.chl.map((r: DesignValue, index: number) => (
                <Fragment key={index}>
                  <polygon points={r} fill={'#ECE9F4'} stroke={'#9A93B5'} strokeWidth={'0.8'} />
                </Fragment>
              ))}
              {vals.sq.map((g: DesignValue, index: number) => (
                <Fragment key={index}>
                  <rect
                    x={g.x}
                    y={g.y}
                    width={g.s}
                    height={g.s}
                    fill={g.unknown ? 'none' : '#1E1C24'}
                    stroke={g.unknown ? '#5E5B66' : undefined}
                    strokeDasharray={g.unknown ? '2 2' : undefined}
                  />
                </Fragment>
              ))}
              {vals.ci.map((g: DesignValue, index: number) => (
                <Fragment key={index}>
                  <circle
                    cx={g.cx}
                    cy={g.cy}
                    r={g.r}
                    fill={'none'}
                    stroke={'#4433B8'}
                    strokeWidth={'1.1'}
                  />
                </Fragment>
              ))}
              {vals.tr.map((g: DesignValue, index: number) => (
                <Fragment key={index}>
                  <polygon points={g.pts} fill={'#D9513C'} />
                </Fragment>
              ))}
              <g
                stroke={'#4433B8'}
                strokeOpacity={'0.45'}
                strokeWidth={'1.1'}
                strokeDasharray={'4 4'}
                fill={'none'}
              >
                {vals.arrows.map((a: DesignValue, index: number) => (
                  <Fragment key={index}>
                    <path d={a.d} />
                  </Fragment>
                ))}
              </g>
              {vals.arrows.map((a: DesignValue, index: number) => (
                <Fragment key={index}>
                  <polygon points={a.head} fill={'#4433B8'} fillOpacity={'0.5'} />
                </Fragment>
              ))}
              <g fontFamily={'IBM Plex Mono, monospace'} fontSize={'11'} fill={'#5E5B66'}>
                {vals.major.map((l: DesignValue, index: number) => (
                  <Fragment key={index}>
                    <text x={l.x} y={'50'} textAnchor={'middle'}>
                      {l.s}
                    </text>
                  </Fragment>
                ))}
                {vals.lonLines.map((l: DesignValue, index: number) => (
                  <Fragment key={index}>
                    <text x={'1188'} y={l.ty}>
                      {l.s}
                    </text>
                  </Fragment>
                ))}
                <text x={'56'} y={'100'} fill={'#1E1C24'} letterSpacing={'1.5'}>
                  {'PERFIL · DECLARACIONES POR 0,25° DE LATITUD'}
                </text>
                <text x={'56'} y={'116'}>
                  {'altura ∝ √ recuento'}
                </text>
                <text x={'56'} y={'372'} fill={'#1E1C24'} letterSpacing={'1.5'}>
                  {'PLANTA ROTADA · NORTE A LA IZQUIERDA'}
                </text>
                <text x={'56'} y={'388'}>
                  {'glifo = operación dominante de la celda'}
                </text>
              </g>
              <g fontFamily={'IBM Plex Mono, monospace'} fontSize={'11'}>
                {vals.calls.map((c: DesignValue, index: number) => (
                  <Fragment key={index}>
                    <line
                      x1={c.x}
                      y1={c.y0}
                      x2={c.x}
                      y2={c.y1}
                      stroke={'#1E1C24'}
                      strokeWidth={'0.6'}
                    />
                    <text x={c.tx} y={c.ty} fill={'#1E1C24'} fontWeight={'500'}>
                      {c.n}
                    </text>
                    <text x={c.tx} y={c.ty2} fill={'#5E5B66'}>
                      {c.s}
                    </text>
                  </Fragment>
                ))}
                {vals.cities.map((c: DesignValue, index: number) => (
                  <Fragment key={index}>
                    <circle
                      cx={c.x}
                      cy={c.y}
                      r={'3.5'}
                      fill={'#F3F1EA'}
                      stroke={'#1E1C24'}
                      strokeWidth={'1.2'}
                    />
                    <line
                      x1={c.x}
                      y1={c.y}
                      x2={c.x}
                      y2={'748'}
                      stroke={'#1E1C24'}
                      strokeWidth={'0.5'}
                      strokeDasharray={'2 3'}
                    />
                    <text x={c.x} y={'768'} fill={'#1E1C24'} textAnchor={'middle'}>
                      {c.s}
                    </text>
                  </Fragment>
                ))}
              </g>
              <g fontFamily={'IBM Plex Mono, monospace'} fontSize={'11'} fill={'#1E1C24'}>
                <line
                  x1={'60'}
                  y1={'860'}
                  x2={'136'}
                  y2={'860'}
                  stroke={'#1E1C24'}
                  strokeWidth={'1.2'}
                />
                <polygon points={'56,860 66,855 66,865'} fill={'#1E1C24'} />
                <text x={'146'} y={'864'}>
                  {'N'}
                </text>
                <rect x={'240'} y={'852'} width={'168'} height={'5'} fill={'#1E1C24'} />
                <rect
                  x={'408'}
                  y={'852'}
                  width={'168'}
                  height={'5'}
                  fill={'none'}
                  stroke={'#1E1C24'}
                  strokeWidth={'1'}
                />
                <text x={'240'} y={'876'}>
                  {'0'}
                </text>
                <text x={'408'} y={'876'} textAnchor={'middle'}>
                  {'~670 km'}
                </text>
                <text x={'576'} y={'876'} textAnchor={'end'}>
                  {'~1.340 km (aprox., N-S)'}
                </text>
                <rect x={'760'} y={'850'} width={'9'} height={'9'} fill={'#1E1C24'} />
                <text x={'778'} y={'859'}>
                  {'Eliminación'}
                </text>
                <circle
                  cx={'900'}
                  cy={'855'}
                  r={'5'}
                  fill={'none'}
                  stroke={'#4433B8'}
                  strokeWidth={'1.2'}
                />
                <text x={'913'} y={'859'}>
                  {'Valorización'}
                </text>
                <polygon points={'1036,860 1046,860 1041,850'} fill={'#D9513C'} />
                <text x={'1054'} y={'859'}>
                  {'Recolección'}
                </text>
                <text x={'760'} y={'882'} fill={'#5E5B66'}>
                  {'operación declarada · no es contaminación ni descarga'}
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
              <span style={{ color: '#5E5B66' }}>{'02 / 05'}</span>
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
                {'SECCIÓN LONGITUDINAL'}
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
                {'La huella'}
                <br />
                {'declarada'}
              </h1>
              <p style={{ margin: '0', fontSize: '15px', lineHeight: '1.42', color: '#3B3842' }}>
                {
                  'Chile leído como un corte: 4.300 km de declaraciones industriales de residuos, agrupadas en celdas de 0,25°. El perfil superior mide cuántas; la planta inferior, qué se declaró hacer con ellas.'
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
                  <div style={{ fontSize: '30px', fontWeight: '300', lineHeight: '1' }}>
                    {vals.nRecords}
                  </div>
                  <div
                    style={{
                      fontFamily: "'IBM Plex Mono', monospace",
                      fontSize: '11px',
                      color: '#5E5B66',
                      marginTop: '4px',
                    }}
                  >
                    {'declaraciones'}
                  </div>
                </div>
                <div>
                  <div style={{ fontSize: '30px', fontWeight: '300', lineHeight: '1' }}>
                    {vals.nEstablishments}
                  </div>
                  <div
                    style={{
                      fontFamily: "'IBM Plex Mono', monospace",
                      fontSize: '11px',
                      color: '#5E5B66',
                      marginTop: '4px',
                    }}
                  >
                    {'códigos VU'}
                  </div>
                </div>
                <div>
                  <div style={{ fontSize: '30px', fontWeight: '300', lineHeight: '1' }}>{'16'}</div>
                  <div
                    style={{
                      fontFamily: "'IBM Plex Mono', monospace",
                      fontSize: '11px',
                      color: '#5E5B66',
                      marginTop: '4px',
                    }}
                  >
                    {'regiones'}
                  </div>
                </div>
                <div>
                  <div style={{ fontSize: '30px', fontWeight: '300', lineHeight: '1' }}>
                    {'247'}
                  </div>
                  <div
                    style={{
                      fontFamily: "'IBM Plex Mono', monospace",
                      fontSize: '11px',
                      color: '#5E5B66',
                      marginTop: '4px',
                    }}
                  >
                    {'actividades CIIU4'}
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
                  'Un registro no equivale a una empresa ni a una descarga. Cantidades sin validar: no se muestran toneladas.'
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
                  {'CAPA'}
                </div>
                {'Residuos_Ind · 2020'}
              </div>
              <div style={{ padding: '10px 14px', borderRight: '1px solid #CFCBD9' }}>
                <div
                  style={{
                    fontFamily: "'IBM Plex Mono', monospace",
                    fontSize: '11px',
                    color: '#5E5B66',
                  }}
                >
                  {'CONTEXTO'}
                </div>
                {'Natural Earth 1:110m'}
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
                <span style={{ fontSize: '22px', fontWeight: '600' }}>{'02'}</span>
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
          <span style={{ color: '#5E5B66' }}>{'02 / 05'}</span>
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
            {'CHILE · RESIDUOS INDUSTRIALES 2020'}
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
            {'La huella'}
            <br />
            {'declarada'}
          </h1>
          <p style={{ margin: '0', fontSize: '26px', lineHeight: '1.3', color: '#3B3842' }}>
            {vals.nRecords +
              ' declaraciones en un marco de 39° de latitud. Casi la mitad, 11.087, se concentra en la Región Metropolitana.'}
          </p>
        </div>
        <svg
          width={'960'}
          height={'880'}
          viewBox={'0 0 960 880'}
          role={'img'}
          aria-label={
            'Chile de norte a sur con glifos por operación declarada y perfil de declaraciones por latitud'
          }
        >
          <g stroke={'#D3CEDC'} strokeWidth={'0.7'} strokeDasharray={'2 6'}>
            {vals.grat.map((g: DesignValue, index: number) => (
              <Fragment key={index}>
                <line x1={'20'} y1={g.y} x2={'960'} y2={g.y} />
              </Fragment>
            ))}
          </g>
          {vals.chl.map((r: DesignValue, index: number) => (
            <Fragment key={index}>
              <polygon points={r} fill={'#ECE9E1'} stroke={'#B9B2C8'} strokeWidth={'0.8'} />
            </Fragment>
          ))}
          {vals.bars.map((b: DesignValue, index: number) => (
            <Fragment key={index}>
              <rect x={'320'} y={b.y} width={b.w} height={'4.6'} fill={'#4433B8'} />
            </Fragment>
          ))}
          <line x1={'320'} y1={'4'} x2={'320'} y2={'876'} stroke={'#1E1C24'} strokeWidth={'1'} />
          {vals.sq.map((g: DesignValue, index: number) => (
            <Fragment key={index}>
              <rect
                x={g.x}
                y={g.y}
                width={g.s}
                height={g.s}
                fill={g.unknown ? 'none' : '#1E1C24'}
                stroke={g.unknown ? '#5E5B66' : undefined}
                strokeDasharray={g.unknown ? '2 2' : undefined}
              />
            </Fragment>
          ))}
          {vals.ci.map((g: DesignValue, index: number) => (
            <Fragment key={index}>
              <circle
                cx={g.cx}
                cy={g.cy}
                r={g.r}
                fill={'none'}
                stroke={'#4433B8'}
                strokeWidth={'1.3'}
              />
            </Fragment>
          ))}
          {vals.tr.map((g: DesignValue, index: number) => (
            <Fragment key={index}>
              <polygon points={g.pts} fill={'#D9513C'} />
            </Fragment>
          ))}
          <g fontFamily={'IBM Plex Mono, monospace'} fontSize={'16'}>
            {vals.grat.map((g: DesignValue, index: number) => (
              <Fragment key={index}>
                <text x={'16'} y={g.ty} fill={'#5E5B66'}>
                  {g.s}
                </text>
              </Fragment>
            ))}
            <text x={'332'} y={'24'} fill={'#1E1C24'} letterSpacing={'1'}>
              {'PERFIL · DECLARACIONES'}
            </text>
            <text x={'332'} y={'44'} fill={'#5E5B66'}>
              {'por 0,25° de latitud · √ recuento'}
            </text>
            {vals.calls.map((c: DesignValue, index: number) => (
              <Fragment key={index}>
                <line
                  x1={c.x0}
                  y1={c.y}
                  x2={'796'}
                  y2={c.y}
                  stroke={'#1E1C24'}
                  strokeOpacity={'0.5'}
                  strokeWidth={'0.8'}
                  strokeDasharray={'3 3'}
                />
                <text x={'806'} y={c.y1} fill={'#1E1C24'} fontWeight={'500'}>
                  {c.n}
                </text>
                <text x={'806'} y={c.y2} fill={'#5E5B66'}>
                  {c.s}
                </text>
              </Fragment>
            ))}
            <text x={'600'} y={'728'} fill={'#1E1C24'} letterSpacing={'1'}>
              {'OPERACIÓN DOMINANTE'}
            </text>
            <rect x={'600'} y={'748'} width={'12'} height={'12'} fill={'#1E1C24'} />
            <text x={'624'} y={'760'} fill={'#1E1C24'}>
              {'Eliminación'}
            </text>
            <circle
              cx={'606'}
              cy={'784'}
              r={'6.5'}
              fill={'none'}
              stroke={'#4433B8'}
              strokeWidth={'1.4'}
            />
            <text x={'624'} y={'790'} fill={'#1E1C24'}>
              {'Valorización'}
            </text>
            <polygon points={'599,820 613,820 606,807'} fill={'#D9513C'} />
            <text x={'624'} y={'820'} fill={'#1E1C24'}>
              {'Recolección'}
            </text>
            <text x={'600'} y={'852'} fill={'#5E5B66'}>
              {'declarada · no es contaminación'}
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
          <span>{'Residuos_Ind 2020 · archivo de tesis · cantidades sin validar'}</span>
          <span>{'Bastián Pinto G.'}</span>
        </div>
      </div>
    </>
  );
}
