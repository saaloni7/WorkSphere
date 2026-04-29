import { Card } from "@/components/common/Card";
import { DonutChartCard, type DonutSlice } from "@/components/charts/DonutChartCard";
import { chartPalette } from "@/styles/theme";
import type { TaskDeadlinePoint } from "@/types";

interface Props {
  points: TaskDeadlinePoint[];
}

const COLOR_FOR: Record<string, string> = {
  "On Track": chartPalette.onTrack,
  "Due this week": chartPalette.atRisk,
  "Due later": chartPalette.notStarted,
  Overdue: chartPalette.overdue,
  "No due date": "#9CA3AF",
};

export function TaskDeadlineChart({ points }: Props) {
  const total = points.reduce((sum, p) => sum + p.count, 0);
  const slices: DonutSlice[] = points.map((p) => ({
    name: p.label,
    value: p.count,
    color: COLOR_FOR[p.label] ?? chartPalette.toDo,
  }));

  return (
    <Card title="Task Deadlines" subtitle="Distribution by deadline status">
      <DonutChartCard
        data={slices}
        centerLabel="Total Tasks"
        centerValue={total}
        height={240}
      />
      <ul className="mt-4 grid grid-cols-2 gap-2 text-sm">
        {slices.map((slice) => {
          const pct = total === 0 ? 0 : Math.round((slice.value / total) * 100);
          return (
            <li key={slice.name} className="flex items-center gap-2">
              <span
                className="inline-block h-2.5 w-2.5 rounded-full"
                style={{ background: slice.color }}
              />
              <span className="text-ws-dark-700 flex-1">{slice.name}</span>
              <span className="font-semibold text-ws-dark-800">
                {slice.value}{" "}
                <span className="text-xs text-ws-dark-600">({pct}%)</span>
              </span>
            </li>
          );
        })}
      </ul>
    </Card>
  );
}
