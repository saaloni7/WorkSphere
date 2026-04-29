import type { ReactNode } from "react";
import { ArrowDownRight, ArrowUpRight, Minus } from "lucide-react";

import { cn } from "@/utils/helpers";

type MetricColor = "blue" | "green" | "purple" | "red" | "orange" | "cyan";

interface MetricCardProps {
  title: string;
  value: ReactNode;
  unit?: string;
  subtext?: string;
  icon: ReactNode;
  color?: MetricColor;
  trend?: number | null;
  trendLabel?: string;
  onClick?: () => void;
  className?: string;
}

const colorMap: Record<MetricColor, { bg: string; ring: string; icon: string }> = {
  blue: { bg: "#EDF2FF", ring: "ring-ws-primary-400/30", icon: "#4F7CFF" },
  green: { bg: "#ECFDF5", ring: "ring-ws-success-500/30", icon: "#10B981" },
  purple: { bg: "#F3E8FF", ring: "ring-ws-purple-400/30", icon: "#A855F7" },
  red: { bg: "#FEF2F2", ring: "ring-ws-danger-500/30", icon: "#EF4444" },
  orange: { bg: "#FFFBEB", ring: "ring-ws-warning-600/30", icon: "#F59E0B" },
  cyan: { bg: "#ECFEFF", ring: "ring-ws-info-400/30", icon: "#22D3EE" },
};

export function MetricCard({
  title,
  value,
  unit,
  subtext,
  icon,
  color = "blue",
  trend,
  trendLabel,
  onClick,
  className,
}: MetricCardProps) {
  const palette = colorMap[color];
  const trendValue = trend ?? 0;
  const TrendIcon =
    trendValue > 0 ? ArrowUpRight : trendValue < 0 ? ArrowDownRight : Minus;
  const trendColor =
    trendValue > 0
      ? "text-ws-success-500"
      : trendValue < 0
        ? "text-ws-danger-500"
        : "text-ws-dark-600";

  return (
    <button
      type="button"
      onClick={onClick}
      className={cn(
        "card group flex w-full items-start gap-4 text-left transition-all duration-fast",
        "hover:-translate-y-0.5 hover:shadow-lg",
        onClick ? "cursor-pointer" : "cursor-default",
        className,
      )}
    >
      <span
        className={cn(
          "flex h-14 w-14 shrink-0 items-center justify-center rounded-xl ring-1 transition-transform group-hover:scale-105",
          palette.ring,
        )}
        style={{ background: palette.bg, color: palette.icon }}
      >
        {icon}
      </span>
      <div className="min-w-0 flex-1">
        <p className="text-xs uppercase tracking-wide text-ws-dark-600">{title}</p>
        <div className="mt-1 flex items-baseline gap-2">
          <span className="font-heading text-3xl font-bold text-ws-dark-800">
            {value}
          </span>
          {unit && <span className="text-sm text-ws-dark-600">{unit}</span>}
        </div>
        <div className="mt-2 flex items-center gap-2 text-xs">
          {trend !== null && trend !== undefined && (
            <span className={cn("inline-flex items-center gap-1 font-semibold", trendColor)}>
              <TrendIcon size={14} />
              {Math.abs(trendValue).toFixed(0)}%
            </span>
          )}
          {(subtext || trendLabel) && (
            <span className="text-ws-dark-600">{subtext ?? trendLabel}</span>
          )}
        </div>
      </div>
    </button>
  );
}
