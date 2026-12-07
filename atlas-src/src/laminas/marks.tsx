export function Ticks({
  x,
  y,
  width,
  height,
  size = 12,
}: {
  x: number;
  y: number;
  width: number;
  height: number;
  size?: number;
}) {
  return (
    <path
      d={`M${x} ${y + size}V${y}H${x + size}M${x + width - size} ${y}H${x + width}V${y + size}M${x} ${y + height - size}V${y + height}H${x + size}M${x + width - size} ${y + height}H${x + width}V${y + height - size}`}
      fill="none"
      stroke="var(--ink)"
      strokeWidth={0.8}
    />
  );
}
export function DashedLink({ d }: { d: string }) {
  return (
    <path d={d} fill="none" stroke="var(--violet)" strokeOpacity={0.45} strokeDasharray="4 4" />
  );
}
