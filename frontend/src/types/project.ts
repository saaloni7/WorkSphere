export type ProjectStatus =
  | "PLANNING"
  | "IN_PROGRESS"
  | "COMPLETED"
  | "ON_HOLD";

export interface Project {
  id: string;
  name: string;
  description: string | null;
  manager_id: string | null;
  start_date: string | null;
  end_date: string | null;
  status: ProjectStatus;
  planned_completion: string | null;
  actual_completion: string | null;
  repository_url: string | null;
  created_at: string;
  updated_at: string;
}

export interface ProjectMetrics {
  id: string;
  project_id: string;
  metric_date: string;
  total_tasks: number;
  tasks_to_do: number;
  tasks_in_progress: number;
  tasks_done: number;
  tasks_overdue: number;
  completion_percentage: number;
  on_time_percentage: number;
  total_commits: number;
  total_prs: number;
  merged_prs: number;
  branches_count: number;
  team_members_active: number;
  avg_productivity_score: number;
  planned_progress: number;
  actual_progress: number;
  planned_completion_date: string | null;
  days_remaining: number;
}
