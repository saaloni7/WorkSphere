import {
  Bar,
  BarChart,
  CartesianGrid,
  Cell,
  LabelList,
  ResponsiveContainer,
  Tooltip,
  XAxis,
  YAxis,
} from "recharts";

import { ChartTooltip } from "./ChartTooltip";
import { themeColors } from "@/styles/theme";

interface BarChartCardProps {
  data: Array<Record<string, string | number>>;
  xKey: string;
  yKey: string;
  colors?: string[];
  layout?: "horizontal" | "vertical";
  height?: number;
  showValueLabels?: boolean;
  yDomain?: [number, number];
}

export function BarChartCard({
  data,
  xKey,
  yKey,
  colors,
  layout = "horizontal",
  height = 280,
  showValueLabels = false,
  yDomain,
}: BarChartCardProps) {
  return (
    <ResponsiveContainer width="100%" height={height}>
      <BarChart
        data={data}
        layout={layout}
        margin={{ top: 16, right: 16, left: 0, bottom: 8 }}
      >
        <CartesianGrid stroke={themeColors.dark.border} strokeDasharray="3 3" />
        {layout === "horizontal" ? (
          <>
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
              allowDecimals={false}
            />
          </>
        ) : (
          <>
            <XAxis
              type="number"
              tick={{ fontSize: 11, fill: themeColors.dark.textMuted }}
              tickLine={false}
              axisLine={{ stroke: themeColors.dark.border }}
              domain={yDomain}
              allowDecimals={false}
            />
            <YAxis
              dataKey={xKey}
              type="category"
              tick={{ fontSize: 11, fill: themeColors.dark.textMuted }}
              tickLine={false}
              axisLine={{ stroke: themeColors.dark.border }}
              width={120}
            />
          </>
        )}
        <Tooltip
          content={<ChartTooltip />}
          cursor={{ fill: "rgba(79,124,255,0.08)" }}
        />
        <Bar dataKey={yKey} radius={[6, 6, 0, 0]}>
          {data.map((_, index) => (
            <Cell
              key={`cell-${index}`}
              fill={colors ? colors[index % colors.length] : themeColors.primary}
            />
          ))}
          {showValueLabels && (
            <LabelList
              dataKey={yKey}
              position={layout === "horizontal" ? "top" : "right"}
              fill={themeColors.dark.textLight}
              style={{ fontSize: 11 }}
            />
          )}
        </Bar>
      </BarChart>
    </ResponsiveContainer>
  );
}
