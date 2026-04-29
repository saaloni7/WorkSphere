import { useEffect } from "react";
import { AlertTriangle, CheckCircle2, Info, X, XCircle } from "lucide-react";

import { dismissToast, type ToastVariant } from "@/store/slices/uiSlice";
import { useAppDispatch, useAppSelector } from "@/store/hooks";

const ICONS: Record<ToastVariant, JSX.Element> = {
  info: <Info size={18} className="text-ws-primary-400" />,
  success: <CheckCircle2 size={18} className="text-ws-success-500" />,
  warning: <AlertTriangle size={18} className="text-ws-warning-600" />,
  danger: <XCircle size={18} className="text-ws-danger-500" />,
};

export function ToastViewport() {
  const dispatch = useAppDispatch();
  const toasts = useAppSelector((state) => state.ui.toasts);

  useEffect(() => {
    if (!toasts.length) return;
    const timers = toasts.map((toast) =>
      window.setTimeout(() => dispatch(dismissToast(toast.id)), 5000),
    );
    return () => timers.forEach((id) => window.clearTimeout(id));
  }, [toasts, dispatch]);

  if (!toasts.length) return null;

  return (
    <div className="pointer-events-none fixed right-4 top-4 z-50 flex flex-col gap-2 sm:right-6 sm:top-6">
      {toasts.map((toast) => (
        <div
          key={toast.id}
          className="pointer-events-auto ws-slide-up flex w-80 max-w-[90vw] items-start gap-3 rounded-lg border border-ws-dark-300 bg-ws-dark-100 p-4 shadow-lg"
          role="status"
        >
          <div className="mt-0.5">{ICONS[toast.variant]}</div>
          <div className="flex-1">
            <p className="font-semibold text-ws-dark-800">{toast.title}</p>
            {toast.description && (
              <p className="mt-1 text-sm text-ws-dark-600">{toast.description}</p>
            )}
          </div>
          <button
            className="btn-icon"
            aria-label="Dismiss"
            onClick={() => dispatch(dismissToast(toast.id))}
          >
            <X size={14} />
          </button>
        </div>
      ))}
    </div>
  );
}
