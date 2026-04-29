import { apiGet, apiPost } from "./api";
import type {
  AuthTokens,
  GitHubAuthPayload,
  LoginPayload,
  RegisterPayload,
  User,
} from "@/types";

export const authApi = {
  login(payload: LoginPayload) {
    return apiPost<AuthTokens>("/auth/login", payload);
  },
  register(payload: RegisterPayload) {
    return apiPost<AuthTokens>("/auth/register", payload);
  },
  refresh(refreshToken: string) {
    return apiPost<AuthTokens>("/auth/refresh", { refresh_token: refreshToken });
  },
  githubExchange(payload: GitHubAuthPayload) {
    return apiPost<AuthTokens>("/auth/github", payload);
  },
  me() {
    return apiGet<User>("/auth/me");
  },
  logout() {
    return apiPost<void>("/auth/logout");
  },
};
