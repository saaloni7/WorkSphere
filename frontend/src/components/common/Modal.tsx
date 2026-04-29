import { useEffect, type ReactNode } from "react";

import { cn } from "@/utils/helpers";
import { X } from "lucide-react";

interface ModalProps {
  open: boolean;
  onClose: () => void;
  title?: ReactNode;
  description?: ReactNode;
  children: ReactNode;
  footer?: ReactNode;
  size?: "sm" | "md" | "lg";
}

const sizes = {
  sm: "max-w-sm",
  md: "max-w-lg",
  lg: "max-w-2xl",
};

export function Modal({
  open,
  onClose,
  title,
  description,
  children,
  footer,
  size = "md",
}: ModalProps) {
  useEffect(() => {
    if (!open) return;
    const handler = (e: KeyboardEvent) => e.key === "Escape" && onClose();
    document.addEventListener("keydown", handler);
    document.body.style.overflow = "hidden";
    return () => {
      document.removeEventListener("keydown", handler);
      document.body.style.overflow = "";
    };
  }, [open, onClose]);

  if (!open) return null;
  return (
    <div
      role="dialog"
      aria-modal="true"
      className="fixed inset-0 z-50 flex items-center justify-center bg-black/60 backdrop-blur-sm ws-fade-in"
      onClick={onClose}
    >
      <div
        className={cn(
          "ws-slide-up bg-ws-dark-100 border border-ws-dark-300 rounded-lg shadow-xl w-[92vw] p-6",
          sizes[size],
        )}
        onClick={(e) => e.stopPropagation()}
      >
        <header className="flex items-start justify-between gap-4 pb-3 mb-4 border-b border-ws-dark-300">
          <div>
            {title && <h3 className="card-title">{title}</h3>}
            {description && <p className="card-subtitle mt-1">{description}</p>}
          </div>
          <button
            onClick={onClose}
            className="btn-icon"
            aria-label="Close"
          >
            <X size={18} />
          </button>
        </header>
        <div>{children}</div>
        {footer && (
          <footer className="mt-6 flex justify-end gap-2">{footer}</footer>
        )}
      </div>
    </div>
  );
}
