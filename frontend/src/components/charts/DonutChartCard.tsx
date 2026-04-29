import { Cell, Pie, PieChart, ResponsiveContainer, Tooltip } from "recharts";

import { ChartTooltip } from "./ChartTooltip";

export interface DonutSlice {
  name: string;
  value: number;
  color: string;
}

interface DonutChartCardProps {
  data: DonutSlice[];
  centerLabel?: string;
  centerValue?: string | number;
  height?: number;
  innerRadius?: number;
  outerRadius?: number;
}

export function DonutChartCard({
  data,
  centerLabel,
  centerValue,
  height = 240,
  innerRadius = 58,
  outerRadius = 90,
}: DonutChartCardProps) {
  return (
    <div className="relative" style={{ height }}>
      <ResponsiveContainer width="100%" height="100%">
        <PieChart>
          <Tooltip content={<ChartTooltip />} />
          <Pie
            data={data}
            innerRadius={innerRadius}
            outerRadius={outerRadius}
            paddingAngle={2}
            dataKey="value"
            stroke="none"
          >
            {data.map((entry) => (
              <Cell key={entry.name} fill={entry.color} />
            ))}
          </Pie>
        </PieChart>
      </ResponsiveContainer>
      {(centerLabel || centerValue !== undefined) && (
        <div className="pointer-events-none absolute inset-0 flex flex-col items-center justify-center text-center">
          {centerValue !== undefined && (
            <span className="font-heading text-2xl font-bold text-ws-dark-800">
              {centerValue}
            </span>
          )}
          {centerLabel && (
            <span className="text-xs uppercase tracking-wide text-ws-dark-600">
              {centerLabel}
            </span>
          )}
        </div>
      )}
    </div>
  );
}
