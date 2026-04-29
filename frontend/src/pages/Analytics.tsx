import { useEffect } from "react";

import { Card } from "@/components/common/Card";
import { LoadingSpinner } from "@/components/common/LoadingSpinner";
import { LineChartCard } from "@/components/charts/LineChartCard";
import { BarChartCard } from "@/components/charts/BarChartCard";
import { useAppDispatch, useAppSelector } from "@/store/hooks";
import { fetchDashboardThunk } from "@/store/slices/metricsSlice";
import { fetchTeamPerformanceThunk } from "@/store/slices/performanceSlice";
import { chartPalette } from "@/styles/theme";
import { format, parseISO } from "date-fns";

export function AnalyticsPage() {
  const dispatch = useAppDispatch();
  const projectId = useAppSelector((state) => state.project.selectedId);
  const metrics = useAppSelector((state) => state.metrics);
  const team = useAppSelector((state) => state.performance.team);

  useEffect(() => {
    if (!projectId) return;
    dispatch(fetchDashboardThunk(projectId));
    dispatch(fetchTeamPerformanceThunk(projectId));
  }, [dispatch, projectId]);

  if (!projectId) {
    return (
      <Card title="No project selected">
        <p className="text-sm text-ws-dark-600">
          Choose a project to view advanced analytics.
        </p>
      </Card>
    );
  }

  if (metrics.status === "loading" && !metrics.data) {
    return (
      <div className="flex h-64 items-center justify-center">
        <LoadingSpinner label="Loading analytics" />
      </div>
    );
  }

  if (!metrics.data) return null;

  const commitTrend = metrics.data.commits_over_time.map((p) => ({
    date: safe(p.date),
    commits: p.commits,
  }));
  const topPerformers = team
    .slice(0, 6)
    .map((m) => ({ name: m.full_name, score: Number(m.overall_score) }));

  return (
    <div className="flex flex-col gap-4">
      <header>
        <h1 className="text-2xl">Analytics</h1>
        <p className="text-sm text-ws-dark-600">
          Aggregate trends across the project and team.
        </p>
      </header>

      <div className="grid gap-4 lg:grid-cols-2">
        <Card title="Commit velocity (7d)">
          <LineChartCard
            data={commitTrend}
            xKey="date"
            series={[
              { dataKey: "commits", name: "Commits", color: chartPalette.actual },
            ]}
            height={260}
          />
        </Card>
        <Card title="Top performers">
          {topPerformers.length === 0 ? (
            <p className="py-12 text-center text-sm text-ws-dark-600">
              No scores yet for this project.
            </p>
          ) : (
            <BarChartCard
              data={topPerformers}
              xKey="name"
              yKey="score"
              layout="vertical"
              height={260}
              showValueLabels
              colors={[
                "#4F7CFF",
                "#22C55E",
                "#A855F7",
                "#F59E0B",
                "#22D3EE",
                "#EF4444",
              ]}
              yDomain={[0, 100]}
            />
          )}
        </Card>
      </div>
    </div>
  );
}

function safe(value: string) {
  try {
    return format(parseISO(value), "MMM d");
  } catch {
    return value;
  }
}
