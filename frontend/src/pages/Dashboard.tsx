import { useEffect } from "react";
import {
  Activity,
  CalendarClock,
  CheckCircle2,
  Clock,
  Gauge,
  Users,
} from "lucide-react";

import { GitActivityPanel } from "@/components/dashboard/GitActivityPanel";
import { LoadingSpinner } from "@/components/common/LoadingSpinner";
import { MetricCard } from "@/components/dashboard/MetricCard";
import { ProjectProgressChart } from "@/components/dashboard/ProjectProgressChart";
import { TaskDeadlineChart } from "@/components/dashboard/TaskDeadlineChart";
import { TaskOverviewChart } from "@/components/dashboard/TaskOverviewChart";
import { TaskStatusChart } from "@/components/dashboard/TaskStatusChart";
import { TeamPerformanceTable } from "@/components/dashboard/TeamPerformanceTable";
import { useAppDispatch, useAppSelector } from "@/store/hooks";
import { useMetrics } from "@/hooks/useMetrics";
import { fetchProjectsThunk } from "@/store/slices/projectSlice";
import { showToast } from "@/store/slices/uiSlice";
import { dashboardApi } from "@/services/dashboard";
import { formatDate, formatRelative } from "@/utils/formatters";
import { Button } from "@/components/common/Button";
import { Card } from "@/components/common/Card";

