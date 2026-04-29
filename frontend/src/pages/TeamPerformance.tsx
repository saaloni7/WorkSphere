import { useEffect } from "react";

import { LoadingSpinner } from "@/components/common/LoadingSpinner";
import { TeamPerformanceTable } from "@/components/dashboard/TeamPerformanceTable";
import { Card } from "@/components/common/Card";
import { useAppDispatch, useAppSelector } from "@/store/hooks";
import {
  fetchTeamPerformanceThunk,
  fetchWeeklyPerformanceThunk,
} from "@/store/slices/performanceSlice";
import { Badge } from "@/components/common/Badge";

export function TeamPerformancePage() {
  const dispatch = useAppDispatch();
  const projectId = useAppSelector((state) => state.project.selectedId);
  const { team, weekly, status } = useAppSelector((state) => state.performance);

  useEffect(() => {
    if (!projectId) return;
    dispatch(fetchTeamPerformanceThunk(projectId));
    dispatch(fetchWeeklyPerformanceThunk(projectId));
  }, [dispatch, projectId]);

  if (!projectId) {
    return (
      <Card title="No project selected">
        <p className="text-sm text-ws-dark-600">
          Choose a project from the header to see team performance.
        </p>
      </Card>
    );
  }

  if (status === "loading" && team.length === 0) {
    return (
      <div className="flex h-64 items-center justify-center">
        <LoadingSpinner label="Computing scores" />
      </div>
    );
  }

  return (
    <div className="flex flex-col gap-4">
      <header>
        <h1 className="text-2xl">Team Performance</h1>
        <p className="text-sm text-ws-dark-600">
          Per-user productivity, completion, and collaboration scores.
        </p>
      </header>
      <TeamPerformanceTable members={team} />
      <Card title="Weekly comparison" subtitle="vs previous 7-day window">
        {weekly.length === 0 ? (
          <p className="py-8 text-center text-sm text-ws-dark-600">
            Not enough history yet to compare.
          </p>
        ) : (
          <div className="overflow-x-auto rounded-md border border-ws-dark-300">
            <table className="data-table">
              <thead>
                <tr>
                  <th>Member</th>
                  <th>Current</th>
                  <th>Previous</th>
                  <th>Change</th>
                  <th>Trend</th>
                </tr>
              </thead>
              <tbody>
                {weekly.map((row) => (
                  <tr key={row.user_id}>
                    <td>{row.full_name}</td>
                    <td className="font-semibold">
                      {Number(row.current_week_score).toFixed(1)}
                    </td>
                    <td>{Number(row.previous_week_score).toFixed(1)}</td>
                    <td
                      className={
                        Number(row.change_points) > 0
                          ? "text-ws-success-500 font-semibold"
                          : Number(row.change_points) < 0
                            ? "text-ws-danger-500 font-semibold"
                            : "text-ws-dark-600"
                      }
                    >
                      {Number(row.change_points) >= 0 ? "+" : ""}
                      {Number(row.change_points).toFixed(1)}
                    </td>
                    <td>
                      <Badge
                        variant={
                          row.trend === "IMPROVING"
                            ? "success"
                            : row.trend === "DECLINING"
                              ? "danger"
                              : "neutral"
                        }
                      >
                        {row.trend}
                      </Badge>
                    </td>
                  </tr>
                ))}
              </tbody>
            </table>
          </div>
        )}
      </Card>
    </div>
  );
}
