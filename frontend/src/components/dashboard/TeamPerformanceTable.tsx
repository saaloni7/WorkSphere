import { ArrowDown, ArrowUp, Minus } from "lucide-react";

import { Avatar } from "@/components/common/Avatar";
import { Badge, statusBadgeVariant } from "@/components/common/Badge";
import { Card } from "@/components/common/Card";
import { LoadingSpinner } from "@/components/common/LoadingSpinner";
import { formatScoreColor } from "@/utils/formatters";
import type { TeamMember } from "@/types";

interface Props {
  members: TeamMember[];
  loading?: boolean;
}

export function TeamPerformanceTable({ members, loading }: Props) {
  return (
    <Card title="Team Performance" subtitle="Latest scores per teammate">
      {loading && !members.length ? (
        <div className="flex h-48 items-center justify-center">
          <LoadingSpinner label="Loading scores" />
        </div>
      ) : members.length === 0 ? (
        <p className="py-12 text-center text-sm text-ws-dark-600">
          No performance data available yet for this project.
        </p>
      ) : (
        <div className="max-h-[400px] overflow-x-auto overflow-y-auto rounded-md border border-ws-dark-300">
          <table className="data-table">
            <thead>
              <tr>
                <th>Member</th>
                <th>Score</th>
                <th>Status</th>
                <th className="text-right">Trend</th>
              </tr>
            </thead>
            <tbody>
              {members.map((member) => (
                <tr key={member.user_id}>
                  <td>
                    <div className="flex items-center gap-3">
                      <Avatar name={member.full_name} src={member.avatar_url} size={36} />
                      <div className="min-w-0">
                        <p className="font-semibold text-ws-dark-800 text-truncate max-w-[160px]">
                          {member.full_name}
                        </p>
                        <p className="text-xs text-ws-dark-600 capitalize">
                          {member.role.toLowerCase()}
                        </p>
                      </div>
                    </div>
                  </td>
                  <td>
                    <span
                      className="font-heading text-lg font-semibold"
                      style={{ color: formatScoreColor(Number(member.overall_score)) }}
                    >
                      {Number(member.overall_score).toFixed(1)}
                    </span>
                  </td>
                  <td>
                    <Badge variant={statusBadgeVariant(member.status_label)}>
                      {member.status_label}
                    </Badge>
                  </td>
                  <td className="text-right">
                    <TrendIndicator
                      trend={member.trend}
                      change={Number(member.change_points)}
                    />
                  </td>
                </tr>
              ))}
            </tbody>
          </table>
        </div>
      )}
    </Card>
  );
}

function TrendIndicator({
  trend,
  change,
}: {
  trend: TeamMember["trend"];
  change: number;
}) {
  const Icon = trend === "IMPROVING" ? ArrowUp : trend === "DECLINING" ? ArrowDown : Minus;
  const color =
    trend === "IMPROVING"
      ? "text-ws-success-500"
      : trend === "DECLINING"
        ? "text-ws-danger-500"
        : "text-ws-dark-600";
  return (
    <span className={`inline-flex items-center gap-1 text-sm font-semibold ${color}`}>
      <Icon size={14} />
      {change >= 0 ? "+" : ""}
      {change.toFixed(1)}
    </span>
  );
}
