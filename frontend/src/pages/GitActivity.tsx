import { useEffect } from "react";

import { Button } from "@/components/common/Button";
import { Card } from "@/components/common/Card";
import { GitActivityPanel } from "@/components/dashboard/GitActivityPanel";
import { LoadingSpinner } from "@/components/common/LoadingSpinner";
import { useAppDispatch, useAppSelector } from "@/store/hooks";
import { fetchDashboardThunk } from "@/store/slices/metricsSlice";
import { dashboardApi } from "@/services/dashboard";
import { showToast } from "@/store/slices/uiSlice";

export function GitActivityPage() {
  const dispatch = useAppDispatch();
  const projectId = useAppSelector((state) => state.project.selectedId);
  const metrics = useAppSelector((state) => state.metrics);

  useEffect(() => {
    if (!projectId) return;
    dispatch(fetchDashboardThunk(projectId));
  }, [dispatch, projectId]);

  if (!projectId) {
    return (
      <Card title="No project selected">
        <p className="text-sm text-ws-dark-600">
          Choose a project from the header to view its Git activity.
        </p>
      </Card>
    );
  }

  if (metrics.status === "loading" && !metrics.data) {
    return (
      <div className="flex h-64 items-center justify-center">
        <LoadingSpinner label="Fetching commits" />
      </div>
    );
  }

  if (!metrics.data) return null;

  const sync = async () => {
    try {
      const result = await dashboardApi.syncGitHub(projectId);
      dispatch(
        showToast({
          title: "Synced",
          description: `${result.new_commits} commits / ${result.new_pull_requests} PRs added.`,
          variant: "success",
        }),
      );
      dispatch(fetchDashboardThunk(projectId));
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
    <div className="flex flex-col gap-4">
      <header className="flex flex-wrap items-end justify-between gap-3">
        <div>
          <h1 className="text-2xl">Git Activity</h1>
          <p className="text-sm text-ws-dark-600">
            Live commits and pull requests for this project.
          </p>
        </div>
        <Button variant="secondary" onClick={sync}>
          Sync now
        </Button>
      </header>
      <GitActivityPanel
        activity={metrics.data.git_activity}
        commitsOverTime={metrics.data.commits_over_time}
        topContributors={metrics.data.top_contributors}
      />
    </div>
  );
}
