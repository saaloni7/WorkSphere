import { apiGet, apiPost, apiPut } from "./api";
import type { Project, ProjectMetrics } from "@/types";

export interface ProjectCreatePayload {
  name: string;
  description?: string | null;
  start_date?: string | null;
  end_date?: string | null;
  status?: string;
  planned_completion?: string | null;
  repository_url?: string | null;
}

export const projectsApi = {
  list(params?: { status?: string; limit?: number; offset?: number }) {
    return apiGet<Project[]>("/projects", { params });
  },
  get(id: string) {
    return apiGet<Project>(`/projects/${id}`);
  },
  create(payload: ProjectCreatePayload) {
    return apiPost<Project>("/projects", payload);
  },
  update(id: string, payload: Partial<ProjectCreatePayload>) {
    return apiPut<Project>(`/projects/${id}`, payload);
  },
  metrics(id: string) {
    return apiGet<ProjectMetrics>(`/projects/${id}/metrics`);
  },
};
