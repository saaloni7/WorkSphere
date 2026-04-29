import { useEffect } from "react";

import { useAppDispatch, useAppSelector } from "@/store/hooks";
import { fetchDashboardThunk } from "@/store/slices/metricsSlice";
import { fetchTeamPerformanceThunk } from "@/store/slices/performanceSlice";
import { POLLING_INTERVAL } from "@/utils/constants";

export function useMetrics() {
  const dispatch = useAppDispatch();
  const projectId = useAppSelector((state) => state.project.selectedId);
  const metrics = useAppSelector((state) => state.metrics);

  useEffect(() => {
    if (!projectId) return;
    dispatch(fetchDashboardThunk(projectId));
    dispatch(fetchTeamPerformanceThunk(projectId));

    const interval = window.setInterval(() => {
      dispatch(fetchDashboardThunk(projectId));
      dispatch(fetchTeamPerformanceThunk(projectId));
    }, POLLING_INTERVAL);

    return () => {
      window.clearInterval(interval);
    };
  }, [dispatch, projectId]);

  return {
    data: metrics.data,
    status: metrics.status,
    error: metrics.error,
    lastUpdated: metrics.lastUpdated,
    projectId,
  };
}
