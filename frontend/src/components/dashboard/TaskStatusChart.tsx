import { Card } from "@/components/common/Card";
import { BarChartCard } from "@/components/charts/BarChartCard";
import { chartPalette } from "@/styles/theme";
import { TASK_STATUS_LABEL } from "@/utils/constants";
import type { TaskStatusPoint } from "@/types";

interface Props {
  points: TaskStatusPoint[];
}

const COLOR_FOR: Record<string, string> = {
  TO_DO: chartPalette.toDo,
  IN_PROGRESS: chartPalette.inProgress,
  DONE: chartPalette.done,
  BLOCKED: "#7C3AED",
  OVERDUE: chartPalette.overdue,
};

export function TaskStatusChart({ points }: Props) {
  const ordered = ["TO_DO", "IN_PROGRESS", "DONE", "BLOCKED"]
    .map((status) => {
      const point = points.find((p) => p.status === status);
      return {
        label: TASK_STATUS_LABEL[status] ?? status,
        value: point?.count ?? 0,
        color: COLOR_FOR[status] ?? chartPalette.toDo,
      };
    })
    .filter((p) => p.value !== undefined);

  return (
    <Card title="Task Status" subtitle="Counts grouped by status">
      <BarChartCard
        data={ordered.map(({ label, value }) => ({ label, value }))}
        xKey="label"
        yKey="value"
        height={240}
        colors={ordered.map((o) => o.color)}
        showValueLabels
      />
      <ul className="mt-4 flex flex-wrap items-center justify-center gap-3 text-xs">
        {ordered.map((o) => (
          <li key={o.label} className="flex items-center gap-2 text-ws-dark-700">
            <span
              className="inline-block h-2.5 w-2.5 rounded-full"
              style={{ background: o.color }}
            />
            {o.label}
          </li>
        ))}
      </ul>
    </Card>
  );
}
