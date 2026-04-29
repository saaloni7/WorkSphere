export type TaskStatus = "TO_DO" | "IN_PROGRESS" | "DONE" | "BLOCKED";
export type TaskPriority = "HIGH" | "MEDIUM" | "LOW";

export interface Task {
  id: string;
  project_id: string;
  title: string;
  description: string | null;
  assigned_to: string | null;
  status: TaskStatus;
  priority: TaskPriority;
  due_date: string | null;
  completed_date: string | null;
  estimated_hours: number | null;
  actual_hours: number | null;
  created_by: string | null;
  created_at: string;
  updated_at: string;
}

export interface TaskCreatePayload {
  project_id: string;
  title: string;
  description?: string | null;
  assigned_to?: string | null;
  status?: TaskStatus;
  priority?: TaskPriority;
  due_date?: string | null;
  estimated_hours?: number | null;
}

export interface TaskUpdatePayload extends Partial<TaskCreatePayload> {
  completed_date?: string | null;
  actual_hours?: number | null;
}
