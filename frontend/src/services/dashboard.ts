import { apiGet, apiPost } from "./api";
import type {
  DashboardMetrics,
  TeamMember,
  WeeklyComparison,
} from "@/types";

export const dashboardApi = {
  dashboard(projectId: string) {
    return apiGet<DashboardMetrics>("/dashboard", {
      params: { project_id: projectId },
    });
  },
  teamPerformance(projectId: string) {
    return apiGet<TeamMember[]>("/team-performance", {
      params: { project_id: projectId },
    });
  },
  weeklyPerformance(projectId: string) {
    return apiGet<WeeklyComparison[]>("/team-performance/weekly", {
      params: { project_id: projectId },
    });
  },
  syncGitHub(projectId: string) {
    return apiPost<{ project_id: string; new_commits: number; new_pull_requests: number }>(
      `/github/sync`,
      undefined,
      { params: { project_id: projectId } },
    );
  },
};
