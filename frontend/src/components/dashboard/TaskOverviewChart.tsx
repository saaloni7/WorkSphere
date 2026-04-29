import { Card } from "@/components/common/Card";
import { DonutChartCard, type DonutSlice } from "@/components/charts/DonutChartCard";
import { chartPalette } from "@/styles/theme";
import { TASK_STATUS_LABEL } from "@/utils/constants";
import type { TaskOverviewSummary } from "@/types";

interface Props {
  overview: TaskOverviewSummary;
}

export function TaskOverviewChart({ overview }: Props) {
  const total =
    overview.to_do + overview.in_progress + overview.done + overview.overdue;

  const slices: DonutSlice[] = [
    { name: TASK_STATUS_LABEL.TO_DO, value: overview.to_do, color: chartPalette.toDo },
    {
      name: TASK_STATUS_LABEL.IN_PROGRESS,
      value: overview.in_progress,
      color: chartPalette.inProgress,
    },
    { name: TASK_STATUS_LABEL.DONE, value: overview.done, color: chartPalette.done },
    { name: "Overdue", value: overview.overdue, color: chartPalette.overdue },
  ];

  return (
    <Card title="Task Overview" subtitle="Across all members">
      <DonutChartCard
        data={slices}
        centerLabel="Total Tasks"
        centerValue={total}
        height={240}
      />
      <ul className="mt-4 grid grid-cols-2 gap-2 text-sm">
        {slices.map((slice) => (
          <li key={slice.name} className="flex items-center gap-2">
            <span
              className="inline-block h-2.5 w-2.5 rounded-full"
              style={{ background: slice.color }}
            />
            <span className="text-ws-dark-700 flex-1">{slice.name}</span>
            <span className="font-semibold text-ws-dark-800">{slice.value}</span>
          </li>
        ))}
      </ul>
    </Card>
  );
}
