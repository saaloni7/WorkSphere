import type { TooltipProps } from "recharts";

export function ChartTooltip({ active, payload, label }: TooltipProps<number, string>) {
  if (!active || !payload?.length) return null;
  return (
    <div className="rounded-md border border-ws-dark-300 bg-ws-dark-100 px-3 py-2 text-xs shadow-lg">
      {label !== undefined && (
        <p className="mb-1 font-semibold text-ws-dark-800">{String(label)}</p>
      )}
      {payload.map((item) => (
        <div key={`${item.name}`} className="flex items-center gap-2 text-ws-dark-700">
          <span
            className="inline-block h-2 w-2 rounded-full"
            style={{ background: item.color }}
          />
          <span className="text-ws-dark-600">{item.name}:</span>
          <span className="font-semibold text-ws-dark-800">{item.value}</span>
        </div>
      ))}
    </div>
  );
}
