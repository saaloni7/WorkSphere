import type { HTMLAttributes } from "react";

import { cn } from "@/utils/helpers";

type Variant = "success" | "warning" | "danger" | "info" | "neutral";

export interface BadgeProps extends HTMLAttributes<HTMLSpanElement> {
  variant?: Variant;
}

const map: Record<Variant, string> = {
  success: "badge-success",
  warning: "badge-warning",
  danger: "badge-danger",
  info: "badge-info",
  neutral: "badge-neutral",
};

export function Badge({ variant = "neutral", className, children, ...rest }: BadgeProps) {
  return (
    <span className={cn("badge", map[variant], className)} {...rest}>
      {children}
    </span>
  );
}

export function statusBadgeVariant(label: string): Variant {
  const normalized = label.toLowerCase();
  if (normalized.includes("high") || normalized.includes("good")) return "success";
  if (normalized.includes("average")) return "warning";
  if (normalized.includes("below") || normalized.includes("poor")) return "danger";
  if (normalized.includes("idle")) return "neutral";
  if (normalized.includes("on track") || normalized.includes("done")) return "success";
  if (normalized.includes("risk") || normalized.includes("pending")) return "warning";
  if (normalized.includes("overdue") || normalized.includes("blocked")) return "danger";
  return "info";
}
