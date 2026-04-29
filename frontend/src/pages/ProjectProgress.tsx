import { useEffect } from "react";

import { Card } from "@/components/common/Card";
import { LoadingSpinner } from "@/components/common/LoadingSpinner";
import { ProjectProgressChart } from "@/components/dashboard/ProjectProgressChart";
import { TaskStatusChart } from "@/components/dashboard/TaskStatusChart";
import { TaskDeadlineChart } from "@/components/dashboard/TaskDeadlineChart";
import { useAppDispatch, useAppSelector } from "@/store/hooks";
import { fetchDashboardThunk } from "@/store/slices/metricsSlice";
import { formatDate } from "@/utils/formatters";

export function ProjectProgressPage() {
  const dispatch = useAppDispatch();
  const projectId = useAppSelector((state) => state.project.selectedId);
  const metrics = useAppSelector((state) => state.metrics);
  const project = useAppSelector((state) =>
    state.project.items.find((p) => p.id === projectId) ?? null,
  );

  useEffect(() => {
    if (!projectId) return;
    dispatch(fetchDashboardThunk(projectId));
  }, [dispatch, projectId]);

  if (!projectId) {
    return (
      <Card title="No project selected">
        <p className="text-sm text-ws-dark-600">
          Pick a project to see its planned vs. actual progress.
        </p>
      </Card>
    );
  }

  if (metrics.status === "loading" && !metrics.data) {
    return (
      <div className="flex h-64 items-center justify-center">
        <LoadingSpinner label="Calculating progress" />
      </div>
    );
  }

  if (!metrics.data) return null;

  return (
    <div className="flex flex-col gap-4">
      <header>
        <h1 className="text-2xl">Project Progress</h1>
        <p className="text-sm text-ws-dark-600">
          {project ? project.name : "—"} · planned completion{" "}
          {project?.planned_completion ? formatDate(project.planned_completion) : "—"}
        </p>
      </header>

      <ProjectProgressChart
        data={metrics.data.project_progress_chart}
        overall={Number(metrics.data.project_progress)}
        estimatedCompletion={project?.planned_completion ?? null}
        daysRemaining={
          project?.end_date
            ? Math.max(
                0,
                Math.round(
                  (new Date(project.end_date).getTime() - Date.now()) /
                    (1000 * 60 * 60 * 24),
                ),
              )
            : 0
        }
      />

      <div className="grid gap-4 lg:grid-cols-2">
        <TaskStatusChart points={metrics.data.task_status_chart} />
        <TaskDeadlineChart points={metrics.data.task_deadline_chart} />
      </div>
    </div>
  );
}