export function DashboardPage() {
  const dispatch = useAppDispatch();
  const { data, status, error, lastUpdated, projectId } = useMetrics();
  const team = useAppSelector((state) => state.performance.team);
  const performanceLoading = useAppSelector(
    (state) => state.performance.status === "loading",
  );

  useEffect(() => {
    dispatch(fetchProjectsThunk());
  }, [dispatch]);

  useEffect(() => {
    if (error) {
      dispatch(
        showToast({
          title: "Dashboard error",
          description: error,
          variant: "danger",
        }),
      );
    }
  }, [error, dispatch]);

  if (!projectId) {
    return (
      <Card title="No project selected">
        <p className="text-sm text-ws-dark-600">
          Choose a project from the header to view its dashboard.
        </p>
      </Card>
    );
  }

  if (status === "loading" && !data) {
    return (
      <div className="flex h-64 items-center justify-center">
        <LoadingSpinner label="Loading dashboard" />
      </div>
    );
  }

  if (!data) {
    return (
      <Card title="Dashboard unavailable">
        <p className="text-sm text-ws-dark-600">
          {error ?? "Metrics could not be loaded. Try syncing GitHub or refreshing."}
        </p>
      </Card>
    );
  }

  const sync = async () => {
    try {
      const result = await dashboardApi.syncGitHub(projectId);
      dispatch(
        showToast({
          title: "GitHub sync complete",
          description: `${result.new_commits} new commits, ${result.new_pull_requests} new PRs.`,
          variant: "success",
        }),
      );
    } catch (err) {
      dispatch(
        showToast({
          title: "Sync failed",
          description: err instanceof Error ? err.message : "Unknown error",
          variant: "danger",
        }),
      );
    }
  };

  return (
    <div className="flex flex-col gap-5">
      <header className="flex flex-col gap-2 sm:flex-row sm:items-end sm:justify-between">
        <div>
          <h1 className="text-2xl">Dashboard</h1>
          <p className="text-sm text-ws-dark-600">
            {data.project_name} · {data.project_status.replace("_", " ")} ·{" "}
            {Number(data.project_progress).toFixed(0)}% complete
          </p>
        </div>
        <div className="flex flex-wrap items-center gap-3">
          <span className="text-xs text-ws-dark-600">
            Last updated {lastUpdated ? formatRelative(new Date(lastUpdated)) : "—"}
          </span>
          <Button variant="secondary" size="sm" onClick={sync}>
            Sync GitHub
          </Button>
        </div>
      </header>

      <section className="grid gap-4 grid-cols-fit">
        <MetricCard
          title="Project Progress"
          value={`${Number(data.project_progress).toFixed(0)}%`}
          icon={<Gauge size={22} />}
          color="blue"
          trend={Number(data.project_progress)}
          subtext="Overall completion"
        />
        <MetricCard
          title="Tasks Completed"
          value={data.tasks_completed.value ?? 0}
          unit={`/ ${data.tasks_completed.total ?? 0}`}
          icon={<CheckCircle2 size={22} />}
          color="green"
          trend={data.tasks_completed.change_percent ?? 0}
          subtext="vs yesterday"
        />
        <MetricCard
          title="On-Time Rate"
          value={`${(data.on_time_tasks.percentage ?? 0).toFixed(0)}%`}
          icon={<Clock size={22} />}
          color="cyan"
          trend={data.on_time_tasks.change_percent ?? 0}
          subtext="vs yesterday"
        />
        <MetricCard
          title="Overdue"
          value={data.overdue_tasks.count ?? 0}
          icon={<CalendarClock size={22} />}
          color="red"
          trend={data.overdue_tasks.change ?? 0}
          subtext="open & past due"
        />
        <MetricCard
          title="Active Members"
          value={data.active_members.count ?? 0}
          unit={data.active_members.total ? `/ ${data.active_members.total}` : undefined}
          icon={<Users size={22} />}
          color="purple"
          trend={data.active_members.change ?? 0}
          subtext="last 14 days"
        />
        <MetricCard
          title="Productivity"
          value={(data.avg_productivity_score.score ?? 0).toFixed(1)}
          icon={<Activity size={22} />}
          color="orange"
          trend={data.avg_productivity_score.change ?? 0}
          subtext="team average"
        />
      </section>

      <section className="grid gap-4 lg:grid-cols-12">
        <div className="lg:col-span-5">
          <TeamPerformanceTable
            members={team.length ? team : data.team_performance}
            loading={performanceLoading}
          />
        </div>
        <div className="lg:col-span-4">
          <TaskOverviewChart overview={data.task_overview} />
        </div>
        <div className="lg:col-span-3">
          <Card title="Project Snapshot">
            <ul className="space-y-3 text-sm">
              <li className="flex items-center justify-between">
                <span className="text-ws-dark-600">Status</span>
                <span className="font-semibold text-ws-dark-800 capitalize">
                  {data.project_status.replace("_", " ").toLowerCase()}
                </span>
              </li>
              <li className="flex items-center justify-between">
                <span className="text-ws-dark-600">Last sync</span>
                <span className="font-semibold text-ws-dark-800">
                  {lastUpdated ? formatRelative(new Date(lastUpdated)) : "—"}
                </span>
              </li>
              <li className="flex items-center justify-between">
                <span className="text-ws-dark-600">Next refresh</span>
                <span className="font-semibold text-ws-dark-800">
                  {lastUpdated
                    ? formatDate(
                        new Date(lastUpdated + 5 * 60 * 1000),
                        "p",
                      )
                    : "—"}
                </span>
              </li>
            </ul>
          </Card>
        </div>
      </section>

      <section className="grid gap-4 lg:grid-cols-12">
        <div className="lg:col-span-12">
          <GitActivityPanel
            activity={data.git_activity}
            commitsOverTime={data.commits_over_time}
            topContributors={data.top_contributors}
          />
        </div>
      </section>

      <section className="grid gap-4 lg:grid-cols-3">
        <ProjectProgressChart
          data={data.project_progress_chart}
          overall={Number(data.project_progress)}
          estimatedCompletion={
            data.project_progress_chart.length
              ? data.project_progress_chart[data.project_progress_chart.length - 1].date
              : null
          }
          daysRemaining={
            (data.project_progress_chart.length || 0) === 0
              ? 0
              : Math.max(
                  0,
                  Math.round(
                    100 -
                      Number(
                        data.project_progress_chart[
                          data.project_progress_chart.length - 1
                        ].actual,
                      ),
                  ),
                )
          }
        />
        <TaskStatusChart points={data.task_status_chart} />
        <TaskDeadlineChart points={data.task_deadline_chart} />
      </section>
    </div>
  );
}
