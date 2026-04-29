import { apiDelete, apiGet, apiPost, apiPut } from "./api";
import type {
  Task,
  TaskCreatePayload,
  TaskStatus,
  TaskUpdatePayload,
} from "@/types";

export const tasksApi = {
  list(params?: {
    projectId?: string;
    status?: TaskStatus;
    assignedTo?: string;
    limit?: number;
    offset?: number;
  }) {
    return apiGet<Task[]>("/tasks", {
      params: {
        project_id: params?.projectId,
        status: params?.status,
        assigned_to: params?.assignedTo,
        limit: params?.limit,
        offset: params?.offset,
      },
    });
  },
  get(id: string) {
    return apiGet<Task>(`/tasks/${id}`);
  },
  create(payload: TaskCreatePayload) {
    return apiPost<Task>("/tasks", payload);
  },
  update(id: string, payload: TaskUpdatePayload) {
    return apiPut<Task>(`/tasks/${id}`, payload);
  },
  updateStatus(id: string, status: TaskStatus) {
    return apiPut<Task>(`/tasks/${id}/status`, { status });
  },
  remove(id: string) {
    return apiDelete<void>(`/tasks/${id}`);
  },
  overdue(projectId?: string) {
    return apiGet<Task[]>("/tasks/overdue", {
      params: { project_id: projectId },
    });
  },
  byDeadline(projectId?: string) {
    return apiGet<Task[]>("/tasks/by-deadline", {
      params: { project_id: projectId },
    });
  },
};
