import { useEffect, useState } from "react";
import { Navigate, useLocation, useNavigate } from "react-router-dom";
import { Eye, EyeOff, Github, Loader2 } from "lucide-react";

import { Button } from "@/components/common/Button";
import { useAppDispatch, useAppSelector } from "@/store/hooks";
import { loginThunk } from "@/store/slices/authSlice";
import { showToast } from "@/store/slices/uiSlice";
import { APP_NAME, GITHUB_CLIENT_ID, GITHUB_REDIRECT_URI } from "@/utils/constants";
import { validateEmail, validatePassword } from "@/utils/validators";

export function LoginPage() {
  const dispatch = useAppDispatch();
  const navigate = useNavigate();
  const location = useLocation();
  const { user, status, error } = useAppSelector((state) => state.auth);

  const [email, setEmail] = useState("admin@worksphere.io");
  const [password, setPassword] = useState("Admin@12345");
  const [remember, setRemember] = useState(true);
  const [showPassword, setShowPassword] = useState(false);
  const [errors, setErrors] = useState<{ email?: string; password?: string }>({});

  useEffect(() => {
    if (error) {
      dispatch(showToast({ title: "Sign-in failed", description: error, variant: "danger" }));
    }
  }, [error, dispatch]);

  if (user) {
    const target = (location.state as { from?: string } | undefined)?.from ?? "/";
    return <Navigate to={target} replace />;
  }

  const submit = async (event: React.FormEvent) => {
    event.preventDefault();
    const emailError = validateEmail(email);
    const passwordError = validatePassword(password);
    if (emailError || passwordError) {
      setErrors({ email: emailError ?? undefined, password: passwordError ?? undefined });
      return;
    }
    setErrors({});
    try {
      await dispatch(loginThunk({ email, password })).unwrap();
      dispatch(showToast({ title: "Welcome back", variant: "success" }));
      navigate("/");
    } catch {
      // toast already shown via effect
    }
  };

  const githubAuth = () => {
    if (!GITHUB_CLIENT_ID) {
      dispatch(
        showToast({
          title: "GitHub not configured",
          description: "Set VITE_GITHUB_CLIENT_ID in your .env to enable OAuth.",
          variant: "warning",
        }),
      );
      return;
    }
    const url = new URL("https://github.com/login/oauth/authorize");
    url.searchParams.set("client_id", GITHUB_CLIENT_ID);
    url.searchParams.set("redirect_uri", GITHUB_REDIRECT_URI);
    url.searchParams.set("scope", "read:user user:email repo");
    url.searchParams.set("state", crypto.randomUUID());
    window.location.assign(url.toString());
  };

  return (
    <div className="flex min-h-screen items-center justify-center bg-ws-dark-50 px-4">
      <div className="w-full max-w-[400px] rounded-lg border border-ws-dark-300 bg-ws-dark-100 p-8 shadow-xl ws-fade-in">
        <div className="mb-6 flex items-center gap-3">
          <span className="flex h-10 w-10 items-center justify-center rounded-md bg-ws-primary-400 text-white">
            <svg viewBox="0 0 32 32" className="h-5 w-5">
              <path
                d="M9 22 L13 10 L16 18 L19 10 L23 22"
                stroke="currentColor"
                strokeWidth="2.4"
                fill="none"
                strokeLinecap="round"
                strokeLinejoin="round"
              />
            </svg>
          </span>
          <span className="font-heading text-lg font-bold">{APP_NAME}</span>
        </div>
        <h1 className="text-2xl">Welcome Back</h1>
        <p className="mt-1 text-sm text-ws-dark-600">
          Sign in to access your engineering dashboard.
        </p>

        <form onSubmit={submit} className="mt-6 space-y-4">
          <div>
            <label htmlFor="email" className="mb-1 block text-sm text-ws-dark-700">
              Email
            </label>
            <input
              id="email"
              type="email"
              autoComplete="email"
              value={email}
              onChange={(e) => setEmail(e.target.value)}
              className="w-full"
              required
            />
            {errors.email && (
              <p className="mt-1 text-xs text-ws-danger-500">{errors.email}</p>
            )}
          </div>
          <div>
            <label htmlFor="password" className="mb-1 block text-sm text-ws-dark-700">
              Password
            </label>
            <div className="relative">
              <input
                id="password"
                type={showPassword ? "text" : "password"}
                autoComplete="current-password"
                value={password}
                onChange={(e) => setPassword(e.target.value)}
                className="w-full pr-10"
                required
              />
              <button
                type="button"
                onClick={() => setShowPassword((v) => !v)}
                className="btn-icon absolute right-1 top-1/2 -translate-y-1/2"
                aria-label={showPassword ? "Hide password" : "Show password"}
              >
                {showPassword ? <EyeOff size={16} /> : <Eye size={16} />}
              </button>
            </div>
            {errors.password && (
              <p className="mt-1 text-xs text-ws-danger-500">{errors.password}</p>
            )}
          </div>

          <div className="flex items-center justify-between text-sm">
            <label className="flex items-center gap-2 text-ws-dark-700">
              <input
                type="checkbox"
                className="h-4 w-4"
                checked={remember}
                onChange={(e) => setRemember(e.target.checked)}
              />
              Remember me
            </label>
            <a className="text-xs">Forgot password?</a>
          </div>

          <Button
            type="submit"
            variant="primary"
            fullWidth
            isLoading={status === "loading"}
            leftIcon={status === "loading" ? <Loader2 size={16} /> : null}
          >
            Sign In
          </Button>

          <div className="relative my-3">
            <div className="absolute inset-0 flex items-center">
              <div className="w-full border-t border-ws-dark-300" />
            </div>
            <div className="relative flex justify-center text-xs">
              <span className="bg-ws-dark-100 px-2 text-ws-dark-600">or</span>
            </div>
          </div>

          <Button
            type="button"
            variant="secondary"
            fullWidth
            onClick={githubAuth}
            leftIcon={<Github size={16} />}
          >
            Continue with GitHub
          </Button>
        </form>

        <p className="mt-6 text-center text-xs text-ws-dark-600">
          New to {APP_NAME}? <a>Create an account</a>
        </p>
      </div>
    </div>
  );
}
