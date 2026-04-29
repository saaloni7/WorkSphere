import type { TeamMember } from "./performance";

export interface ApiError {
  error: string;
  status_code: number;
  details?: Record<string, unknown>;
}

export interface MetricChange {
  value?: number | null;
  total?: number | null;
  count?: number | null;
  percentage?: number | null;
  score?: number | null;
  change?: number | null;
  change_percent?: number | null;
}

export interface TaskOverviewSummary {
  to_do: number;
  in_progress: number;
  done: number;
  overdue: number;
}

export interface GitActivitySummary {
  commits: number;
  prs: number;
  merged: number;
  branches: number;
}

export interface ProjectProgressPoint {
  date: string;
  planned: number;
  actual: number;
}

export interface TaskStatusPoint {
  status: string;
  count: number;
}

export interface TaskDeadlinePoint {
  label: string;
  count: number;
}

export interface CommitsTimePoint {
  date: string;
  commits: number;
}

export interface TopContributor {
  user_id: string;
  full_name: string;
  avatar_url: string | null;
  commits: number;
  additions: number;
  deletions: number;
}

export interface DashboardMetrics {
  project_id: string;
  project_name: string;
  project_status: string;
  project_progress: number;

  tasks_completed: MetricChange;
  on_time_tasks: MetricChange;
  overdue_tasks: MetricChange;
  active_members: MetricChange;
  avg_productivity_score: MetricChange;

  team_performance: TeamMember[];
  task_overview: TaskOverviewSummary;
  git_activity: GitActivitySummary;

  project_progress_chart: ProjectProgressPoint[];
  task_status_chart: TaskStatusPoint[];
  task_deadline_chart: TaskDeadlinePoint[];
  commits_over_time: CommitsTimePoint[];
  top_contributors: TopContributor[];
}
