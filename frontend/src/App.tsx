import { useEffect } from "react";
import { Navigate, Route, Routes, useLocation } from "react-router-dom";

import { DashboardLayout } from "@/components/layout/DashboardLayout";
import { LoadingSpinner } from "@/components/common/LoadingSpinner";
import { useAppDispatch, useAppSelector } from "@/store/hooks";
import { fetchMeThunk } from "@/store/slices/authSlice";
import { fetchProjectsThunk } from "@/store/slices/projectSlice";
import { AnalyticsPage } from "@/pages/Analytics";
import { DashboardPage } from "@/pages/Dashboard";
import { GitActivityPage } from "@/pages/GitActivity";
import { GitHubCallbackPage } from "@/pages/GitHubCallback";
import { LoginPage } from "@/pages/LoginPage";
import { NotFoundPage } from "@/pages/NotFound";
import { ProjectProgressPage } from "@/pages/ProjectProgress";
import { TaskBoardPage } from "@/pages/TaskBoard";
import { TeamPerformancePage } from "@/pages/TeamPerformance";

function ProtectedRoutes() {
  const location = useLocation();
  const auth = useAppSelector((state) => state.auth);

  if (!auth.initialized && auth.status === "loading") {
    return (
      <div className="flex min-h-screen items-center justify-center">
        <LoadingSpinner label="Restoring session" />
      </div>
    );
  }

  if (!auth.user) {
    return <Navigate to="/login" replace state={{ from: location.pathname }} />;
  }
  return <DashboardLayout />;
}

export default function App() {
  const dispatch = useAppDispatch();
  const accessToken = useAppSelector((state) => state.auth.accessToken);
  const isAuthenticated = useAppSelector((state) => Boolean(state.auth.user));

  useEffect(() => {
    if (accessToken) {
      void dispatch(fetchMeThunk());
    }
  }, [dispatch, accessToken]);

  useEffect(() => {
    if (isAuthenticated) {
      void dispatch(fetchProjectsThunk());
    }
  }, [dispatch, isAuthenticated]);

  return (
    <Routes>
      <Route path="/login" element={<LoginPage />} />
      <Route path="/auth/github/callback" element={<GitHubCallbackPage />} />
      <Route element={<ProtectedRoutes />}>
        <Route path="/" element={<DashboardPage />} />
        <Route path="/team" element={<TeamPerformancePage />} />
        <Route path="/tasks" element={<TaskBoardPage />} />
        <Route path="/git" element={<GitActivityPage />} />
        <Route path="/progress" element={<ProjectProgressPage />} />
        <Route path="/analytics" element={<AnalyticsPage />} />
      </Route>
      <Route path="*" element={<NotFoundPage />} />
    </Routes>
  );
}
