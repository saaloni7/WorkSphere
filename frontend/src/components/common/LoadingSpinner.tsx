import { cn } from "@/utils/helpers";

interface LoadingSpinnerProps {
  size?: number;
  className?: string;
  label?: string;
}

export function LoadingSpinner({ size = 28, className, label }: LoadingSpinnerProps) {
  return (
    <div className={cn("flex flex-col items-center justify-center gap-2", className)}>
      <span
        className="inline-block rounded-full border-4 border-ws-primary-400 border-t-transparent spin"
        style={{ width: size, height: size }}
        aria-hidden
      />
      {label && <span className="text-xs text-ws-dark-600">{label}</span>}
    </div>
  );
}
