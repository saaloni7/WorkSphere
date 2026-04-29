import { useCallback } from "react";

import { logout as logoutAction } from "@/store/slices/authSlice";
import { useAppDispatch, useAppSelector } from "@/store/hooks";

export function useAuth() {
  const dispatch = useAppDispatch();
  const auth = useAppSelector((state) => state.auth);

  const logout = useCallback(() => {
    dispatch(logoutAction());
  }, [dispatch]);

  return {
    user: auth.user,
    accessToken: auth.accessToken,
    isAuthenticated: Boolean(auth.user && auth.accessToken),
    status: auth.status,
    error: auth.error,
    initialized: auth.initialized,
    logout,
  };
}
