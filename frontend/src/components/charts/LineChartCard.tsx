import {
  CartesianGrid,
  Legend,
  Line,
  LineChart,
  ResponsiveContainer,
  Tooltip,
  XAxis,
  YAxis,
} from "recharts";

import { ChartTooltip } from "./ChartTooltip";
import { themeColors } from "@/styles/theme";

interface SeriesDef {
  dataKey: string;
  name: string;
  color: string;
  strokeDasharray?: string;
}

interface LineChartCardProps {
  data: Array<Record<string, string | number>>;
  series: SeriesDef[];
  xKey: string;
  height?: number;
  yDomain?: [number, number];
}

export function LineChartCard({
  data,
  series,
  xKey,
  height = 280,
  yDomain,
}: LineChartCardProps) {
  return (
    <ResponsiveContainer width="100%" height={height}>
      <LineChart data={data} margin={{ top: 8, right: 16, left: 0, bottom: 8 }}>
        <CartesianGrid stroke={themeColors.dark.border} strokeDasharray="3 3" />
        <XAxis
          dataKey={xKey}
          tick={{ fontSize: 11, fill: themeColors.dark.textMuted }}
          tickLine={false}
          axisLine={{ stroke: themeColors.dark.border }}
        />
        <YAxis
          tick={{ fontSize: 11, fill: themeColors.dark.textMuted }}
          tickLine={false}
          axisLine={{ stroke: themeColors.dark.border }}
          domain={yDomain}
        />
        <Tooltip content={<ChartTooltip />} cursor={{ stroke: themeColors.dark.border }} />
        <Legend
          wrapperStyle={{ fontSize: 12, color: themeColors.dark.textLight }}
          iconType="circle"
        />
        {series.map((s) => (
          <Line
            key={s.dataKey}
            type="monotone"
            dataKey={s.dataKey}
            name={s.name}
            stroke={s.color}
            strokeWidth={2}
            strokeDasharray={s.strokeDasharray}
            dot={{ fill: s.color, r: 3 }}
            activeDot={{ r: 5 }}
          />
        ))}
      </LineChart>
    </ResponsiveContainer>
  );
}
