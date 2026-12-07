import { Fragment } from 'react';
import type { LaminaData } from './data';
import { valuesFor, type DesignValue, type ReferenceProps } from './ReferenceLogic';
import { calculate as calcH } from './reference/h01';
import { calculate as calcV } from './reference/v01';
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
                'Secuencia de cuatro planos: Chile, macrozona sur, Aysén y Puerto Chacabuco, cada uno con su unidad de lectura'
              }
            >
              <g
                fontFamily={'IBM Plex Sans Condensed, sans-serif'}
                fontSize={'34'}
                fontWeight={'300'}
                fill={'#1E1C24'}
              >
                <text x={'290'} y={'92'}>
                  {'A cada escala, una unidad distinta:'}
                </text>
                <text x={'290'} y={'132'}>
                  {'la celda agrega, el punto ubica,'}
                </text>
                <text x={'290'} y={'172'} fill={'#4433B8'}>
                  {'el polígono dibuja.'}
                </text>
              </g>
              <g stroke={'#D3CEDC'} strokeWidth={'0.7'} strokeDasharray={'2 6'}>
                {vals.guides.map((l: DesignValue, index: number) => (
                  <Fragment key={index}>
                    <line x1={l.x1} y1={l.y1} x2={l.x2} y2={l.y2} />
                  </Fragment>
                ))}
              </g>
              {vals.frames.map((p: DesignValue, index: number) => (
                <Fragment key={index}>
                  <rect x={p.x} y={p.y} width={p.w} height={p.h} fill={'#ECE9E1'} />
                </Fragment>
              ))}
              <g stroke={'#1E1C24'} strokeWidth={'0.9'} fill={'none'}>
                {vals.ticks.map((t: DesignValue, index: number) => (
                  <Fragment key={index}>
                    <path d={t} />
                  </Fragment>
                ))}
              </g>
              <svg
                x={vals.f1.x}
                y={vals.f1.y}
                width={vals.f1.w}
                height={vals.f1.h}
                viewBox={vals.f1.vb}
              >
                {vals.chl1.map((r: DesignValue, index: number) => (
                  <Fragment key={index}>
                    <polygon points={r} fill={'#F7F5EF'} stroke={'#C9C4D3'} strokeWidth={'0.7'} />
                  </Fragment>
                ))}
                {vals.m1.map((m: DesignValue, index: number) => (
                  <Fragment key={index}>
                    <rect x={m.x} y={m.y} width={m.s} height={m.s} fill={'#4433B8'} />
                  </Fragment>
                ))}
              </svg>
              <svg
                x={vals.f2.x}
                y={vals.f2.y}
                width={vals.f2.w}
                height={vals.f2.h}
                viewBox={vals.f2.vb}
              >
                {vals.chl2.map((r: DesignValue, index: number) => (
                  <Fragment key={index}>
                    <polygon points={r} fill={'#F7F5EF'} stroke={'#C9C4D3'} strokeWidth={'0.7'} />
                  </Fragment>
                ))}
                {vals.m2.map((m: DesignValue, index: number) => (
                  <Fragment key={index}>
                    <rect x={m.x} y={m.y} width={m.s} height={m.s} fill={m.fill} />
                  </Fragment>
                ))}
              </svg>
              <svg
                x={vals.f3.x}
                y={vals.f3.y}
                width={vals.f3.w}
                height={vals.f3.h}
                viewBox={vals.f3.vb}
              >
                <g stroke={'#E4E0EC'} strokeWidth={'0.6'}>
                  {vals.g3.map((l: DesignValue, index: number) => (
                    <Fragment key={index}>
                      <line x1={l.x1} y1={l.y1} x2={l.x2} y2={l.y2} />
                    </Fragment>
                  ))}
                </g>
                {vals.m3.map((m: DesignValue, index: number) => (
                  <Fragment key={index}>
                    <circle
                      cx={m.x}
                      cy={m.y}
                      r={m.r}
                      fill={m.fill}
                      stroke={m.stroke}
                      strokeWidth={'0.8'}
                    />
                  </Fragment>
                ))}
              </svg>
              <svg
                x={vals.f4.x}
                y={vals.f4.y}
                width={vals.f4.w}
                height={vals.f4.h}
                viewBox={vals.f4.vb}
              >
                <g stroke={'#E4E0EC'} strokeWidth={'0.6'}>
                  {vals.g4.map((l: DesignValue, index: number) => (
                    <Fragment key={index}>
                      <line x1={l.x1} y1={l.y1} x2={l.x2} y2={l.y2} />
                    </Fragment>
                  ))}
                </g>
                {vals.m4p.map((m: DesignValue, index: number) => (
                  <Fragment key={index}>
                    <polygon
                      points={m.pts}
                      fill={'#D9513C'}
                      fillOpacity={'0.72'}
                      stroke={'#1E1C24'}
                      strokeWidth={'0.7'}
                    />
                  </Fragment>
                ))}
                {vals.m4r.map((m: DesignValue, index: number) => (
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
              </svg>
              {vals.wins.map((w: DesignValue, index: number) => (
                <Fragment key={index}>
                  <rect
                    x={w.x}
                    y={w.y}
                    width={w.w}
                    height={w.h}
                    fill={'#4433B8'}
                    fillOpacity={'0.08'}
                    stroke={'#4433B8'}
                    strokeOpacity={'0.7'}
                    strokeWidth={'0.8'}
                    strokeDasharray={'3 3'}
                  />
                </Fragment>
              ))}
              <g
                stroke={'#4433B8'}
                strokeOpacity={'0.45'}
                strokeWidth={'0.9'}
                strokeDasharray={'4 4'}
                fill={'none'}
              >
                {vals.links.map((l: DesignValue, index: number) => (
                  <Fragment key={index}>
                    <path d={l.d} />
                  </Fragment>
                ))}
              </g>
              <g fontFamily={'IBM Plex Mono, monospace'} fontSize={'11'} fill={'#4433B8'}>
                {vals.zl.map((z: DesignValue, index: number) => (
                  <Fragment key={index}>
                    <circle cx={z.ex} cy={z.ey} r={'2.2'} />
                    <text x={z.x} y={z.y} letterSpacing={'1'}>
                      {z.s}
                    </text>
                  </Fragment>
                ))}
              </g>
              <g fontFamily={'IBM Plex Mono, monospace'} fontSize={'11'} fill={'#1E1C24'}>
                {vals.labels4.map((t: DesignValue, index: number) => (
                  <Fragment key={index}>
                    <line
                      x1={t.x}
                      y1={t.y}
                      x2={t.lx}
                      y2={t.ly}
                      stroke={'#1E1C24'}
                      strokeOpacity={'0.5'}
                      strokeWidth={'0.7'}
                      strokeDasharray={'3 3'}
                    />
                    <line
                      x1={t.lx}
                      y1={t.ly}
                      x2={t.hx2}
                      y2={t.ly}
                      stroke={'#1E1C24'}
                      strokeWidth={'0.6'}
                    />
                    <circle cx={t.x} cy={t.y} r={'1.8'} fill={'#1E1C24'} />
                    <text x={t.tx} y={t.ty} textAnchor={t.anchor}>
                      {t.s}
                    </text>
                  </Fragment>
                ))}
                {vals.heads.map((h: DesignValue, index: number) => (
                  <Fragment key={index}>
                    <text x={h.x} y={h.y1} fontWeight={'500'} letterSpacing={'1.4'}>
                      {h.n}
                    </text>
                    <line
                      x1={h.x}
                      y1={h.hy}
                      x2={h.hx2}
                      y2={h.hy}
                      stroke={'#1E1C24'}
                      strokeWidth={'0.6'}
                    />
                    <text x={h.x} y={h.y2} fill={'#5E5B66'}>
                      {h.e}
                    </text>
                    <line
                      x1={h.x}
                      y1={'792'}
                      x2={h.hx2}
                      y2={'792'}
                      stroke={'#1E1C24'}
                      strokeWidth={'0.6'}
                    />
                    <text
                      x={h.x}
                      y={'806'}
                      fontWeight={'500'}
                      letterSpacing={'1.2'}
                      fill={'#4433B8'}
                    >
                      {h.unit}
                    </text>
                    <text x={h.x} y={'822'} fill={'#3B3842'}>
                      {h.count}
                    </text>
                    <rect x={h.x} y={'838'} width={h.bar} height={'4'} fill={'#1E1C24'} />
                    <text x={h.x} y={'858'} fill={'#5E5B66'}>
                      {h.km}
                    </text>
                  </Fragment>
                ))}
                <text x={'40'} y={'910'} fill={'#5E5B66'}>
                  {
                    'Cada ventana punteada se amplía en el plano siguiente · norte arriba en todos los planos · WGS84, CRS de origen inferido'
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
              <span style={{ color: '#5E5B66' }}>{'01 / 05'}</span>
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
                {'SECUENCIA DE ESCALAS'}
              </span>
              <h1
                style={{
                  margin: '0',
                  fontWeight: '300',
                  fontSize: '50px',
                  lineHeight: '0.95',
                  letterSpacing: '-0.01em',
                }}
              >
                {'Cuatro escalas, cuatro unidades'}
              </h1>
              <p style={{ margin: '0', fontSize: '15px', lineHeight: '1.42', color: '#3B3842' }}>
                {
                  'El acercamiento como método. Al cambiar de escala, cambia lo que se puede afirmar: la celda resume declaraciones de todo el país, el punto las ubica en los canales y el polígono dibuja las superficies provisionales frente a Puerto Chacabuco.'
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
                    <rect x={'2'} y={'2'} width={'10'} height={'10'} fill={'#4433B8'} />
                  </svg>
                  <span>{'Celda · ∝ √ recuento'}</span>
                </div>
                <div style={{ display: 'flex', gap: '10px', alignItems: 'center' }}>
                  <svg width={'14'} height={'14'} aria-hidden={'true'}>
                    <rect x={'2'} y={'2'} width={'10'} height={'10'} fill={'#1E1C24'} />
                  </svg>
                  <span>{'Acuicultura de agua dulce'}</span>
                </div>
                <div style={{ display: 'flex', gap: '10px', alignItems: 'center' }}>
                  <svg width={'14'} height={'14'} aria-hidden={'true'}>
                    <circle cx={'7'} cy={'7'} r={'5.5'} fill={'none'} stroke={'#4433B8'} />
                  </svg>
                  <span>{'Punto · acuicultura marina'}</span>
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
                      stroke={'#1E1C24'}
                      strokeWidth={'0.7'}
                    />
                  </svg>
                  <span>{'Procesamiento · polígono prov.'}</span>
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
                      strokeDasharray={'3 2'}
                    />
                  </svg>
                  <span>{'Ventana ampliada'}</span>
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
                  {'CRS'}
                </div>
                {'WGS84 · origen inferido'}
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
                {'Archivo de tesis · 2020'}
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
                <span style={{ fontSize: '22px', fontWeight: '600' }}>{'01'}</span>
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
          <span style={{ color: '#5E5B66' }}>{'01 / 05'}</span>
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
            {'SECUENCIA DE ESCALAS'}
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
            {'Cuatro escalas,'}
            <br />
            {'cuatro unidades'}
          </h1>
          <p style={{ margin: '0', fontSize: '26px', lineHeight: '1.3', color: '#3B3842' }}>
            {
              'Al acercarse cambia lo que se puede afirmar: la celda agrega, el punto ubica, el polígono dibuja.'
            }
          </p>
        </div>
        <svg
          width={'960'}
          height={'880'}
          viewBox={'0 0 960 880'}
          role={'img'}
          aria-label={'Cuatro planos encadenados: Chile, sur, Aysén y Puerto Chacabuco'}
        >
          {vals.frames.map((p: DesignValue, index: number) => (
            <Fragment key={index}>
              <rect x={p.x} y={p.y} width={p.w} height={p.h} fill={'#ECE9E1'} />
            </Fragment>
          ))}
          <svg
            x={vals.f1.x}
            y={vals.f1.y}
            width={vals.f1.w}
            height={vals.f1.h}
            viewBox={vals.f1.vb}
          >
            {vals.chl1.map((r: DesignValue, index: number) => (
              <Fragment key={index}>
                <polygon points={r} fill={'#F7F5EF'} stroke={'#C9C4D3'} strokeWidth={'0.8'} />
              </Fragment>
            ))}
            {vals.m1.map((m: DesignValue, index: number) => (
              <Fragment key={index}>
                <rect x={m.x} y={m.y} width={m.s} height={m.s} fill={'#4433B8'} />
              </Fragment>
            ))}
          </svg>
          <svg
            x={vals.f2.x}
            y={vals.f2.y}
            width={vals.f2.w}
            height={vals.f2.h}
            viewBox={vals.f2.vb}
          >
            {vals.chl2.map((r: DesignValue, index: number) => (
              <Fragment key={index}>
                <polygon points={r} fill={'#F7F5EF'} stroke={'#C9C4D3'} strokeWidth={'0.8'} />
              </Fragment>
            ))}
            {vals.m2.map((m: DesignValue, index: number) => (
              <Fragment key={index}>
                <rect x={m.x} y={m.y} width={m.s} height={m.s} fill={m.fill} />
              </Fragment>
            ))}
          </svg>
          <svg
            x={vals.f3.x}
            y={vals.f3.y}
            width={vals.f3.w}
            height={vals.f3.h}
            viewBox={vals.f3.vb}
          >
            {vals.m3.map((m: DesignValue, index: number) => (
              <Fragment key={index}>
                <circle
                  cx={m.x}
                  cy={m.y}
                  r={m.r}
                  fill={m.fill}
                  stroke={m.stroke}
                  strokeWidth={'0.9'}
                />
              </Fragment>
            ))}
          </svg>
          <svg
            x={vals.f4.x}
            y={vals.f4.y}
            width={vals.f4.w}
            height={vals.f4.h}
            viewBox={vals.f4.vb}
          >
            {vals.m4p.map((m: DesignValue, index: number) => (
              <Fragment key={index}>
                <polygon
                  points={m.pts}
                  fill={'#D9513C'}
                  fillOpacity={'0.72'}
                  stroke={'#1E1C24'}
                  strokeWidth={'0.8'}
                />
              </Fragment>
            ))}
            {vals.m4r.map((m: DesignValue, index: number) => (
              <Fragment key={index}>
                <circle
                  cx={m.x}
                  cy={m.y}
                  r={m.r}
                  fill={'none'}
                  stroke={'#4433B8'}
                  strokeWidth={'1.2'}
                />
              </Fragment>
            ))}
          </svg>
          <g stroke={'#1E1C24'} strokeWidth={'1'} fill={'none'}>
            {vals.ticks.map((t: DesignValue, index: number) => (
              <Fragment key={index}>
                <path d={t} />
              </Fragment>
            ))}
          </g>
          {vals.wins.map((w: DesignValue, index: number) => (
            <Fragment key={index}>
              <rect
                x={w.x}
                y={w.y}
                width={w.w}
                height={w.h}
                fill={'#4433B8'}
                fillOpacity={'0.08'}
                stroke={'#4433B8'}
                strokeOpacity={'0.7'}
                strokeWidth={'1'}
                strokeDasharray={'4 3'}
              />
            </Fragment>
          ))}
          <g
            stroke={'#4433B8'}
            strokeOpacity={'0.45'}
            strokeWidth={'1.2'}
            strokeDasharray={'4 4'}
            fill={'none'}
          >
            {vals.links.map((l: DesignValue, index: number) => (
              <Fragment key={index}>
                <path d={l.d} />
              </Fragment>
            ))}
          </g>
          <g fontFamily={'IBM Plex Mono, monospace'} fontSize={'16'}>
            {vals.links.map((l: DesignValue, index: number) => (
              <Fragment key={index}>
                <circle cx={l.ex} cy={l.ey} r={'3'} fill={'#4433B8'} />
                <rect x={l.bx} y={l.by} width={'48'} height={'22'} fill={'#F3F1EA'} />
                <text x={l.tx} y={l.ty} textAnchor={'middle'} fill={'#4433B8'}>
                  {l.s}
                </text>
              </Fragment>
            ))}
            {vals.heads.map((h: DesignValue, index: number) => (
              <Fragment key={index}>
                <text
                  x={h.x}
                  y={h.y1}
                  fontSize={'18'}
                  fontWeight={'500'}
                  fill={'#1E1C24'}
                  letterSpacing={'1'}
                >
                  {h.n}
                </text>
                <text x={h.x} y={h.y2} fill={'#4433B8'}>
                  {h.u}
                </text>
                <text x={h.x} y={h.y3} fill={'#5E5B66'}>
                  {h.c}
                </text>
              </Fragment>
            ))}
            {vals.labels4.map((t: DesignValue, index: number) => (
              <Fragment key={index}>
                <line
                  x1={t.x}
                  y1={t.y}
                  x2={t.lx}
                  y2={t.ly}
                  stroke={'#1E1C24'}
                  strokeOpacity={'0.5'}
                  strokeWidth={'0.8'}
                  strokeDasharray={'3 3'}
                />
                <line
                  x1={t.lx}
                  y1={t.ly}
                  x2={t.hx2}
                  y2={t.ly}
                  stroke={'#1E1C24'}
                  strokeWidth={'0.7'}
                />
                <circle cx={t.x} cy={t.y} r={'2.2'} fill={'#1E1C24'} />
                <text x={t.tx} y={t.ty} textAnchor={t.anchor} fill={'#1E1C24'}>
                  {t.s}
                </text>
              </Fragment>
            ))}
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
          <span>{'Archivo de tesis · 2020 · WGS84, CRS de origen inferido'}</span>
          <span>{'Bastián Pinto G.'}</span>
        </div>
      </div>
    </>
  );
}
