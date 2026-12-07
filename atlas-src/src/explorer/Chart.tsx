import { useEffect, useRef } from 'react';
import * as echarts from 'echarts/core';
import { BarChart, LineChart, HeatmapChart, SankeyChart } from 'echarts/charts';
import {
  GridComponent,
  TooltipComponent,
  LegendComponent,
  VisualMapComponent,
} from 'echarts/components';
import { SVGRenderer } from 'echarts/renderers';
echarts.use([
  BarChart,
  LineChart,
  HeatmapChart,
  SankeyChart,
  GridComponent,
  TooltipComponent,
  LegendComponent,
  VisualMapComponent,
  SVGRenderer,
]);
export function Chart({
  option,
  height = 300,
  onSelect,
  label,
}: {
  option: echarts.EChartsCoreOption;
  height?: number;
  onSelect?: (name: string) => void;
  label: string;
}) {
  const el = useRef<HTMLDivElement>(null),
    chart = useRef<echarts.ECharts | null>(null),
    click = useRef(onSelect);
  click.current = onSelect;
  useEffect(() => {
    if (!el.current) return;
    const c = echarts.init(el.current, undefined, { renderer: 'svg' });
    chart.current = c;
    c.on('click', (p: unknown) => {
      const e = p as { name?: string };
      if (e.name) click.current?.(e.name);
    });
    const ro = new ResizeObserver(() => c.resize());
    ro.observe(el.current);
    return () => {
      ro.disconnect();
      c.dispose();
      chart.current = null;
    };
  }, []);
  useEffect(() => {
    chart.current?.setOption(
      {
        animation: false,
        textStyle: { fontFamily: 'Arial, sans-serif', fontSize: 13, color: '#29282c' },
        ...option,
      },
      { notMerge: true },
    );
  }, [option]);
  const minWidth = label.startsWith('Flujos') ? 950 : label.startsWith('Matriz') ? 740 : 0;
  return (
    <>
      <div
        className="chart-scroll"
        tabIndex={minWidth ? 0 : undefined}
        role={minWidth ? 'region' : undefined}
        aria-label={minWidth ? 'Desplazamiento horizontal de ' + label : undefined}
      >
        <div ref={el} style={{ height, width: '100%', minWidth }} role="img" aria-label={label} />
      </div>
      {minWidth > 0 && (
        <p className="mobile-chart-hint small-note">
          Desliza horizontalmente para explorar el gráfico completo.
        </p>
      )}
    </>
  );
}
