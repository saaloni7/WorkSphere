export type PerformanceTrend = "IMPROVING" | "DECLINING" | "STABLE";

export interface PerformanceScore {
  id: string;
  user_id: string;
  project_id: string;
  score_date: string;
  commits_count: number;
  lines_added: number;
  lines_deleted: number;
  productivity_score: number;
  tasks_completed: number;
  tasks_on_time: number;
  tasks_late: number;
  completion_efficiency: number;
  pr_reviews_given: number;
  helpful_comments: number;
  mentoring_sessions: number;
  collaboration_score: number;
  overall_score: number;
}

export interface PerformanceTrendRecord {
  id: string;
  user_id: string;
  project_id: string;
  score_date: string;
  previous_score: number;
  current_score: number;
  change_points: number;
  trend: PerformanceTrend;
}

export interface TeamMember {
  user_id: string;
  full_name: string;
  email: string;
  avatar_url: string | null;
  role: string;
  overall_score: number;
  productivity_score: number;
  completion_efficiency: number;
  collaboration_score: number;
  status_label: string;
  trend: PerformanceTrend;
  change_points: number;
}

export interface WeeklyComparison {
  user_id: string;
  full_name: string;
  current_week_score: number;
  previous_week_score: number;
  change_points: number;
  trend: PerformanceTrend;
}
