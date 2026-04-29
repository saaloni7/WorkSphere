import type { HTMLAttributes, ReactNode } from "react";

import { cn } from "@/utils/helpers";

export interface CardProps extends Omit<HTMLAttributes<HTMLDivElement>, "title"> {
  title?: ReactNode;
  subtitle?: ReactNode;
  headerAction?: ReactNode;
  bodyClassName?: string;
}

export function Card({
  className,
  title,
  subtitle,
  headerAction,
  bodyClassName,
  children,
  ...rest
}: CardProps) {
  const hasHeader = Boolean(title || subtitle || headerAction);
  return (
    <div className={cn("card ws-fade-in", className)} {...rest}>
      {hasHeader && (
        <header className="card-header">
          <div>
            {title && <h3 className="card-title">{title}</h3>}
            {subtitle && <p className="card-subtitle mt-1">{subtitle}</p>}
          </div>
          {headerAction && <div className="flex items-center gap-2">{headerAction}</div>}
        </header>
      )}
      <div className={cn(bodyClassName)}>{children}</div>
    </div>
  );
}
