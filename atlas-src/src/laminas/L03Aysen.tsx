import { Fragment } from 'react';
import type { LaminaData } from './data';
import { valuesFor, type DesignValue, type ReferenceProps } from './ReferenceLogic';
import { calculate as calcH } from './reference/h03';
import { calculate as calcV } from './reference/v03';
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
                'Plano de Aysén con registros acuícolas y polígonos provisionales, más tres diagramas de apoyo'
              }
            >
              <rect x={'40'} y={'40'} width={vals.mapW} height={vals.mapH} fill={'#FBFAF6'} />
              <g stroke={'#E4E0EC'} strokeWidth={'0.5'}>
                {vals.minorH.map((l: DesignValue, index: number) => (
                  <Fragment key={index}>
                    <line x1={'40'} y1={l.v} x2={vals.mapR} y2={l.v} />
                  </Fragment>
                ))}
                {vals.minorV.map((l: DesignValue, index: number) => (
                  <Fragment key={index}>
                    <line x1={l.v} y1={'40'} x2={l.v} y2={vals.mapB} />
                  </Fragment>
                ))}
              </g>
              <g stroke={'#B9B2C8'} strokeWidth={'0.8'}>
                {vals.majorH.map((l: DesignValue, index: number) => (
                  <Fragment key={index}>
                    <line x1={'40'} y1={l.v} x2={vals.mapR} y2={l.v} />
                  </Fragment>
                ))}
                {vals.majorV.map((l: DesignValue, index: number) => (
                  <Fragment key={index}>
                    <line x1={l.v} y1={'40'} x2={l.v} y2={vals.mapB} />
                  </Fragment>
                ))}
              </g>
              {vals.pol.map((m: DesignValue, index: number) => (
                <Fragment key={index}>
                  <rect
                    x={m.x}
                    y={m.y}
                    width={m.s}
                    height={m.s}
                    fill={'#D9513C'}
                    fillOpacity={'0.72'}
                  />
                </Fragment>
              ))}
              {vals.rings.map((m: DesignValue, index: number) => (
                <Fragment key={index}>
                  <circle
                    cx={m.x}
                    cy={m.y}
                    r={m.r}
                    fill={'none'}
                    stroke={'#4433B8'}
                    strokeWidth={'1'}
                  />
                </Fragment>
              ))}
              {vals.dots.map((m: DesignValue, index: number) => (
                <Fragment key={index}>
                  <circle cx={m.x} cy={m.y} r={m.r} fill={m.fill} />
                </Fragment>
              ))}
              <g fontFamily={'IBM Plex Mono, monospace'} fontSize={'11'} fill={'#5E5B66'}>
                {vals.majorH.map((l: DesignValue, index: number) => (
                  <Fragment key={index}>
                    <text x={'46'} y={l.t}>
                      {l.s}
                    </text>
                  </Fragment>
                ))}
                {vals.majorV.map((l: DesignValue, index: number) => (
                  <Fragment key={index}>
                    <text x={l.t} y={'32'} textAnchor={'middle'}>
                      {l.s}
                    </text>
                  </Fragment>
                ))}
              </g>
              <g fontFamily={'IBM Plex Mono, monospace'} fontSize={'11'} fill={'#1E1C24'}>
                {vals.places.map((p: DesignValue, index: number) => (
                  <Fragment key={index}>
                    <rect x={p.bx} y={p.by} width={'6'} height={'6'} fill={'#1E1C24'} />
                    <line
                      x1={p.x}
                      y1={p.y}
                      x2={p.lx}
                      y2={p.ly}
                      stroke={'#1E1C24'}
                      strokeOpacity={'0.5'}
                      strokeWidth={'0.7'}
                      strokeDasharray={'3 3'}
                    />
                    <text x={p.tx} y={p.ly} fontWeight={'500'}>
                      {p.s}
                    </text>
                  </Fragment>
                ))}
                <polygon points={'520,96 528,74 536,96 528,90'} fill={'#1E1C24'} />
                <text x={'528'} y={'112'} textAnchor={'middle'}>
                  {'N'}
                </text>
                <rect x={'60'} y={'872'} width={'74'} height={'4'} fill={'#1E1C24'} />
                <rect
                  x={'134'}
                  y={'872'}
                  width={'74'}
                  height={'4'}
                  fill={'none'}
                  stroke={'#1E1C24'}
                  strokeWidth={'0.8'}
                />
                <text x={'60'} y={'894'}>
                  {'0'}
                </text>
                <text x={'134'} y={'894'} textAnchor={'middle'}>
                  {'25'}
                </text>
                <text x={'208'} y={'894'} textAnchor={'middle'}>
                  {'50 km'}
                </text>
                <text x={'40'} y={'932'} fill={'#5E5B66'}>
                  {'Sin línea de costa: pendiente cartografía detallada con licencia'}
                </text>
              </g>
              <g fontFamily={'IBM Plex Mono, monospace'} fontSize={'11'}>
                <text x={'620'} y={'52'} fill={'#1E1C24'} letterSpacing={'1.4'}>
                  {'A · ' + vals.nPolygons + ' POLÍGONOS PROVISIONALES'}
                </text>
                <text x={'620'} y={'68'} fill={'#5E5B66'}>
                  {'ordenados por superficie · altura ∝ √ SUPERFICIE'}
                </text>
                <line
                  x1={'620'}
                  y1={'290'}
                  x2={'1200'}
                  y2={'290'}
                  stroke={'#1E1C24'}
                  strokeWidth={'0.8'}
                />
                {vals.bars.map((b: DesignValue, index: number) => (
                  <Fragment key={index}>
                    <rect x={b.x} y={b.y} width={'1.3'} height={b.h} fill={'#D9513C'} />
                  </Fragment>
                ))}
                <text x={'626'} y={'88'} fill={'#1E1C24'}>
                  {vals.nSurfaceMax + '*'}
                </text>
                <text x={'620'} y={'310'} fill={'#5E5B66'}>
                  {'Σ ' + vals.nSurface + '*  ·  hoja D3: 1.104 ha  ·  sin reconciliar'}
                </text>
                <text x={'620'} y={'372'} fill={'#1E1C24'} letterSpacing={'1.4'}>
                  {'B · REGISTROS ACUÍCOLAS POR COMUNA · 2020'}
                </text>
                {vals.comunas.map((c: DesignValue, index: number) => (
                  <Fragment key={index}>
                    <text x={'620'} y={c.ty} fill={'#1E1C24'}>
                      {c.s}
                    </text>
                    <rect x={'730'} y={c.y} width={c.w} height={'14'} fill={'#4433B8'} />
                    <text x={c.nx} y={c.ty} fill={'#1E1C24'}>
                      {c.n}
                    </text>
                  </Fragment>
                ))}
                <text x={'620'} y={'572'} fill={'#1E1C24'} letterSpacing={'1.4'}>
                  {'C · CONCESIONES ACS · ' + vals.nAcs + ' CÓDIGOS'}
                </text>
                <text x={'620'} y={'588'} fill={'#5E5B66'}>
                  {'1 punto = 3 concesiones · listado sin coordenadas'}
                </text>
                {vals.acs.map((d: DesignValue, index: number) => (
                  <Fragment key={index}>
                    <circle
                      cx={d.x}
                      cy={d.y}
                      r={'2.6'}
                      fill={d.fill}
                      fillOpacity={d.opacity ?? 1}
                    />
                  </Fragment>
                ))}
                {vals.acsLab.map((t: DesignValue, index: number) => (
                  <Fragment key={index}>
                    <text x={t.x} y={'806'} fill={'#1E1C24'} fontWeight={'500'}>
                      {t.s}
                    </text>
                    <text x={t.x} y={'822'} fill={'#5E5B66'}>
                      {t.n}
                    </text>
                  </Fragment>
                ))}
                <text x={'620'} y={'880'} fill={'#5E5B66'}>
                  {'No se ubican en el mapa: no hay coordenadas ni cruce'}
                </text>
                <text x={'620'} y={'896'} fill={'#5E5B66'}>
                  {'validado entre código de centro y código VU.'}
                </text>
              </g>
              <path d={vals.mapTicks} fill={'none'} stroke={'#1E1C24'} strokeWidth={'0.9'} />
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
              <span style={{ color: '#5E5B66' }}>{'03 / 05'}</span>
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
                {'PLANTA · ESCALA GRÁFICA'}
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
                {'Los canales'}
                <br />
                {'de Aysén'}
              </h1>
              <p style={{ margin: '0', fontSize: '15px', lineHeight: '1.42', color: '#3B3842' }}>
                {
                  'Sin línea de costa, los propios registros dibujan el archipiélago. Cada anillo es un punto con declaraciones acuícolas de 2020; cada cuadrado coral, un polígono provisional.'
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
                    <circle cx={'7'} cy={'7'} r={'5.5'} fill={'none'} stroke={'#4433B8'} />
                  </svg>
                  <span>{'Acuicultura marina · r ∝ √ registros'}</span>
                </div>
                <div style={{ display: 'flex', gap: '10px', alignItems: 'center' }}>
                  <svg width={'14'} height={'14'} aria-hidden={'true'}>
                    <circle cx={'7'} cy={'7'} r={'3.5'} fill={'#1E1C24'} />
                  </svg>
                  <span>{'Agua dulce'}</span>
                </div>
                <div style={{ display: 'flex', gap: '10px', alignItems: 'center' }}>
                  <svg width={'14'} height={'14'} aria-hidden={'true'}>
                    <circle cx={'7'} cy={'7'} r={'3.5'} fill={'#D9513C'} />
                  </svg>
                  <span>{'Procesamiento'}</span>
                </div>
                <div style={{ display: 'flex', gap: '10px', alignItems: 'center' }}>
                  <svg width={'14'} height={'14'} aria-hidden={'true'}>
                    <rect
                      x={'2'}
                      y={'2'}
                      width={'10'}
                      height={'10'}
                      fill={'#D9513C'}
                      fillOpacity={'0.72'}
                    />
                  </svg>
                  <span>{'Polígono provisional · ∝ √ SUPERFICIE'}</span>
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
                  'CRS de origen inferidos (3857 y 32718). Polígonos sin vincular a concesiones ACS.'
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
                  {'EXTENSIÓN'}
                </div>
                {'43,75°–46,4° S'}
              </div>
              <div style={{ padding: '10px 14px', borderRight: '1px solid #CFCBD9' }}>
                <div
                  style={{
                    fontFamily: "'IBM Plex Mono', monospace",
                    fontSize: '11px',
                    color: '#5E5B66',
                  }}
                >
                  {'FUENTE'}
                </div>
                {'Archivo de tesis'}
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
                <span style={{ fontSize: '22px', fontWeight: '600' }}>{'03'}</span>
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
          <span style={{ color: '#5E5B66' }}>{'03 / 05'}</span>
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
            {'PLANTA · REGIÓN DE AYSÉN'}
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
            {'Los canales'}
            <br />
            {'de Aysén'}
          </h1>
          <p style={{ margin: '0', fontSize: '26px', lineHeight: '1.3', color: '#3B3842' }}>
            {'Sin línea de costa, los registros dibujan el archipiélago. Cisnes y Aysén reúnen ' +
              vals.nCisnesAysen +
              ' de ' +
              vals.nAysen +
              ' registros acuícolas: el ' +
              vals.nAysenPercent +
              '.'}
          </p>
        </div>
        <svg
          width={'960'}
          height={'880'}
          viewBox={'0 0 960 880'}
          role={'img'}
          aria-label={
            'Plano de Aysén con registros acuícolas y polígonos provisionales, y tres diagramas de apoyo'
          }
        >
          <rect x={'0'} y={'0'} width={vals.mapW} height={'880'} fill={'#FBFAF6'} />
          <g stroke={'#E4E0EC'} strokeWidth={'0.6'}>
            {vals.minor.map((l: DesignValue, index: number) => (
              <Fragment key={index}>
                <line x1={l.x1} y1={l.y1} x2={l.x2} y2={l.y2} />
              </Fragment>
            ))}
          </g>
          <g stroke={'#B9B2C8'} strokeWidth={'0.9'}>
            {vals.major.map((l: DesignValue, index: number) => (
              <Fragment key={index}>
                <line x1={l.x1} y1={l.y1} x2={l.x2} y2={l.y2} />
              </Fragment>
            ))}
          </g>
          <g stroke={'#1E1C24'} strokeWidth={'1.2'} fill={'none'}>
            <path d={'M0,14 V0 H14'} />
            <path d={vals.tr} />
            <path d={'M0,866 V880 H14'} />
            <path d={vals.br} />
          </g>
          {vals.pol.map((m: DesignValue, index: number) => (
            <Fragment key={index}>
              <rect
                x={m.x}
                y={m.y}
                width={m.s}
                height={m.s}
                fill={'#D9513C'}
                fillOpacity={'0.72'}
              />
            </Fragment>
          ))}
          {vals.rings.map((m: DesignValue, index: number) => (
            <Fragment key={index}>
              <circle
                cx={m.x}
                cy={m.y}
                r={m.r}
                fill={'none'}
                stroke={'#4433B8'}
                strokeWidth={'1.1'}
              />
            </Fragment>
          ))}
          {vals.dots.map((m: DesignValue, index: number) => (
            <Fragment key={index}>
              <circle cx={m.x} cy={m.y} r={'4.5'} fill={m.fill} />
            </Fragment>
          ))}
          <g fontFamily={'IBM Plex Mono, monospace'} fontSize={'16'}>
            {vals.majorLab.map((t: DesignValue, index: number) => (
              <Fragment key={index}>
                <text x={t.x} y={t.y} fill={'#5E5B66'}>
                  {t.s}
                </text>
              </Fragment>
            ))}
            {vals.places.map((p: DesignValue, index: number) => (
              <Fragment key={index}>
                <rect x={p.bx} y={p.by} width={'7'} height={'7'} fill={'#1E1C24'} />
                <line
                  x1={p.x}
                  y1={p.y}
                  x2={p.lx}
                  y2={p.ly}
                  stroke={'#1E1C24'}
                  strokeOpacity={'0.5'}
                  strokeWidth={'0.8'}
                  strokeDasharray={'3 3'}
                />
                <text x={p.tx} y={p.ty} fill={'#1E1C24'} fontWeight={'500'} textAnchor={p.a}>
                  {p.s}
                </text>
              </Fragment>
            ))}
            <text x={'556'} y={'18'} fill={'#1E1C24'} letterSpacing={'1'}>
              {'A · REGISTROS POR COMUNA'}
            </text>
            {vals.comunas.map((c: DesignValue, index: number) => (
              <Fragment key={index}>
                <text x={'556'} y={c.ty} fill={'#1E1C24'}>
                  {c.s}
                </text>
                <text x={'960'} y={c.ty} fill={'#1E1C24'} textAnchor={'end'}>
                  {c.n}
                </text>
                <rect x={'556'} y={c.y} width={c.w} height={'12'} fill={'#4433B8'} />
              </Fragment>
            ))}
            <text x={'556'} y={'300'} fill={'#1E1C24'} letterSpacing={'1'}>
              {'B · ' + vals.nPolygons + ' POLÍGONOS PROVISIONALES'}
            </text>
            <text x={'556'} y={'322'} fill={'#5E5B66'}>
              {'por superficie · altura ∝ √ SUPERFICIE'}
            </text>
            {vals.bars.map((b: DesignValue, index: number) => (
              <Fragment key={index}>
                <rect x={b.x} y={b.y} width={'1'} height={b.h} fill={'#D9513C'} />
              </Fragment>
            ))}
            <line
              x1={'556'}
              y1={'500'}
              x2={'960'}
              y2={'500'}
              stroke={'#1E1C24'}
              strokeWidth={'0.8'}
            />
            <text x={'556'} y={'526'} fill={'#5E5B66'}>
              {'Σ ' + vals.nSurface + '* · D3: 1.104 ha'}
            </text>
            <text x={'556'} y={'590'} fill={'#1E1C24'} letterSpacing={'1'}>
              {'C · CONCESIONES ACS'}
            </text>
            <text x={'556'} y={'612'} fill={'#5E5B66'}>
              {'1 punto = 5 concesiones'}
            </text>
            {vals.acs.map((d: DesignValue, index: number) => (
              <Fragment key={index}>
                <circle cx={d.x} cy={d.y} r={'3'} fill={d.fill} fillOpacity={d.opacity ?? 1} />
              </Fragment>
            ))}
            {vals.acsLab.map((t: DesignValue, index: number) => (
              <Fragment key={index}>
                <text x={t.x} y={'780'} fill={'#1E1C24'} fontWeight={'500'}>
                  {t.s}
                </text>
                <text x={t.x} y={'802'} fill={'#5E5B66'}>
                  {t.n}
                </text>
              </Fragment>
            ))}
            <text x={'556'} y={'850'} fill={'#5E5B66'}>
              {'sin coordenadas: no se ubican'}
            </text>
            <text x={'556'} y={'872'} fill={'#5E5B66'}>
              {'en el mapa'}
            </text>
          </g>
          <g fontFamily={'IBM Plex Mono, monospace'} fontSize={'16'}>
            <circle
              cx={'24'}
              cy={'790'}
              r={'7'}
              fill={'none'}
              stroke={'#4433B8'}
              strokeWidth={'1.3'}
            />
            <text x={'40'} y={'795'} fill={'#1E1C24'}>
              {'acuicultura marina'}
            </text>
            <rect
              x={'18'}
              y={'812'}
              width={'12'}
              height={'12'}
              fill={'#D9513C'}
              fillOpacity={'0.72'}
            />
            <text x={'40'} y={'823'} fill={'#1E1C24'}>
              {'polígono provisional'}
            </text>
            <circle cx={'24'} cy={'846'} r={'4.5'} fill={'#1E1C24'} />
            <text x={'40'} y={'851'} fill={'#1E1C24'}>
              {'agua dulce'}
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
          <span>{'Archivo de tesis · 2020 · CRS inferido · sin línea de costa'}</span>
          <span>{'Bastián Pinto G.'}</span>
        </div>
      </div>
    </>
  );
}
