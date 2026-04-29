import { format, parseISO } from "date-fns";

import { Card } from "@/components/common/Card";
import { LineChartCard } from "@/components/charts/LineChartCard";
import { chartPalette } from "@/styles/theme";
import type { ProjectProgressPoint } from "@/types";

interface Props {
  data: ProjectProgressPoint[];
  overall: number;
  estimatedCompletion: string | null;
  daysRemaining: number;
}

export function ProjectProgressChart({
  data,
  overall,
  estimatedCompletion,
  daysRemaining,
}: Props) {
  const chartData = data.map((p) => ({
    date: safeDate(p.date),
    Planned: Number(p.planned),
    Actual: Number(p.actual),
  }));

  return (
    <Card title="Project Progress" subtitle="Planned vs actual">
      <LineChartCard
        data={chartData}
        xKey="date"
        series={[
          {
            dataKey: "Planned",
            name: "Planned",
            color: chartPalette.planned,
            strokeDasharray: "6 4",
          },
          { dataKey: "Actual", name: "Actual", color: chartPalette.actual },
        ]}
        height={240}
        yDomain={[0, 100]}
      />
      <div className="mt-4 grid grid-cols-3 gap-3 text-center text-xs">
        <Metric label="Overall" value={`${overall.toFixed(0)}%`} tone="text-ws-primary-400" />
        <Metric
          label="Est. Completion"
          value={estimatedCompletion ? safeDate(estimatedCompletion) : "—"}
          tone="text-ws-warning-600"
        />
        <Metric
          label="Days Remaining"
          value={daysRemaining.toString()}
          tone="text-ws-success-500"
        />
      </div>
    </Card>
  );
}

function Metric({ label, value, tone }: { label: string; value: string; tone: string }) {
  return (
    <div className="rounded-md border border-ws-dark-300 bg-ws-dark-50 p-3">
      <p className="text-ws-dark-600">{label}</p>
      <p className={`mt-1 font-heading text-lg font-bold ${tone}`}>{value}</p>
    </div>
  );
}

function safeDate(value: string) {
  try {
    return format(parseISO(value), "MMM d");
  } catch {
    return value;
  }
}
