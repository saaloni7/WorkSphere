import { apiDelete, apiGet, apiPost, apiPut } from "./api";
import type {
  PerformanceScore,
  PerformanceTrendRecord,
  User,
} from "@/types";

export const usersApi = {
  list(params?: { role?: string; is_active?: boolean; limit?: number; offset?: number }) {
    return apiGet<User[]>("/users", { params });
  },
  get(id: string) {
    return apiGet<User>(`/users/${id}`);
  },
  create(payload: Partial<User> & { password?: string }) {
    return apiPost<User>("/users", payload);
  },
  update(id: string, payload: Partial<User>) {
    return apiPut<User>(`/users/${id}`, payload);
  },
  remove(id: string) {
    return apiDelete<void>(`/users/${id}`);
  },
  performance(id: string, projectId: string) {
    return apiGet<PerformanceScore | null>(`/users/${id}/performance`, {
      params: { project_id: projectId },
    });
  },
  performanceTrend(id: string, days = 90) {
    return apiGet<PerformanceTrendRecord[]>(`/users/${id}/performance-trend`, {
      params: { days },
    });
  },
};
