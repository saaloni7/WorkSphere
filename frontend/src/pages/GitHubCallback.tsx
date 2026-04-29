import { useEffect, useRef } from "react";
import { useNavigate, useSearchParams } from "react-router-dom";

import { LoadingSpinner } from "@/components/common/LoadingSpinner";
import { useAppDispatch } from "@/store/hooks";
import { githubLoginThunk } from "@/store/slices/authSlice";
import { showToast } from "@/store/slices/uiSlice";

export function GitHubCallbackPage() {
  const dispatch = useAppDispatch();
  const navigate = useNavigate();
  const [params] = useSearchParams();
  const handled = useRef(false);

  useEffect(() => {
    if (handled.current) return;
    handled.current = true;
    const code = params.get("code");
    const state = params.get("state") ?? undefined;
    if (!code) {
      dispatch(
        showToast({
          title: "GitHub auth failed",
          description: "Missing OAuth code in callback URL.",
          variant: "danger",
        }),
      );
      navigate("/login", { replace: true });
      return;
    }
    dispatch(githubLoginThunk({ code, state }))
      .unwrap()
      .then(() => {
        dispatch(showToast({ title: "Signed in with GitHub", variant: "success" }));
        navigate("/", { replace: true });
      })
      .catch((err) => {
        dispatch(
          showToast({
            title: "GitHub auth failed",
            description: typeof err === "string" ? err : "Could not sign in.",
            variant: "danger",
          }),
        );
        navigate("/login", { replace: true });
      });
  }, [dispatch, navigate, params]);

  return (
    <div className="flex min-h-screen items-center justify-center">
      <LoadingSpinner label="Finalising GitHub sign-in" />
    </div>
  );
}
