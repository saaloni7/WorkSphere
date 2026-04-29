export const APP_NAME = import.meta.env.VITE_APP_NAME ?? "WorkSphere";
export const API_URL = import.meta.env.VITE_API_URL ?? "/api";
export const POLLING_INTERVAL = Number(
  import.meta.env.VITE_POLLING_INTERVAL ?? 300_000,
);
export const GITHUB_CLIENT_ID = import.meta.env.VITE_GITHUB_CLIENT_ID ?? "";
export const GITHUB_REDIRECT_URI =
  import.meta.env.VITE_GITHUB_REDIRECT_URI ??
  `${window.location.origin}/auth/github/callback`;

export const ACCESS_TOKEN_KEY = "ws_access_token";
export const REFRESH_TOKEN_KEY = "ws_refresh_token";
export const SELECTED_PROJECT_KEY = "ws_selected_project_id";
export const THEME_KEY = "ws_theme";

export const TASK_STATUS_LABEL: Record<string, string> = {
  TO_DO: "To Do",
  IN_PROGRESS: "In Progress",
  DONE: "Done",
  BLOCKED: "Blocked",
};

export const TASK_PRIORITY_LABEL: Record<string, string> = {
  HIGH: "High",
  MEDIUM: "Medium",
  LOW: "Low",
};

export const ROLE_LABEL: Record<string, string> = {
  ADMIN: "Admin",
  MANAGER: "Manager",
  DEVELOPER: "Developer",
  DESIGNER: "Designer",
};
